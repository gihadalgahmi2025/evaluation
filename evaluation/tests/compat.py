# Copyright (c) 2026, Aljahmi and contributors
# For license information, please see license.txt
"""Site-backed test base shared by Frappe v16 and v17."""

import json
import tomllib
from pathlib import Path

from frappe.tests import IntegrationTestCase

_FIXTURE_SETTINGS = (
	"test_dependencies",
	"test_ignore",
	"EXTRA_TEST_RECORD_DEPENDENCIES",
	"IGNORE_TEST_RECORD_DEPENDENCIES",
)


def _has_explicit_fixtures(module):
	"""Recognize Frappe fixture declarations; empty boilerplate files are not fixtures."""
	if any(hasattr(module, key) for key in _FIXTURE_SETTINGS) or getattr(module, "test_records", None):
		return True
	filename = getattr(module, "__file__", None)
	if not filename:
		return False
	for name, load in (("test_records.json", json.load), ("test_records.toml", tomllib.load)):
		path = Path(filename).with_name(name)
		if path.is_file():
			with path.open("rb") as stream:
				return bool(load(stream))
	return False


class FrappeTestCase(IntegrationTestCase):
	"""Keep Frappe's integration lifecycle without implicit fixture traversal.

	Evaluation's tests create their own records; smoke tests only inspect metadata.
	Set ``AUTO_TEST_RECORDS = True`` or provide Frappe fixture data or dependency
	overrides in a test module when automatic DocType fixtures are needed.
	"""

	AUTO_TEST_RECORDS = False

	@classmethod
	def setUpClass(cls):
		if getattr(cls, "_integration_test_case_class_setup_done", False):
			return
		# UnitTestCase discovers the module and DocType. Run it once before
		# IntegrationTestCase so its own call is a no-op, then temporarily hide
		# the inferred DocType from automatic fixture generation only.
		super(IntegrationTestCase, cls).setUpClass()
		doctype = cls.doctype
		if doctype and not cls.AUTO_TEST_RECORDS and not _has_explicit_fixtures(cls.module):
			cls.doctype = None
		try:
			super().setUpClass()
		finally:
			cls.doctype = doctype


__all__ = ["FrappeTestCase"]
