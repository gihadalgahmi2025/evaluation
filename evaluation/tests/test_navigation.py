# Copyright (c) 2026, Aljahmi and contributors
# For license information, please see license.txt
"""Desk navigation of the app: Sidebars, Workspaces, Dock and their references.

The rules the navigation is built on:

* every module ships exactly one Sidebar and one standard Workspace;
* the Dock lists every module sidebar, with an icon from the app's sprite;
* a DocType is listed (unfiltered) in one sidebar only, in its own module -
  the other entries pointing at it are filtered views;
* child tables are never listed; every non-child DocType is reachable;
* every link, card, chart and dashboard referenced exists in the app;
* nothing refers to the merged Enemy Order of Battle / Military Divisions.
"""

from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

import frappe
from evaluation.tests.compat import FrappeTestCase
from frappe.modules import scrub

APP_ROOT = Path(frappe.get_app_path("evaluation"))
MODULES = [m.strip() for m in (APP_ROOT / "modules.txt").read_text().splitlines() if m.strip()]
#: sidebar item types this app may ship (the Sidebar Item options in Frappe 16.62)
LINK_TYPES = {"DocType", "Page", "Report", "Workspace", "Dashboard", "URL"}
#: Sidebar Item fields added after 16.62 - must not be shipped, the user's bench runs 16.62
NEWER_ITEM_FIELDS = {"anchors", "item_type", "link_doctype", "overrides"}
NEWER_SIDEBAR_FIELDS = {"allowed_item_types", "editor_roles", "not_a_desk_shell", "sequence_id"}
#: DocTypes deliberately left out of the sidebars: Geolocation is the legacy
#: location store kept for the coordinate normaliser and the entity matcher
#: (System Manager only); users work with the coordinates on the records.
NOT_LISTED = {"Geolocation"}
#: Core references deliberately surfaced from a module that does not own them.
#: Keep the local lookup explicit so core DocTypes are never counted as app-owned.
EXTERNAL_DOCTYPES = {
	"Country": {
		"name": "Country",
		"module": "Geo",
		"istable": 0,
		"sidebar": "Geographic Management",
		"fields": [{"fieldname": "country_name"}, {"fieldname": "code"}],
	},
}


def _load(path: Path) -> dict:
	return json.loads(path.read_text(encoding="utf-8"))


def _named(kind: str) -> dict[str, dict]:
	"""name -> document of the shipped JSON files of one kind (e.g. ``number_card``)."""
	pattern = "*/*_dashboard/*/*.json" if kind == "dashboard" else f"*/{kind}/*/*.json"
	return {d["name"]: d for d in (_load(p) for p in APP_ROOT.glob(pattern) if p.stem == p.parent.name)}


def _doctypes() -> dict[str, dict]:
	return {
		d["name"]: d
		for d in (_load(p) for p in APP_ROOT.glob("*/doctype/*/*.json") if p.stem == p.parent.name)
		if d.get("doctype") == "DocType"
	}


def _sidebars() -> dict[str, dict]:
	return _named("sidebar")


def _module_folder(module: str) -> str:
	return scrub(module)


class TestNavigation(FrappeTestCase):
	def test_one_sidebar_and_workspace_per_module(self):
		for module in MODULES:
			folder = APP_ROOT / _module_folder(module)
			sidebar = folder / "sidebar" / scrub(module) / f"{scrub(module)}.json"
			workspace = folder / "workspace" / scrub(module) / f"{scrub(module)}.json"
			self.assertTrue(sidebar.exists(), f"{module} has no Sidebar")
			self.assertTrue(workspace.exists(), f"{module} has no Workspace")

			sb = _load(sidebar)
			self.assertEqual(
				(sb["module"], sb["title"], sb["name"], sb["app"]), (module, module, module, "evaluation")
			)
			self.assertEqual(sb["standard"], 1)
			self.assertFalse(NEWER_SIDEBAR_FIELDS & set(sb), f"{module}: field newer than Frappe 16.62")
			self.assertFalse(set(re.findall(r"[/?#%\\]", sb["title"])), f"{module}: title is not routable")

			ws = _load(workspace)
			self.assertEqual((ws["module"], ws["name"], ws["standard"], ws["public"]), (module, module, 1, 1))
			# the sidebar opens on the module's workspace
			first = sb["items"][0]
			self.assertEqual((first["link_type"], first["link_to"]), ("Workspace", module))

	def test_dock_lists_every_module(self):
		dock = _load(APP_ROOT / "dock" / "evaluation" / "evaluation.json")
		self.assertEqual(
			(dock["name"], dock["app"], dock["standard"], dock["user"]), ("evaluation", "evaluation", 1, "")
		)
		self.assertEqual([i["link_to"] for i in dock["items"]], [i["title"] for i in dock["items"]])
		self.assertEqual(sorted(i["link_to"] for i in dock["items"]), sorted(MODULES))
		self.assertTrue(all(i["link_type"] == "Sidebar" for i in dock["items"]))

		sprite = (APP_ROOT / "public" / "icons" / "evaluation-icons.svg").read_text()
		symbols = set(re.findall(r'<symbol id="icon-([^"]+)"', sprite))
		icons = {i["icon"] for i in dock["items"]} | {s["header_icon"] for s in _sidebars().values()}
		self.assertFalse(icons - symbols, f"icons missing from evaluation-icons.svg: {icons - symbols}")
		self.assertIn(
			"/assets/evaluation/icons/evaluation-icons.svg",
			frappe.get_hooks("app_include_icons", app_name="evaluation"),
		)

	def test_sidebar_items_are_valid(self):
		doctypes, reports = _doctypes(), _named("report")
		dashboards, workspaces = _named("dashboard"), _named("workspace")
		for name, sidebar in _sidebars().items():
			keys = Counter()
			for item in sidebar["items"]:
				label = f"{name} / {item['label']}"
				self.assertFalse(NEWER_ITEM_FIELDS & set(item), f"{label}: field newer than Frappe 16.62")
				self.assertIn(item["type"], ("Link", "Section Break", "Spacer"), label)
				if item["type"] != "Link":
					continue
				self.assertIn(item["link_type"], LINK_TYPES, label)
				self.assertNotIn("route", item, f"{label}: only Page items may carry a route")
				keys[(item["link_type"], item["link_to"], item.get("filters"))] += 1

				target = item["link_to"]
				if item["link_type"] == "DocType":
					self.assertIn(target, doctypes | EXTERNAL_DOCTYPES, f"{label}: unknown DocType {target}")
					self.assertFalse((doctypes | EXTERNAL_DOCTYPES)[target].get("istable"), f"{label}: {target} is a child table")
				elif item["link_type"] == "Report":
					self.assertIn(target, reports, f"{label}: unknown report {target}")
				elif item["link_type"] == "Dashboard":
					self.assertIn(target, dashboards, f"{label}: unknown dashboard {target}")
				elif item["link_type"] == "Workspace":
					self.assertIn(target, workspaces, f"{label}: unknown workspace {target}")

				if item.get("filters"):
					for doctype, fieldname, _op, _value in json.loads(item["filters"]):
						self.assertEqual(doctype, target, label)
						self._assert_field((doctypes | EXTERNAL_DOCTYPES)[target], fieldname, label)
			duplicates = [key for key, count in keys.items() if count > 1]
			self.assertFalse(duplicates, f"{name}: items listed twice: {duplicates}")

	def test_each_doctype_listed_once_in_its_own_module(self):
		doctypes = _doctypes()
		owners: dict[str, list[str]] = {}
		for name, sidebar in _sidebars().items():
			for item in sidebar["items"]:
				if item["type"] == "Link" and item["link_type"] == "DocType" and not item.get("filters"):
					owners.setdefault(item["link_to"], []).append(name)

		twice = {dt: where for dt, where in owners.items() if len(where) > 1}
		self.assertFalse(twice, f"DocTypes listed in more than one sidebar: {twice}")

		elsewhere = {
			dt: where[0]
			for dt, where in owners.items()
			if where[0] != (EXTERNAL_DOCTYPES[dt]["sidebar"] if dt in EXTERNAL_DOCTYPES else doctypes[dt]["module"])
		}
		self.assertFalse(elsewhere, f"DocTypes listed outside their module: {elsewhere}")
		self.assertTrue(EXTERNAL_DOCTYPES.keys() <= owners.keys(), "core reference missing from its allowed sidebar")
		self.assertFalse(EXTERNAL_DOCTYPES.keys() & doctypes.keys(), "core DocTypes must not be defined by Evaluation")

		reachable = set(owners) | {
			item["link_to"]
			for sidebar in _sidebars().values()
			for item in sidebar["items"]
			if item["type"] == "Link" and item["link_type"] == "DocType"
		}
		unreachable = sorted(
			dt for dt, d in doctypes.items() if not d.get("istable") and dt not in reachable | NOT_LISTED
		)
		self.assertFalse(unreachable, f"DocTypes no sidebar leads to: {unreachable}")
		self.assertFalse(
			reachable & NOT_LISTED, f"listed although hidden on purpose: {reachable & NOT_LISTED}"
		)

	def test_every_report_is_listed(self):
		listed = {
			item["link_to"]
			for sidebar in _sidebars().values()
			for item in sidebar["items"]
			if item["type"] == "Link" and item["link_type"] == "Report"
		}
		self.assertFalse(set(_named("report")) - listed, "reports missing from the sidebars")

	def test_workspace_references_exist(self):
		cards, charts, doctypes, reports = (
			_named("number_card"),
			_named("dashboard_chart"),
			_doctypes(),
			_named("report"),
		)
		for name, ws in _named("workspace").items():
			content = json.loads(ws["content"])
			shortcuts = {s["label"]: s for s in ws["shortcuts"]}
			card_breaks = {link["label"] for link in ws["links"] if link["type"] == "Card Break"}
			for block in content:
				data = block["data"]
				if block["type"] == "number_card":
					self.assertIn(data["number_card_name"], cards, name)
				elif block["type"] == "chart":
					self.assertIn(data["chart_name"], charts, name)
				elif block["type"] == "shortcut":
					self.assertIn(data["shortcut_name"], shortcuts, name)
				elif block["type"] == "card":
					self.assertIn(data["card_name"], card_breaks, name)
			self.assertIn(
				ws["indicator_color"], ("green", "cyan", "blue", "orange", "yellow", "gray", "grey"), name
			)
			for link in ws["links"]:
				if link["type"] != "Link":
					continue
				known = (doctypes | EXTERNAL_DOCTYPES) if link["link_type"] == "DocType" else reports
				self.assertIn(link["link_to"], known, f"{name} / {link['label']}")
				if link["link_type"] == "DocType":
					self.assertFalse(
						known[link["link_to"]].get("istable"), f"{name}: child table {link['link_to']}"
					)
			for shortcut in ws["shortcuts"]:
				for doctype, fieldname, *_rest in json.loads(shortcut["stats_filter"] or "[]"):
					self._assert_field((doctypes | EXTERNAL_DOCTYPES)[doctype], fieldname, f"{name} / {shortcut['label']}")

	def test_dashboard_references_exist(self):
		cards, charts = _named("number_card"), _named("dashboard_chart")
		for name, dashboard in _named("dashboard").items():
			for row in dashboard["cards"]:
				self.assertIn(row["card"], cards, name)
			for row in dashboard["charts"]:
				self.assertIn(row["chart"], charts, name)

	def test_no_reference_to_removed_doctypes(self):
		removed = re.compile(
			r"Enemy Order of Battle|Military Divisions|enemy_order_of_battle|military_divisions"
		)
		for kind in ("sidebar", "workspace", "number_card", "dashboard_chart", "dashboard"):
			for path in APP_ROOT.glob(
				"*/*_dashboard/*/*.json" if kind == "dashboard" else f"*/{kind}/*/*.json"
			):
				self.assertIsNone(removed.search(path.read_text()), str(path))
		self.assertFalse(frappe.db.exists("DocType", "Enemy Order of Battle"))
		self.assertFalse(frappe.db.exists("DocType", "Military Divisions"))

	def test_apps_screen_entry(self):
		from evaluation.permissions import check_app_permission

		entry = frappe.get_hooks("add_to_apps_screen", app_name="evaluation")[0]
		self.assertEqual(entry["route"], "/desk/evaluation")
		self.assertTrue((APP_ROOT / "public" / "images" / "evaluation-logo.svg").exists())
		self.assertTrue(check_app_permission())  # Administrator
		frappe.set_user("Guest")
		try:
			self.assertFalse(check_app_permission())
		finally:
			frappe.set_user("Administrator")

	def _assert_field(self, doctype: dict, fieldname: str, label: str):
		if fieldname == "workflow_state":
			# added by the workflow the app creates for the DocType
			from evaluation.setup_data import WORKFLOWS

			flows = {w["document_type"] for w in WORKFLOWS}
			self.assertIn(doctype["name"], flows, f"{label}: {doctype['name']} has no workflow")
			return
		standard = {"docstatus", "name", "owner", "creation", "modified", "parent", "idx"}
		fields = {f["fieldname"] for f in doctype["fields"]}
		self.assertIn(fieldname, fields | standard, f"{label}: {doctype['name']} has no field {fieldname}")
