# Copyright (c) 2026, Aljahmi and contributors
# For license information, please see license.txt
"""Keep the existing test suite importable on Frappe v16 and v17."""

try:
	from frappe.tests.utils import FrappeTestCase
except ImportError:
	from frappe.tests import IntegrationTestCase as FrappeTestCase

__all__ = ["FrappeTestCase"]
