# Copyright (c) 2026, Aljahmi and contributors
# For license information, please see license.txt
"""Desk navigation of the Evaluation app (Frappe v16).

Everything the desk shows is shipped as JSON and synced by ``bench migrate``:

========================  ==================================================
``<module>/sidebar/``     one Sidebar per module: Home, Dashboard, records,
                          filtered views, Reports and Setup sections
``<module>/workspace/``   one standard Workspace per module: its landing page
                          (number cards, charts, counted shortcuts, cards)
``dock/evaluation/``      the app's Dock: the module sidebars, in the order of
                          the intelligence cycle
``*/number_card/``,       the cards, charts and per-module dashboards the
``*/dashboard_chart/``,   sidebars and workspaces show
``*_dashboard/``
========================  ==================================================

Standard workspaces and sidebars belong to the app: a site changes them with
the desk's own customisation (kept as a layer over the shipped document and
undone with *Reset*), so an update never overwrites local arrangements.

This module only re-imports those files, e.g. after a restore or when a site
was migrated with an older copy of a file::

	bench --site <site> execute evaluation.workspace_builder.build_workspaces --kwargs "{'force': True}"
"""

from __future__ import annotations

from pathlib import Path

import frappe

APP_ROOT = Path(__file__).parent

#: folder name -> DocType of the shipped navigation documents, in import order
#: (a workspace links cards and charts, a sidebar links workspaces and dashboards,
#: the dock links sidebars)
NAVIGATION_FOLDERS = {
	"number_card": "Number Card",
	"dashboard_chart": "Dashboard Chart",
	"dashboard": "Dashboard",
	"workspace": "Workspace",
	"sidebar": "Sidebar",
	"dock": "Dock",
}


def navigation_files(kinds: tuple[str, ...] | None = None) -> list[Path]:
	"""Return the app's shipped navigation JSON files, grouped in import order."""
	kinds = kinds or tuple(NAVIGATION_FOLDERS)
	files: list[Path] = []
	for kind in kinds:
		if kind == "dock":
			pattern = "dock/*/*.json"
		elif kind == "dashboard":
			pattern = "*/*_dashboard/*/*.json"
		else:
			pattern = f"*/{kind}/*/*.json"
		files += sorted(
			path
			for path in APP_ROOT.glob(pattern)
			if path.stem == path.parent.name and "doctype" not in path.parts
		)
	return files


def import_navigation(kinds: tuple[str, ...] | None = None, force: bool = False) -> int:
	"""Import the shipped navigation documents; returns how many files were (re)imported.

	Without ``force`` a file is imported only when it is newer than the record on
	the site, exactly like ``bench migrate``.
	"""
	from frappe.modules.import_file import import_file_by_path

	imported = 0
	for path in navigation_files(kinds):
		try:
			if import_file_by_path(str(path), force=force, reset_permissions=False):
				imported += 1
		except Exception:
			frappe.log_error(title=f"Evaluation: could not import {path.relative_to(APP_ROOT)}")
	frappe.clear_cache()
	return imported


def build_workspaces(force: bool = False) -> int:
	"""Make sure the module workspaces, sidebars and the dock are on the site."""
	return import_navigation(("number_card", "dashboard_chart", "workspace", "sidebar", "dock"), force=force)


def build_dashboards(force: bool = False) -> int:
	"""Make sure the shipped number cards, charts and dashboards are on the site."""
	return import_navigation(("number_card", "dashboard_chart", "dashboard"), force=force)


# kept for ``bench execute`` compatibility with older instructions
build_charts_and_cards = build_dashboards
build_number_cards = build_dashboards
