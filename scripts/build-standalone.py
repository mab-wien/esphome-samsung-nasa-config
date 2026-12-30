#!/usr/bin/env python3
"""Builds the single-file release from the modular configuration.

The main file and the modules it includes are joined into one YAML: sections with the same name become one section, comments
stay. The result needs no packages/ folder, only a secrets.yaml. The C++ header is loaded as an external component from this
repository at the given commit. For another language the German texts are replaced with the table in scripts/translations/.

  scripts/build-standalone.py --lang de --commit SHA --date YYYY-MM-DD --output FILE
  scripts/build-standalone.py --lang en ...
  --component-source PATH   use a local folder for the header instead of the commit on GitHub (for tests before a push)

The same input gives the same file. The build stops if a translation is missing, unused or ambiguous.
"""
import argparse
import re
import sys
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
MAIN = ROOT / "esphome" / "samsung-ehs-mono-ht-quiet.yaml"
REPOSITORY = "mab-wien/esphome-samsung-nasa-config"
HEADER_INCLUDE = "    - components/energy_buckets/energy_buckets.h"
# Comments that only make sense in the modular configuration
MODULAR_COMMENT = re.compile(r"^\s*#.*\bpackages/")
TITLE = "Samsung EHS Mono HT Quiet"
TEXT = r"""'(?:[^']|'')*'|"[^"\\]*"|[^\s'"#!|>&*][^#]*?"""


def split_sections(text, indent=""):
    """Text as (leading comment block, [(key, comments before, key line, content lines)])."""
    lines, head, sections, before = text.rstrip("\n").split("\n"), [], [], []
    if not indent:
        while lines and lines[0].startswith("#"):
            head.append(lines.pop(0))
    key = re.compile(rf"{indent}([a-z_0-9]+):")
    for line in lines:
        if m := key.match(line):
            sections.append((m[1], before, line, []))
            before = []
        elif not sections or line.startswith(indent + "#") and not indent:
            before.append(line)
        else:
            sections[-1][3].append(line)
    if any(line.strip() for line in before):
        sys.exit(f"Comment without a section: {before}")
    return head, sections


def append(target, content, where):
    """Adds the content of a section to the same section of an earlier module: lists are joined, mappings merged by key."""
    is_list = [any(line.startswith("  - ") for line in part) for part in (target, content)]
    if all(is_list):
        return target + content
    if any(is_list):
        sys.exit(f"{where}: a list in one module, a mapping in another")
    old = {k: (b, line, c) for k, b, line, c in split_sections("\n".join(target), "  ")[1]}
    for k, b, line, c in split_sections("\n".join(content), "  ")[1]:
        if k in old:
            if not (c and old[k][2]) or any(not x.startswith("    ") for x in c + old[k][2] if x):
                sys.exit(f"{where}: {k} is set in several modules")
            old[k] = (old[k][0] + b, line, old[k][2] + c)
        else:
            old[k] = (b, line, c)
    return [x for b, line, c in old.values() for x in [*b, line, *c]]


def join_modules():
    """Header comment and sections of the joined configuration."""
    head, main = split_sections(MAIN.read_text())
    includes = re.findall(r"(?m)^ *- !include (\S+)", MAIN.read_text())
    if other := [name for name in includes if not name.startswith("packages/") or ".." in name]:
        sys.exit(f"Not part of the standard configuration: {', '.join(other)}")
    files = [(name, *split_sections((MAIN.parent / name).read_text())) for name in includes]
    # Same order as in ESPHome: modules first, main file last. The sections of the main file still come first in the output.
    result = {k: [[x for x in b if x.strip()], line, []] for k, b, line, _ in main if k != "packages"}
    for name, module_head, sections in [*files, (MAIN.name, [], [s for s in main if s[0] != "packages"])]:
        for k, before, line, content in sections:
            before = [x for x in before if x.strip()]
            while content and not content[-1].strip():
                content.pop()
            if k not in result:
                if module_head:
                    gap = [""] if not content or not content[0].startswith("  - ") else []
                    before, module_head = [*module_head, *gap, *before], []
                result[k] = [before, line, content]
                continue
            if name != MAIN.name and k != "esphome":
                content, module_head = [*(f"  {x}" for x in module_head + before), *content], []
            result[k][2] = append(result[k][2], content, f"{name}: {k}") if result[k][2] else content
    # Settings of the main file first, then what the modules add
    order = [k for k, *_ in split_sections("\n".join(next(s[3] for s in main if s[0] == "esphome")), "  ")[1]]
    parts = split_sections("\n".join(result["esphome"][2]), "  ")[1]
    parts.sort(key=lambda x: order.index(x[0]) if x[0] in order else len(order))
    result["esphome"][2] = [x for _, b, line, c in parts for x in [*b, line, *c]]
    return head, result


def embed_header(sections, source):
    """Replaces the local include with the external component that carries the same header."""
    content = sections["esphome"][2]
    i = content.index(HEADER_INCLUDE)
    if content[i - 1] != "  includes:" or i + 1 < len(content) and content[i + 1].startswith("    - "):
        sys.exit("esphome: includes: has other entries, they are missing in a single file")
    del content[i - 1:i + 1]
    sections["external_components"][2] += [
        "  # C++ helper for energy, run time and starts per mode (energy_buckets.h)",
        f"  - source: {source}",
        "    components: [energy_buckets]",
    ]
    sections["energy_buckets"] = [[], "energy_buckets:", []]


def set_version(sections, commit):
    """The version is known here, so the single file has the commit instead of the setting for the build."""
    if sections.pop("substitutions")[2] != ["  version: unversioned"]:
        sys.exit("substitutions: only the version can be set in a single file")
    content = sections["esphome"][2]
    # Quoted, a commit can consist of digits only
    content[content.index("    version: ${version}")] = f"    version: '{commit[:7]}'"


def fields(lines):
    """Yields (line number, kind, match) for every text a user sees; the groups are before, text and after."""
    section, mapping = "", None
    for n, line in enumerate(lines):
        if m := re.match(r"([a-z_0-9]+):", line):
            section, mapping = m[1], None
        if section == "esphome" and lines[n - 1] == "  project:":
            continue
        if mapping is not None and line.strip() and not line.lstrip().startswith("#"):
            if len(line) - len(line.lstrip()) <= mapping:
                mapping = None
            elif m := re.match(rf"(\s+(?:\d+|0x[0-9A-Fa-f]+): )({TEXT})(\s*(?:#.*)?)$", line):
                yield n, "states", m
                continue
            else:
                sys.exit(f"Unexpected line in mapping: {line.strip()}")
        if re.match(r"\s+mapping:\s*(#.*)?$", line):
            mapping = len(line) - len(line.lstrip())
        elif m := re.match(rf"((?:    |  - )name: )({TEXT})(\s*(?:#.*)?)$", line):
            yield n, "entities", m
        elif section == "esphome" and (m := re.match(rf"(      name: )({TEXT})(\s*(?:#.*)?)$", line)):
            yield n, "devices", m
        elif m := re.match(rf"(\s+format: )({TEXT})(\s*(?:#.*)?)$", line):
            yield n, "messages", m
        elif re.match(r"\s*(- )?(name|format): (?!!secret)", line):
            sys.exit(f"Text field not recognised: {line.strip()}")


class UniqueKeys(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        double = [k for k, c in Counter(key.value for key, _ in node.value).items() if c > 1]
        if double:
            sys.exit(f"Ambiguous translation, listed twice: {', '.join(double)}")
        return super().construct_mapping(node, deep)


def translate(text, lang):
    """Text with the entries of the table; every problem is collected and reported together."""
    table = yaml.load((ROOT / "scripts" / "translations" / f"{lang}.yaml").read_text(), UniqueKeys)
    kinds, errors = ("devices", "entities", "states", "messages"), []
    unchanged = {kind: table["unchanged"].get(kind, []) for kind in kinds}
    neutral = [re.compile(p) for p in table["neutral"]]
    for kind in kinds:
        errors += [f"{kind}: '{t}' is both translated and unchanged" for t in unchanged[kind] if t in table[kind]]
        errors += [f"{kind}: '{t}' has no text" for t, new in table[kind].items() if not isinstance(new, str) or not new.strip()]
    lines, used = text.split("\n"), set()
    for n, kind, m in fields(lines):
        old = yaml.safe_load(m[2])
        if kind != "states" and any(p.fullmatch(old) for p in neutral):
            continue
        used.add((kind, old))
        if old in table[kind]:
            new = table[kind][old]
            if re.findall(r"%\w", old) != re.findall(r"%\w", new) and kind == "messages":
                errors.append(f"messages: placeholders differ in '{new}'")
            lines[n] = f"{m[1]}'{new}'{m[3]}"
        elif old not in unchanged[kind]:
            errors.append(f"{kind}: no translation for '{old}'")
    for kind in kinds:
        errors += [f"{kind}: '{t}' is not used" for t in [*table[kind], *unchanged[kind]] if (kind, t) not in used]
    # Names quoted in comments, so that they match the entity
    names = {**table["devices"], **table["entities"]}
    for n, line in enumerate(lines):
        if m := re.match(r"((?:[^#'\"]|'[^']*'|\"[^\"]*\")*)(#.*)$", line):
            lines[n] = m[1] + re.sub(r'"([^"]+)"', lambda q: f'"{names.get(q[1], q[1])}"', m[2])
    text, count = re.subn(r"(?m)^(  fsv_language: )\w+", rf"\g<1>{table['fsv_language']}", "\n".join(lines))
    if count != 1:
        errors.append("fsv_language not found")
    if errors:
        sys.exit(f"Translation {lang}:\n  " + "\n  ".join(errors))
    return text, table["language"]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--lang", required=True)
    p.add_argument("--commit", required=True)
    p.add_argument("--date", required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--component-source")
    a = p.parse_args()
    if not re.fullmatch(r"[0-9a-f]{40}", a.commit):
        sys.exit("--commit needs the full commit id")
    head, sections = join_modules()
    set_version(sections, a.commit)
    embed_header(sections, a.component_source or f"github://{REPOSITORY}@{a.commit}")
    body = "\n" + "\n\n".join("\n".join([*b, line, *c]) for b, line, c in sections.values()) + "\n"
    body, language = translate(body, a.lang) if a.lang != "de" else (body, "German")
    secrets = (MAIN.parent / "secrets.example.yaml").read_text().rstrip("\n").split("\n")
    text = "\n".join([
        f"# {TITLE}, complete configuration in one file, entity names in {language}.",
        "# Reads values and offers three controls: heating on/off, DHW on/off, water law offset -5...+5 K. They act on the unit.",
        f"# Generated from https://github.com/{REPOSITORY}/tree/{a.commit}",
        f"# Build date: {a.date}. For changes to the project edit the modules there, not this file.",
        "#",
        "# Save a secrets.yaml with these entries next to this file (README, quick start):",
        *(f"#   {line}" for line in secrets if not line.startswith("#")),
        "#",
        *head,
        body,
    ])
    text = "\n".join(line for line in text.split("\n") if not MODULAR_COMMENT.search(line)).rstrip("\n") + "\n"
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(text)
    print(f"{a.output}: {text.count(chr(10))} lines")


if __name__ == "__main__":
    main()
