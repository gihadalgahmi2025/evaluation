# Copyright (c) 2026, Aljahmi and contributors
# For license information, please see license.txt
"""Smoke tests for the new Village reference."""

import frappe
from evaluation.tests.compat import FrappeTestCase


class TestVillage(FrappeTestCase):
	def test_metadata_and_controller(self):
		from frappe.model.document import get_controller

		meta = frappe.get_meta("Village")
		self.assertEqual(meta.module, "Geographic Management")
		self.assertEqual(meta.get_field("sub_district").options, "Sub-district")
		self.assertTrue(get_controller("Village"))

	def test_required_fields_have_labels(self):
		for field in frappe.get_meta("Village").fields:
			if field.reqd:
				self.assertTrue(field.label)
