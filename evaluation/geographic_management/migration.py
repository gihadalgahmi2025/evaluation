# Copyright (c) 2026, Aljahmi and contributors
# For license information, please see license.txt
"""Read-only diagnostics and guarded rename support for existing geography data."""

from __future__ import annotations

import json
from collections import defaultdict

import frappe
from evaluation.geographic_management.hierarchy import LEVELS, normalize_code, normalize_name

RENAMES = (("Governorate Directorate", "District"), ("Insulation", "Sub-district"))
MODULE = "Geographic Management"
OLD_MODULE = "Reconnaissance"


class MigrationConflict(RuntimeError):
	"""A site has an ambiguity that cannot be resolved without administrator review."""


def _table_exists(doctype):
	return bool(frappe.db.table_exists(doctype, cached=False))


def _exists(doctype):
	return bool(frappe.db.exists("DocType", doctype))


def _module(doctype):
	return frappe.db.get_value("DocType", doctype, ["module", "custom"], as_dict=True)


def _table_rows(doctype):
	if not _table_exists(doctype):
		return []
	return frappe.db.sql(f"select `name` from `tab{doctype}` order by `name`", pluck=True)


def _table_count(doctype):
	if not _table_exists(doctype):
		return 0
	return frappe.db.sql(f"select count(*) from `tab{doctype}`")[0][0]


def _state(old, new):
	return {
		"old": old,
		"new": new,
		"old_definition": _exists(old),
		"new_definition": _exists(new),
		"old_table": _table_exists(old),
		"new_table": _table_exists(new),
		"old_count": _table_count(old),
		"new_count": _table_count(new),
	}


def inspect() -> dict:
	"""Read-only preflight. No data is mutated and no record names are exposed."""
	states = [_state(old, new) for old, new in RENAMES]
	conflicts = []
	for state in states:
		old, new = state["old"], state["new"]
		if state["old_definition"] and state["new_definition"]:
			conflicts.append(f"Both {old} and {new} DocType definitions exist; manual review is required.")
		if state["old_table"] and state["new_table"]:
			conflicts.append(f"Both {old} and {new} physical tables exist; no merge or deletion is permitted.")
		if state["old_definition"] and not state["old_table"]:
			conflicts.append(f"{old} definition exists but its table is missing.")
		if state["new_definition"] and not state["new_table"] and not state["old_definition"]:
			conflicts.append(f"{new} definition exists but its table is missing.")
		if state["old_definition"] and not state["new_definition"] and state["new_table"]:
			conflicts.append(f"{new} table exists without its definition while {old} still exists.")
		if not state["old_definition"] and state["old_table"]:
			conflicts.append(f"{old} physical table remains without its definition.")
		if not state["old_definition"] and not state["new_definition"] and state["new_table"]:
			conflicts.append(f"{new} physical table remains without its definition.")
		for doctype, exists in ((old, state["old_definition"]), (new, state["new_definition"])):
			if exists:
				meta = _module(doctype)
				if meta.custom or meta.module not in (OLD_MODULE, MODULE):
					conflicts.append(f"{doctype} is custom or belongs to another module; refusing to rename it.")
	for doctype in ("Governorate", "Village"):
		if _exists(doctype):
			meta = _module(doctype)
			if meta.custom or meta.module not in (OLD_MODULE, MODULE):
				conflicts.append(f"{doctype} is custom or belongs to another module; refusing to move it.")
	if frappe.db.exists("Module Def", MODULE):
		meta = frappe.db.get_value("Module Def", MODULE, ["custom", "app_name"], as_dict=True)
		if meta.custom or (meta.app_name and meta.app_name != "evaluation"):
			conflicts.append(f"{MODULE} Module Def is custom or belongs to another app; manual review is required.")
		# Recent Frappe versions sync modules before before_migrate and rename
		# a custom module to "(Custom)" or "(Custom 2)". Detect that too so
		# the preflight failure rolls back the framework's sync transaction.
		for row in frappe.get_all("Module Def", filters={"name": ["like", f"{MODULE} (Custom%"], "custom": 1}, fields=["name"], limit=0):
			suffix = row.name.removeprefix(f"{MODULE} (Custom").removesuffix(")")
			if suffix == "" or (suffix.startswith(" ") and suffix[1:].isdigit()):
				conflicts.append(f"A custom {MODULE} Module Def was displaced; manual review is required.")
				break
	return {"renames": states, "conflicts": conflicts}


def _check():
	state = inspect()
	if state["conflicts"]:
		raise MigrationConflict("; ".join(state["conflicts"]))
	return state


def preflight() -> dict:
	"""Stop migrations before other patches when conflicts require review."""
	return _check()


def _ensure_module():
	"""Register only this app's module on Frappe versions without automatic sync."""
	if not frappe.db.exists("Module Def", MODULE):
		previous = frappe.conf.get("developer_mode")
		frappe.conf.developer_mode = 0
		try:
			frappe.get_doc(
				{"doctype": "Module Def", "module_name": MODULE, "app_name": "evaluation", "custom": 0}
			).insert(ignore_permissions=True)
		finally:
			frappe.conf.developer_mode = previous
	else:
		meta = frappe.db.get_value("Module Def", MODULE, ["custom", "app_name"], as_dict=True)
		if meta.custom or (meta.app_name and meta.app_name != "evaluation"):
			raise MigrationConflict(f"{MODULE} Module Def is custom or belongs to another app.")
		if not meta.app_name:
			frappe.db.set_value("Module Def", MODULE, "app_name", "evaluation", update_modified=False)
	if getattr(frappe.local, "module_app", {}).get(frappe.scrub(MODULE)) != "evaluation":
		frappe.cache.delete_value("app_modules")
		frappe.setup_module_map()
		if getattr(frappe.local, "module_app", {}).get(frappe.scrub(MODULE)) != "evaluation":
			raise MigrationConflict(f"{MODULE} is not mapped to Evaluation; another app may claim it.")


def _set_module(doctype):
	if not _exists(doctype):
		return
	meta = _module(doctype)
	if meta.custom or meta.module not in (OLD_MODULE, MODULE):
		raise MigrationConflict(f"{doctype} is custom or belongs to another module; refusing to move it.")
	if meta.module != MODULE:
		frappe.db.set_value("DocType", doctype, "module", MODULE, update_modified=False)


def _clear_dynamic_link_cache():
	frappe.local.dynamic_link_map = None
	frappe.flags.link_fields = {}
	frappe.cache.delete_keys("dynamic_link_map::")


def _rename(old, new):
	from frappe.model.rename_doc import rename_doc

	before = _table_rows(old)
	if _exists(new) or _table_exists(new):
		raise MigrationConflict(f"{new} already exists; refusing to merge or overwrite.")
	_clear_dynamic_link_cache()
	# The patch runner sets this; also protect direct execute from developer-mode
	# disk moves/exports. The rename hook needs the new controller to be importable
	# before the model sync moves this DocType into its new module.
	old_patch = frappe.flags.in_patch
	old_dev = frappe.conf.get("developer_mode")
	old_user = frappe.session.user
	controller = None
	frappe.flags.in_patch = True
	frappe.conf.developer_mode = 0
	try:
		if old_user != "Administrator":
			frappe.set_user("Administrator")
		# Move module before rename so the new name resolves to the canonical
		# controller in Geographic Management during Frappe's after_rename hook.
		_set_module(old)
		# Prime the controller cache while old metadata still exists. Clear only
		# the old entry, then let Frappe resolve the normal extended controller
		# again once the temporary preload has served its purpose.
		if old == "Governorate Directorate":
			from evaluation.geographic_management.doctype.district import district
			controller = district.District
		elif old == "Insulation":
			from evaluation.geographic_management.doctype.sub_district import sub_district
			controller = sub_district.Subdistrict
		if controller:
			# The target definition was proven absent; replace any stale cache entry.
			frappe.controllers.setdefault(frappe.local.site, {})[new] = controller
		frappe.clear_cache(doctype=old)
		rename_doc("DocType", old, new, force=True, ignore_permissions=True, rebuild_search=False, show_alert=False)
	finally:
		if controller and frappe.controllers.get(frappe.local.site, {}).get(new) is controller:
			frappe.controllers[frappe.local.site].pop(new, None)
		if frappe.session.user != old_user:
			frappe.set_user(old_user)
		frappe.flags.in_patch = old_patch
		frappe.conf.developer_mode = old_dev
	_set_module(new)
	if not _exists(new) or _exists(old) or _table_exists(old) or not _table_exists(new):
		raise MigrationConflict(f"{old} -> {new} did not complete; restore from backup before retrying.")
	after = _table_rows(new)
	if before != after:
		raise MigrationConflict(f"Record names changed during {old} -> {new}; restore from backup.")
	return {"old": old, "new": new, "records": len(before), "same_names": True}


def execute():
	"""Pre-model patch: rename only app-owned legacy types if safe; never merge."""
	state = _check()
	_ensure_module()
	results = []
	for item in state["renames"]:
		if item["old_definition"]:
			results.append(_rename(item["old"], item["new"]))
	for old, new in RENAMES:
		if _exists(new):
			_update_known_references(old, new)
	_set_module("Governorate")
	if _exists("Personality") and _table_exists("DocField"):
		# This legacy Data field had a DocType name in options, which is invalid
		# for Data. Keep its value and field type; only clear the exact stale option.
		frappe.db.set_value(
			"DocField", {"parent": "Personality", "fieldname": "insulation_name", "fieldtype": "Data", "options": "Insulation"},
			"options", None, update_modified=False,
		)
	_clear_dynamic_link_cache()
	frappe.clear_cache()
	return results


def _duplicates(rows, field, parent_field=None):
	groups = defaultdict(list)
	for row in rows:
		value = normalize_name(row.get(field)) if field != "administrative_code" else normalize_code(row.get(field))
		if not value:
			continue
		groups[(row.get(parent_field) if parent_field else None, value)].append(row.get("name"))
	return {"groups": sum(len(names) > 1 for names in groups.values()), "records": sum(len(names) for names in groups.values() if len(names) > 1)}


def audit() -> dict:
	"""Aggregate-only diagnostic; Administrator/System Manager only if called from HTTP."""
	if getattr(frappe.local, "request", None):
		frappe.only_for(("System Manager", "Administrator"))
	state = inspect()
	result = {"preflight": state, "levels": {}, "references": {}}
	for key, spec in LEVELS.items():
		if key == "country":
			continue
		doctype = spec.doctype if _exists(spec.doctype) else spec.legacy_doctype
		if not doctype or not _exists(doctype) or not _table_exists(doctype):
			continue
		meta = frappe.get_meta(doctype)
		fields = [f for f in spec.fields if f == "name" or meta.has_field(f)]
		rows = frappe.get_all(doctype, fields=fields, limit=0)
		item = {"doctype": doctype, "count": len(rows), "missing_parent": 0, "dangling_parent": 0, "duplicate_names": {"groups": 0, "records": 0}, "duplicate_codes": {"groups": 0, "records": 0}}
		if spec.parent_field:
			if not meta.has_field(spec.parent_field):
				# A legacy definition may predate the new parent field (for
				# example Governorate.country); every row is missing it.
				item["missing_parent"] = len(rows)
			else:
				item["missing_parent"] = sum(not row.get(spec.parent_field) for row in rows)
				parent = LEVELS[spec.parent]
				parent_doctype = parent.doctype if _exists(parent.doctype) else parent.legacy_doctype
				if parent_doctype and _exists(parent_doctype):
					for row in rows:
						value = row.get(spec.parent_field)
						if value and not frappe.db.exists(parent_doctype, value):
							item["dangling_parent"] += 1
		if spec.title_field in fields:
			item["duplicate_names"] = _duplicates(rows, spec.title_field, spec.parent_field if key in ("sub_district", "village") else None)
		if spec.code_field in fields:
			item["duplicate_codes"] = _duplicates(rows, spec.code_field)
		result["levels"][key] = item
	for old, new in RENAMES:
		result["references"][old] = _reference_counts(old, new)
	return result


REFERENCE_FIELDS = (
	("Version", "ref_doctype"),
	("Comment", "reference_doctype"),
	("File", "attached_to_doctype"),
	("ToDo", "reference_type"),
	("DocShare", "share_doctype"),
	("User Permission", "allow"),
	("Notification", "document_type"),
	("Notification Log", "document_type"),
	("Workflow", "document_type"),
	("Report", "ref_doctype"),
	("Print Format", "doc_type"),
	("Client Script", "dt"),
	("Server Script", "reference_doctype"),
	("DocType Link", "link_doctype"),
	("Custom Field", "dt"),
	("Property Setter", "doc_type"),
	("Number Card", "document_type"),
	("Dashboard Chart", "document_type"),
	("Data Change Log", "source_doctype"),
	("Entity Match Candidate", "matched_doctype"),
	("Custom DocPerm", "parent"),
)

# Data fields are not updated by Frappe's DocType rename (only Link options
# and values are). These exact Evaluation fields store technical DocType names.
DATA_REFERENCE_FIELDS = (("Data Change Log", "source_doctype"), ("Entity Match Candidate", "matched_doctype"))
NAVIGATION_REFERENCES = (
	("Workspace Link", "link_type", "DocType"),
	("Workspace Shortcut", "type", "DocType"),
	("Sidebar Item", "link_type", "DocType"),
	("Sidebar Item", "link_doctype", "DocType"),
)


def _update_known_references(old, new):
	for doctype, field in DATA_REFERENCE_FIELDS:
		if not _exists(doctype) or not _table_exists(doctype) or not frappe.get_meta(doctype).has_field(field):
			continue
		frappe.db.set_value(doctype, {field: old}, field, new, update_modified=False)
	for doctype, field, value in NAVIGATION_REFERENCES:
		if not _exists(doctype) or not _table_exists(doctype):
			continue
		meta = frappe.get_meta(doctype)
		if meta.has_field(field) and meta.has_field("link_to"):
			frappe.db.set_value(doctype, {field: value, "link_to": old}, "link_to", new, update_modified=False)


def _reference_counts(old, new):
	result = {"old": {}, "new": {}}
	for doctype, field in REFERENCE_FIELDS:
		if not _exists(doctype) or not _table_exists(doctype):
			continue
		if not frappe.get_meta(doctype).has_field(field):
			continue
		for label, name in (("old", old), ("new", new)):
			count = frappe.db.count(doctype, {field: name})
			if count:
				result[label][f"{doctype}.{field}"] = count
	for doctype, field, fieldtype in (("DocField", "options", "Link"), ("Custom Field", "options", "Link")):
		if not _exists(doctype) or not _table_exists(doctype):
			continue
		for label, name in (("old", old), ("new", new)):
			count = frappe.db.count(doctype, {field: name, "fieldtype": fieldtype})
			if count:
				result[label][f"{doctype}.{field} (Link)"] = count
	if _exists("Property Setter") and _table_exists("Property Setter"):
		for label, name in (("old", old), ("new", new)):
			count = frappe.db.count("Property Setter", {"property": "options", "value": name})
			if count:
				result[label]["Property Setter.options"] = count
	for doctype in dict.fromkeys(item[0] for item in NAVIGATION_REFERENCES):
		if not _exists(doctype) or not _table_exists(doctype):
			continue
		meta = frappe.get_meta(doctype)
		fields = [field for parent, field, _value in NAVIGATION_REFERENCES if parent == doctype and meta.has_field(field)]
		if not fields or not meta.has_field("link_to"):
			continue
		for label, name in (("old", old), ("new", new)):
			# Newer Frappe stores both Sidebar columns; count a row once if
			# either column identifies it as a DocType link.
			rows = frappe.get_all(
				doctype, fields=["name"], filters={"link_to": name},
				or_filters=[[field, "=", "DocType"] for field in fields], limit=0,
			)
			if rows:
				result[label][f"{doctype}.link_to"] = len(rows)
	return result


@frappe.whitelist(methods=["GET"])
def integrity_report():
	"""Aggregate migration diagnostics, available only to administrators."""
	frappe.only_for(("System Manager", "Administrator"))
	return audit()


def report():
	"""Print a read-only report from bench execute; no personal data is printed."""
	print(json.dumps(audit(), ensure_ascii=False, indent=2))
