#!/usr/bin/env python3
"""Builds the generated files from the German modules: the single files for download and the modules in other languages.

Single file: complete.yaml and the modules it includes are joined into one YAML. Sections with the same name become one section,
comments stay, substitutions are filled in. The result needs no packages/ folder, only a secrets.yaml. The C++ helper is loaded as an
external component from this repository at the given commit. For another language the German texts are replaced with the table in
scripts/translations/.

  scripts/build-standalone.py --lang de --commit SHA --date YYYY-MM-DD --output FILE
  scripts/build-standalone.py --lang en ...
  --component-source PATH   use a local folder for the helper instead of the commit on GitHub (for tests before a push)

Modules in other languages (esphome/packages/en/), to be run after every change of a module or translation and committed with it:

  scripts/build-standalone.py --modules

The same input gives the same file. The build stops if a translation is missing, unused or ambiguous.
"""
import argparse
import re
import sys
from collections import Counter
from pathlib import Path

import yaml

from modules import ESPHOME, JINJA, LANGUAGES, MAIN, PACKAGES, ROOT, files

REPOSITORY = "mab-wien/esphome-samsung-nasa-config"
# Comments that only make sense in the modular configuration
MODULAR_COMMENT = re.compile(r"^\s*#.*\b(packages/|modules\b|this repository\b|your configuration\b)")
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


def strip_modules(name, text):
    """Module without the parts that only matter for including it."""
    head, sections = split_sections(text)
    sections = [x for x in sections if x[0] not in ("substitutions", "packages")]
    for k, before, line, content in sections:
        if k == "esphome" and name != MAIN.name:
            content[:] = [x for x in content if not x.startswith("  min_version: ")]
    return head, [x for x in sections if x[0] != "esphome" or any(line.strip() for line in x[3])]


def join_modules(source, commit):
    """Header comment and sections of the joined configuration."""
    context = {"components_source": source, "version": f"'{commit[:7]}'"}  # quoted, a commit can consist of digits only
    parts = [(path, scope) for path, _, scope in files(MAIN, context)]
    result, head = {}, []
    # Same order as in ESPHome: modules first, main file last. The sections of the main file still come first in the output.
    texts = [(path, strip_modules(path.name, JINJA.from_string(path.read_text()).render({**context, **scope}))) for path, scope in parts]
    main_head, main = texts[-1][1]
    result = {k: [[x for x in b if x.strip()], line, []] for k, b, line, _ in main}
    for path, (module_head, sections) in texts:
        if path == MAIN:
            module_head = []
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
            if path != MAIN and k != "esphome":
                content, module_head = [*(f"  {x}" for x in module_head + before), *content], []
            result[k][2] = append(result[k][2], content, f"{path.name}: {k}") if result[k][2] else content
    # Settings of the main file first, then what the modules add
    order = [k for k, *_ in split_sections("\n".join(next(s[3] for s in main if s[0] == "esphome")), "  ")[1]]
    parts = split_sections("\n".join(result["esphome"][2]), "  ")[1]
    parts.sort(key=lambda x: order.index(x[0]) if x[0] in order else len(order))
    result["esphome"][2] = [x for _, b, line, c in parts for x in [*b, line, *c]]
    return main_head, result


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
            elif m := re.match(rf"(\s+(?:(?:\d+|0x[0-9A-Fa-f]+):|-) )({TEXT})(\s*(?:#.*)?)$", line):
                yield n, "states", m
                continue
            else:
                sys.exit(f"Unexpected line in mapping: {line.strip()}")
        if re.match(r"\s+(mapping|- map):\s*(#.*)?$", line):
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


def translate(texts, lang):
    """Texts with the entries of the table, by name; every problem is collected and reported together."""
    table = yaml.load((ROOT / "scripts" / "translations" / f"{lang}.yaml").read_text(), UniqueKeys)
    kinds, errors = ("devices", "entities", "states", "messages"), []
    unchanged = {kind: table["unchanged"].get(kind, []) for kind in kinds}
    neutral = [re.compile(p) for p in table["neutral"]]
    for kind in kinds:
        errors += [f"{kind}: '{t}' is both translated and unchanged" for t in unchanged[kind] if t in table[kind]]
        errors += [f"{kind}: '{t}' has no text" for t, new in table[kind].items() if not isinstance(new, str) or not new.strip()]
    # Names quoted in comments, so that they match the entity
    names = {**table["devices"], **table["entities"]}
    used, result = set(), {}
    for name, text in texts.items():
        lines = text.split("\n")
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
        for n, line in enumerate(lines):
            if m := re.match(r"((?:[^#'\"]|'[^']*'|\"[^\"]*\")*)(#.*)$", line):
                lines[n] = m[1] + re.sub(r'"([^"]+)"', lambda q: f'"{names.get(q[1], q[1])}"', m[2])
        # Language of the FSV texts, in a module the default of the substitution
        result[name] = re.sub(r"(?m)^(  (?:fsv_)?language: )\w+", rf"\g<1>{table['fsv_language']}", "\n".join(lines))
    for kind in kinds:
        errors += [f"{kind}: '{t}' is not used" for t in [*table[kind], *unchanged[kind]] if (kind, t) not in used]
    if not any(f"language: {table['fsv_language']}" in text for text in result.values()):
        errors.append("fsv_language not found")
    if errors:
        sys.exit(f"Translation {lang}:\n  " + "\n  ".join(errors))
    return result, table["language"]


def translated_modules(lang):
    """Content of every file in packages/<lang>/, made from the German modules. The boards have no texts."""
    skip = {"boards", *LANGUAGES}
    sources = {p.relative_to(PACKAGES): p.read_text() for p in sorted(PACKAGES.rglob("*.yaml")) if p.relative_to(PACKAGES).parts[0] not in skip}
    return {PACKAGES / lang / name: f"# Generated from packages/{name} with scripts/translations/{lang}.yaml, do not edit here.\n{text}"
            for name, text in translate(sources, lang)[0].items()}


def write_modules():
    for lang in LANGUAGES:
        new = translated_modules(lang)
        for path in (PACKAGES / lang).rglob("*.yaml") if (PACKAGES / lang).exists() else ():
            if path not in new:
                path.unlink()
        for path, text in new.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
        print(f"{(PACKAGES / lang).relative_to(ROOT)}: {len(new)} files")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--modules", action="store_true")
    p.add_argument("--lang")
    p.add_argument("--commit")
    p.add_argument("--date")
    p.add_argument("--output", type=Path)
    p.add_argument("--component-source")
    a = p.parse_args()
    if a.modules:
        return write_modules()
    if not (a.lang and a.date and a.output) or not re.fullmatch(r"[0-9a-f]{40}", a.commit or ""):
        sys.exit("A single file needs --lang, --commit with the full commit id, --date and --output")
    head, sections = join_modules(a.component_source or f"github://{REPOSITORY}@{a.commit}", a.commit)
    body = "\n" + "\n\n".join("\n".join([*b, line, *c]) for b, line, c in sections.values()) + "\n"
    body, language = (x if isinstance(x, str) else x["file"] for x in translate({"file": body}, a.lang)) if a.lang != "de" else (body, "German")
    secrets = (ESPHOME / "secrets.example.yaml").read_text().rstrip("\n").split("\n")
    text = "\n".join([
        f"# {TITLE}, complete configuration in one file, entity names in {language}.",
        "# Reads values and offers three controls: heating on/off, DHW on/off, water law offset -5...+5 K. They act on the unit.",
        f"# Generated from https://github.com/{REPOSITORY}/tree/{a.commit}",
        f"# Build date: {a.date}. For changes to the project edit the modules there, not this file.",
        "#",
        "# Save a secrets.yaml with these entries next to this file (README, quick start):",
        *(f"#   {line}" for line in secrets if not line.startswith("#")),
        "#",
        *(line for line in "\n".join([*head, body]).split("\n") if not MODULAR_COMMENT.search(line)),
    ]).rstrip("\n") + "\n"
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(text)
    print(f"{a.output}: {text.count(chr(10))} lines")


if __name__ == "__main__":
    main()
