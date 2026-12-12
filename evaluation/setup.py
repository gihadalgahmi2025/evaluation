# Copyright (c) 2026, Aljahmi and contributors
# For license information, please see license.txt
"""Install / migrate lifecycle for the Evaluation app.

``after_install`` builds the reference data the app needs to be usable on a
fresh site: roles, workflows, naming series, default criteria, readiness
metrics and the report/dashboard fixtures.  Everything is idempotent so it can
also be re-run from ``bench execute`` after a failed install.
"""

from __future__ import annotations

from contextlib import contextmanager
from functools import wraps

import frappe
from evaluation.setup_data import BOOTSTRAP_DOCS, DEFAULT_ROLES, WORKFLOWS
from frappe import _


# ---------------------------------------------------------------------------
# Lifecycle hooks
# ---------------------------------------------------------------------------
@contextmanager
def without_file_export():
	"""Treat the site as non-developer while the app builds its desk records.

	In developer mode Frappe writes every standard Report / Dashboard Chart /
	Number Card / Dashboard / Workspace it saves back into the app folder
	(``Wrote document file ...``), leaving ``apps/evaluation`` dirty after each
	install or migrate and generating stray report ``.js`` files.  The shipped
	JSON files are the source of truth, so the builders must never export.
	"""
	conf = frappe.local.conf
	missing = object()
	previous = conf.get("developer_mode", missing)
	conf["developer_mode"] = 0
	try:
		yield
	finally:
		if previous is missing:
			conf.pop("developer_mode", None)
		else:
			conf["developer_mode"] = previous


def _no_file_export(fn):
	@wraps(fn)
	def wrapper(*args, **kwargs):
		with without_file_export():
			return fn(*args, **kwargs)

	return wrapper


@_no_file_export
def after_install():
	frappe.flags.in_install_app = "evaluation"
	clear_invalid_doctype_links()
	create_roles()
	create_custom_fields()
	create_workflows()
	seed_reference_data()
	rebuild_trees()
	create_workspaces()
	create_reports()
	create_dashboards()
	create_notifications()
	create_print_formats()
	create_email_templates()
	frappe.flags.in_install_app = None
	frappe.db.commit()
	print(_("Evaluation app initialised successfully."))


@_no_file_export
def after_migrate():
	clear_invalid_doctype_links()
	create_roles()
	create_custom_fields()
	create_workflow_states()
	create_workflow_actions()
	sync_workflows()
	# refresh the derived desk surfaces so code changes reach existing sites
	create_workspaces()
	create_reports()
	create_dashboards()
	create_print_formats()
	# notification / email template texts are translatable Jinja since 0.1;
	# refresh the app-owned records (see notification_builder)
	create_notifications()
	create_email_templates()


def before_uninstall():
	pass


# ---------------------------------------------------------------------------
# Roles
# ---------------------------------------------------------------------------
def create_roles():
	for role, description, desk_access in DEFAULT_ROLES:
		if frappe.db.exists("Role", role):
			continue
		doc = frappe.get_doc(
			{
				"doctype": "Role",
				"role_name": role,
				"desk_access": desk_access,
				"description": description,
			}
		)
		doc.insert(ignore_permissions=True)


# ---------------------------------------------------------------------------
# Custom fields on core doctypes
# ---------------------------------------------------------------------------
CUSTOM_FIELDS = [
	# User -> Evaluation Unit assignment (drives row level permissions)
	{
		"dt": "User",
		"fieldname": "evaluation_section",
		"fieldtype": "Section Break",
		"label": "Evaluation Access",
		"insert_after": "roles",
		"collapsible": 1,
	},
	{
		"dt": "User",
		"fieldname": "evaluation_role_profile",
		"fieldtype": "Link",
		"options": "Evaluation Designation",
		"label": "Evaluation Designation",
		"insert_after": "evaluation_section",
	},
	{
		"dt": "User",
		"fieldname": "evaluation_units",
		"fieldtype": "Small Text",
		"label": "Evaluation Units (comma separated)",
		"description": "Evaluation Units this user can access. Leave blank for all units allowed by role.",
		"insert_after": "evaluation_role_profile",
	},
	{
		"dt": "User",
		"fieldname": "evaluation_clearance",
		"fieldtype": "Select",
		"options": "\nUnclassified\nRestricted\nConfidential\nSecret",
		"label": "Intel Clearance Level",
		"default": "Unclassified",
		"insert_after": "evaluation_units",
	},
	# File -> attach intel documents to reports
	{
		"dt": "File",
		"fieldname": "evaluation_unit",
		"fieldtype": "Link",
		"options": "Evaluation Unit",
		"label": "Evaluation Unit",
		"insert_after": "folder",
		"read_only": 1,
	},
	# --- Activity Processing Engine custom fields ---
	{
		"dt": "Daily Activities",
		"fieldname": "entity_extraction_done",
		"fieldtype": "Check",
		"label": "Entities Extracted",
		"insert_after": "notes",
		"default": "0",
	},
	{
		"dt": "Daily Activities",
		"fieldname": "extraction_summary",
		"fieldtype": "Small Text",
		"label": "Entity Extraction Summary",
		"insert_after": "entity_extraction_done",
		"read_only": 1,
	},
	{
		"dt": "Personality",
		"fieldname": "normalized_name",
		"fieldtype": "Data",
		"label": "Normalized Name",
		"insert_after": "personality_name",
		"read_only": 1,
	},
	{
		"dt": "Personality",
		"fieldname": "extraction_confidence",
		"fieldtype": "Percent",
		"label": "Extraction Confidence",
		"insert_after": "normalized_name",
		"default": "0",
	},
	{
		"dt": "Personality",
		"fieldname": "verification_status",
		"fieldtype": "Select",
		"label": "Verification Status",
		"options": "\nUnverified\nUnder Review\nVerified",
		"insert_after": "extraction_confidence",
		"default": "Unverified",
	},
]


#: Arabic labels shipped by older versions. Source labels are English now (the
#: Arabic text lives in ``locale/ar.po``); these are replaced on migrate unless
#: the site has customised the label.
LEGACY_CUSTOM_FIELD_LABELS = {
	"entity_extraction_done": "تم استخراج الكيانات",
	"extraction_summary": "ملخص استخراج الكيانات",
	"normalized_name": "الاسم الموحد",
	"extraction_confidence": "درجة ثقة الاستخراج",
	"verification_status": "حالة التحقق",
}


def create_custom_fields():
	for spec in CUSTOM_FIELDS:
		name = f"{spec['dt']}-{spec['fieldname']}"
		if frappe.db.exists("Custom Field", name):
			legacy = LEGACY_CUSTOM_FIELD_LABELS.get(spec["fieldname"])
			if legacy and frappe.db.get_value("Custom Field", name, "label") == legacy:
				frappe.db.set_value("Custom Field", name, "label", spec["label"])
				frappe.clear_cache(doctype=spec["dt"])
			continue
		doc = frappe.get_doc({"doctype": "Custom Field", **spec})
		doc.insert(ignore_permissions=True)


# ---------------------------------------------------------------------------
# DocType Link cleanup
# ---------------------------------------------------------------------------
#: Modules owned by the evaluation app - used to scope the cleanup query.
EVALUATION_MODULES = (
	"Activity Processing Engine",
	"Data Review Center",
	"Evaluation",
	"Operations",
	"Order Of Battle",
	"Personnel",
	"Reconnaissance",
	"Targeting",
)


def clear_invalid_doctype_links():
	"""Drop *invalid* ``DocType Link`` rows of this app's doctypes.

	Frappe v16 re-validates every stored ``DocType Link`` row (see
	``frappe.core.doctype.doctype.doctype.validate_links_table_fieldnames``)
	whenever a Custom Field is created or a DocType is saved.  Rows left behind
	by older versions of the app point at doctypes / columns that no longer
	exist and block ``install-app`` / ``migrate``.  Valid rows - the form's
	"Connections" panel - are kept.
	"""
	if not frappe.db.table_exists("DocType Link"):
		return
	rows = frappe.db.sql(
		"""
		SELECT dl.name, dl.link_doctype, dl.link_fieldname, dl.is_child_table,
			dl.parent_doctype, dl.table_fieldname
		FROM `tabDocType Link` dl
		INNER JOIN `tabDocType` dt ON dt.name = dl.parent
		WHERE dl.parenttype = 'DocType' AND dt.module IN %s
		""",
		(EVALUATION_MODULES,),
		as_dict=True,
	)
	invalid = [row.name for row in rows if not _is_valid_doctype_link(row)]
	if invalid:
		frappe.db.delete("DocType Link", {"name": ("in", invalid)})
		print(f"Removed {len(invalid)} invalid DocType Link row(s)")


def _is_valid_doctype_link(row) -> bool:
	def has_column(doctype, fieldname):
		return bool(
			doctype
			and fieldname
			and frappe.db.exists("DocType", doctype)
			and frappe.db.table_exists(doctype)
			and frappe.db.has_column(doctype, fieldname)
		)

	if not has_column(row.link_doctype, row.link_fieldname):
		return False
	if row.is_child_table:
		return bool(
			row.parent_doctype
			and row.table_fieldname
			and frappe.db.exists(
				"DocField", {"parent": row.parent_doctype, "fieldname": row.table_fieldname}
			)
		)
	return True


TREE_DOCTYPES = (
	"Evaluation Unit",
	"Enemy Order of Battle",
	"Force Arrangement",
	"Military Divisions",
	"Personality",
	"Activity Side",
	"Target Category",
)


def rebuild_trees():
	"""(Re)build the nested set of every tree doctype of the app."""
	from frappe.utils.nestedset import rebuild_tree

	for doctype in TREE_DOCTYPES:
		if frappe.db.table_exists(doctype) and frappe.get_meta(doctype).has_field("lft"):
			rebuild_tree(doctype)
	frappe.db.commit()


# ---------------------------------------------------------------------------
# Workflows
# ---------------------------------------------------------------------------
def create_workflows():
	create_workflow_states()
	create_workflow_actions()
	for spec in WORKFLOWS:
		sync_workflow(spec)


def create_workflow_states():
	states = {
		"Draft": "Inverse",
		"Pending Review": "Warning",
		"Validated": "Info",
		"Approved": "Success",
		"Active": "Primary",
		"Rejected": "Danger",
		"Closed": "Info",
		"Cancelled": "Danger",
	}
	for state, style in states.items():
		if frappe.db.exists("Workflow State", state):
			continue
		frappe.get_doc(
			{"doctype": "Workflow State", "workflow_state_name": state, "style": style}
		).insert(ignore_permissions=True)


def create_workflow_actions():
	for action in (
		"Submit for Review",
		"Validate",
		"Approve",
		"Reject",
		"Reopen",
		"Close",
		"Activate",
	):
		if frappe.db.exists("Workflow Action Master", action):
			continue
		frappe.get_doc(
			{"doctype": "Workflow Action Master", "workflow_action_name": action}
		).insert(ignore_permissions=True)


def sync_workflow(spec: dict):
	"""Create the workflow and its transitions, skipping anything already there."""
	name = spec.get("workflow_name")
	if frappe.db.exists("Workflow", name):
		return

	doc = frappe.get_doc(
		{
			"doctype": "Workflow",
			"workflow_name": name,
			"document_type": spec["document_type"],
			"workflow_state_field": "workflow_state",
			"is_active": 1,
			"send_email_alert": 0,
			"states": spec["states"],
			"transitions": spec["transitions"],
		}
	)
	doc.insert(ignore_permissions=True)


def sync_workflows():
	for spec in WORKFLOWS:
		sync_workflow(spec)


# ---------------------------------------------------------------------------
# Reference data (master records)
# ---------------------------------------------------------------------------
def seed_reference_data():
	if frappe.flags.in_test:
		return
	for doctype, rows in BOOTSTRAP_DOCS.items():
		for row in rows:
			insert_if_missing(doctype, row)


def insert_if_missing(doctype: str, values: dict, key_field: str | None = None):
	"""Insert ``values`` unless an identical key record already exists."""
	key_field = key_field or next(
		(f.fieldname for f in frappe.get_meta(doctype).fields if f.unique), "name"
	)
	if values.get(key_field) and frappe.db.exists(doctype, {key_field: values[key_field]}):
		return

	name = values.get(key_field) or values.get("name")
	if name and frappe.db.exists(doctype, name):
		return

	try:
		frappe.get_doc({"doctype": doctype, **values}).insert(ignore_permissions=True)
	except frappe.DuplicateEntryError:
		pass
	except frappe.ValidationError:
		pass


# ---------------------------------------------------------------------------
# Desk surfaces
# ---------------------------------------------------------------------------
def create_workspaces():
	from evaluation.workspace_builder import build_workspaces

	build_workspaces()


def create_reports():
	from evaluation.report_builder import build_reports

	build_reports()


def create_dashboards():
	"""Sync the shipped chart / card / dashboard JSON, then add what is missing.

	During ``install-app`` Frappe syncs dashboards only *after* ``after_install``
	runs, so without the explicit sync the builder would try to create the
	standard charts itself - which Frappe refuses outside developer mode.
	"""
	from evaluation.dashboard_builder import build_dashboards
	from frappe.utils.dashboard import sync_dashboards

	sync_dashboards("evaluation")
	build_dashboards()


def create_notifications():
	from evaluation.notification_builder import build_notifications

	build_notifications()


def create_print_formats():
	from evaluation.print_builder import build_print_formats

	build_print_formats()


def create_email_templates():
	from evaluation.notification_builder import build_email_templates

	build_email_templates()
