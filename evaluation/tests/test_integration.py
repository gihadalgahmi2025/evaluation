# Copyright (c) 2026, Aljahmi and contributors
# For license information, please see license.txt
"""End-to-end tests: Target lifecycle, Daily Activities fan-out, unit scoping.

These create real records, so they need a test site
(``bench --site <site> run-tests --app evaluation``).
"""

from __future__ import annotations

import frappe
from evaluation.targeting.doctype.target.target import CARVER_CRITERIA
from evaluation.tests.compat import FrappeTestCase
from frappe.utils import add_to_date, now_datetime, nowdate


def _unit(name: str) -> str:
	if not frappe.db.exists("Evaluation Unit", name):
		frappe.get_doc({"doctype": "Evaluation Unit", "unit_name": name}).insert(ignore_permissions=True)
	return name


def _force(name: str, unit: str) -> str:
	if not frappe.db.exists("Force Arrangement", name):
		frappe.get_doc(
			{"doctype": "Force Arrangement", "name_div": name, "evaluation_unit": unit}
		).insert(ignore_permissions=True)
	return name


def _side() -> str:
	if not frappe.db.exists("Activity Side", "Test Side"):
		frappe.get_doc({"doctype": "Activity Side", "side_name": "Test Side"}).insert(ignore_permissions=True)
	return "Test Side"


def _target(**values):
	doc = frappe.get_doc(
		{
			"doctype": "Target",
			"target_name": f"Test target {frappe.generate_hash(length=6)}",
			"evaluation_unit": _unit("Test Unit A"),
			**values,
		}
	)
	doc.insert(ignore_permissions=True)
	return doc


def _user(email: str, units: str | None = None, roles=("Evaluation User", "Evaluation Intel Officer")) -> str:
	# Frappe v17 uses random User IDs by default; v16 uses the email as ID.
	name = frappe.db.get_value("User", {"email": email}, "name")
	if name:
		user = frappe.get_doc("User", name)
	else:
		user = frappe.get_doc(
			{"doctype": "User", "email": email, "first_name": email.split("@")[0], "send_welcome_email": 0}
		)
		user.insert(ignore_permissions=True)
	user.add_roles(*roles)
	frappe.db.set_value("User", user.name, "evaluation_units", units)
	frappe.clear_cache(user=user.name)
	from evaluation.permissions import clear_scope_cache

	clear_scope_cache()
	return user.name


class TestTargetLifecycle(FrappeTestCase):
	def tearDown(self):
		frappe.set_user("Administrator")

	def test_carver_validation(self):
		with self.assertRaises(frappe.ValidationError):
			_target(carver_lines=[{"criterion": "Criticality", "score": 9}])
		with self.assertRaises(frappe.ValidationError):
			_target(
				carver_lines=[
					{"criterion": "Criticality", "score": 3},
					{"criterion": "Criticality", "score": 4},
				]
			)

	def test_priority_is_computed_on_save(self):
		doc = _target(
			confidence="High",
			source_reliability="A",
			carver_lines=[{"criterion": c, "score": 5} for c in CARVER_CRITERIA],
		)
		self.assertEqual(doc.priority_range, "Critical")
		self.assertGreaterEqual(doc.priority_score, 90)

	def test_tst_gets_validity_window(self):
		doc = _target(is_tst=1)
		self.assertTrue(doc.valid_until)
		self.assertIn(doc.priority_range, ("High", "Critical"))

	def test_validity_window_order(self):
		with self.assertRaises(frappe.ValidationError):
			_target(valid_from=now_datetime(), valid_until=add_to_date(now_datetime(), hours=-1))

	def test_status_log_and_review_rules(self):
		doc = _target()
		self.assertEqual(doc.workflow_state, "Draft")
		# leaving Draft requires category + type
		doc.workflow_state = "Validated"
		self.assertRaises(frappe.ValidationError, doc.save)
		doc.reload()

		category = frappe.get_all("Target Category", limit=1, pluck="name")
		ttype = frappe.get_all("Target Type", limit=1, pluck="name")
		if not (category and ttype):
			self.skipTest("seed data (Target Category / Target Type) missing")
		doc.update({"target_category": category[0], "target_type": ttype[0], "workflow_state": "Validated"})
		doc.save()
		self.assertEqual(doc.status_log[-1].from_status, "Draft")
		self.assertEqual(doc.status_log[-1].to_status, "Validated")

		# a No-Strike target is never approved
		doc.no_strike = 1
		doc.workflow_state = "Approved"
		self.assertRaises(frappe.ValidationError, doc.save)

	def test_expire_targets(self):
		from evaluation.targeting.doctype.target.target import expire_targets

		doc = _target(valid_from=add_to_date(now_datetime(), days=-2), valid_until=add_to_date(now_datetime(), days=-1))
		frappe.db.set_value("Target", doc.name, {"docstatus": 1, "workflow_state": "Approved"})
		expire_targets()
		doc.reload()
		self.assertEqual(doc.workflow_state, "Closed")
		self.assertEqual(doc.status_log[-1].to_status, "Closed")


class TestDailyActivitiesFanOut(FrappeTestCase):
	def _activity(self, **values):
		unit = _unit("Test Unit A")
		doc = frappe.get_doc(
			{
				"doctype": "Daily Activities",
				"activity_side": _side(),
				"evaluation_unit": unit,
				"military_division": _force("Test Brigade A", unit),
				"the_topic": f"Movement observed {frappe.generate_hash(length=6)}",
				"start_of_event": nowdate(),
				**values,
			}
		)
		doc.insert(ignore_permissions=True)
		return doc

	def _approve(self, doc):
		from frappe.model.workflow import apply_workflow

		self.assertEqual(doc.workflow_state, "Draft")
		for action, state in (("Submit for Review", "Pending Review"), ("Validate", "Validated"), ("Approve", "Approved")):
			doc = apply_workflow(doc, action)
			self.assertEqual(doc.workflow_state, state)
		self.assertEqual(doc.docstatus, 1)
		return doc

	def test_submit_creates_intel_and_target_once(self):
		doc = self._activity(generates_intel=1, generates_target=1)
		doc = self._approve(doc)
		doc.reload()
		self.assertTrue(doc.auto_intel_report)
		self.assertTrue(doc.linked_target)
		self.assertEqual(frappe.db.get_value("Target", doc.linked_target, "intel_source"), doc.auto_intel_report)
		self.assertEqual(frappe.db.count("Intel Report", {"source_daily_activity": doc.name}), 1)
		self.assertEqual(
			frappe.db.get_value("Force Arrangement", doc.military_division, "last_daily_activity"), doc.name
		)

		# a retried side effect must not duplicate anything
		from evaluation.reconnaissance.doctype.daily_activities.daily_activities import after_submit_activity

		after_submit_activity(doc)
		self.assertEqual(frappe.db.count("Intel Report", {"source_daily_activity": doc.name}), 1)
		self.assertEqual(frappe.db.count("Target", {"intel_source": doc.auto_intel_report}), 1)

	def test_cancel_reverts_side_effects(self):
		doc = self._activity(generates_intel=1, generates_target=1)
		doc = self._approve(doc)
		doc.reload()
		report, target = doc.auto_intel_report, doc.linked_target
		doc.cancel()
		self.assertFalse(frappe.db.exists("Intel Report", report))
		self.assertFalse(frappe.db.exists("Target", target))
		self.assertNotEqual(
			frappe.db.get_value("Force Arrangement", doc.military_division, "last_daily_activity"), doc.name
		)


class TestUnitScoping(FrappeTestCase):
	@classmethod
	def setUpClass(cls):
		super().setUpClass()
		frappe.set_user("Administrator")
		cls.unit_a, cls.unit_b = _unit("Test Unit A"), _unit("Test Unit B")
		cls.target_a = _target(evaluation_unit=cls.unit_a).name
		cls.target_b = _target(evaluation_unit=cls.unit_b).name
		cls.scoped = _user("scoped-a@example.com", cls.unit_a)
		cls.unassigned = _user("unassigned@example.com", None)

	def tearDown(self):
		frappe.set_user("Administrator")

	def test_scoped_user_sees_only_own_unit(self):
		self.assertEqual(frappe.db.get_value("User", self.scoped, "evaluation_units"), self.unit_a)
		frappe.set_user(self.scoped)
		names = frappe.get_list("Target", pluck="name", limit_page_length=0)
		self.assertIn(self.target_a, names)
		self.assertNotIn(self.target_b, names)
		self.assertTrue(frappe.has_permission("Target", "read", self.target_a))
		self.assertFalse(frappe.has_permission("Target", "read", self.target_b))

	def test_unassigned_user_sees_nothing(self):
		frappe.set_user(self.unassigned)
		self.assertEqual(frappe.get_list("Target", pluck="name", limit_page_length=0), [])

	def test_scoped_user_can_create_in_own_unit_only(self):
		frappe.set_user(self.scoped)
		self.assertTrue(frappe.has_permission("Target", "create"))
		doc = frappe.get_doc({"doctype": "Target", "target_name": "scoped", "evaluation_unit": self.unit_b})
		self.assertRaises(frappe.PermissionError, doc.insert)

	def test_manager_is_unrestricted(self):
		from evaluation.permissions import has_unit_access

		frappe.set_user("Administrator")
		names = frappe.get_list("Target", pluck="name", limit_page_length=0)
		self.assertIn(self.target_a, names)
		self.assertIn(self.target_b, names)
		# has_permission hooks must return a real bool - None denies access in Frappe
		self.assertIs(has_unit_access(frappe.get_doc("Target", self.target_b)), True)

	def test_dashboard_counts_respect_scope(self):
		from evaluation.utils import get_dashboard_stats

		frappe.set_user(self.scoped)
		scoped_total = get_dashboard_stats()["targets"]
		frappe.set_user("Administrator")
		self.assertLess(scoped_total, get_dashboard_stats()["targets"])


class TestUnitTree(FrappeTestCase):
	"""Nested-set maintenance and parent-unit scope inheritance."""

	@classmethod
	def setUpClass(cls):
		super().setUpClass()
		frappe.set_user("Administrator")
		cls.parent = _unit("Test Parent Unit")
		for child in ("Test Child Unit 1", "Test Child Unit 2"):
			if not frappe.db.exists("Evaluation Unit", child):
				frappe.get_doc(
					{"doctype": "Evaluation Unit", "unit_name": child, "parent_evaluation_unit": cls.parent}
				).insert(ignore_permissions=True)
		cls.child_target = _target(evaluation_unit="Test Child Unit 1").name
		cls.outside_target = _target(evaluation_unit=_unit("Test Unit B")).name
		cls.parent_user = _user("parent-scope@example.com", cls.parent)

	def tearDown(self):
		frappe.set_user("Administrator")

	def test_nested_set_is_maintained(self):
		lft, rgt = frappe.db.get_value("Evaluation Unit", self.parent, ["lft", "rgt"])
		self.assertGreater(lft, 0)
		self.assertGreater(rgt, lft)
		child_lft = frappe.db.get_value("Evaluation Unit", "Test Child Unit 1", "lft")
		self.assertTrue(lft < child_lft < rgt)

	def test_parent_is_flagged_as_group(self):
		self.assertEqual(frappe.db.get_value("Evaluation Unit", self.parent, "is_group"), 1)

	def test_descendants_and_ancestors(self):
		from evaluation.utils import get_ancestors, get_descendants

		self.assertEqual(
			sorted(get_descendants("Evaluation Unit", self.parent)), ["Test Child Unit 1", "Test Child Unit 2"]
		)
		self.assertIn(self.parent, get_ancestors("Evaluation Unit", "Test Child Unit 2"))

	def test_parent_unit_user_sees_child_unit_records(self):
		from evaluation.permissions import get_user_units

		self.assertIn("Test Child Unit 1", get_user_units(self.parent_user))
		frappe.set_user(self.parent_user)
		names = frappe.get_list("Target", pluck="name", limit_page_length=0)
		self.assertIn(self.child_target, names)
		self.assertNotIn(self.outside_target, names)

	def test_scoped_report_rows(self):
		from frappe.desk.query_report import run

		def total_targets():
			res = run("Target Priority Board", filters={}, ignore_prepared_report=True)
			return sum(int(row.get("targets") or 0) for row in res["result"])

		frappe.set_user(self.parent_user)
		visible = frappe.db.count("Target", {"evaluation_unit": ("in", ["Test Child Unit 1", "Test Child Unit 2", self.parent])})
		scoped_total = total_targets()
		frappe.set_user("Administrator")
		self.assertEqual(scoped_total, visible)
		self.assertLess(scoped_total, total_targets())

	def test_unit_with_children_cannot_be_deleted(self):
		self.assertRaises(frappe.ValidationError, frappe.delete_doc, "Evaluation Unit", self.parent)


class TestDemoData(FrappeTestCase):
	def test_registry_survives_process_and_delete_cleans_up(self):
		from evaluation import demo_data

		saved = frappe.db.get_default(demo_data.REGISTRY_KEY)  # demo data loaded on this site
		self.addCleanup(lambda: (frappe.db.set_default(demo_data.REGISTRY_KEY, saved), frappe.db.commit()))
		demo_data.CREATED.clear()
		frappe.db.set_default(demo_data.REGISTRY_KEY, None)
		side = frappe.get_doc(
			{"doctype": "Activity Side", "side_name": f"Demo side {frappe.generate_hash(length=6)}"}
		).insert(ignore_permissions=True)
		demo_data._record("Activity Side", side.name)
		demo_data._save_registry()
		demo_data.CREATED.clear()  # simulate a new request / bench process
		self.assertEqual(demo_data._load_registry(), [["Activity Side", side.name]])
		result = demo_data.delete_demo_data()
		self.assertEqual(result["failed"], [])
		self.assertFalse(frappe.db.exists("Activity Side", side.name))
		self.assertEqual(demo_data._load_registry(), [])


class TestHooks(FrappeTestCase):
	def test_every_hook_path_resolves(self):
		import evaluation.hooks as hooks

		paths = []

		def walk(value):
			if isinstance(value, str):
				paths.append(value)
			elif isinstance(value, dict):
				for v in value.values():
					walk(v)
			elif isinstance(value, (list, tuple)):
				for v in value:
					walk(v)

		for key in ("doc_events", "scheduler_events", "permission_query_conditions", "has_permission"):
			walk(getattr(hooks, key, {}))
		for path in paths:
			frappe.get_attr(path)  # raises when broken

	def test_scoped_doctypes_in_sync(self):
		import evaluation.hooks as hooks
		from evaluation.permissions import SCOPED_DOCTYPES

		self.assertEqual(set(hooks._SCOPED_DOCTYPES), set(SCOPED_DOCTYPES))
		for doctype in SCOPED_DOCTYPES:
			self.assertTrue(frappe.get_meta(doctype).has_field("evaluation_unit"), doctype)

	def test_common_rules_ignore_other_apps(self):
		from evaluation.utils import validate_common_rules

		todo = frappe.get_doc({"doctype": "ToDo", "description": "  keep my spaces  "})
		validate_common_rules(todo)
		self.assertEqual(todo.description, "  keep my spaces  ")
