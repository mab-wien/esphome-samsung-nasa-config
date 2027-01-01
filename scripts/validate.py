#!/usr/bin/env python3
"""Checks the configuration without building it: exactly three controls, everything else read-only.

  scripts/validate.py                       modules and documentation
  scripts/validate.py --standalone DE EN    also the single files: same content as the modules, English differs in texts only
  scripts/validate.py --resolved MODULAR DE EN READONLY
                                            compares the output of "esphome config" of the variants; READONLY is the modular
                                            configuration with enable_control false
  scripts/validate.py --test-secrets FILE   writes placeholder values for a test build

All problems are reported together, the exit code is 1 if there is one.
"""
import argparse
import importlib
import re
import sys
from collections import Counter
from pathlib import Path

import yaml

from modules import ESPHOME, LANGUAGES, MAIN, MODULES, PACKAGES, ROOT, SWITCHES, extend, files, load, problems, resolve

EXPERIMENTAL = ESPHOME / "experimental"
ENTITIES = ("sensor", "binary_sensor", "text_sensor", "switch", "button", "number")
# Basic Control: exactly these entities may write to the unit, as (section, message, id). They have no other keys, so no own
# limits, start values or automations; without them the configuration is read-only.
CONTROLS = {("switch", 0x4000, "heating_power"), ("switch", 0x4065, "dhw_power"), ("number", 0x4248, "water_law_target")}
CONTROL_KEYS = {"platform", "message", "nasa_device_id", "name", "device_id", "id"}
CONTROL_ID = re.compile(r"\b(" + "|".join(i for *_, i in CONTROLS) + r")\b")
OFFSET_LIMITS = {"min_value": -5, "max_value": 5}
TRANSITION = "nasa_roh"  # empty sub-device, see packages/esp/main.yaml
# Everything else is read-only. Sections and actions that are not listed here could write, directly or indirectly.
SECTIONS = {"api", "binary_sensor", "button", "captive_portal", "energy_buckets", "esp32", "esphome", "external_components", "globals",
            "interval", "logger", "mdns", "number", "ota", "samsung_nasa", "script", "sensor", "switch", "text_sensor", "time",
            "uart", "udp", "web_server", "wifi"}
ACTIONS = {"component.update", "logger.log", "logger.set_level", "samsung_nasa.request_read", "samsung_nasa.send_structure",
           "script.execute", "script.wait", "switch.turn_off", "udp.write", "wifi.enable"}
READING_METHODS = re.compile(r"set_debug_log_\w+|register_address(_callback)?")
WRITING_CODE = re.compile(r"(?:\.|->)\s*(?:control|make_call|perform|turn_on|turn_off|toggle|press|write\w*|send_structure|request_write\w*)\s*\("
                          r"|App\s*\.\s*get_(?:switch|number|select|climate|button|uart)\w*|\bNASA_\w+")
PRIVATE = re.compile(r"\b(?:192\.168|10\.\d+|172\.(?:1[6-9]|2\d|3[01]))\.\d+\.\d+\b|\b(?:[0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}\b")


def walk(node, path=()):
    yield path, node
    if isinstance(node, dict):
        for key, value in node.items():
            yield from walk(value, (*path, key))
    elif isinstance(node, list):
        for i, value in enumerate(node):
            yield from walk(value, (*path, i))


def entities(config):
    return [(domain, e) for domain in ENTITIES for e in config.get(domain, [])]


def message(entity):
    return int(str(entity.get("message", "0")), 0)


def check_writing(name, config, controls):
    """Only the given controls can write to the unit, and nothing else in the configuration uses them."""
    for section in sorted({k for k, v in config.items() if v != []} - SECTIONS):  # select: [] in base creates nothing
        problems.append(f"{name}: section {section} is not released")
    if set(config.get("api") or {}) - {"encryption"}:
        problems.append(f"{name}: api offers more than the entities")
    found = {(d, message(e), e.get("id")) for d, e in entities(config) if d in ("switch", "button", "number") and e["platform"] != "template"}
    if found != controls:
        problems.extend(f"{name}: {d} {m:#06x} ({i}) {'writes to the unit' if (d, m, i) in found else 'is missing'}"
                        for d, m, i in sorted(found ^ controls, key=str))
    for domain, e in entities(config):
        if domain == "number" and e["platform"] == "template" or domain == "switch" and e["platform"] == "template" and "device_id" in e:
            problems.append(f"{name}: {domain} '{e.get('name')}' is not a released control")
        if (domain, message(e), e.get("id")) in controls and (more := set(e) - CONTROL_KEYS):
            problems.append(f"{name}: {e['id']} has additional settings: {', '.join(sorted(more))}")
    for path, node in walk(config):
        where = ".".join(map(str, path))
        key = path[-1] if path else ""
        if isinstance(key, str) and "." in key and path[0] != "external_components" and key not in ACTIONS:
            problems.append(f"{name}: action {key} is not released")
        if key == "samsung_nasa.send_structure" and (not isinstance(node, dict) or node.get("data_type") != "read"):
            problems.append(f"{name}: {key} writes to the unit")
        if not isinstance(node, str):
            continue
        used = CONTROL_ID.search(node)
        if used and not (path[0] in ("switch", "number") and len(path) == 3 and key == "id") and "samsung_nasa.request_read" not in path:
            problems.append(f"{name}: {used[0]} is used in {where}")
        for method in re.findall(r"id\(samsung_nasa_\w+\)\s*(?:(?:\.|->)\s*(\w+))?", node):
            if not READING_METHODS.fullmatch(method):
                problems.append(f"{name}: lambda calls {method or 'an alias'} of the component")
        if m := WRITING_CODE.search(node):
            problems.append(f"{name}: '{m[0]}' in {where} can write to the unit")


def check_config(name, config, controls=CONTROLS):
    """Controls, unique ids and names, neutral placeholders."""
    check_writing(name, config, controls)
    for path, node in walk(config):
        if isinstance(node, str) and PRIVATE.search(node):
            problems.append(f"{name}: concrete address in {'.'.join(map(str, path))}")
    ids = [e["id"] for items in config.values() if isinstance(items, list) for e in items if isinstance(e, dict) and "id" in e]
    ids += [d["id"] for d in config["esphome"]["devices"]]
    problems.extend(f"{name}: id {i} defined {c} times" for i, c in Counter(ids).items() if c > 1)
    # sensor and text_sensor are both "sensor." in Home Assistant
    names = Counter((domain.replace("text_", ""), e.get("device_id"), re.sub(r"\W+", "_", e["name"].lower()))
                    for domain, e in entities(config) if "name" in e)
    problems.extend(f"{name}: name used {c} times: {n}" for n, c in names.items() if c > 1)


def comparable(config):
    """Without the only differences between the modules and a single file: the version, and where the C++ helper comes from."""
    config = {k: v for k, v in config.items() if k != "substitutions"}
    config["esphome"] = config["esphome"] | {"project": config["esphome"]["project"]["name"]}
    config["external_components"] = [c for c in config["external_components"] if c.get("components") != ["energy_buckets"]]
    # The order of the sections is different, it has no effect
    return config


def is_text(path):
    """Fields that may differ between languages."""
    return (path[-1] == "name" and (path[0] in ENTITIES and len(path) == 3 or path[:2] == ("esphome", "devices"))
            or len(path) > 1 and path[-2] in ("mapping", "map") or path[-1] == "to" and "map" in path or path[-1] == "format"
            or path == ("samsung_nasa", "fsv_language"))


def compare(name, first, second, texts=False):
    a, b = dict(walk(comparable(first))), dict(walk(comparable(second)))
    # The position in a list is part of the path, the order of keys does not matter
    if set(a) != set(b):
        problems.append(f"{name}: different structure: {sorted(map(str, set(a) ^ set(b)))[:5]}")
    different = [p for p in a.keys() & b.keys() if not isinstance(a[p], (dict, list)) and repr(a[p]) != repr(b[p])]
    problems.extend(f"{name}: {'.'.join(map(str, p))}: {str(a[p])[:60]} / {str(b[p])[:60]}"
                    for p in different if not (texts and is_text(p)))
    return len(different)


def check_files():
    """Includes, anchors and guesses in all files, then every variant of the switches."""
    for lang in ("de", *LANGUAGES):
        folder = PACKAGES if lang == "de" else PACKAGES / lang
        included = [path for path, *_ in files(MAIN, {"language": lang}, every=True)]
        for path in sorted(folder.rglob("*.yaml")):
            if path.relative_to(PACKAGES).parts[0] in (() if lang != "de" else LANGUAGES):
                continue
            if included.count(path) != 1:
                problems.append(f"{path.relative_to(ROOT)} is included {included.count(path)} times")
        if lang != "de":
            expected = importlib.import_module("build-standalone").translated_modules(lang)
            for path in sorted({*expected, *folder.rglob("*.yaml")}):
                if not path.exists() or path not in expected or path.read_text() != expected[path]:
                    problems.append(f"{path.relative_to(ROOT)} is not up to date: scripts/build-standalone.py --modules")
    for path in ESPHOME.rglob("*.yaml"):
        if path.name == "secrets.yaml" or ".esphome" in path.parts:
            continue
        for token in yaml.scan(path.read_text()):
            if isinstance(token, (yaml.AnchorToken, yaml.AliasToken)):
                problems.append(f"{path.relative_to(ROOT)}:{token.start_mark.line + 1}: YAML anchor or alias")
        if m := re.search(r"#.*\b(presumabl|suspect|probabl|likely)\w*", path.read_text()):
            problems.append(f"{path.relative_to(ROOT)}: guess in a comment: {m[0][:80]}")
    for path in [MAIN, MODULES, *(PACKAGES.rglob("*.yaml"))]:
        if "experimental" in path.read_text().lower():
            problems.append(f"{path.relative_to(ROOT)} mentions the experimental area")
    # Every module switched off, alone, and with the other languages; only the module control may write
    variants = {"only the base": {m: False for m in SWITCHES}}
    for m in SWITCHES:
        variants[f"without {m}"] = {m: False}
        variants[f"only {m}"] = {x: x == m for x in SWITCHES}
    for name, switches in variants.items():
        config = resolve(**{f"enable_{m}": on for m, on in switches.items()})
        check_config(name, config, CONTROLS if switches.get("control", True) else set())
        unused = {d["id"] for d in config["esphome"]["devices"]} - {e.get("device_id") for _, e in entities(config)} - {TRANSITION}
        if unused:
            problems.append(f"{name}: sub-devices without entities: {', '.join(sorted(unused))}")
    config = resolve()
    for lang in LANGUAGES:
        other = resolve(language=lang)
        check_config(lang, other)
        compare(f"modules de and {lang}", config, other, texts=True)
    return config


def check_experimental():
    """Modules outside the standard configuration: only buttons that are disabled in Home Assistant and locked against repetition."""
    for path in sorted(EXPERIMENTAL.glob("*.yaml")) if EXPERIMENTAL.exists() else []:
        name, config = path.relative_to(ROOT), load(path)
        scripts = {s["id"]: s for s in config.get("script", [])}
        if set(config) != {"button", "script"}:
            problems.append(f"{name}: only the sections button and script are allowed")
        for b in config.get("button", []):
            if b.get("platform") != "template" or b.get("disabled_by_default") is not True or b.get("entity_category") not in ("config", "diagnostic"):
                problems.append(f"{name}: '{b.get('name')}' needs platform template, disabled_by_default and entity_category")
            press = b.get("on_press")
            if not (isinstance(press, list) and len(press) == 1 and list(press[0]) == ["script.execute"] and press[0]["script.execute"] in scripts):
                problems.append(f"{name}: '{b.get('name')}' may only start a script of this file")
        for i, s in scripts.items():
            keys = [p[-1] for p, _ in walk(s) if p]
            if s.get("mode") != "single" or "delay" not in keys:
                problems.append(f"{name}: script {i} needs mode: single and a delay against repetition")
            if {"script.execute", "repeat", "while", "button.press"} & set(keys):
                problems.append(f"{name}: script {i} may not start anything again")
        if "WARNING" not in path.read_text() or not (path.parent / "README.md").exists():
            problems.append(f"{name}: safety warning or README.md is missing")


def headings(text):
    return re.findall(r"(?m)^(#+) (.*)$", re.sub(r"(?ms)^ *```.*?^ *```", "", text))


def anchor(heading):
    heading = re.sub(r"\[([^]]*)\]\([^)]*\)", r"\1", heading).lower()
    return re.sub(r"[^\w\- ]", "", heading).strip().replace(" ", "-")


def check_docs():
    """Both languages have the same structure and link each other, local links lead to existing files and headings."""
    files = [p for p in ROOT.rglob("*.md") if not {".git", ".esphome", "dist"} & set(p.parts)]
    for path in files:
        text = path.read_text()
        for link in re.findall(r"\]\(([^)\s]+)\)", re.sub(r"(?ms)^ *```.*?^ *```", "", text)):
            if link.startswith("http"):
                continue
            target, _, part = link.partition("#")
            file = (path.parent / target).resolve() if target else path
            if not file.exists():
                problems.append(f"{path.relative_to(ROOT)}: {link} does not exist")
            elif part and part not in [anchor(h) for _, h in headings(file.read_text())]:
                problems.append(f"{path.relative_to(ROOT)}: no heading for {link}")
        if path.name.endswith(".en.md"):
            continue
        other = path.with_name(path.name.replace(".md", ".en.md"))
        if not other.exists():
            problems.append(f"{path.relative_to(ROOT)}: no English version")
            continue
        english = other.read_text()
        if f"]({other.name})" not in text or f"]({path.name})" not in english:
            problems.append(f"{path.relative_to(ROOT)}: the languages do not link each other")
        for what, count in (("headings", lambda t: [h for h, _ in headings(t)]), ("table rows", lambda t: t.count("\n|")),
                            ("ids and versions", lambda t: sorted(re.findall(r"0x\w{4}\b|\b\d+\.\d+\.\d{1,2}\b", t))),
                            ("links", lambda t: sorted(re.sub(r"(\.en)?\.md.*|-(de|en)\.yaml|#.*", "", x)
                                                       for x in re.findall(r"\]\(([^)]+)\)", t)))):
            if count(text) != count(english):
                problems.append(f"{path.relative_to(ROOT)}: {what} differ from the English version")


def test_secrets():
    """Values from the documentation address range, nothing real."""
    values = {"name": "test", "api_key": "MDEyMzQ1Njc4OTAxMjM0NTY3ODkwMTIzNDU2Nzg5MDE=", "subnet": "255.255.255.0"}
    keys = load(ESPHOME / "secrets.example.yaml")
    return "".join(f'{k}: "{values.get(k) or ("192.0.2.1" if "192.168." in str(v) else v or "test-only")}"\n' for k, v in keys.items())


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--standalone", nargs=2, metavar=("DE", "EN"))
    p.add_argument("--resolved", nargs=4, metavar=("MODULAR", "DE", "EN", "READONLY"))
    p.add_argument("--test-secrets", type=Path, metavar="FILE")
    a = p.parse_args()
    if a.test_secrets:
        a.test_secrets.write_text(test_secrets())
        return
    if a.resolved:
        config, german, english, readonly = map(load, a.resolved)
        for domain, e in entities(readonly):
            if domain in ("switch", "button", "number") and e["platform"] != "template" or domain == "number":
                problems.append(f"read-only: {domain} '{e['name']}' can write to the unit")
        if len(entities(config)) != len(entities(readonly)) + len(CONTROLS):
            problems.append("read-only: more is missing than the controls")
        # The limits come from the component
        for name, resolved in zip(("modules", "de", "en"), (config, german, english)):
            for e in resolved["number"]:
                if any(float(e.get(k, "nan")) != v for k, v in OFFSET_LIMITS.items()):
                    problems.append(f"{name}: {e['id']} is not limited to {OFFSET_LIMITS}")
    else:
        config = check_files()
        check_docs()
        check_config("modules", config)
        check_experimental()
    if a.standalone:
        german, english = (extend(load(path)) for path in a.standalone)
        for name, single in (("de", german), ("en", english)):
            check_config(name, single)
            if "packages" in single or "!include" in str(single):
                problems.append(f"{name}: needs other files")
    if a.standalone or a.resolved:
        compare("modules and de", config, german)
        texts = compare("de and en", german, english, texts=True)
        print(f"{texts} texts differ between de and en")
    print("Entities: " + ", ".join(f"{domain} {len(config.get(domain, []))}" for domain in ENTITIES)
          + f", total {len(entities(config))}; sub-devices: {len(config['esphome']['devices'])}")
    if problems:
        sys.exit("Problems:\n  " + "\n  ".join(problems))
    print("No problems found")


if __name__ == "__main__":
    main()
