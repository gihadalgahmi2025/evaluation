# Copyright (c) 2026, Aljahmi and contributors
# For license information, please see license.txt
"""v0.1 - move Personality education / work history rows to the app's own tables.

Older versions of the app shipped DocTypes named ``Employee Education`` and
``Employee External Work History``.  Those names belong to ERPNext/HRMS, so
the app now ships ``Personality Education`` / ``Personality Work History``
instead.  Rows that were saved against a Personality still live in the old
tables; copy them over (field names are identical) and remove only those
rows, leaving ERPNext's own Employee rows untouched.
"""

from __future__ import annotations

import frappe

MOVES = {
	"Employee Education": "Personality Education",
	"Employee External Work History": "Personality Work History",
}


def execute():
	for old, new in MOVES.items():
		if not (frappe.db.table_exists(old) and frappe.db.table_exists(new)):
			continue
		rows = frappe.db.sql(
			f"SELECT * FROM `tab{old}` WHERE parenttype = 'Personality'", as_dict=True
		)
		if not rows:
			continue
		new_columns = set(frappe.db.get_table_columns(new))
		moved = 0
		for row in rows:
			if frappe.db.exists(new, row.name):
				continue
			values = {k: v for k, v in row.items() if k in new_columns}
			frappe.db.sql(
				"INSERT INTO `tab{}` ({}) VALUES ({})".format(
					new,
					", ".join(f"`{c}`" for c in values),
					", ".join(["%s"] * len(values)),
				),
				tuple(values.values()),
			)
			moved += 1
		frappe.db.delete(old, {"parenttype": "Personality"})
		print(f"  moved {moved} row(s) from {old} to {new}")
	frappe.db.commit()
