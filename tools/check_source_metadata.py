#!/usr/bin/env python3
"""Offline checks for translation rows and limited local schema references.

This does not validate installed Frappe metadata, permissions, translations or
arbitrary external Link targets. It never imports the app or writes files.
"""
from __future__ import annotations

import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "evaluation"
TOKENS = re.compile(r"\{\d*\}|<[^>]+>")


def check_translation(rows):
    issues = []
    seen = set()
    for lineno, row in enumerate(rows, 1):
        if len(row) not in (2, 3):
            issues.append(f"line {lineno}: expected 2 or 3 columns")
            continue
        source, translated = row[:2]
        context = row[2] if len(row) == 3 else ""
        key = (source, context)
        if not source.strip() or not translated.strip():
            issues.append(f"line {lineno}: empty source or translation")
        if key in seen:
            issues.append(f"line {lineno}: duplicate source and context")
        seen.add(key)
        if sorted(TOKENS.findall(source)) != sorted(TOKENS.findall(translated)):
            issues.append(f"line {lineno}: positional placeholder or HTML tag mismatch")
    return issues


def check_doctype_references(definitions):
    """Check Table targets and Dynamic Link selector fields defined in source.

    Ordinary Link targets may be provided by Frappe or another installed app,
    so this intentionally does not infer that they are broken or valid.
    """
    issues = []
    names = {}
    for path, definition in definitions:
        name = definition.get("name")
        if not name:
            issues.append(f"{path}: DocType has no name")
        elif name in names:
            issues.append(f"{path}: duplicate DocType name {name}")
        else:
            names[name] = definition
    for path, definition in definitions:
        fields = definition.get("fields", [])
        by_name = {f.get("fieldname"): f for f in fields if f.get("fieldname")}
        for field in fields:
            fieldtype, options = field.get("fieldtype"), field.get("options")
            where = f"{path}:{field.get('fieldname', '<unnamed>')}"
            if fieldtype in ("Table", "Table MultiSelect"):
                if options not in names:
                    issues.append(f"{where}: table target {options!r} not defined in app source")
                elif not names[options].get("istable"):
                    issues.append(f"{where}: table target {options!r} is not marked as a child table")
            elif fieldtype == "Dynamic Link" and options not in by_name:
                issues.append(f"{where}: dynamic-link selector {options!r} not defined on this DocType")
    return issues


def main():
    issues = []
    definitions = []
    paths = sorted(APP.rglob("*.json"))
    for path in paths:
        try:
            value = json.loads(path.read_text(encoding="utf-8"))
        except (ValueError, UnicodeError) as exc:
            issues.append(f"{path.relative_to(ROOT)}: invalid JSON: {exc}")
            continue
        if isinstance(value, dict) and value.get("doctype") == "DocType":
            definitions.append((str(path.relative_to(ROOT)), value))
    issues.extend(check_doctype_references(definitions))
    with (APP / "translations" / "ar.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f, strict=True))
    issues.extend(f"evaluation/translations/ar.csv:{issue}" for issue in check_translation(rows))
    print(f"Checked {len(paths)} JSON files, {len(definitions)} DocTypes and {len(rows)} translation rows.")
    print("Scope: JSON parsing, local child-table/dynamic-link declarations, CSV structure and tokens only.")
    if issues:
        print("\n".join(issues))
        return 1
    print("No issues detected within this limited scope.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
