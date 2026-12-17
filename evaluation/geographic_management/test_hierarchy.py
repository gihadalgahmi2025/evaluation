# Copyright (c) 2026, Aljahmi and contributors
# For license information, please see license.txt
"""Pure hierarchy tests; run without Frappe or a database."""

import copy
import unittest

from evaluation.geographic_management.hierarchy import (
	LEVEL_ORDER,
	HierarchyError,
	collect_ancestors,
	get_level,
	level_key,
	normalize_code,
	normalize_name,
	normalize_selection,
	pagination,
	resolve_selection,
	search_terms,
	validate_selection,
)

RECORDS = {
	"country": {
		"YE": {"name": "YE", "country_name": "Yemen", "code": "YE"},
		"SA": {"name": "SA", "country_name": "Saudi Arabia", "code": "SA"},
	},
	"governorate": {
		"G1": {"name": "G1", "country": "YE"},
		"G2": {"name": "G2", "country": "SA"},
		"G0": {"name": "G0", "country": None},
	},
	"district": {
		"D1": {"name": "D1", "governorate_name": "G1"},
		"D2": {"name": "D2", "governorate_name": "G2"},
		"D0": {"name": "D0", "governorate_name": None},
		"D-missing": {"name": "D-missing", "governorate_name": "missing"},
	},
	"sub_district": {
		"S1": {"name": "S1", "directorate_name": "D1", "governorate_name": "G1"},
		"S2": {"name": "S2", "directorate_name": "D2", "governorate_name": "G2"},
		"S0": {"name": "S0", "directorate_name": "D0", "governorate_name": "G1"},
		"S-unknown": {"name": "S-unknown", "directorate_name": None, "governorate_name": None},
		"S-historical": {"name": "S-historical", "directorate_name": None, "governorate_name": "G1"},
		"S-dangling": {"name": "S-dangling", "directorate_name": "missing", "governorate_name": "G2"},
	},
	"village": {
		"V1": {"name": "V1", "sub_district": "S1"},
		"V2": {"name": "V2", "sub_district": "S2"},
		"V0": {"name": "V0", "sub_district": "S0"},
		"V-unknown": {"name": "V-unknown", "sub_district": None},
	},
}


def load(level, name):
	return RECORDS[level].get(name)


class TestGeographicHierarchy(unittest.TestCase):
	def test_level_names_and_legacy_aliases(self):
		self.assertEqual(level_key("Governorate Directorate"), "district")
		self.assertEqual(level_key("Insulation"), "sub_district")
		self.assertEqual(level_key("Sub-district"), "sub_district")
		self.assertEqual(level_key("subdistrict"), "sub_district")
		self.assertEqual(get_level("district").legacy_doctype, "Governorate Directorate")
		with self.assertRaises(HierarchyError):
			level_key("Geolocation")

	def test_country_is_core_and_has_no_parent(self):
		country = get_level("country")
		self.assertEqual((country.doctype, country.parent, country.code_field), ("Country", None, "code"))
		self.assertNotIn("name_ar", country.fields)

	def test_normalizes_names_without_changing_record_names(self):
		self.assertEqual(normalize_name("  أَحْمَد   علي  "), "احمد علي")
		self.assertEqual(normalize_name("  North   DISTRICT "), "north district")
		self.assertEqual(normalize_code("  Ab-01  "), "ab-01")
		self.assertEqual(normalize_code(None), "")

	def test_selection_shape_and_duplicate_aliases(self):
		self.assertEqual(normalize_selection({"district": " D1 ", "village": ""})["district"], "D1")
		self.assertEqual(tuple(normalize_selection()), LEVEL_ORDER)
		with self.assertRaises(HierarchyError):
			normalize_selection({"sub_district": "S1", "insulation": "S1"})
		with self.assertRaises(HierarchyError):
			normalize_selection(["G1"])

	def test_selection_rejects_non_names(self):
		for value in (1, True, {}, [], "x" * 141):
			with self.subTest(value=value), self.assertRaises(HierarchyError):
				normalize_selection({"district": value})

	def test_ancestors_complete_known_chain(self):
		self.assertEqual(
			collect_ancestors("village", "V1", load),
			{"country": "YE", "governorate": "G1", "district": "D1", "sub_district": "S1", "village": "V1"},
		)

	def test_missing_parents_are_not_invented(self):
		self.assertEqual(
			collect_ancestors("village", "V-unknown", load),
			{"country": None, "governorate": None, "district": None, "sub_district": None, "village": "V-unknown"},
		)
		self.assertEqual(collect_ancestors("district", "D0", load)["governorate"], None)

	def test_historical_governorate_fallback(self):
		result = collect_ancestors("sub_district", "S0", load)
		self.assertEqual((result["district"], result["governorate"], result["country"]), ("D0", "G1", "YE"))
		self.assertEqual(collect_ancestors("sub_district", "S-historical", load)["governorate"], "G1")

	def test_real_district_governorate_wins(self):
		def fallback_loader(level, name):
			if level == "sub_district" and name == "S1":
				return {"name": "S1", "directorate_name": "D1", "governorate_name": "G2"}
			return load(level, name)

		self.assertEqual(collect_ancestors("sub_district", "S1", fallback_loader)["governorate"], "G1")

	def test_dangling_parent_stops_chain_and_fallback_must_exist(self):
		self.assertEqual(collect_ancestors("district", "D-missing", load)["governorate"], None)
		self.assertEqual(collect_ancestors("sub_district", "S-dangling", load)["governorate"], "G2")
		def missing_fallback(level, name):
			if level == "sub_district":
				return {"name": name, "directorate_name": None, "governorate_name": "missing"}
			return load(level, name)
		self.assertIsNone(collect_ancestors("sub_district", "S-historical", missing_fallback)["governorate"])

	def test_unknown_requested_record_is_rejected(self):
		with self.assertRaises(HierarchyError):
			collect_ancestors("district", "missing", load)

	def test_changed_higher_level_clears_only_known_conflicts(self):
		selection = {"country": "YE", "governorate": "G1", "district": "D2", "sub_district": "S-unknown", "village": "V-unknown"}
		result = resolve_selection(selection, "governorate", load)
		self.assertIsNone(result["selection"]["district"])
		self.assertEqual(result["selection"]["sub_district"], "S-unknown")
		self.assertEqual(result["selection"]["village"], "V-unknown")
		self.assertEqual(result["cleared"], ["district"])

	def test_explicit_clear_preserves_unknown_descendants(self):
		result = resolve_selection({"district": None, "sub_district": "S1", "village": "V-unknown"}, "district", load)
		self.assertIsNone(result["selection"]["sub_district"])
		self.assertEqual(result["selection"]["village"], "V-unknown")
		self.assertEqual(result["cleared"], ["sub_district"])

	def test_changed_lower_level_fills_known_ancestors(self):
		result = resolve_selection({"district": "D2", "sub_district": "S1"}, "sub_district", load)
		self.assertEqual(result["selection"]["district"], "D1")
		self.assertEqual(result["selection"]["governorate"], "G1")
		self.assertEqual(result["selection"]["country"], "YE")

	def test_deepest_selection_is_authoritative_without_changed(self):
		result = resolve_selection({"country": "SA", "governorate": "G2", "district": "D2", "village": "V1"}, loader=load)
		self.assertEqual(result["selection"]["district"], "D1")
		self.assertEqual(result["selection"]["governorate"], "G1")
		self.assertEqual(result["selection"]["country"], "YE")

	def test_known_contradictions_are_rejected(self):
		with self.assertRaises(HierarchyError):
			validate_selection({"governorate": "G2", "district": "D1"}, load)

	def test_unknown_links_are_valid(self):
		self.assertTrue(validate_selection({"governorate": "G2", "district": "D0"}, load))
		self.assertTrue(validate_selection({"country": "YE", "village": "V-unknown"}, load))

	def test_resolution_does_not_mutate_input(self):
		selection = {"district": "D1", "village": "V2"}
		original = copy.deepcopy(selection)
		resolve_selection(selection, "district", load)
		self.assertEqual(selection, original)

	def test_literal_partial_search_terms(self):
		self.assertEqual(search_terms("  أَحْمَد  "), ["أَحْمَد", "احمد"])
		self.assertEqual(search_terms("%_"), ["%_"])
		self.assertEqual(search_terms(None), [])
		with self.assertRaises(HierarchyError):
			search_terms(1)
		with self.assertRaises(HierarchyError):
			search_terms("x" * 141)

	def test_pagination_is_bounded_and_strict(self):
		self.assertEqual(pagination("2", "1000"), (2, 100))
		self.assertEqual(pagination(None, ""), (0, 20))
		for start, length in ((-1, 20), (0, 0), (True, 20), (1.5, 20), (0, False), (0, "bad")):
			with self.subTest(start=start, length=length), self.assertRaises(HierarchyError):
				pagination(start, length)


if __name__ == "__main__":
	unittest.main()
