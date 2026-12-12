# Copyright (c) 2026, Aljahmi and contributors
# For license information, please see license.txt
"""v0.1 - give Personality its own naming series.

Personality used ``HR-EMP.-.#####``, which shares its counter (``tabSeries``
key ``HR-EMP-``) with ERPNext's Employee.  New records now use ``PRS-.#####``.
Existing documents keep their names; only the stored ``naming_series`` value
and site customisations pointing at the old series are updated.  The
``HR-EMP-`` counter itself is left alone because ERPNext still uses it.
"""

from __future__ import annotations

import frappe

OLD = "HR-EMP.-.#####"
NEW = "PRS-.#####"


def execute():
	if not frappe.db.table_exists("Personality"):
		return
	if frappe.db.has_column("Personality", "naming_series"):
		frappe.db.sql(
			"UPDATE `tabPersonality` SET naming_series = %s WHERE naming_series = %s OR naming_series = 'HR-EMP-'",
			(NEW, OLD),
		)
	for ps in frappe.get_all(
		"Property Setter",
		filters={
			"doc_type": "Personality",
			"field_name": "naming_series",
			"property": ("in", ("options", "default")),
		},
		fields=["name", "property", "value"],
	):
		if "HR-EMP" not in (ps.value or ""):
			continue
		if ps.property == "default":
			frappe.db.set_value("Property Setter", ps.name, "value", NEW)
		else:
			options = [o for o in (ps.value or "").split("\n") if o.strip() and "HR-EMP" not in o]
			if NEW not in options:
				options.insert(0, NEW)
			frappe.db.set_value("Property Setter", ps.name, "value", "\n".join(options))
	frappe.clear_cache(doctype="Personality")
