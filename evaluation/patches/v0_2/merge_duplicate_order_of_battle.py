# Copyright (c) 2026, Aljahmi and contributors
# For license information, please see license.txt
"""v0.2 - fold the duplicate order-of-battle DocTypes into Force Arrangement.

``Enemy Order of Battle`` and ``Military Divisions`` were parallel trees of the
same enemy units that ``Force Arrangement`` already holds. Their schema files
are gone, so this patch (running after the model sync, while their tables still
exist) moves their data across and removes them:

1. every node becomes a Force Arrangement unit - or is merged into the unit it
   was linked to / already shares its name with (empty fields only, nothing is
   overwritten) - keeping the tree shape;
2. references are repointed: Intel Report ``enemy_unit`` -> ``observed_force``,
   attachments, comments, versions, assignments, shares and user permissions;
3. the DocTypes, their leftover customisations and tables are dropped, as are
   the obsolete link columns (``linked_enemy_ob``, ``enemy_unit``,
   ``military_divisions_name``).

It is idempotent: once the tables are gone there is nothing left to do.
"""

from __future__ import annotations

import frappe
from frappe.utils import cint, cstr

TARGET = "Force Arrangement"

#: source column -> Force Arrangement field, copied when the target is empty
EOB_FIELDS = {
	"estimated_strength": "estimated_strength",
	"capability_status": "capability_status",
	"confidence_level": "observation_confidence",
	"mgrs": "mgrs",
	"latitude": "latitude",
	"longitude": "longitude",
	"location": "location",
	"governorate": "governorate_name",
	"directorate": "directorate_name",
	"evaluation_unit": "evaluation_unit",
	"last_observed": "last_observed",
	"last_daily_activity": "last_daily_activity",
}

#: (doctype, doctype column, name column) of records that point at a document
REFERENCES = (
	("Comment", "reference_doctype", "reference_name"),
	("File", "attached_to_doctype", "attached_to_name"),
	("Version", "ref_doctype", "docname"),
	("ToDo", "reference_type", "reference_name"),
	("DocShare", "share_doctype", "share_name"),
	("User Permission", "allow", "for_value"),
)

#: link columns made obsolete by the merge
OBSOLETE_COLUMNS = {
	"Force Arrangement": ["linked_enemy_ob"],
	"Intel Report": ["enemy_unit"],
	"Daily Activities": ["military_divisions_name"],
}


def execute():
	merged = {}
	if frappe.db.table_exists("Enemy Order of Battle"):
		merged["Enemy Order of Battle"] = merge_tree(
			"Enemy Order of Battle",
			title_field="unit_name",
			parent_field="parent_enemy_ob",
			describe=describe_eob,
			linked=linked_eob,
		)
		repoint_intel_reports(merged["Enemy Order of Battle"])
	if frappe.db.table_exists("Military Divisions"):
		merged["Military Divisions"] = merge_tree(
			"Military Divisions",
			title_field="military_divisions_name",
			parent_field="parent_military_divisions",
		)

	for source, mapping in merged.items():
		repoint_references(source, mapping)
		remap_demo_registry(source, mapping)
		drop_doctype(source)
		print(f"  merged {len(mapping)} {source} record(s) into {TARGET}")

	drop_obsolete_columns()
	frappe.db.commit()


# ---------------------------------------------------------------------------
# Records
# ---------------------------------------------------------------------------
def read_rows(doctype: str) -> list[dict]:
	table = frappe.qb.Table(f"tab{doctype}")
	return frappe.qb.from_(table).select("*").run(as_dict=True)


def parents_first(rows: list[dict], parent_field: str) -> list[dict]:
	"""Order rows so a parent always comes before its children."""
	by_name = {row["name"]: row for row in rows}
	ordered, placed = [], set()

	def place(row, trail=()):
		if row["name"] in placed or row["name"] in trail:
			return
		parent = by_name.get(row.get(parent_field))
		if parent:
			place(parent, (*trail, row["name"]))
		placed.add(row["name"])
		ordered.append(row)

	for row in sorted(rows, key=lambda r: (cint(r.get("lft")), cstr(r.get("creation")))):
		place(row)
	return ordered


def merge_tree(source, title_field, parent_field, describe=None, linked=None) -> dict[str, str]:
	"""Merge every node of ``source`` into Force Arrangement; return ``{old: new}``."""
	mapping: dict[str, str] = {}
	rows = parents_first(read_rows(source), parent_field)
	for row in rows:
		title = cstr(row.get(title_field) or row["name"]).strip()
		existing = (linked(row) if linked else None) or next(
			(c for c in (row["name"], title) if c and frappe.db.exists(TARGET, c)), None
		)
		notes = describe(row) if describe else None
		if existing:
			fill_empty(existing, row, notes)
			mapping[row["name"]] = existing
			continue

		new_name = create_unit(
			row, title=title, parent=mapping.get(row.get(parent_field)), notes=notes
		)
		if new_name:
			mapping[row["name"]] = new_name

	keep_original_estimates(rows, mapping)
	return mapping


def keep_original_estimates(rows: list[dict], mapping: dict[str, str]):
	"""A formation now shows the sum of its sub-units; note the estimate it had before."""
	for row in rows:
		original = cint(row.get("estimated_strength"))
		target = mapping.get(row["name"])
		if not original or not target:
			continue
		current, notes = frappe.db.get_value(TARGET, target, ["estimated_strength", "notes_div"])
		if cint(current) != original:
			line = f"Estimated Strength before the merge: {original}"
			frappe.db.set_value(
				TARGET, target, "notes_div", "\n".join(filter(None, [notes, line])), update_modified=False
			)


def fill_empty(name: str, row: dict, notes: str | None = None):
	fields = [*EOB_FIELDS.values(), "notes_div"]
	current = frappe.db.get_value(TARGET, name, fields, as_dict=True) or {}
	values = {
		target: row.get(source)
		for source, target in EOB_FIELDS.items()
		if row.get(source) not in (None, "", 0) and not current.get(target)
	}
	if notes:
		values["notes_div"] = "\n".join(filter(None, [current.get("notes_div"), notes]))
	if values:
		frappe.db.set_value(TARGET, name, values, update_modified=False)


def create_unit(row: dict, title: str, parent: str | None, notes: str | None) -> str | None:
	doc = frappe.new_doc(TARGET)
	doc.name_div = title
	doc.is_group = cint(row.get("is_group"))
	for source, target in EOB_FIELDS.items():
		if row.get(source) not in (None, ""):
			doc.set(target, row.get(source))
	if row.get("estimated_size") and frappe.db.exists("Division Size", row["estimated_size"]):
		doc.size_div = row["estimated_size"]
	if row.get("unit_type") and frappe.db.exists("Division Type", row["unit_type"]):
		doc.append("type_div", {"type_div_name": row["unit_type"]})
	doc.notes_div = notes

	# A unit without an evaluation unit stays visible to managers, who can fix it.
	# If the unit cannot sit under its old parent (e.g. a different evaluation
	# unit), it is kept as a root rather than lost.
	error = None
	for attempt_parent in (parent, None) if parent else (None,):
		attempt = frappe.copy_doc(doc)
		attempt.parent_force_arrangement = attempt_parent
		attempt.flags.ignore_mandatory = True
		attempt.flags.ignore_permissions = True
		attempt.flags.ignore_links = True
		frappe.db.savepoint("merge_unit")
		try:
			attempt.insert()
		except Exception as exc:  # noqa: BLE001 - keep migrating, report below
			frappe.db.rollback(save_point="merge_unit")
			error = exc
			continue
		frappe.db.release_savepoint("merge_unit")
		return attempt.name
	frappe.log_error(
		title=f"Evaluation: could not merge {row['name']} into {TARGET}", message=repr(error)
	)
	return None


def describe_eob(row: dict) -> str | None:
	"""Keep the free-text type / size that have no matching master record."""
	lines = []
	if row.get("unit_type") and not frappe.db.exists("Division Type", row["unit_type"]):
		lines.append(f"Unit Type: {row['unit_type']}")
	if row.get("estimated_size") and not frappe.db.exists("Division Size", row["estimated_size"]):
		lines.append(f"Estimated Size: {row['estimated_size']}")
	return "\n".join(lines) or None


def linked_eob(row: dict) -> str | None:
	"""The Force Arrangement an Enemy Order of Battle node was paired with, either way round."""
	if row.get("linked_force_arrangement") and frappe.db.exists(TARGET, row["linked_force_arrangement"]):
		return row["linked_force_arrangement"]
	if frappe.db.has_column(TARGET, "linked_enemy_ob"):
		return frappe.db.get_value(TARGET, {"linked_enemy_ob": row["name"]}, "name")
	return None


# ---------------------------------------------------------------------------
# References
# ---------------------------------------------------------------------------
def repoint_intel_reports(mapping: dict[str, str]):
	if not frappe.db.has_column("Intel Report", "enemy_unit"):
		return
	for name, enemy_unit in frappe.db.sql(
		"""select name, enemy_unit from `tabIntel Report`
		where coalesce(enemy_unit, '') != '' and coalesce(observed_force, '') = ''"""
	):
		if enemy_unit in mapping:
			frappe.db.set_value(
				"Intel Report", name, "observed_force", mapping[enemy_unit], update_modified=False
			)


def repoint_references(source: str, mapping: dict[str, str]):
	for doctype, doctype_field, name_field in REFERENCES:
		if not frappe.db.table_exists(doctype):
			continue
		for name, old in frappe.get_all(
			doctype, filters={doctype_field: source}, fields=["name", name_field], as_list=True
		):
			if old in mapping:
				frappe.db.set_value(
					doctype,
					name,
					{doctype_field: TARGET, name_field: mapping[old]},
					update_modified=False,
				)
			else:
				frappe.db.delete(doctype, {"name": name})


def remap_demo_registry(source: str, mapping: dict[str, str]):
	"""Keep ``delete_demo_data`` able to remove demo units that were moved."""
	from evaluation.demo_data import REGISTRY_KEY, _load_registry

	entries = _load_registry()
	if not entries:
		return
	updated = []
	for doctype, name in entries:
		if doctype == source:
			if name not in mapping:
				continue
			doctype, name = TARGET, mapping[name]
		if [doctype, name] not in updated:
			updated.append([doctype, name])
	frappe.db.set_default(REGISTRY_KEY, frappe.as_json(updated, indent=None))


# ---------------------------------------------------------------------------
# Schema
# ---------------------------------------------------------------------------
def drop_doctype(doctype: str):
	for dt, field in (
		("Custom Field", "dt"),
		("Property Setter", "doc_type"),
		("Custom DocPerm", "parent"),
		("Client Script", "dt"),
		("Server Script", "reference_doctype"),
		("Number Card", "document_type"),
		("Dashboard Chart", "document_type"),
		("List View Settings", "name"),
	):
		if frappe.db.table_exists(dt):
			for name in frappe.get_all(dt, filters={field: doctype}, pluck="name"):
				frappe.delete_doc(dt, name, force=True, ignore_permissions=True, ignore_missing=True)
	# site customisations that link to the removed DocType would break their forms
	frappe.db.delete("Custom Field", {"fieldtype": "Link", "options": doctype})

	if frappe.db.exists("DocType", doctype):
		frappe.delete_doc("DocType", doctype, force=True, ignore_permissions=True, ignore_missing=True)
	frappe.db.sql_ddl(f"DROP TABLE IF EXISTS `tab{doctype}`")
	frappe.clear_cache(doctype=doctype)


def drop_obsolete_columns():
	for doctype, fields in OBSOLETE_COLUMNS.items():
		if not frappe.db.table_exists(doctype):
			continue
		for field in fields:
			if frappe.db.has_column(doctype, field):
				drop_column(doctype, field)
			frappe.db.delete("Property Setter", {"doc_type": doctype, "field_name": field})
			frappe.db.delete("Custom Field", {"dt": doctype, "fieldname": field})
		frappe.clear_cache(doctype=doctype)


def drop_column(doctype: str, field: str):
	"""Drop a column and, on SQLite, the indexes that would otherwise block it.

	MariaDB and PostgreSQL drop a column's single-column indexes with it.
	"""
	table = f"tab{doctype}"
	if frappe.db.db_type == "sqlite":
		for (index,) in frappe.db.sql(
			"select name from sqlite_master where type = 'index' and tbl_name = %s and sql like %s",
			(table, f"%{field}%"),
		):
			frappe.db.sql_ddl(f'DROP INDEX IF EXISTS "{index}"')
	frappe.db.sql_ddl(f"ALTER TABLE `{table}` DROP COLUMN `{field}`")
