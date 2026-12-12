# Copyright (c) 2026, Aljahmi and contributors
# For license information, please see license.txt
"""Row level permissions for the Evaluation app.

The app has three layers of access:

1. **Role permissions** (declared on every DocType) - who may read/write the
   doctype at all.
2. **Evaluation Unit scoping** - a user assigned to one or more Evaluation Units
   only sees records belonging to those units (and their descendants).
   Users with a scope-exempt role (System Manager, Evaluation Manager) see
   everything.  **A non-exempt user with no unit assignment sees nothing**
   (deny by default) - assign units on the User form (*Evaluation Access*)
   or link the user to a Personality record.
3. **Classification gating** - only users with an Intel/Officer role may read
   raw coordinates or un-redacted intel.

All functions below are wired into ``hooks.py`` (``permission_query_conditions``
and ``has_permission``).  Remember that in Frappe a ``has_permission`` hook can
only *deny*: any falsy return value (including ``None``) refuses access, so
every hook here returns an explicit ``True``/``False``.
"""

from __future__ import annotations

import frappe
from frappe import _

SCOPE_EXEMPT_ROLES = {"System Manager", "Administrator", "Evaluation Manager"}
INTEL_ROLES = {
	"System Manager",
	"Administrator",
	"Evaluation Manager",
	"Evaluation Commander",
	"Evaluation Intel Officer",
}

#: DocTypes whose records carry an ``evaluation_unit`` and are scoped by it
SCOPED_DOCTYPES = (
	"Army Chief",
	"Casualty Report",
	"Daily Activities",
	"Evaluation Score Card",
	"Force Arrangement",
	"Intel Report",
	"Operation Order",
	"Personality",
	"Situation Report",
	"Target",
	"Threat Assessment",
)

#: cache key prefix used to store the resolved unit scope of a user
_SCOPE_CACHE_KEY = "evaluation_unit_scope"
_NO_ACCESS = "1=0"


# ---------------------------------------------------------------------------
# Scope resolution
# ---------------------------------------------------------------------------
def is_scope_exempt(user: str | None = None) -> bool:
	user = user or frappe.session.user
	return user == "Administrator" or bool(set(frappe.get_roles(user)) & SCOPE_EXEMPT_ROLES)


def get_user_units(user: str | None = None) -> list[str] | None:
	"""Evaluation Units the user may see.

	Returns ``None`` when the user is scope exempt (no restriction) and a -
	possibly empty - list of unit names otherwise.  Resolution order:

	1. ``System Manager`` / ``Evaluation Manager`` -> ``None`` (all units).
	2. ``User.evaluation_units`` (comma/newline separated, created by setup.py).
	3. Fallback: the unit of the Personality linked to the user (``user_id``).

	Every unit is expanded to its descendants so a parent-unit user sees child
	units too.
	"""
	user = user or frappe.session.user
	if is_scope_exempt(user):
		return None

	cache_key = f"{_SCOPE_CACHE_KEY}:{user}"
	cached = frappe.cache.get_value(cache_key)
	if cached is not None:
		return cached

	units: list[str] = []
	if frappe.db.has_column("User", "evaluation_units"):
		assigned = frappe.db.get_value("User", user, "evaluation_units") or ""
		units = [u.strip() for u in assigned.replace("\n", ",").split(",") if u.strip()]

	if not units and frappe.db.has_column("Personality", "user_id"):
		units = [
			u
			for u in frappe.get_all(
				"Personality", filters={"user_id": user}, pluck="evaluation_unit", ignore_permissions=True
			)
			if u
		]

	from evaluation.utils import get_descendants

	expanded: set[str] = set()
	for unit in units:
		if not frappe.db.exists("Evaluation Unit", unit):
			continue
		expanded.add(unit)
		expanded.update(get_descendants("Evaluation Unit", unit))

	result = sorted(expanded)
	frappe.cache.set_value(cache_key, result, expires_in_sec=3600)
	return result


def clear_scope_cache(doc=None, method=None):
	"""Drop the cached unit scope of every user (wired to User / Evaluation Unit /
	Personality changes in hooks.py)."""
	frappe.cache.delete_keys(f"{_SCOPE_CACHE_KEY}:")


def _scope_condition(doctype: str, user: str | None = None) -> str:
	"""SQL fragment restricting ``doctype`` to the user's units ('' = unrestricted)."""
	units = get_user_units(user)
	if units is None:
		return ""
	if not units:
		return _NO_ACCESS
	values = ", ".join(frappe.db.escape(u) for u in units)
	return f"`tab{doctype}`.`evaluation_unit` in ({values})"


# ---------------------------------------------------------------------------
# Permission query conditions (list view / reports / link search)
# ---------------------------------------------------------------------------
def scoped_query(user: str | None = None, doctype: str | None = None) -> str:
	"""Generic ``permission_query_conditions`` hook (Frappe passes ``doctype``)."""
	if not doctype:
		return ""
	return _scope_condition(doctype, user)


def evaluation_unit_query(user: str | None = None, doctype: str | None = None) -> str:
	units = get_user_units(user)
	if units is None:
		return ""
	if not units:
		return _NO_ACCESS
	values = ", ".join(frappe.db.escape(u) for u in units)
	return f"`tabEvaluation Unit`.`name` in ({values})"


# kept for backwards compatibility with older hooks / custom scripts
def daily_activities_query(user: str | None = None, doctype: str | None = None) -> str:
	return _scope_condition("Daily Activities", user)


def intel_report_query(user: str | None = None, doctype: str | None = None) -> str:
	return _scope_condition("Intel Report", user)


def target_query(user: str | None = None, doctype: str | None = None) -> str:
	return _scope_condition("Target", user)


# ---------------------------------------------------------------------------
# has_permission hooks (single document access)
# ---------------------------------------------------------------------------
def has_unit_access(doc, ptype: str | None = None, user: str | None = None, debug: bool = False) -> bool:
	"""Deny access to a record outside the user's units.  Never returns ``None``."""
	units = get_user_units(user)
	if units is None:
		return True

	unit = doc.get("evaluation_unit") if hasattr(doc, "get") else None
	if not unit:
		# a document being created may not have its unit yet; validation of the
		# mandatory field happens on save.  Existing records without a unit are
		# hidden from scoped users, exactly like the list view condition.
		return bool(ptype == "create" or (hasattr(doc, "is_new") and doc.is_new()))
	return unit in units


def has_evaluation_unit_access(doc, ptype=None, user=None, debug=False) -> bool:
	units = get_user_units(user)
	return units is None or doc.name in units


def data_review_queue_query(user: str | None = None, doctype: str | None = None) -> str:
	"""Review items inherit the scope of their source Daily Activity."""
	units = get_user_units(user)
	if units is None:
		return ""
	if not units:
		return _NO_ACCESS
	values = ", ".join(frappe.db.escape(u) for u in units)
	return (
		"`tabData Review Queue`.`source_activity` in "
		f"(select `name` from `tabDaily Activities` where `evaluation_unit` in ({values}))"
	)


def has_data_review_queue_access(doc, ptype=None, user=None, debug=False) -> bool:
	units = get_user_units(user)
	if units is None:
		return True
	source = doc.get("source_activity") if hasattr(doc, "get") else None
	if not source:
		return bool(ptype == "create" or (hasattr(doc, "is_new") and doc.is_new()))
	unit = frappe.db.get_value("Daily Activities", source, "evaluation_unit")
	return bool(unit and unit in units)


# backwards compatible aliases
def has_activity_permission(doc, ptype=None, user=None, debug=False) -> bool:
	return has_unit_access(doc, ptype, user)


def has_intel_permission(doc, ptype=None, user=None, debug=False) -> bool:
	return has_unit_access(doc, ptype, user)


def has_target_permission(doc, ptype=None, user=None, debug=False) -> bool:
	return has_unit_access(doc, ptype, user)


def validate_unit_scope(doc, method=None):
	"""Block saving a record into a unit the user may not access."""
	if doc.doctype not in SCOPED_DOCTYPES or frappe.flags.in_install or frappe.flags.in_migrate:
		return
	units = get_user_units()
	unit = doc.get("evaluation_unit")
	if units is not None and unit and unit not in units:
		frappe.throw(
			_("You are not allowed to save records for Evaluation Unit {0}").format(frappe.bold(unit)),
			frappe.PermissionError,
		)


# ---------------------------------------------------------------------------
# Classification helpers used by controllers
# ---------------------------------------------------------------------------
CLEARANCE_LEVELS = ("Unclassified", "Restricted", "Confidential", "Secret")


def get_user_clearance(user: str | None = None) -> str:
	user = user or frappe.session.user
	if is_scope_exempt(user):
		return CLEARANCE_LEVELS[-1]
	if not frappe.db.has_column("User", "evaluation_clearance"):
		return CLEARANCE_LEVELS[0]
	return frappe.db.get_value("User", user, "evaluation_clearance") or CLEARANCE_LEVELS[0]


def has_clearance(level: str | None, user: str | None = None) -> bool:
	if not level or level not in CLEARANCE_LEVELS:
		return True
	return CLEARANCE_LEVELS.index(get_user_clearance(user)) >= CLEARANCE_LEVELS.index(level)


def can_view_precise_coordinates(user: str | None = None) -> bool:
	return bool(set(frappe.get_roles(user or frappe.session.user)) & INTEL_ROLES)


def scrub_doc_for_user(doc, user: str | None = None):
	"""Mask sensitive fields in place when the user lacks clearance."""
	if can_view_precise_coordinates(user):
		return doc

	for fieldname in ("latitude", "longitude", "mgrs", "location"):
		if doc.meta.has_field(fieldname):
			doc.set(fieldname, None)
	return doc


def require_role(*roles: str):
	"""Decorator - raise :class:`frappe.PermissionError` when role is missing."""

	def wrapper(fn):
		def inner(*args, **kwargs):
			if not set(frappe.get_roles()) & set(roles):
				frappe.throw(
					_("You need one of these roles to continue: {0}").format(", ".join(roles)),
					frappe.PermissionError,
				)
			return fn(*args, **kwargs)

		inner.__name__ = fn.__name__
		inner.__doc__ = fn.__doc__
		return inner

	return wrapper


__all__ = [
	"SCOPED_DOCTYPES",
	"can_view_precise_coordinates",
	"clear_scope_cache",
	"get_user_clearance",
	"get_user_units",
	"has_clearance",
	"has_unit_access",
	"is_scope_exempt",
	"require_role",
	"scoped_query",
	"scrub_doc_for_user",
	"validate_unit_scope",
]


def check_app_permission() -> bool:
	"""Whether the Evaluation tile shows on the apps screen and its dock opens.

	Used by ``add_to_apps_screen`` in hooks.py. Website users never see it; desk users
	need one of the app's roles (or System Manager), so the tile is not offered to
	people who would land on empty workspaces.
	"""
	if frappe.session.user == "Administrator":
		return True
	if frappe.get_cached_value("User", frappe.session.user, "user_type") != "System User":
		return False
	from evaluation.setup_data import DEFAULT_ROLES

	allowed = {role[0] for role in DEFAULT_ROLES} | {"System Manager"}
	return bool(allowed & set(frappe.get_roles()))
