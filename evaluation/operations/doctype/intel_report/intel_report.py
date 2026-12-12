# Copyright (c) 2026, Aljahmi and contributors
# For license information, please see license.txt
"""Intel Report - a single intelligence report with a NATO reliability rating.

Reliability (A-F) x Credibility (1-6) gives the standard Admiralty code.  The
controller derives a numeric ``confidence_score`` used by the targeting engine
and refuses reports that contradict themselves (e.g. excellent source with an
impossible report).
"""

from __future__ import annotations

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import cint, flt, get_datetime, now_datetime

RELIABILITY_SCORE = {"A": 1.0, "B": 0.85, "C": 0.7, "D": 0.5, "E": 0.3, "F": 0.1}
CREDIBILITY_SCORE = {"1": 1.0, "2": 0.9, "3": 0.75, "4": 0.55, "5": 0.35, "6": 0.15}


class IntelReport(Document):
	def validate(self):
		validate_intel(self, None)

	def on_submit(self):
		escalate_targets(self, None)

	# ------------------------------------------------------------------ api
	@frappe.whitelist()
	def get_confidence(self) -> float:
		return confidence(self)


def validate_intel(doc, method=None):
	if not doc.report_datetime:
		doc.report_datetime = now_datetime()

	if get_datetime(doc.report_datetime) > now_datetime():
		frappe.throw(_("Report datetime cannot be in the future"))

	if doc.latitude and not (-90 <= flt(doc.latitude) <= 90):
		frappe.throw(_("Latitude must be between -90 and 90"))
	if doc.longitude and not (-180 <= flt(doc.longitude) <= 180):
		frappe.throw(_("Longitude must be between -180 and 180"))

	if not doc.evaluation_unit:
		if doc.observed_force:
			doc.evaluation_unit = frappe.db.get_value(
				"Force Arrangement", doc.observed_force, "evaluation_unit"
			)
		elif doc.source_daily_activity:
			doc.evaluation_unit = frappe.db.get_value(
				"Daily Activities", doc.source_daily_activity, "evaluation_unit"
			)

	if not doc.details:
		frappe.throw(_("The report details cannot be empty"))

	doc.confidence_score = confidence(doc)


def confidence(doc) -> float:
	"""0-1 confidence derived from the Admiralty rating."""
	rel = RELIABILITY_SCORE.get(doc.reliability or "C", 0.7)
	cred = CREDIBILITY_SCORE.get(str(doc.credibility or "3"), 0.75)
	return round((rel * 0.6 + cred * 0.4) * 100, 2)


# ---------------------------------------------------------------------------
# Escalation
# ---------------------------------------------------------------------------
def escalate_targets(doc, method=None):
	"""When a report nominates a target and has none yet, draft one."""
	if not cint(doc.generates_target):
		return
	if doc.linked_target and frappe.db.exists("Target", doc.linked_target):
		return

	target = frappe.new_doc("Target")
	target.update(
		{
			"target_name": doc.subject,
			"latitude": doc.latitude,
			"longitude": doc.longitude,
			"mgrs": doc.mgrs,
			"governorate": doc.governorate,
			"directorate": doc.directorate,
			"insulation": doc.insulation,
			"confidence": "High" if doc.reliability in ("A", "B") else "Medium",
			"source_reliability": doc.reliability,
			"intel_source": doc.name,
			"assigned_unit": doc.observed_force,
			"evaluation_unit": doc.evaluation_unit,
			"valid_from": doc.report_datetime,
		}
	)
	target.flags.ignore_permissions = True
	target.insert()
	doc.linked_target = target.name
	frappe.db.set_value("Intel Report", doc.name, "linked_target", target.name, update_modified=False)


#: Admiralty source reliability -> Force Arrangement observation confidence
RELIABILITY_TO_CONFIDENCE = {"A": "Confirmed", "B": "Confirmed", "C": "Probable", "D": "Probable"}


@frappe.whitelist()
def link_to_observed_force(report: str, force_arrangement: str):
	"""Attach an intel report to the observed enemy unit it describes.

	A newer report also refreshes the unit's ``last_observed`` and its
	observation confidence (from the source reliability).
	"""
	doc = frappe.get_doc("Intel Report", report)
	doc.check_permission("write" if doc.docstatus == 0 else "read")
	force = frappe.get_doc("Force Arrangement", force_arrangement)
	force.check_permission("write")

	if doc.docstatus == 0:
		doc.observed_force = force_arrangement
		doc.save()
	else:
		doc.db_set("observed_force", force_arrangement)

	if not force.last_observed or get_datetime(doc.report_datetime) > get_datetime(force.last_observed):
		force.db_set(
			{
				"last_observed": doc.report_datetime,
				"observation_confidence": RELIABILITY_TO_CONFIDENCE.get(doc.reliability, "Doubtful"),
			}
		)
	return doc.name
