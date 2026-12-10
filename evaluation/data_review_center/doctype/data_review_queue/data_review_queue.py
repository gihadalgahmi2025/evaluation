# Copyright (c) 2026, Aljahmi and contributors
# For license information, please see license.txt
from __future__ import annotations

import frappe
from frappe import _
from frappe.model.document import Document

DECISIONS = ("Approved", "Rejected", "Merged", "Archived")


class DataReviewQueue(Document):
	def validate(self):
		if not self.created_on:
			self.created_on = frappe.utils.now()

	@frappe.whitelist()
	def decide(
		self,
		decision: str,
		final_value: str | None = None,
		merge_into: str | None = None,
		notes: str | None = None,
	) -> dict:
		"""Desk action - record a reviewer decision and apply it to the central records."""
		from evaluation.activity_processing_engine.review_center import decide_review

		self.check_permission("write")
		if decision not in DECISIONS:
			frappe.throw(_("Invalid review decision: {0}").format(decision))
		if decision == "Merged" and not merge_into:
			frappe.throw(_("Select the Personality to merge into"))
		result = decide_review(
			self.name,
			decision,
			final_value=final_value,
			merge_into=merge_into,
			notes=notes,
		)
		if result.get("review_decision"):
			frappe.db.set_value(self.doctype, self.name, "review_decision", result["review_decision"])
		return result
