"""Update report definitions for Frappe v16 compatibility.

* Converts reports whose query uses ``%(placeholder)s`` parameters to
  ``Script Report`` type, so the frontend renders their declared filters
  and the ``evaluation.<module>.report.<name>.<name>.execute`` controller
  (which supplies ``None`` for unset filters) runs them.
* Rewrites two stored queries that referenced Target columns that were
  renamed on Frappe v16 (``t.priority`` -> ``t.priority_range``).
"""

from __future__ import annotations

import frappe


SCRIPT_REPORTS = [
    "Unit Ranking",
    "Combat Power Index",
    "Observation Coverage",
    "Order of Battle Summary",
    "Logistics Readiness",
    "CARVER Matrix",
    "BDA Register",
    "Situation Overview",
    "Casualty Summary",
    "Personnel Roster",
]

# (report_name, old_fragment, new_fragment)
QUERY_FIXES = [
    (
        "CARVER Matrix",
        "AND (%(priority)s IS NULL OR t.priority = %(priority)s)",
        "AND (%(priority_range)s IS NULL OR t.priority_range = %(priority_range)s)",
    ),
    (
        "CARVER Matrix",
        "t.priority                     AS `Priority`,",
        "t.priority_range               AS `Priority`,",
    ),
    (
        "Target Priority Board",
        "t.priority                     AS `Priority`,",
        "t.priority_range               AS `Priority`,",
    ),
    (
        "Target Priority Board",
        "GROUP BY t.priority, t.workflow_state",
        "GROUP BY t.priority_range, t.workflow_state",
    ),
    (
        "Target Priority Board",
        "ORDER BY FIELD(t.priority, 'Critical','High','Medium','Low'), t.workflow_state",
        "ORDER BY FIELD(t.priority_range, 'Critical','High','Medium','Low'), t.workflow_state",
    ),
]


def execute():
	for report_name in SCRIPT_REPORTS:
		frappe.db.sql(
			"UPDATE `tabReport` SET report_type='Script Report' WHERE name=%s",
			(report_name,),
		)

	# Replace the fragment inside the stored query rather than overwriting it,
	# to avoid clobbering user adjustments to the rest of the SQL.
	for report_name, old, new in QUERY_FIXES:
		rows = frappe.db.sql(
			"SELECT query FROM `tabReport` WHERE name=%s", (report_name,), as_dict=True
		)
		if not rows:
			continue
		query = rows[0].get("query") or ""
		if old in query:
			frappe.db.sql(
				"UPDATE `tabReport` SET query=%s WHERE name=%s",
				(query.replace(old, new), report_name),
			)
