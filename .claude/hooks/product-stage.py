#!/usr/bin/env python3
"""SessionStart hook: print the stage of the product that owns the session's folder.

Reads the 3 hub catalogs (wow2's, then each hub it lists) through the reader of `scripts/gen-repo-registry.py`.
The owner is the entry with the deepest checkout path containing `cwd`; its `local`, else `workbench/{owner}/{name}`
from `repositories[0]`. Prints one line, nothing when no entry owns the folder (the workspace root included), and
`unset` when the entry has no `stage`. Never blocks: any error prints one warning line and exits 0.
"""
import importlib.util
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
GENERATOR = ROOT / "scripts" / "gen-repo-registry.py"
DOC = "conventions/development/product-stages.md"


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


def owner(cwd, items):
    best, depth = None, -1
    for entry in items:
        path = checkout(entry)
        if path is None or path == ROOT or not (cwd == path or path in cwd.parents):
            continue
        if len(path.parts) > depth:
            best, depth = entry, len(path.parts)
    return best


def line(payload):
    cwd = Path(payload.get("cwd") or "").resolve()
    entry = owner(cwd, entries(reader()))
    if entry is None:
        return ""
    stage = entry.get("stage") or "unset"
    return "PRODUCT STAGE for %s (%s): %s -- what it allows: %s" % (entry.get("name") or entry["slug"], entry["slug"], stage, DOC)


def main():
    try:
        payload = json.loads(sys.stdin.read() or "{}")
        text = line(payload)
    except BaseException as error:  # SystemExit from the reader included
        text = "PRODUCT STAGE hook warning: could not read the catalogs (%s: %s)" % (type(error).__name__, str(error)[:120])
    if text:
        print(text)


if __name__ == "__main__":
    main()
    sys.exit(0)
