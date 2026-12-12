"""Pure offline tests for the limited source metadata checker."""
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("check_source_metadata", ROOT / "tools/check_source_metadata.py")
CHECKS = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CHECKS)


class TestTranslations(unittest.TestCase):
    def test_valid_context_and_tokens(self):
        rows = [["Hello {0}", "مرحباً {0}"], ["Hello {0}", "أهلاً {0}", "greeting"]]
        self.assertEqual(CHECKS.check_translation(rows), [])

    def test_reports_malformed_and_duplicate_rows_and_token_mismatch(self):
        rows = [["a"], ["", "b"], ["same", "نفس"], ["same", "مثل"], ["Hi {0}", "أهلاً"]]
        errors = CHECKS.check_translation(rows)
        self.assertEqual(len(errors), 4)
        self.assertTrue(any("duplicate" in e for e in errors))
        self.assertTrue(any("mismatch" in e for e in errors))


class TestReferences(unittest.TestCase):
    def test_valid_table_and_dynamic_link(self):
        definitions = [("parent", {"name": "Parent", "fields": [
            {"fieldname": "rows", "fieldtype": "Table", "options": "Child"},
            {"fieldname": "type", "fieldtype": "Link", "options": "DocType"},
            {"fieldname": "reference", "fieldtype": "Dynamic Link", "options": "type"},
        ]}), ("child", {"name": "Child", "istable": 1})]
        self.assertEqual(CHECKS.check_doctype_references(definitions), [])

    def test_missing_targets_and_wrong_table_kind(self):
        definitions = [("p", {"name": "Parent", "fields": [
            {"fieldname": "one", "fieldtype": "Table", "options": "Missing"},
            {"fieldname": "two", "fieldtype": "Table", "options": "Parent"},
            {"fieldname": "three", "fieldtype": "Dynamic Link", "options": "unknown"},
        ]})]
        self.assertEqual(len(CHECKS.check_doctype_references(definitions)), 3)

    def test_duplicate_names_rejected(self):
        self.assertTrue(CHECKS.check_doctype_references([("one", {"name": "X"}), ("two", {"name": "X"})]))


if __name__ == "__main__":
    unittest.main()
