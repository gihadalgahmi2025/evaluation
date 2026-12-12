# Copyright (c) 2026, Aljahmi and contributors
# For license information, please see license.txt
"""Target - enemy target with CARVER analysis, BDA and an approval workflow.

Priority model
--------------
``priority_score`` (0-100) is the sum of four components:

============  ======  ==========================================================
Component     Points  Source
============  ======  ==========================================================
CARVER        45      sum of the CARVER line scores (1-5 each, 6 criteria = 30)
Confidence    25      ``confidence``: High 1.0, Medium 0.7, Low 0.3
Reliability   20      ``source_reliability`` (Admiralty A-F)
Freshness     10      decays linearly to 0 over 14 days since the intel time
============  ======  ==========================================================

``priority_range`` is derived from the score (Critical >= 90, High >= 70,
Medium >= 40, else Low).  Time Sensitive Targets (TST) are never ranked below
High and get a 6 hour validity window when none is set.
"""

from __future__ import annotations

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import add_to_date, cint, flt, get_datetime, now_datetime, time_diff_in_hours

CARVER_CRITERIA = ("Criticality", "Accessibility", "Recuperability", "Vulnerability", "Effect", "Recognizability")
CARVER_MIN, CARVER_MAX = 1, 5

CONFIDENCE_FACTOR = {"High": 1.0, "Medium": 0.7, "Low": 0.3}
RELIABILITY_FACTOR = {"A": 1.0, "B": 0.85, "C": 0.70, "D": 0.50, "E": 0.30, "F": 0.10}

WEIGHT_CARVER, WEIGHT_CONFIDENCE, WEIGHT_RELIABILITY, WEIGHT_FRESHNESS = 45, 25, 20, 10
FRESHNESS_WINDOW_HOURS = 14 * 24
TST_WINDOW_HOURS = 6

PRIORITY_BANDS = ((90, "Critical"), (70, "High"), (40, "Medium"), (0, "Low"))
PRIORITY_ORDER = ("Low", "Medium", "High", "Critical")

#: workflow states that end the life of a target
FINAL_STATES = ("Closed", "Rejected")
#: states that require a complete target record
REVIEWED_STATES = ("Validated", "Approved", "Closed")


class Target(Document):
	def validate(self):
		self.validate_carver_lines()
		self.inherit_from_sources()
		self.apply_tst_rules()
		self.validate_validity_window()
		self.validate_for_review()
		compute_priority_score(self)
		self.track_status_change()

	# ------------------------------------------------------------ validation
	def validate_carver_lines(self):
		seen = set()
		for row in self.carver_lines or []:
			if row.criterion in seen:
				frappe.throw(_("Row {0}: CARVER criterion {1} is listed twice").format(row.idx, _(row.criterion)))
			seen.add(row.criterion)
			if not CARVER_MIN <= cint(row.score) <= CARVER_MAX:
				frappe.throw(
					_("Row {0}: CARVER score must be between {1} and {2}").format(row.idx, CARVER_MIN, CARVER_MAX)
				)

	def inherit_from_sources(self):
		"""Fill evaluation unit / reliability / unit from the intel source when left blank."""
		if self.intel_source:
			source = frappe.db.get_value(
				"Intel Report",
				self.intel_source,
				["evaluation_unit", "observed_force", "reliability"],
				as_dict=True,
			)
			if source:
				self.evaluation_unit = self.evaluation_unit or source.evaluation_unit
				self.assigned_unit = self.assigned_unit or source.observed_force
				self.source_reliability = self.source_reliability or source.reliability

		if not self.evaluation_unit and self.assigned_unit:
			self.evaluation_unit = frappe.db.get_value("Force Arrangement", self.assigned_unit, "evaluation_unit")

	def apply_tst_rules(self):
		if self.target_type and cint(frappe.db.get_value("Target Type", self.target_type, "is_tst")):
			self.is_tst = 1
		if cint(self.is_tst):
			self.valid_from = self.valid_from or now_datetime()
			if not self.valid_until:
				self.valid_until = add_to_date(get_datetime(self.valid_from), hours=TST_WINDOW_HOURS)

	def validate_validity_window(self):
		if self.valid_from and self.valid_until and get_datetime(self.valid_until) < get_datetime(self.valid_from):
			frappe.throw(_("Valid Until cannot be earlier than Valid From"))

	def validate_for_review(self):
		"""A target leaving Draft must be complete; a No-Strike target is never approved."""
		if self.workflow_state not in REVIEWED_STATES:
			return
		missing = [
			_(self.meta.get_label(f)) for f in ("target_category", "target_type") if not self.get(f)
		]
		if missing:
			frappe.throw(_("Please set {0} before moving the target to {1}").format(
				", ".join(missing), _(self.workflow_state)
			))
		if self.workflow_state == "Approved":
			if cint(self.no_strike):
				frappe.throw(_("A No-Strike target cannot be approved."))
			if not (self.latitude and self.longitude) and not self.mgrs:
				frappe.throw(_("Coordinates (latitude/longitude or MGRS) are mandatory before approving a target."))
			if not self.intel_source:
				frappe.throw(_("An intel source is mandatory before approving a target."))

	# ------------------------------------------------------------ audit trail
	def track_status_change(self):
		"""Append a Target Status Log row whenever the workflow state changes."""
		previous = self.get_doc_before_save()
		old_state = previous.workflow_state if previous else None
		if not self.workflow_state or old_state == self.workflow_state:
			return
		self.append(
			"status_log",
			{
				"from_status": old_state,
				"to_status": self.workflow_state,
				"changed_by": frappe.session.user,
				"changed_on": now_datetime(),
			},
		)


# ---------------------------------------------------------------------------
# Scoring
# ---------------------------------------------------------------------------
def freshness_factor(doc, now=None) -> float:
	"""1.0 for brand new intel, decaying linearly to 0 over 14 days."""
	reference = None
	if doc.get("intel_source"):
		reference = frappe.db.get_value("Intel Report", doc.intel_source, "report_datetime")
	reference = reference or doc.get("valid_from") or doc.get("creation")
	if not reference:
		return 1.0
	age = time_diff_in_hours(now or now_datetime(), get_datetime(reference))
	return max(0.0, min(1.0, 1 - flt(age) / FRESHNESS_WINDOW_HOURS))


def priority_band(score: float) -> str:
	for cutoff, label in PRIORITY_BANDS:
		if flt(score) >= cutoff:
			return label
	return "Low"


def compute_priority_score(doc, now=None) -> float:
	"""Set ``priority_score`` and ``priority_range`` on *doc* and return the score."""
	carver_total = sum(cint(row.score) for row in (doc.get("carver_lines") or []))
	carver_max = CARVER_MAX * len(CARVER_CRITERIA)

	score = min(carver_total, carver_max) / carver_max * WEIGHT_CARVER
	score += CONFIDENCE_FACTOR.get(doc.get("confidence"), 0) * WEIGHT_CONFIDENCE
	score += RELIABILITY_FACTOR.get(doc.get("source_reliability"), 0) * WEIGHT_RELIABILITY
	score += freshness_factor(doc, now) * WEIGHT_FRESHNESS

	doc.priority_score = round(min(score, 100.0), 2)
	band = priority_band(doc.priority_score)
	if cint(doc.get("is_tst")) and PRIORITY_ORDER.index(band) < PRIORITY_ORDER.index("High"):
		band = "High"
	doc.priority_range = band
	return doc.priority_score


# ---------------------------------------------------------------------------
# Scheduled / bulk jobs
# ---------------------------------------------------------------------------
def _open_targets(extra_filters=None):
	filters = {"docstatus": ("<", 2), "workflow_state": ("not in", FINAL_STATES)}
	filters.update(extra_filters or {})
	return frappe.get_all("Target", filters=filters, pluck="name", limit_page_length=0)


def expire_targets() -> int:
	"""Close approved targets whose validity window has passed. Returns the count."""
	count = 0
	now = now_datetime()
	for name in _open_targets({"valid_until": ("<", now), "docstatus": 1}):
		doc = frappe.get_doc("Target", name)
		doc.append(
			"status_log",
			{
				"from_status": doc.workflow_state,
				"to_status": "Closed",
				"changed_by": "Administrator",
				"changed_on": now,
				"remarks": _("Validity window expired"),
			},
		)
		doc.workflow_state = "Closed"
		doc.flags.ignore_permissions = True
		doc.save()
		count += 1
	return count


def recompute_priorities() -> int:
	"""Refresh the priority score of every open target. Returns the number changed."""
	changed = 0
	for name in _open_targets():
		doc = frappe.get_doc("Target", name)
		old = (flt(doc.priority_score), doc.priority_range)
		compute_priority_score(doc)
		if (flt(doc.priority_score), doc.priority_range) != old:
			frappe.db.set_value(
				"Target",
				name,
				{"priority_score": doc.priority_score, "priority_range": doc.priority_range},
				update_modified=False,
			)
			changed += 1
	return changed


@frappe.whitelist()
def recompute_priorities_now() -> int:
	"""Desk action (Target list) - recompute every open target's priority."""
	frappe.only_for(("System Manager", "Evaluation Manager", "Evaluation Commander", "Evaluation Intel Officer"))
	return recompute_priorities()
