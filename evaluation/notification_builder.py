# Copyright (c) 2026, Aljahmi and contributors
# For license information, please see license.txt
"""Notifications and email templates shipped with the Evaluation app."""

from __future__ import annotations

import frappe

#: Subjects and messages are Jinja templates rendered when the notification is
#: sent, so ``{{ _("...") }}`` translates them into the recipient-side language
#: of the triggering session (a module level ``_()`` would freeze whatever
#: language happened to be active when this module was imported).
NOTIFICATIONS = [
	{
		"name": "New Critical Target",
		"document_type": "Target",
		"event": "Value Change",
		"value_changed": "priority_range",
		"condition": 'doc.priority_range == "Critical" and doc.docstatus < 2',
		"subject": '{{ _("Critical target nominated: {0}").format(doc.target_name) }}',
		"message": """
			<p>{{ _("A target was raised to Critical priority.") }}</p>
			<ul>
				<li>{{ _("Target") }}: <a href="/app/target/{{ doc.name }}">{{ doc.target_name }}</a></li>
				<li>{{ _("Type") }}: {{ _(doc.target_type) if doc.target_type else "-" }}</li>
				<li>{{ _("Unit") }}: {{ doc.evaluation_unit }}</li>
				<li>{{ _("Confidence") }}: {{ _(doc.confidence) if doc.confidence else "-" }}</li>
			</ul>
		""",
		"roles": ["Evaluation Commander", "Evaluation Intel Officer", "Evaluation Fires Officer"],
	},
	{
		"name": "Intel Report Submitted",
		"document_type": "Intel Report",
		"event": "Submit",
		"subject": '{{ _("Intel report {0} submitted").format(doc.name) }}',
		"message": """
			<p>{{ doc.subject }}</p>
			<p>{{ _("Source") }}: {{ _(doc.source_type) if doc.source_type else "-" }} ({{ doc.reliability or "" }}{{ doc.credibility or "" }})</p>
			<p><a href="/app/intel-report/{{ doc.name }}">{{ _("Open report") }}</a></p>
		""",
		"roles": ["Evaluation Intel Officer", "Evaluation Manager"],
	},
	{
		"name": "Observation Stale",
		"document_type": "Force Arrangement",
		"event": "Value Change",
		"value_changed": "last_observed",
		"condition": "0",  # raised by the scheduled job instead
		"subject": '{{ _("No observation for {0}").format(doc.name_div) }}',
		"message": '<p>{{ _("Unit {0} has not been observed recently.").format(doc.name_div) }}</p>',
		"roles": ["Evaluation Intel Officer"],
		"disabled": 1,
	},
	{
		"name": "Score Card Approved",
		"document_type": "Evaluation Score Card",
		"event": "Value Change",
		"value_changed": "status",
		"condition": 'doc.status == "Approved"',
		"subject": '{{ _("Score card {0} approved").format(doc.name) }}',
		"message": """
			<p>{{ doc.score_card_title }} - {{ _("total score") }} <b>{{ doc.total_score }}</b></p>
			<p>{{ _("Rank") }}: {{ doc.rank }}</p>
		""",
		"roles": ["Evaluation Manager"],
	},
]


#: fragments of the untranslated template bodies shipped by earlier versions.
LEGACY_TEMPLATE_MARKERS = ("<p>Good morning,</p>", "priority target has been nominated.</p>")


def _refresh_standard(doctype: str, name: str, values: dict) -> bool:
	"""Refresh the text of a standard record owned by this app.

	Records the site has customised (``is_standard`` cleared / other module)
	are left alone - duplicate a record to customise it.
	"""
	doc = frappe.get_doc(doctype, name)
	if doctype == "Notification" and (not doc.is_standard or doc.module != "Evaluation"):
		return False
	if doctype == "Email Template" and not any(m in (doc.response or "") for m in LEGACY_TEMPLATE_MARKERS):
		# Email Templates have no "standard" flag: only upgrade the untranslated
		# text shipped by earlier versions, never a template the site edited.
		return False
	if all(doc.get(k) == v for k, v in values.items()):
		return False
	frappe.db.set_value(doctype, name, values, update_modified=False)
	return True


def build_notifications():
	created = 0
	for spec in NOTIFICATIONS:
		name = spec["name"]
		if frappe.db.exists("Notification", name):
			_refresh_standard("Notification", name, {"subject": spec["subject"], "message": spec["message"]})
			continue
		try:
			doc = frappe.get_doc(
				{
					"doctype": "Notification",
					"name": name,
					"subject": spec["subject"],
					"document_type": spec["document_type"],
					"event": spec["event"],
					"value_changed": spec.get("value_changed"),
					"condition": spec.get("condition") or "",
					"message": spec["message"],
					"channel": "System Notification",
					"enabled": 0 if spec.get("disabled") else 1,
					"module": "Evaluation",
					"is_standard": 1,
					"send_system_notification": 1,
					"send_email": 1,
					"recipients": [{"receiver_by_role": r} for r in spec["roles"]],
				}
			)
			doc.flags.ignore_permissions = True
			doc.insert(ignore_permissions=True, set_name=name)
			created += 1
		except Exception as exc:  # noqa: BLE001
			frappe.log_error(title=f"Evaluation notification {name}", message=str(exc))
	frappe.db.commit()
	return created


EMAIL_TEMPLATES = [
	{
		"name": "Evaluation Morning Digest",
		"subject": '{{ _("Evaluation morning digest - {0}").format(unit) }}',
		"response": """
			<p>{{ _("Good morning,") }}</p>
			<p>{{ _("Here is the overnight reconnaissance picture for {0}:").format("<b>" ~ unit ~ "</b>") }}</p>
			{{ stats_table }}
			<p><a href="/app/evaluation">{{ _("Open Evaluation") }}</a></p>
		""",
	},
	{
		"name": "Evaluation Critical Target Alert",
		"subject": '{{ _("Critical target: {0}").format(target_name) }}',
		"response": """
			<p>{{ _("A critical priority target has been nominated.") }}</p>
			<ul>
				<li>{{ _("Target") }}: {{ target_name }}</li>
				<li>{{ _("Unit") }}: {{ unit }}</li>
				<li>{{ _("Priority score") }}: {{ score }}</li>
			</ul>
		""",
	},
]


def build_email_templates():
	created = 0
	for spec in EMAIL_TEMPLATES:
		if frappe.db.exists("Email Template", spec["name"]):
			_refresh_standard(
				"Email Template", spec["name"], {"subject": spec["subject"], "response": spec["response"]}
			)
			continue
		try:
			frappe.get_doc(
				{
					"doctype": "Email Template",
					"name": spec["name"],
					"subject": spec["subject"],
					"response": spec["response"],
					"use_html": 1,
				}
			).insert(ignore_permissions=True, set_name=spec["name"])
			created += 1
		except Exception as exc:  # noqa: BLE001
			frappe.log_error(title=f"Evaluation email template {spec['name']}", message=str(exc))
	frappe.db.commit()
	return created
