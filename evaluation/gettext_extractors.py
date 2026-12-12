# Copyright (c) 2026, Aljahmi and contributors
# For license information, please see license.txt
"""Babel extractors for strings that the app defines as Python data.

Frappe's standard extractors only see ``_()`` / ``__()`` calls and the JSON
files of DocTypes, Reports, Workspaces, etc. A large part of this app's UI is
generated from Python specs instead (workspaces, reports, charts, number cards,
print formats, workflows, roles and reference data), so those strings would
never reach ``main.pot`` / ``ar.po``.

The extractors are registered in ``babel_extractors.csv`` at the repository
root, which Frappe reads in ``bench generate-pot-file`` and
``bench update-po-files``.
"""

from __future__ import annotations

import ast
import io
import json
import re
from collections.abc import Iterator
from pathlib import Path

from frappe.gettext.extractors.python import extract as extract_python

#: ``SELECT ... AS `Label``` - report column labels.
SQL_ALIAS = re.compile(r"\bAS\s+`([^`]+)`", re.IGNORECASE)
#: ``{{ _("Label") }}`` inside Jinja templates stored in Python strings.
JINJA_CALL = re.compile(r"""\b_\(\s*"((?:[^"\\]|\\.)+)"\s*\)""")
#: dict keys whose literal value is shown to the user.
LABEL_KEYS = {"label", "title", "report_name", "chart_name", "dashboard_name", "description"}
#: helper calls whose first positional argument is a label.
LABEL_CALLS = {"_shortcut", "_link", "_card"}
#: block types whose second tuple element is user-visible text.
TEXT_BLOCKS = {"header"}

Message = tuple[int, str, str, list[str]]


def _const_str(node) -> str | None:
	if isinstance(node, ast.Constant) and isinstance(node.value, str):
		value = node.value.strip()
		return value or None
	return None


def _walk_specs(tree: ast.AST) -> Iterator[Message]:
	for node in ast.walk(tree):
		if isinstance(node, ast.Dict):
			fields = {_const_str(k): v for k, v in zip(node.keys, node.values, strict=False) if k is not None}
			if _const_str(fields.get("fieldtype")) == "Select" and (options := _const_str(fields.get("options"))):
				for option in options.split("\n"):
					if option.strip():
						yield node.lineno, "_", option.strip(), ["Option of a Select custom field"]
			for key, value in zip(node.keys, node.values, strict=False):
				if _const_str(key) in LABEL_KEYS and (text := _const_str(value)):
					# long SQL / HTML descriptions are not labels
					if "\n" not in text and len(text) <= 200:
						yield node.lineno, "_", text, [f"Value of '{key.value}' in an Evaluation spec"]
		elif isinstance(node, ast.Call):
			name = getattr(node.func, "id", None) or getattr(node.func, "attr", None)
			if name in LABEL_CALLS and node.args and (text := _const_str(node.args[0])):
				yield node.lineno, "_", text, [f"Label passed to {name}()"]
		elif isinstance(node, ast.Tuple) and len(node.elts) >= 2:
			first, second = node.elts[0], node.elts[1]
			if _const_str(first) in TEXT_BLOCKS and (text := _const_str(second)):
				yield node.lineno, "_", text, ["Workspace header"]
			elif (text := _const_str(first)) and isinstance(second, ast.List):
				yield node.lineno, "_", text, ["Workspace card label"]
		elif isinstance(node, ast.Constant) and isinstance(node.value, str):
			for match in SQL_ALIAS.finditer(node.value):
				yield node.lineno, "_", match.group(1), ["Report column label"]
			for match in JINJA_CALL.finditer(node.value):
				yield node.lineno, "_", match.group(1), ["Print format text"]


def extract_specs(fileobj, keywords, comment_tags, options) -> Iterator[Message]:
	"""Builder modules: regular ``_()`` calls plus the labels in their specs."""
	data = fileobj.read()
	yield from extract_python(io.BytesIO(data), keywords, comment_tags, options)
	yield from _walk_specs(ast.parse(data.decode("utf-8")))


def _autoname_field(doctype: str) -> str | None:
	"""Return ``xxx`` for DocTypes named ``field:xxx`` (read from the JSON)."""
	from frappe.modules import scrub

	app_root = Path(__file__).parent
	for path in app_root.glob(f"*/doctype/{scrub(doctype)}/{scrub(doctype)}.json"):
		autoname = json.loads(path.read_text()).get("autoname") or ""
		if autoname.startswith("field:"):
			return autoname.split(":", 1)[1]
	return None


def extract_setup_data(fileobj, keywords, comment_tags, options) -> Iterator[Message]:
	"""Roles, workflow states / actions and seeded reference records."""
	data = fileobj.read()
	yield from extract_python(io.BytesIO(data), keywords, comment_tags, options)

	from evaluation import setup_data

	for role in setup_data.DEFAULT_ROLES:
		name = role.get("role_name") if isinstance(role, dict) else role[0]
		if name:
			yield 0, "_", name, ["Name of a Role"]

	for workflow in setup_data.WORKFLOWS:
		for state in workflow.get("states", []):
			if state.get("state"):
				yield 0, "_", state["state"], ["Workflow state"]
		for transition in workflow.get("transitions", []):
			if transition.get("action"):
				yield 0, "_", transition["action"], ["Workflow action"]

	for doctype, rows in setup_data.BOOTSTRAP_DOCS.items():
		field = _autoname_field(doctype)
		if not field or doctype in UNTRANSLATED_REFERENCE_DOCTYPES:
			continue
		for row in rows:
			if text := (row.get(field) or "").strip():
				yield 0, "_", text, [f"Name of a {doctype} record (reference data)"]


#: reference DocTypes whose names are internal keys rather than display labels.
UNTRANSLATED_REFERENCE_DOCTYPES = {"Combat Power Weight"}


#: JSON documents Frappe has no extractor for -> the keys that hold their visible text
JSON_LABEL_KEYS = {"Number Card": ("label",), "Dashboard": ("dashboard_name",)}


def extract_json_labels(fileobj, keywords, comment_tags, options) -> Iterator[Message]:
	"""Number Card labels and Dashboard names of the shipped JSON files."""
	data = json.loads(fileobj.read().decode("utf-8"))
	if not isinstance(data, dict):
		return
	for key in JSON_LABEL_KEYS.get(data.get("doctype"), ()):
		if text := (data.get(key) or "").strip():
			yield 0, "_", text, [f"{key} of a {data['doctype']}"]
