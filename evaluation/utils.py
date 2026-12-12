# Copyright (c) 2026, Aljahmi and contributors
# For license information, please see license.txt
"""Shared helpers for the Evaluation app.

Everything that more than one DocType needs lives here so controllers stay
thin.  Functions are written to be safe to call from the desk, from background
jobs and from the REST API.
"""

from __future__ import annotations

import math
from typing import Iterable

import frappe
from frappe import _
from frappe.utils import (
	cint,
	cstr,
	flt,
	get_datetime,
	getdate,
	now_datetime,
	time_diff_in_seconds,
)

# ---------------------------------------------------------------------------
# Constants shared across the app
# ---------------------------------------------------------------------------
CONFIDENCE_LEVELS = ("Confirmed", "Probable", "Doubtful")
CONFIDENCE_WEIGHT = {"Confirmed": 1.0, "Probable": 0.7, "Doubtful": 0.4}

THREAT_LEVELS = ("Low", "Medium", "High", "Critical")
THREAT_CUTOFFS = ((0.75, "Critical"), (0.55, "High"), (0.30, "Medium"), (0.0, "Low"))

TARGET_PRIORITIES = ("Critical", "High", "Medium", "Low")
PRIORITY_SCORE_RANGE = {"Critical": (90, 100), "High": (70, 89), "Medium": (40, 69), "Low": (0, 39)}

CHILD_TABLE_FIELDS = {"Table", "Table MultiSelect"}


# ---------------------------------------------------------------------------
# Generic hooks (attached to "*" in hooks.py)
# ---------------------------------------------------------------------------
def geojson_point(value) -> tuple[float | None, float | None]:
	"""(latitude, longitude) of the first Point in a Geolocation field value.

	Geolocation fields store GeoJSON (``FeatureCollection``) with ``[lon, lat]``
	coordinates; anything else returns ``(None, None)``.
	"""
	if not value:
		return None, None
	try:
		data = frappe.parse_json(value) if isinstance(value, str) else value
	except Exception:
		return None, None

	stack = [data]
	while stack:
		item = stack.pop(0)
		if isinstance(item, list):
			stack.extend(item)
		elif isinstance(item, dict):
			if item.get("type") == "Point" and len(item.get("coordinates") or []) >= 2:
				lon, lat = item["coordinates"][:2]
				return flt(lat), flt(lon)
			stack.extend(v for k, v in item.items() if k in ("features", "geometry", "geometries"))
	return None, None


def is_evaluation_doctype(doctype: str) -> bool:
	"""True when ``doctype`` belongs to one of this app's modules."""
	from frappe.modules.utils import get_module_app

	module = frappe.get_meta(doctype).module
	if not module:
		return False
	try:
		return get_module_app(module) == "evaluation"
	except Exception:
		return False


def validate_common_rules(doc, method=None):
	"""Universal guard rails applied to every document in the app.

	* strips trailing spaces from text fields so joins stay reliable
	* rejects dates in the impossible future (data entry mistakes)

	Only documents of this app are touched - the hook is registered for ``*``
	so it would otherwise rewrite ERPNext/HRMS/core records too.
	"""
	if not is_evaluation_doctype(doc.doctype):
		return

	for df in doc.meta.fields:
		if df.fieldtype == "Data" and not df.options and isinstance(doc.get(df.fieldname), str):
			value = doc.get(df.fieldname)
			if value != value.strip():
				doc.set(df.fieldname, value.strip())

	if doc.meta.has_field("valid_from") and doc.meta.has_field("valid_until"):
		if doc.get("valid_from") and doc.get("valid_until"):
			if get_datetime(doc.valid_until) < get_datetime(doc.valid_from):
				frappe.throw(_("Valid Until cannot be earlier than Valid From"))

	if doc.meta.has_field("period_from") and doc.meta.has_field("period_to"):
		if doc.get("period_from") and doc.get("period_to"):
			if getdate(doc.period_to) < getdate(doc.period_from):
				frappe.throw(_("Period To cannot be earlier than Period From"))


# ---------------------------------------------------------------------------
# Display helpers
# ---------------------------------------------------------------------------
def get_force_display_name(force_arrangement: str | None) -> str:
	"""Return ``Unit Name (echelon)`` for a Force Arrangement record."""
	if not force_arrangement:
		return ""
	row = frappe.db.get_value(
		"Force Arrangement", force_arrangement, ["name_div", "size_div"], as_dict=True
	)
	if not row:
		return force_arrangement
	return f"{row.name_div}" + (f" ({row.size_div})" if row.size_div else "")


def get_readiness_color(value: float | None) -> str:
	"""Traffic-light colour for a readiness percentage."""
	value = flt(value)
	if value >= 80:
		return "green"
	if value >= 60:
		return "orange"
	return "red"


def get_unit_strength(force_arrangement: str, as_of: str | None = None) -> float:
	"""Current strength percentage of an observed enemy unit."""
	return flt(
		frappe.db.get_value("Force Arrangement", force_arrangement, "strength_pct") or 0
	)


def mask_coordinates(value, precision: int = 3) -> str:
	"""Reduce coordinate precision for users without clearance."""
	try:
		return f"{round(flt(value), precision)}"
	except Exception:
		return cstr(value)


def format_mgrs(value) -> str:
	"""Pretty print an MGRS string.

	``38SMB45217834`` -> ``38S MB 4521 7834`` (zone+band, 100km square,
	easting, northing).  Short or malformed values are returned unchanged so the
	helper is always safe to use in a print format.
	"""
	text = cstr(value).replace(" ", "").upper()
	if len(text) < 7:
		return text

	zone = text[:2]
	band = text[2]
	square = text[3:5]
	rest = text[5:]
	if len(rest) % 2:
		return f"{zone}{band} {square} {rest}"
	half = len(rest) // 2
	return f"{zone}{band} {square} {rest[:half]} {rest[half:]}"


# ---------------------------------------------------------------------------
# Formatting / parsing helpers
# ---------------------------------------------------------------------------
def pct(part: float, total: float, ndigits: int = 2) -> float:
	"""Safe percentage helper (never raises on zero totals)."""
	total = flt(total)
	if not total:
		return 0.0
	return round(flt(part) * 100.0 / total, ndigits)


def clamp(value: float, low: float = 0.0, high: float = 100.0) -> float:
	return max(low, min(high, flt(value)))


def weighted_average(pairs: Iterable[tuple[float, float]]) -> float:
	"""``pairs`` is an iterable of ``(value, weight)`` tuples."""
	total_weight = 0.0
	total = 0.0
	for value, weight in pairs:
		weight = flt(weight)
		if weight <= 0:
			continue
		total += flt(value) * weight
		total_weight += weight
	return round(total / total_weight, 2) if total_weight else 0.0


def days_between(later, earlier) -> int:
	if not later or not earlier:
		return 0
	delta = get_datetime(later) - get_datetime(earlier)
	return int(delta.total_seconds() // 86400)


def is_stale(last_seen, max_age_hours: int = 48) -> bool:
	"""True when a record has not been refreshed within ``max_age_hours``."""
	if not last_seen:
		return True
	return time_diff_in_seconds(now_datetime(), get_datetime(last_seen)) > max_age_hours * 3600


def freshness_label(last_seen) -> str:
	"""Human label used on lists / dashboards."""
	if not last_seen:
		return _("Never observed")
	hours = int(time_diff_in_seconds(now_datetime(), get_datetime(last_seen)) // 3600)
	if hours < 1:
		return _("Fresh (under 1 hour)")
	if hours < 24:
		return _("{0} hours ago").format(hours)
	return _("{0} days ago").format(hours // 24)


def haversine_km(lat1, lon1, lat2, lon2) -> float:
	"""Great-circle distance in kilometres between two points."""
	try:
		lat1, lon1, lat2, lon2 = map(math.radians, (flt(lat1), flt(lon1), flt(lat2), flt(lon2)))
	except Exception:
		return 0.0
	dlat, dlon = lat2 - lat1, lon2 - lon1
	a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
	return round(2 * 6371 * math.asin(math.sqrt(a)), 2)


# ---------------------------------------------------------------------------
# Tree / hierarchy helpers
# ---------------------------------------------------------------------------
def _parent_field(doctype: str) -> str:
	return frappe.get_meta(doctype).nsm_parent_field or f"parent_{frappe.scrub(doctype)}"


def get_descendants(doctype: str, name: str) -> list[str]:
	"""All descendant names of a tree record, excluding itself.

	Uses the nested set when it is maintained and falls back to walking the
	parent field otherwise (sites created before the trees were rebuilt).
	"""
	row = frappe.db.get_value(doctype, name, ["lft", "rgt"], as_dict=True)
	if not row:
		return []
	if row.lft and row.rgt and row.rgt > row.lft:
		return frappe.get_all(
			doctype,
			filters={"lft": (">", row.lft), "rgt": ("<", row.rgt)},
			pluck="name",
			order_by="lft asc",
		)
	parent_field, out, frontier = _parent_field(doctype), [], [name]
	while frontier:
		children = frappe.get_all(doctype, filters={parent_field: ("in", frontier)}, pluck="name")
		children = [c for c in children if c not in out and c != name]
		out.extend(children)
		frontier = children
	return out


def get_ancestors(doctype: str, name: str) -> list[str]:
	"""Ancestor names of a tree record, nearest first."""
	row = frappe.db.get_value(doctype, name, ["lft", "rgt"], as_dict=True)
	if not row:
		return []
	if row.lft and row.rgt and row.rgt > row.lft:
		return frappe.get_all(
			doctype,
			filters={"lft": ("<", row.lft), "rgt": (">", row.rgt)},
			pluck="name",
			order_by="lft desc",
		)
	parent_field, out, current = _parent_field(doctype), [], name
	while True:
		parent = frappe.db.get_value(doctype, current, parent_field)
		if not parent or parent in out or parent == name:
			return out
		out.append(parent)
		current = parent


# ---------------------------------------------------------------------------
# Whitelisted API used by dashboards and the desk UI
# ---------------------------------------------------------------------------
def _count(doctype: str, filters: dict) -> int:
	"""Row count that respects role and Evaluation Unit permissions."""
	return len(frappe.get_list(doctype, filters=filters, pluck="name", limit_page_length=0))


@frappe.whitelist()
def get_dashboard_stats(evaluation_unit: str | None = None):
	"""Aggregate counters rendered on the Evaluation workspace.

	Counts go through ``frappe.get_list`` so a user only ever counts records
	they are allowed to read.
	"""
	unit_filter = {"evaluation_unit": evaluation_unit} if evaluation_unit else {}
	submitted = {**unit_filter, "docstatus": 1}
	live = {**unit_filter, "docstatus": ("<", 2)}
	active_targets = {**live, "workflow_state": ("not in", ["Draft", "Rejected", "Closed"])}

	return {
		"targets": _count("Target", live),
		"active_targets": _count("Target", active_targets),
		"daily_activities": _count("Daily Activities", submitted),
		"open_intel": _count("Intel Report", {**unit_filter, "docstatus": 0}),
		"situation_reports": _count("Situation Report", submitted),
		"threats": _count("Threat Assessment", live),
		"observed_units": _count("Force Arrangement", unit_filter),
		"personnel": _count("Personality", unit_filter),
		"critical_threats": _count("Threat Assessment", {**unit_filter, "overall_threat_level": "Critical"}),
		"critical_targets": _count("Target", {**live, "priority_range": "Critical"}),
	}


@frappe.whitelist()
def search_enemy_forces(txt: str, limit: int = 20):
	"""Type-ahead used by the link fields on recon documents."""
	txt = cstr(txt).strip()
	return frappe.get_list(
		"Force Arrangement",
		or_filters=[["name_div", "like", f"%{txt}%"], ["name", "like", f"%{txt}%"]],
		fields=["name", "name_div", "size_div", "strength_pct", "current_posture"],
		limit_page_length=min(cint(limit) or 20, 100),
	)


@frappe.whitelist()
def get_unit_hierarchy(force_arrangement: str):
	"""Return the parent chain of an observed unit (for breadcrumbs)."""
	frappe.has_permission("Force Arrangement", "read", force_arrangement, throw=True)
	ancestors = get_ancestors("Force Arrangement", force_arrangement)
	return [
		frappe.db.get_value("Force Arrangement", name, ["name", "name_div"], as_dict=True)
		for name in ancestors
	]
