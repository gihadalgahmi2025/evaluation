# Copyright (c) 2026, Aljahmi and contributors
# For license information, please see license.txt
"""سجل التدقيق غير القابل للتلاعب لكل عملية تكامل بين الأنشطة والسجلات المركزية."""
from __future__ import annotations

import frappe


def log_change(
    entity_type: str,
    entity_name: str,
    action: str,
    source_activity: str = None,
    source_doctype: str = None,
    source_name: str = None,
    old_value: str = None,
    new_value: str = None,
    changed_by: str = None,
    decision: str = None,
    notes: str = None,
):
    """تسجيل حدث تغيير في سجل التدقيق.

    Never commits and never rolls back the caller's transaction: the log row is
    written inside a savepoint so a logging failure cannot undo the business
    change it describes (or vice versa).
    """
    frappe.db.savepoint("evaluation_audit_log")
    try:
        doc = frappe.get_doc({
            "doctype": "Data Change Log",
            "entity_type": entity_type,
            "entity_name": entity_name,
            "action": action,
            "source_activity": source_activity,
            "source_doctype": source_doctype,
            "source_name": source_name,
            "old_value": old_value,
            "new_value": new_value,
            "changed_by": changed_by or frappe.session.user,
            "decision": decision,
            "notes": notes,
            "timestamp": frappe.utils.now(),
        })
        doc.insert(ignore_permissions=True)
        return doc.name
    except Exception:
        # لا نوقف العملية الأصلية إذا فشل التسجيل - نتراجع عن سطر السجل فقط
        frappe.db.rollback(save_point="evaluation_audit_log")
        frappe.log_error(title=f"Audit log failed: {entity_type} {entity_name}")
        return None
