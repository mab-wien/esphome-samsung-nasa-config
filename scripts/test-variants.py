#!/usr/bin/env python3
"""Checks with ESPHome that the modules work in every intended combination, and the use cases of the README.

Runs in the ESPHome image, from the folder of the repository. Includes from GitHub are answered from this checkout, so the files are
tested as they are here, also before a push. Only the component itself is downloaded.

  scripts/test-variants.py                 validate all variants
  scripts/test-variants.py NAME ...        validate only these
  scripts/test-variants.py --compile NAME  build the firmware as well, one after the other
  scripts/test-variants.py --list          names of the variants

The result is a list with the number of entities per variant. Nothing is tested on a real unit.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from modules import ESPHOME, MAIN, MODULES, ROOT, SWITCHES, entities_of, load_resolved

URL = "https://github.com/mab-wien/esphome-samsung-nasa-config"
TAG = "test-version"  # a fixed version in the copy of this repository
README = (ROOT / "README.md").read_text()
COMPONENT = re.search(r'nasa_version: "([0-9a-f]{40})"', (ESPHOME / "local.example.yaml").read_text())[1]
SECRETS = 'wifi_ssid: test\nwifi_password: test-only\napi_key: MDEyMzQ1Njc4OTAxMjM0NTY3ODkwMTIzNDU2Nzg5MDE=\nsyslog_server_ip: 192.0.2.1\n'
LOCAL = (ESPHOME / "local.example.yaml").read_text()
# An existing configuration without modules, with ids as in the example of the component
EXISTING = f"""
esphome: {{name: existing}}
esp32: {{board: esp32dev, framework: {{type: esp-idf}}}}
logger:
wifi: {{ssid: test, password: test-only}}
api:
time: [{{platform: homeassistant, id: my_time}}]
uart: {{tx_pin: GPIO17, rx_pin: GPIO16, baud_rate: 9600, parity: EVEN}}
external_components: [{{source: "github://Beormund/esphome-samsung-nasa@{COMPONENT}", components: [samsung_nasa]}}]
samsung_nasa:
  nasa_controller_id: my_controller
  nasa_client: {{nasa_client_id: my_client}}
  structure_reads: true
  devices:
    - {{address: 20.00.00, id: nasa_device_1}}
    - {{address: 10.00.00, id: nasa_device_2}}
    - {{address: 62.xx.xx, id: nasa_wifi_kit}}
sensor:
  - {{platform: samsung_nasa, message: 0x8238, nasa_device_id: nasa_device_2, name: Compressor, id: compressor}}
number:
  - {{platform: samsung_nasa, fsv: 2011, nasa_device_id: nasa_device_1, name: Water Law High, id: fsv_2011}}
"""
IDS = "{indoor_id: nasa_device_1, outdoor_id: nasa_device_2, wifikit_id: nasa_wifi_kit, time_id: my_time, controller_id: my_controller, client_id: my_client}"
DUPLICATE = "sensor: [{id: !remove fsv_2011}]\n"  # exists in both, the own number stays


def snippets(number):
    """YAML blocks of a use case as (file name or None, content)."""
    part = re.search(rf"(?ms)^### {number}\. .*?(?=^##)", README)[0]
    for block in re.findall(r"(?ms)^```yaml\n(.*?)^```", part):
        name = re.match(r"# (my/\S+\.yaml)\n", block)
        yield (name[1] if name else None), block


def uncomment(text):
    """The commented examples of local.example.yaml, switched on."""
    return re.sub(r"(?m)^( *)# ((?: *- |[a-z_]+:| {2,}).*)$", r"\1\2", text)


def switches(**on):
    return "substitutions: {" + ", ".join(f"enable_{k}: {str(v).lower()}" for k, v in on.items()) + "}\n"


def remote(*modules, lang="", ref="main", ids=IDS):
    entries = "".join(f"\n      - {{path: esphome/packages/{lang}{m}/main.yaml, vars: {ids}}}" for m in modules)
    return f"packages:\n  - url: {URL}\n    ref: {ref}\n    files:{entries}\n"


def variants():
    """Name: list of files that ESPHome merges, the last one has priority. {name: content} adds files to include."""
    every = {m: True for m in SWITCHES}
    only = lambda *m: switches(**{x: x in m for x in SWITCHES})
    result = {
        "standard-de": [LOCAL, "substitutions: {language: de}\n"],
        "standard-en": [LOCAL],
        "all-modules-de": [LOCAL, switches(**every), "substitutions: {language: de}\n"],
        "all-modules-en": [LOCAL, switches(**every)],
        "read-only": [LOCAL, switches(control=False)],
        "minimal": [LOCAL, only()],
        "fixed-version": [LOCAL, f"substitutions: {{config_version: {TAG}}}\n"],
        "component-test": [LOCAL, "substitutions: {nasa_version: test}\n"],
        "local-example-uncommented": [uncomment(LOCAL), dict(x for n in (6, 7) for x in snippets(n) if x[0]) | {
            "my/zone.yaml": "sensor: [{platform: samsung_nasa, message: '${msg_room}', nasa_device_id: samsung_indoor, name: 'Zone ${zone}'}]\n"}],
        "complete": ["packages: [!include complete.yaml]\n"],
        "existing-main-file": [EXISTING, f"substitutions: {{enable_base: false, language: en, {IDS[1:-1]}}}\npackages:\n  - url: {URL}\n"
                                         "    ref: main\n    files: [esphome/samsung-ehs-mono-ht-quiet.yaml]\n" + DUPLICATE],
        "existing-all-direct": [EXISTING, switches(**every) + remote(*SWITCHES, lang="en/") + DUPLICATE],
    }
    for m in SWITCHES:
        result[f"without-{m}"] = [LOCAL, switches(**{x: x != m for x in SWITCHES})]
        result[f"only-{m}"] = [LOCAL, only(m)]
        result[f"direct-{m}"] = [EXISTING, remote(m, ref=TAG) + (DUPLICATE if m == "fsv" else "")]
    for n in range(2, 11):
        blocks = list(snippets(n))
        base = EXISTING if n == 8 else LOCAL
        extra = [DUPLICATE] if n == 8 else []
        if n == 10:
            extra = [{"my_components/my_component/__init__.py": "import esphome.config_validation as cv\nCONFIG_SCHEMA = cv.Schema({})\n"
                                                                "async def to_code(config):\n    pass\n"}]
        result[f"readme-{n}"] = [base, *(b for name, b in blocks if not name), {name: b for name, b in blocks if name}, *extra]
    return result


def prepare(folder):
    """Copy of this repository as the answer for GitHub, with a branch main and a fixed version."""
    repo = folder / "repo"
    for folder_name in ("packages", "components"):
        shutil.copytree(ESPHOME / folder_name, repo / "esphome" / folder_name, ignore=shutil.ignore_patterns("__pycache__"))
    for main in (MAIN, MODULES):
        shutil.copy(main, repo / "esphome")
    env = {**os.environ, "GIT_CONFIG_COUNT": "2", "GIT_CONFIG_KEY_0": f"url.file://{repo}.insteadOf", "GIT_CONFIG_VALUE_0": URL,
           "GIT_CONFIG_KEY_1": "safe.directory", "GIT_CONFIG_VALUE_1": "*"}
    author = ["-c", "user.name=test", "-c", "user.email=test"]
    for args in (["init", "-q", "-b", "main"], ["add", "-A"], [*author, "commit", "-qm", "test"], ["tag", TAG]):
        subprocess.run(["git", "-C", repo, *args], check=True, env=env)
    (folder / "repo.git").symlink_to(repo)  # the address of components ends with .git
    return env


def write(folder, name, parts):
    """One folder per variant; the parts become packages of a short main file."""
    target = folder / name
    shutil.copytree(folder / "repo" / "esphome", target) if name == "complete" else target.mkdir()
    (target / "secrets.yaml").write_text(subprocess.run([sys.executable, ROOT / "scripts/validate.py", "--test-secrets", "/dev/stdout"], check=True,
                                                        capture_output=True, text=True).stdout if name == "complete" else SECRETS)
    includes = []
    for i, part in enumerate(parts):
        for file, content in (part.items() if isinstance(part, dict) else [(f"part{i}.yaml", part)]):
            (target / file).parent.mkdir(parents=True, exist_ok=True)
            (target / file).write_text(content)
            if not isinstance(part, dict):
                includes.append(file)
    (target / "test.yaml").write_text("packages:\n" + "".join(f"  - !include {x}\n" for x in includes))
    return target


def esphome(target, env, command):
    return subprocess.run(["esphome", command, "test.yaml"], cwd=target, env=env, capture_output=True, text=True)


def reason(result):
    lines = [x for x in (result.stdout + result.stderr).splitlines() if not re.match(r"\S*(INFO|WARNING)|Auto configured", x)]
    return "\n".join([x for x in lines if "error:" in x][:10] + lines)[:3000]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("names", nargs="*")
    p.add_argument("--compile", action="store_true")
    p.add_argument("--list", action="store_true")
    a = p.parse_args()
    every = variants()
    if a.list:
        return print("\n".join(every))
    if unknown := set(a.names) - set(every):
        sys.exit(f"Unknown variant: {', '.join(unknown)}")
    names, failed, entities = a.names or list(every), [], {}
    with tempfile.TemporaryDirectory() as t:
        folder = Path(t)
        env = prepare(folder)
        targets = {name: write(folder, name, every[name]) for name in names}
        with ThreadPoolExecutor(4) as pool:
            for name, r in zip(names, pool.map(lambda n: esphome(targets[n], env, "config"), names)):
                if r.returncode:
                    failed.append(name)
                    print(f"{name}: invalid\n{reason(r)}", flush=True)
                    continue
                entities[name] = entities_of(load_resolved(r.stdout))
                print(f"{name}: valid, {len(entities[name])} entities", flush=True)
        for first, second in (("standard-en", "fixed-version"), ("all-modules-de", "complete")):
            if {first, second} <= set(entities) and (missing := entities[first] - entities[second]):
                failed.append(second)
                print(f"{second}: entities of {first} are missing: {sorted(map(str, missing))[:5]}")
        for name in names if a.compile else ():
            if name in failed:
                continue
            r = esphome(targets[name], env, "compile")
            shutil.rmtree(targets[name])  # several hundred MB each
            size = re.findall(r"(?:RAM|Flash): .*?([\d.]+%)", r.stdout + r.stderr)
            print(f"{name}: " + (f"built, RAM {size[0]}, flash {size[1]}" if not r.returncode and len(size) > 1 else "build failed\n" + reason(r)),
                  flush=True)
            if r.returncode:
                failed.append(name)
    if failed:
        sys.exit(f"Failed: {', '.join(failed)}")
    print(f"{len(names)} variants without problems")


if __name__ == "__main__":
    main()
