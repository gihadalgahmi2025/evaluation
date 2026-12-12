# Copyright (c) 2026, Aljahmi and contributors
# For license information, please see license.txt
"""ربط الأنشطة بترتيب القوات (Force Arrangement) وتحديث المؤشرات بعد الاعتماد."""
from __future__ import annotations

import frappe
from evaluation.activity_processing_engine.audit_trail import log_change
from frappe import _


def suggest_unit_links(activity_name: str, observed_force: str = None,
                       governorate: str = None, context: str = "") -> list:
    """
    يقترح تشكيلات عسكرية محتملة من النشاط للعرض على المستخدم للمراجعة.
    يُعيد قائمة بالمرشحين مع درجات التشابه.
    """
    from evaluation.activity_processing_engine.entity_matcher import match_unit

    query = observed_force or ""
    if governorate:
        query = f"{governorate} {query}".strip()
    if not query:
        return []
    return match_unit(query, limit=5, threshold=0.45)


def link_activity_to_unit(activity_name: str, force_arrangement: str,
                          relationship: str = "observed",
                          notes: str = None, changed_by: str = None):
    """يربط نشاط يومي بتشكيل عسكري بعد اعتماد المستخدم.

    The activity is usually submitted, so nothing is written on it except a
    comment; the unit pointer is only moved forward (never to an older
    observation).
    """
    frappe.db.savepoint("link_activity_unit")
    try:
        activity = frappe.db.get_value("Daily Activities", activity_name, ["name", "date"], as_dict=True)
        if not activity or not frappe.db.exists("Force Arrangement", force_arrangement):
            return False
        frappe.get_doc("Daily Activities", activity_name).add_comment(
            "Info", _("Linked to unit {0} ({1}). {2}").format(force_arrangement, relationship, notes or "")
        )

        # تحديث مؤشر التشكيل
        observed_on = activity.date or frappe.utils.now_datetime()
        last = frappe.db.get_value("Force Arrangement", force_arrangement, "last_observed")
        if not last or frappe.utils.get_datetime(observed_on) >= frappe.utils.get_datetime(last):
            frappe.db.set_value(
                "Force Arrangement",
                force_arrangement,
                {"last_daily_activity": activity_name, "last_observed": observed_on},
                update_modified=False,
            )

        log_change(
            entity_type="Force Arrangement",
            entity_name=force_arrangement,
            action="linked_activity",
            source_activity=activity_name,
            new_value=relationship,
            changed_by=changed_by or frappe.session.user,
            notes=notes or _("Activity {0} linked to the formation").format(activity_name),
        )
        return True
    except Exception:
        frappe.db.rollback(save_point="link_activity_unit")
        frappe.log_error(title=f"Could not link {activity_name} to {force_arrangement}")
        return False
