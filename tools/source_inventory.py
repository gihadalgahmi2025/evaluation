#!/usr/bin/env python3
"""Generate a deterministic, offline inventory of source metadata.

This is a source index, not an installed-site or semantic security audit.
No application modules are imported, and no source expressions are executed.
"""
from __future__ import annotations

import argparse
import ast
import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "evaluation"


def rel(path):
    return path.relative_to(ROOT).as_posix()


def parse_python(path):
    return ast.parse(path.read_text(encoding="utf-8"), filename=rel(path))


def assignment(tree, name):
    for node in tree.body:
        if isinstance(node, (ast.Assign, ast.AnnAssign)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            if any(isinstance(t, ast.Name) and t.id == name for t in targets):
                return node.value
    raise ValueError(f"assignment not found: {name}")


def static_value(node, names=None):
    """Resolve literals, references and two known workflow row constructors only."""
    names = names or {}
    if isinstance(node, ast.Name) and node.id in names:
        return names[node.id]
    if isinstance(node, (ast.List, ast.Tuple)):
        return [static_value(item, names) for item in node.elts]
    if isinstance(node, ast.Dict):
        return {static_value(k, names): static_value(v, names) for k, v in zip(node.keys, node.values)}
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
        constructors = {
            "_state": ("state", "doc_status", "allow_edit"),
            "_transition": ("action", "state", "next_state", "allowed", "condition"),
        }
        keys = constructors.get(node.func.id)
        if keys and not node.keywords and len(node.args) <= len(keys):
            return dict(zip(keys, [static_value(arg, names) for arg in node.args]))
    return ast.literal_eval(node)


def workflow_specs():
    tree = parse_python(APP / "setup_data.py")
    names = {}
    for name in ("_INTEL_FLOW_STATES", "_INTEL_FLOW_TRANSITIONS", "_OPERATIONS_STATES",
                 "_OPERATIONS_TRANSITIONS", "_TARGET_STATES", "_TARGET_TRANSITIONS"):
        names[name] = static_value(assignment(tree, name), names)
    return static_value(assignment(tree, "WORKFLOWS"), names)


def methods(path):
    source = path.read_text(encoding="utf-8")
    tree = ast.parse(source, filename=rel(path))
    result = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            result.append({"name": node.name, "line": node.lineno,
                           "decorators": [ast.get_source_segment(source, d) for d in node.decorator_list]})
        elif isinstance(node, ast.ClassDef):
            for method in node.body:
                if isinstance(method, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    result.append({"name": f"{node.name}.{method.name}", "line": method.lineno,
                                   "decorators": [ast.get_source_segment(source, d) for d in method.decorator_list]})
    return result


def generate():
    metadata = []
    for path in sorted(APP.rglob("*.json")):
        value = json.loads(path.read_text(encoding="utf-8"))
        metadata.append({"path": rel(path), "definition": value})
    doctypes = []
    for item in metadata:
        d = item["definition"]
        if not isinstance(d, dict) or d.get("doctype") != "DocType":
            continue
        path = ROOT / item["path"]
        controller = path.with_suffix(".py")
        clients = sorted(path.parent.glob("*.js"))
        doctypes.append({"name": d["name"], "metadata_path": item["path"],
                         "controller": rel(controller) if controller.exists() else None,
                         "controller_methods": methods(controller) if controller.exists() else [],
                         "client_scripts": [rel(p) for p in clients]})
    report_tree = parse_python(APP / "report_builder.py")
    specs = static_value(assignment(report_tree, "REPORT_SPECS"))
    report_specs = []
    for spec in specs:
        query = spec.get("query", "")
        report_specs.append({"name": spec.get("report_name"), "ref_doctype": spec.get("ref_doctype"),
                             "report_type": spec.get("report_type"), "module": spec.get("module"),
                             "filters": spec.get("filters", []), "columns": spec.get("columns", []),
                             "sql_tables_static": sorted(set(re.findall(r'`tab([^`]+)`', query)))})
    pyfiles = sorted(APP.rglob("*.py"))
    tests = []
    endpoints = []
    for path in pyfiles:
        found = methods(path)
        if path.name.startswith("test_"):
            tests.append({"path": rel(path), "test_methods": [m for m in found if m["name"].split(".")[-1].startswith("test_")]})
        for method in found:
            if any("whitelist" in decorator for decorator in method["decorators"]):
                endpoints.append({"path": rel(path), **method})
    hooks = parse_python(APP / "hooks.py")
    hook_names = ("scheduler_events", "doc_events", "doctype_js", "doctype_list_js", "doctype_tree_js",
                  "permission_query_conditions", "has_permission", "app_include_js", "app_include_css")
    hook_source = {}
    for name in hook_names:
        try:
            hook_source[name] = ast.get_source_segment((APP / "hooks.py").read_text(encoding="utf-8"),
                                                       assignment(hooks, name))
        except ValueError:
            pass
    ar = APP / "translations" / "ar.csv"
    with ar.open(encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f))
    categories = Counter(item["definition"].get("doctype", "<none>") if isinstance(item["definition"], dict)
                         else "<list>" for item in metadata)
    return {"schema_version": 1, "basis": "repository source only; not installed state",
            "modules": (APP / "modules.txt").read_text(encoding="utf-8").splitlines(),
            "counts": {"metadata_files": len(metadata), "doctypes": len(doctypes),
                       "metadata_types": dict(sorted(categories.items())), "test_files": len(tests),
                       "test_methods_static": sum(len(t["test_methods"]) for t in tests)},
            "metadata": metadata, "doctype_index": doctypes,
            "roles": static_value(assignment(parse_python(APP / "setup_data.py"), "DEFAULT_ROLES")),
            "workflows": workflow_specs(), "report_specs": report_specs,
            "hooks_source_expressions": hook_source, "whitelisted_functions_static": endpoints,
            "tests_static": tests,
            "translation": {"path": rel(ar), "sha256": hashlib.sha256(ar.read_bytes()).hexdigest(),
                            "rows": len(rows), "note": "Row count does not measure translation coverage."}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "docs" / "source-inventory.json")
    args = parser.parse_args()
    output = json.dumps(generate(), ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(output, encoding="utf-8")
    print(f"Wrote {args.output} ({len(output.encode('utf-8'))} bytes)")


if __name__ == "__main__":
    main()
