#!/usr/bin/env python3
"""Replaces the release "latest" with tested files. Runs in the workflow Release only.

  scripts/release.py DIST

The new files are uploaded to a draft and compared there. Only then does the draft take the place of the published release.
If anything fails after that, the previous release and its tag are restored. Other releases and tags are never touched.
"""
import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from validate import entities, load

TAG = "latest"
TITLE = "Latest – Samsung EHS Mono HT Quiet"
FILES = ["samsung-ehs-mono-ht-quiet-de.yaml", "samsung-ehs-mono-ht-quiet-en.yaml", "SHA256SUMS.txt"]
REPOSITORY, COMMIT = os.environ["GITHUB_REPOSITORY"], os.environ["GITHUB_SHA"]
SERVER, API = os.environ["GITHUB_SERVER_URL"], os.environ["GITHUB_API_URL"]
# Tags of our drafts, they never exist in Git
NEXT, PREVIOUS = f"{TAG}-next-", f"{TAG}-previous-"
RUN = os.environ["GITHUB_RUN_ID"]
WAIT = float(os.environ.get("RELEASE_WAIT", "10"))


def request(method, url, data=None, accept="application/vnd.github+json", kind="application/json", token=True):
    headers = {"Accept": accept, "User-Agent": "release-script"}
    if token:
        headers |= {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "X-GitHub-Api-Version": "2022-11-28"}
    if data is not None:
        headers["Content-Type"] = kind
        data = data if isinstance(data, bytes) else json.dumps(data).encode()
    with urllib.request.urlopen(urllib.request.Request(url, data, headers, method=method), timeout=60) as r:
        return r.read()


def api(method, path, data=None):
    body = request(method, f"{API}/repos/{REPOSITORY}/{path}", data)
    return json.loads(body) if body else None


def find(path):
    try:
        return api("GET", path)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise


def drafts(prefix):
    return [r for r in api("GET", "releases?per_page=100") if r["draft"] and r["tag_name"].startswith(prefix)]


def is_current():
    return api("GET", "commits/main")["sha"] == COMMIT


def publish(release, commit):
    """Publishes a draft as the latest release; GitHub creates the tag at the commit."""
    if find(f"git/ref/tags/{TAG}"):
        api("DELETE", f"git/refs/tags/{TAG}")
    api("PATCH", f"releases/{release['id']}", {"tag_name": TAG, "target_commitish": commit, "draft": False,
                                               "prerelease": False, "make_latest": "true"})
    if api("GET", f"commits/{TAG}")["sha"] != commit:
        raise RuntimeError("the tag is not at the tested commit")


def check_downloads(files):
    """The permanent links must deliver the new files, GitHub may need a moment."""
    for attempt in range(12):
        try:
            if all(request("GET", f"{SERVER}/{REPOSITORY}/releases/latest/download/{name}", accept="*/*", token=False) == data
                   for name, data in files.items()):
                return
        except urllib.error.HTTPError as e:
            if e.code != 404:
                raise
        time.sleep(WAIT)
    raise RuntimeError("the download links do not deliver the new files")


def notes(dist):
    german = load(dist / FILES[0])
    source = next(c["source"] for c in german["external_components"] if c["components"] == ["samsung_nasa"])
    component, commit = source.removeprefix("github://").split("@")
    link = f"{SERVER}/{REPOSITORY}"
    return f"""Complete configurations in one file: read values and three controls (heating on/off, DHW on/off, water law offset). Built automatically from the modules in this repository and compiled before the release.

| | |
|---|---|
| Build date | {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC |
| Commit | [{COMMIT[:7]}]({link}/commit/{COMMIT}) |
| ESPHome | {os.environ["ESPHOME_VERSION"]} |
| samsung_nasa | [{component}@{commit[:7]}]({SERVER}/{component}/commit/{commit}) |
| Entities | {len(entities(german))} |

**Installation:** download the German (`-de`) or English (`-en`) file, save a `secrets.yaml` next to it and follow the \
[quick start]({link}/blob/{COMMIT}/README.en.md#quick-start). The files differ in the names and texts shown in Home Assistant. \
Choose the language before the first upload: changing it later creates new entities without history.

This release is replaced with every tested change. `SHA256SUMS.txt` contains the checksums.
"""


def main():
    dist = Path(sys.argv[1])
    files = {name: (dist / name).read_bytes() for name in FILES}
    sums = dict(reversed(line.split()) for line in files["SHA256SUMS.txt"].decode().splitlines())
    if sums != {name: hashlib.sha256(files[name]).hexdigest() for name in FILES[:2]}:
        sys.exit("SHA256SUMS.txt does not match the files")
    if not is_current():
        print("main has a newer commit, its own run makes the release")
        return

    # Left over from an interrupted run
    old = find(f"releases/tags/{TAG}")
    previous = drafts(PREVIOUS)
    if not old and previous:
        publish(previous[0], previous[0]["target_commitish"])
        old = api("GET", f"releases/tags/{TAG}")
    if old and old.get("immutable"):
        sys.exit("The release is immutable. A release that is replaced needs the repository setting 'immutable releases' to be off.")
    # The token of a workflow run cannot move a tag between commits with different workflow files (HTTP 403). Stop before the published
    # release is touched; a release with the own account (manual-...) is allowed to.
    if old and not RUN.startswith("manual-"):
        changed = api("GET", f"compare/{api('GET', f'commits/{TAG}')['sha']}...{COMMIT}").get("files", [])
        if any(f["filename"].startswith(".github/workflows/") for f in changed):
            sys.exit("The workflow files have changed: publish this release with the own account. The previous release stays online.")
    for release in drafts(NEXT):
        api("DELETE", f"releases/{release['id']}")

    new = api("POST", "releases", {"tag_name": NEXT + RUN, "target_commitish": COMMIT, "name": TITLE, "body": notes(dist), "draft": True})
    switched = False
    try:
        for name, data in files.items():
            asset = json.loads(request("POST", f"{new['upload_url'].split('{')[0]}?name={name}", data, kind="application/octet-stream"))
            if request("GET", asset["url"], accept="application/octet-stream") != data:
                raise RuntimeError(f"{name} differs after the upload")
        if not is_current():
            print("main has a newer commit, its own run makes the release")
            api("DELETE", f"releases/{new['id']}")
            return
        old_commit = api("GET", f"commits/{TAG}")["sha"] if old else None
        switched = True
        if old:
            api("PATCH", f"releases/{old['id']}", {"tag_name": PREVIOUS + RUN, "target_commitish": old_commit, "draft": True})
        publish(new, COMMIT)
        if api("GET", "releases/latest")["id"] != new["id"]:
            raise RuntimeError("GitHub does not show the release as latest")
        check_downloads(files)
    except BaseException:
        if switched:
            api("PATCH", f"releases/{new['id']}", {"tag_name": NEXT + RUN, "draft": True})
            if old:
                publish(old, old_commit)
                print("Previous release restored")
            elif find(f"git/ref/tags/{TAG}"):
                api("DELETE", f"git/refs/tags/{TAG}")
        api("DELETE", f"releases/{new['id']}")
        raise
    for release in drafts(PREVIOUS):
        api("DELETE", f"releases/{release['id']}")
    print(f"Released {COMMIT[:7]}: {SERVER}/{REPOSITORY}/releases/tag/{TAG}")


if __name__ == "__main__":
    main()
