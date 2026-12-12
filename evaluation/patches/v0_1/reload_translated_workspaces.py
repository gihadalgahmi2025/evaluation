"""Re-import the Activity Processing Engine / Data Review Center workspaces.

Earlier versions shipped these two workspaces with Arabic source labels and an
invalid link format, so they rendered empty (no content blocks). The JSON files
now use English source labels (translated through ``translations/ar.csv``)
and the v16 workspace layout.

A plain migrate skips them whenever the site's record is newer than the file
(e.g. on a site that was installed recently), hence the forced reload. Only
the standard, public records owned by this app are touched.
"""

from __future__ import annotations

import frappe

WORKSPACES = {
	"Activity Processing Engine": "activity_processing_engine",
	"Data Review Center": "data_review_center",
}


def execute():
	for name, module in WORKSPACES.items():
		if frappe.db.exists("Workspace", name):
			ws = frappe.db.get_value("Workspace", name, ["for_user", "module"], as_dict=True)
			if ws.for_user or ws.module not in (name, None, ""):
				continue
		frappe.reload_doc(module, "workspace", frappe.scrub(name), force=True)
	frappe.clear_cache()
