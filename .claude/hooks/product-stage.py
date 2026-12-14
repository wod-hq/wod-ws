#!/usr/bin/env python3
"""SessionStart / UserPromptSubmit hook and agent CLI: print the product stage and its rule.

Reads the 3 hub catalogs (wow2's, then each hub it lists) through the reader of `scripts/gen-repo-registry.py`, and
the rule text per stage from `product-stage.md` beside this file (the script holds no rule prose).

Hook: the stdin payload's `cwd` picks the line. CLI: `product-stage.py --path <file-or-dir>` picks it from the path
and reads no stdin.
- The owner is the entry with the deepest checkout path containing the folder; its `local`, else
  `workbench/{owner}/{name}` from `repositories[0]`. An owner gives its own line, `unset` when it has no `stage`.
- The workspace root, or any folder inside it that no entry owns, gives one summary line over every entry.
- A folder outside the workspace prints nothing.
Never blocks: any error prints one warning line and exits 0.
"""
import importlib.util
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
GENERATOR = ROOT / "scripts" / "gen-repo-registry.py"
RULES = Path(__file__).resolve().with_name("product-stage.md")
DOC = "conventions/development/product-stages.md"
WARNING = "PRODUCT STAGE hook warning: "


class Warn(Exception):
    """A failure the hook names itself; the message becomes the warning line."""


def reader():
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("gen_repo_registry", GENERATOR)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.load


def entries(load):
    root = load(str(ROOT / "catalog.yml"))
    result = list(root.get("entries") or [])
    for ref in root.get("hubs") or []:
        result += (load(str(ROOT / ref["local"] / "catalog.yml")).get("entries") or [])
    return result


def checkout(entry):
    local = entry.get("local")
    if not local and entry.get("repositories"):
        local = "workbench/" + entry["repositories"][0]
    return (ROOT / local).resolve() if local else None


def inside(path, folder):
    return path == folder or folder in path.parents


def owner(cwd, items):
    best, depth = None, -1
    for entry in items:
        path = checkout(entry)
        if path is None or path == ROOT or not inside(cwd, path):
            continue
        if len(path.parts) > depth:
            best, depth = entry, len(path.parts)
    return best


def rules():
    """`product-stage.md` as {stage: rule text}, in file order; each `## {Stage}` section holds exactly one line."""
    try:
        text = RULES.read_text(encoding="utf-8")
    except OSError as error:
        raise Warn("could not read %s (%s)" % (RULES.name, error.strerror or type(error).__name__))
    sections, key = {}, None
    for raw in text.splitlines():
        header = re.match(r"^##\s+(\S.*?)\s*$", raw)
        if header:
            key = header.group(1)
            if key in sections:
                raise Warn("%s is malformed (duplicate ## %s)" % (RULES.name, key))
            sections[key] = []
        elif key is not None and raw.strip():
            sections[key].append(raw.strip())
    if not sections:
        raise Warn("%s is malformed (no ## sections)" % RULES.name)
    for key, lines in sections.items():
        if len(lines) != 1:
            raise Warn("%s is malformed (## %s holds %d lines, not 1)" % (RULES.name, key, len(lines)))
    return {key: lines[0] for key, lines in sections.items()}


def rule_for(stage, table, who):
    if stage not in table:
        raise Warn("%s has no ## %s section (%s)" % (RULES.name, stage, who))
    return table[stage]


def product_line(entry):
    stage = entry.get("stage") or "unset"
    slug = entry.get("slug") or "?"
    name = entry.get("name") or slug
    return "PRODUCT STAGE for %s (%s): %s -- %s -> %s" % (name, slug, stage, rule_for(stage, rules(), name), DOC)


def summary_line(items):
    if not items:
        raise Warn("the catalogs list no products")
    table = rules()
    order = list(table)
    groups = {}
    for entry in items:
        groups.setdefault(entry.get("stage") or "unset", []).append(entry.get("slug") or "?")
    ranked = sorted(groups, key=lambda s: (-len(groups[s]), order.index(s) if s in order else len(order), s))
    top = ranked[0]
    text = rule_for(top, table, "the most common stage")
    if len(ranked) == 1:
        return "PRODUCT STAGE for every %s product (%d): %s -- %s -> %s" % (ROOT.name, len(items), top, text, DOC)
    others = "; ".join("%s: %s" % (stage, ", ".join(groups[stage])) for stage in ranked[1:])
    return "PRODUCT STAGES in %s: %s (%d) -- %s; others -- %s -> %s" % (ROOT.name, top, len(groups[top]), text, others, DOC)


def line(folder):
    """The line for a folder or file: its owner's, the workspace summary, or "" outside the workspace."""
    folder = folder.resolve()
    if not inside(folder, ROOT):
        return ""
    items = entries(reader())
    entry = owner(folder, items)
    return product_line(entry) if entry is not None else summary_line(items)


def target(args):
    """The path after `--path`, or None for the hook form (the stdin payload's `cwd`)."""
    if "--path" not in args:
        return None
    rest = args[args.index("--path") + 1:]
    if not rest or not rest[0]:
        raise Warn("--path needs a file or folder")
    return Path(rest[0])


def main(args=None):
    try:
        path = target(sys.argv[1:] if args is None else args)
        if path is None:
            payload = json.loads(sys.stdin.read() or "{}")
            path = Path(payload.get("cwd") or "")
        text = line(path)
    except Warn as warning:
        text = WARNING + str(warning)
    except BaseException as error:  # SystemExit from the reader included
        text = WARNING + "could not read the catalogs (%s: %s)" % (type(error).__name__, str(error)[:120])
    if text:
        print(text)


if __name__ == "__main__":
    main()
    sys.exit(0)
