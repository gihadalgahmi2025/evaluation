# Copyright (c) 2026, Aljahmi and contributors
# For license information, please see license.txt
"""Switch existing sites to the v16 navigation of the app.

Older releases built the six module workspaces from Python (public, not
standard) and shipped no Sidebar or Dock, so the desk showed a computed
sidebar listing every DocType of a module, child tables included. The
app now ships, per module, a standard Workspace and a Sidebar, plus the
app's Dock and per-module dashboards (see ``evaluation.workspace_builder``).

This patch imports them over the old records regardless of timestamps and
removes the number cards that belonged to the merged Enemy Order of Battle
(Frappe does not reap orphan number cards).
"""

import frappe
from evaluation.workspace_builder import import_navigation

#: number cards of the removed Enemy Order of Battle / duplicated unit count
OBSOLETE_NUMBER_CARDS = ("OB Nodes", "Units Under Observation")


def execute():
	import_navigation(force=True)

	for card in OBSOLETE_NUMBER_CARDS:
		if not frappe.db.exists("Number Card", card):
			continue
		for child in ("Workspace Number Card", "Number Card Link"):
			if frappe.db.table_exists(child):
				frappe.db.delete(
					child, {"number_card_name" if child == "Workspace Number Card" else "card": card}
				)
		frappe.delete_doc("Number Card", card, force=True, ignore_permissions=True, ignore_missing=True)

	frappe.clear_cache()
