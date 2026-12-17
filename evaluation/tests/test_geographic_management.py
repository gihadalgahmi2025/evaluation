# Copyright (c) 2026, Aljahmi and contributors
# For license information, please see license.txt
"""Site-backed geographic integration tests; run only in a Frappe test site."""

from unittest.mock import patch

import frappe
from evaluation.geographic_management import migration, service
from evaluation.tests.compat import FrappeTestCase


class TestGeographicManagement(FrappeTestCase):
	def setUp(self):
		super().setUp()
		self.token = frappe.generate_hash(length=8)
		self.savepoint = f"geo_{self.token}"
		frappe.db.savepoint(self.savepoint)

	def tearDown(self):
		frappe.set_user("Administrator")
		service.invalidate()
		frappe.db.rollback(save_point=self.savepoint)
		frappe.db.release_savepoint(self.savepoint)
		super().tearDown()

	def create(self, doctype, **values):
		return frappe.get_doc({"doctype": doctype, **values}).insert(ignore_permissions=True)

	def governorate(self, suffix="G1", **values):
		return self.create("Governorate", governorate_name=f"Geo {self.token} {suffix}", **values)

	def district(self, suffix="D1", **values):
		return self.create("District", directorate_name=f"Geo {self.token} {suffix}", **values)

	def subdistrict(self, suffix="S1", **values):
		return self.create("Sub-district", insulation=f"Geo {self.token} {suffix}", **values)

	def village(self, suffix="V1", **values):
		return self.create("Village", village_name=f"Geo {self.token} {suffix}", **values)

	def country(self):
		if not frappe.db.exists("Country", "Yemen"):
			return self.create("Country", country_name="Yemen", code="YE")
		return frappe.get_doc("Country", "Yemen")

	def test_metadata_and_core_country(self):
		for name, parent in (("Governorate", "country"), ("District", "governorate_name"), ("Sub-district", "directorate_name"), ("Village", "sub_district")):
			meta = frappe.get_meta(name)
			self.assertEqual(meta.module, "Geographic Management")
			self.assertEqual(meta.get_field(parent).fieldtype, "Link")
		self.assertEqual(frappe.get_meta("Country").module, "Geo")
		self.assertEqual(frappe.get_meta("Governorate").get_field("country").options, "Country")

	def test_harness_skips_implicit_fixtures_but_preserves_doctype(self):
		from pathlib import Path
		from tempfile import TemporaryDirectory
		from types import SimpleNamespace

		from frappe.tests import IntegrationTestCase, UnitTestCase

		self.assertTrue(issubclass(FrappeTestCase, IntegrationTestCase))
		seen = []

		def unit_setup(cls):
			cls.doctype = getattr(cls, "fixture_doctype", "District")
			cls.module = getattr(cls, "fixture_module", SimpleNamespace())

		def integration_setup(cls):
			seen.append(cls.doctype)
			if cls.__name__ == "Failure":
				raise RuntimeError("fixture setup failed")

		class Smoke(FrappeTestCase):
			pass

		class Explicit(FrappeTestCase):
			AUTO_TEST_RECORDS = True

		class Configured(FrappeTestCase):
			fixture_module = SimpleNamespace(IGNORE_TEST_RECORD_DEPENDENCIES=["Payment Gateway"])

		class Records(FrappeTestCase):
			fixture_module = SimpleNamespace(test_records=[{"name": "Example"}])

		class NoDocType(FrappeTestCase):
			fixture_doctype = None

		class Failure(FrappeTestCase):
			pass

		with (
			TemporaryDirectory() as directory,
			patch.object(UnitTestCase, "setUpClass", classmethod(unit_setup)),
			patch.object(IntegrationTestCase, "setUpClass", classmethod(integration_setup)),
		):
			path = Path(directory) / "test_records.json"
			path.write_text("[]", encoding="utf-8")

			class EmptyFile(FrappeTestCase):
				fixture_module = SimpleNamespace(__file__=str(Path(directory) / "test_example.py"))

			class FileRecords(FrappeTestCase):
				fixture_module = EmptyFile.fixture_module

			Smoke.setUpClass()
			Explicit.setUpClass()
			Configured.setUpClass()
			Records.setUpClass()
			NoDocType.setUpClass()
			EmptyFile.setUpClass()
			path.write_text('[{"name": "Example"}]', encoding="utf-8")
			FileRecords.setUpClass()
			with self.assertRaisesRegex(RuntimeError, "fixture setup failed"):
				Failure.setUpClass()

		self.assertEqual(seen, [None, "District", "District", "District", None, None, "District", None])
		self.assertEqual(Smoke.doctype, "District")
		self.assertEqual(Explicit.doctype, "District")
		self.assertEqual(Configured.doctype, "District")
		self.assertEqual(Records.doctype, "District")
		self.assertIsNone(NoDocType.doctype)
		self.assertEqual(EmptyFile.doctype, "District")
		self.assertEqual(FileRecords.doctype, "District")
		self.assertEqual(Failure.doctype, "District")

	def test_parents_are_optional(self):
		governorate = self.governorate()
		district = self.district()
		subdistrict = self.subdistrict()
		village = self.village()
		self.assertFalse(governorate.country)
		self.assertFalse(district.governorate_name)
		self.assertFalse(subdistrict.directorate_name)
		self.assertFalse(village.sub_district)

	def test_known_chain_and_ancestors(self):
		country = self.country()
		governorate = self.governorate(country=country.name)
		district = self.district(governorate_name=governorate.name)
		subdistrict = self.subdistrict(directorate_name=district.name)
		village = self.village(sub_district=subdistrict.name)
		self.assertEqual(service.ancestors("village", village.name), {
			"country": country.name, "governorate": governorate.name, "district": district.name,
			"sub_district": subdistrict.name, "village": village.name,
		})

	def test_parent_filter_and_pagination(self):
		first, second = self.governorate("G1"), self.governorate("G2")
		district = self.district("D1", governorate_name=first.name)
		self.district("D2", governorate_name=second.name)
		rows = service.search("district", parent=first.name, query=self.token)
		self.assertEqual([row["name"] for row in rows], [district.name])
		self.assertEqual(len(service.search("district", query=self.token, page_length=1)), 1)
		self.assertEqual(len(service.search("district", query=self.token, start=1, page_length=1)), 1)

	def test_arabic_english_code_and_partial_search(self):
		governorate = self.governorate()
		district = self.district(governorate_name=governorate.name, name_ar=f"حي-{self.token}", name_en=f"North-{self.token}", administrative_code=f"GEO-{self.token}")
		for query in (f"حي-{self.token}", f"North-{self.token}", f"GEO-{self.token}"):
			with self.subTest(query=query):
				self.assertIn(district.name, [row["name"] for row in service.search("district", query=query)])

	def test_filters_json_alias_and_frappe_shapes(self):
		governorate = self.governorate()
		district = self.district(governorate_name=governorate.name)
		for filters in (
			{"governorate": governorate.name},
			[["governorate_name", "=", governorate.name]],
			[["District", "governorate_name", "=", governorate.name]],
			[["District", "governorate_name", "=", governorate.name, 0]],
			frappe.as_json({"governorate_name": governorate.name}),
		):
			with self.subTest(filters=filters):
				self.assertIn(district.name, [row["name"] for row in service.search("district", query=self.token, filters=filters)])

	def test_invalid_filters_and_parent_are_rejected(self):
		with self.assertRaises(frappe.ValidationError):
			service.search("district", filters={"unknown": "value"})
		with self.assertRaises(frappe.ValidationError):
			service.search("district", parent="missing-geographic-parent")
		with self.assertRaises(frappe.ValidationError):
			service.search("district", parent_level="country", parent="Yemen")

	def test_standard_link_search_adapter(self):
		governorate = self.governorate()
		district = self.district(governorate_name=governorate.name, administrative_code=f"LNK-{self.token}")
		rows = service.standard_search("District", self.token, "name", 0, 20, {"governorate_name": governorate.name})
		self.assertIn(district.name, [row[0] for row in rows])
		rows = service.standard_search("District", self.token, "name", 0, 20, {}, as_dict="1")
		self.assertIn(district.name, [row["value"] for row in rows])

	def test_normalized_code_duplicate_is_rejected(self):
		code = f"CODE-{self.token}"
		self.district("D1", administrative_code=code)
		with self.assertRaises(frappe.DuplicateEntryError):
			self.district("D2", administrative_code=code.lower())

	def test_scoped_title_allows_other_parents(self):
		first, second = self.district("D1"), self.district("D2")
		title = f"Geo {self.token} repeated"
		self.create("Sub-district", insulation=title, directorate_name=first.name)
		self.create("Sub-district", insulation=title, directorate_name=second.name)
		with self.assertRaises(frappe.DuplicateEntryError):
			self.create("Sub-district", insulation=title.upper(), directorate_name=first.name)

	def test_global_title_normalization(self):
		self.create("Governorate", governorate_name=f"أحمد-{self.token}")
		with self.assertRaises(frappe.DuplicateEntryError):
			self.create("Governorate", governorate_name=f"احمد-{self.token}")

	def test_historical_duplicate_allows_unrelated_edit(self):
		district = self.district()
		title = f"Geo {self.token} duplicate"
		first = self.create("Sub-district", insulation=title, directorate_name=district.name)
		second = self.create("Sub-district", insulation=f"Geo {self.token} second", directorate_name=district.name)
		frappe.db.set_value("Sub-district", second.name, "insulation", title, update_modified=False)
		second.reload()
		second.name_en = f"Historical {self.token}"
		second.save(ignore_permissions=True)
		self.assertEqual(first.insulation, second.insulation)

	def test_historical_governorate_is_preserved(self):
		district = self.district()
		subdistrict = self.subdistrict(directorate_name=district.name, governorate_name=f"Historical {self.token}")
		self.assertEqual(subdistrict.governorate_name, f"Historical {self.token}")
		self.assertEqual(service.ancestors("sub_district", subdistrict.name)["governorate"], None)

	def test_country_search_uses_core_data(self):
		country = self.country()
		rows = service.search("country", query="Yemen")
		self.assertIn(country.name, [row["name"] for row in rows])
		self.assertEqual(rows[0]["doctype"], "Country")
		self.assertNotIn("Country", frappe.get_hooks("standard_queries", app_name="evaluation"))

	def test_permissions_are_checked_on_search(self):
		frappe.set_user("Guest")
		try:
			with self.assertRaises(frappe.PermissionError):
				service.search("district")
		finally:
			frappe.set_user("Administrator")

	def test_record_cache_invalidates_after_parent_change(self):
		first, second = self.governorate("G1"), self.governorate("G2")
		district = self.district(governorate_name=first.name)
		self.assertEqual(service.get_record("district", district.name)["governorate_name"], first.name)
		district.governorate_name = second.name
		district.save(ignore_permissions=True)
		self.assertEqual(service.get_record("district", district.name)["governorate_name"], second.name)

	def test_migration_preflight_refuses_coexistence(self):
		states = [
			{"old": "Governorate Directorate", "new": "District", "old_definition": True, "new_definition": True, "old_table": True, "new_table": True},
			{"old": "Insulation", "new": "Sub-district", "old_definition": False, "new_definition": False, "old_table": False, "new_table": False},
		]
		with (
			patch.object(migration, "_state", side_effect=states),
			patch.object(migration, "_exists", return_value=False),
			patch.object(migration, "_module", return_value=frappe._dict(module="Reconnaissance", custom=0)),
			patch.object(frappe.db, "exists", return_value=False),
		):
			result = migration.inspect()
		self.assertTrue(any("Both Governorate Directorate and District DocType definitions" in item for item in result["conflicts"]))
		self.assertTrue(any("physical tables" in item for item in result["conflicts"]))
		states = [
			{"old": "Governorate Directorate", "new": "District", "old_definition": False, "new_definition": False, "old_table": False, "new_table": True},
			{"old": "Insulation", "new": "Sub-district", "old_definition": False, "new_definition": False, "old_table": False, "new_table": False},
		]
		with (
			patch.object(migration, "_state", side_effect=states),
			patch.object(migration, "_exists", return_value=False),
			patch.object(frappe.db, "exists", return_value=False),
		):
			result = migration.inspect()
		self.assertTrue(any("District physical table remains without its definition" in item for item in result["conflicts"]))

	def test_migration_audit_is_aggregate_only(self):
		result = migration.audit()
		self.assertIn("preflight", result)
		self.assertIn("levels", result)
		self.assertIn("Governorate Directorate", result["references"])
		self.assertIn("Insulation", result["references"])
		self.assertNotIn(self.token, frappe.as_json(result))
