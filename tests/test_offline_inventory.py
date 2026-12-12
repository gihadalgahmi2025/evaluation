"""Offline checks; these do not replace a Frappe/Bench test run."""
import ast
import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("source_inventory", ROOT / "tools/source_inventory.py")
INVENTORY = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(INVENTORY)


class TestSourceInventory(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inventory = INVENTORY.generate()

    def test_all_metadata_matches_source(self):
        expected = sorted(p.relative_to(ROOT).as_posix() for p in (ROOT / "evaluation").rglob("*.json"))
        self.assertEqual(expected, [item["path"] for item in self.inventory["metadata"]])
        for item in self.inventory["metadata"]:
            self.assertEqual(item["definition"], json.loads((ROOT / item["path"]).read_text(encoding="utf-8")))

    def test_every_doctype_indexed_once_with_complete_fields(self):
        definitions = [entry for entry in self.inventory["metadata"]
                       if isinstance(entry["definition"], dict) and entry["definition"].get("doctype") == "DocType"]
        self.assertEqual(len(definitions), len(self.inventory["doctype_index"]))
        self.assertEqual({entry["path"] for entry in definitions},
                         {entry["metadata_path"] for entry in self.inventory["doctype_index"]})
        self.assertEqual(len(definitions), len({entry["definition"]["name"] for entry in definitions}))
        self.assertTrue(all(isinstance(entry["definition"].get("fields", []), list) for entry in definitions))

    def test_static_workflows_and_roles(self):
        self.assertEqual(len(self.inventory["workflows"]), 6)
        self.assertEqual(len(self.inventory["roles"]), 7)
        self.assertTrue(all(w["states"] and w["transitions"] for w in self.inventory["workflows"]))

    def test_committed_inventory_is_current(self):
        committed = json.loads((ROOT / "docs/source-inventory.json").read_text(encoding="utf-8"))
        self.assertEqual(self.inventory, committed)

    def test_extractor_rejects_arbitrary_function_calls(self):
        with self.assertRaises(ValueError):
            INVENTORY.static_value(ast.parse("dangerous()", mode="eval").body)


class TestLegacyCleanupGuard(unittest.TestCase):
    def test_cleanup_refuses_without_accessing_registry_or_database(self):
        source = (ROOT / "evaluation/demo_data.py").read_text(encoding="utf-8")
        tree = ast.parse(source)
        fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "delete_demo_data")
        # Test the actual function body without importing Frappe or touching a site.
        module = ast.Module(body=[fn], type_ignores=[])
        namespace = {}
        exec(compile(module, "evaluation/demo_data.py", "exec"), namespace)
        with self.assertRaisesRegex(RuntimeError, "cleanup is disabled"):
            namespace["delete_demo_data"]()


if __name__ == "__main__":
    unittest.main()
