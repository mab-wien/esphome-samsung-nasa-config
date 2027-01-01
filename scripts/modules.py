"""Reads the modular configuration like ESPHome: packages with conditions, substitutions and !extend.

Shared by build-standalone.py and validate.py. Needs only PyYAML and Jinja2, both are part of the ESPHome image.
"""
import re
import sys
from collections import Counter
from pathlib import Path

import jinja2
import yaml

ROOT = Path(__file__).resolve().parent.parent
ESPHOME = ROOT / "esphome"
MAIN = ESPHOME / "complete.yaml"  # board, operation of the ESP and all modules
MODULES = ESPHOME / "samsung-ehs-mono-ht-quiet.yaml"  # all modules with their switches
PACKAGES = ESPHOME / "packages"
LANGUAGES = ("en",)  # besides German, generated folders in packages/
SWITCHES = ("indoor", "outdoor", "energy", "service", "fsv", "nasa", "control")
JINJA = jinja2.Environment(variable_start_string="${", variable_end_string="}", block_start_string="<%", block_end_string="%>",
                           comment_start_string="<#", comment_end_string="#>", undefined=jinja2.StrictUndefined)
problems = []


class Include:
    def __init__(self, file, condition=True, vars=None):
        self.file, self.condition, self.vars = file, condition, vars or {}


class Loader(yaml.SafeLoader):
    """Keeps !secret, !lambda and !extend as text; keys must be unique."""

    def construct_mapping(self, node, deep=False):
        for key, count in Counter(key.value for key, _ in node.value).items():
            if count > 1:
                problems.append(f"{self.name}: key {key} listed twice in line {node.start_mark.line + 1}")
        return super().construct_mapping(node, deep)


def include(loader, node):
    return Include(**loader.construct_mapping(node, True)) if isinstance(node, yaml.MappingNode) else Include(loader.construct_scalar(node))


Loader.add_constructor("!include", include)
Loader.add_multi_constructor("!", lambda loader, tag, node: f"!{tag} {loader.construct_scalar(node)}")


def load(path):
    with open(path) as f:
        return yaml.load(f, Loader)


def render(node, context):
    """Replaces ${...} in all texts."""
    if isinstance(node, dict):
        return {render(k, context): render(v, context) for k, v in node.items()}
    if isinstance(node, list):
        return [render(v, context) for v in node]
    return JINJA.from_string(node).render(context) if isinstance(node, str) and "${" in node else node


def is_true(value):
    value = str(value).lower()
    if value not in ("true", "false"):
        sys.exit(f"Not a condition: {value}")
    return value == "true"


def merge(first, second):
    """Like ESPHome packages: lists are joined, mappings merged, the later value wins."""
    if isinstance(first, dict) and isinstance(second, dict):
        return first | {k: merge(first[k], v) if k in first else v for k, v in second.items()}
    if isinstance(first, list) and isinstance(second, list):
        return first + second
    return second


def extend(node):
    """Adds the entries with "id: !extend ..." to the entry they name."""
    if isinstance(node, dict):
        return {k: extend(v) for k, v in node.items()}
    if not isinstance(node, list):
        return node
    marked = [isinstance(x, dict) and str(x.get("id")).startswith("!extend ") for x in node]
    result = [x for x, m in zip(node, marked) if not m]
    for x in (x for x, m in zip(node, marked) if m):
        name = x["id"].removeprefix("!extend ")
        for i, y in enumerate(result):
            if isinstance(y, dict) and y.get("id") == name:
                result[i] = merge(y, {k: v for k, v in x.items() if k != "id"})
                break
        else:
            problems.append(f"!extend {name}: there is no such id")
    return [extend(x) for x in result]


def files(path, context, every=False, scope=None):
    """Files of the configuration in the order in which ESPHome merges them, as (path, content, its own vars).

    context collects the substitutions. Packages further down and the including file have priority, as in ESPHome.
    every=True follows the packages that are switched off as well.
    """
    config, scope, result = load(path), scope or {}, []
    for key, value in (config.pop("substitutions", None) or {}).items():
        context.setdefault(key, render(value, {**context, **scope}))
    for package in reversed(config.pop("packages", [])):
        if not isinstance(package, Include):
            sys.exit(f"{path.name}: packages: only !include is possible")
        names = {**context, **scope}
        if every or is_true(render(package.condition, names)):
            target = (path.parent / render(package.file, names)).resolve()
            if not target.exists():
                sys.exit(f"{path.name}: {package.file} does not exist")
            result = files(target, context, every, {**scope, **package.vars}) + result
    return [*result, (path, config, scope)]


def resolve(path=MAIN, **substitutions):
    """The whole configuration as one mapping, as "esphome config" sees it before its own defaults."""
    context, result = dict(substitutions), {}
    for _, config, scope in files(path, context):
        result = merge(result, render(config, {**context, **scope}))
    return extend(result)


def load_resolved(text):
    """Output of "esphome config"."""
    return yaml.load(text, Loader)


def entities_of(config):
    """Entities that Home Assistant shows, as (section, name)."""
    return {(d, e["name"]) for d in ("sensor", "binary_sensor", "text_sensor", "switch", "button", "number", "climate")
            for e in config.get(d, []) if e.get("name") and not e.get("internal")}
