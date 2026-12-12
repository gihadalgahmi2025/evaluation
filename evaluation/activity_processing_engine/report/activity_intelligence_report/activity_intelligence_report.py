# Copyright (c) 2026, Aljahmi and contributors
# For license information, please see license.txt
"""Activity Intelligence Report controller."""
from __future__ import annotations

import frappe
from evaluation.report_builder import apply_scope
from frappe import _


def execute(filters=None):
    """إرجاع أعمدة التقرير وبيانات الاستخبارات التشغيلية."""
    columns = [
        {"label": _("Activity"), "fieldname": "activity", "fieldtype": "Link", "options": "Daily Activities", "width": 150},
        {"label": _("Date"), "fieldname": "date", "fieldtype": "Date", "width": 100},
        {"label": _("Formation"), "fieldname": "unit", "fieldtype": "Link", "options": "Force Arrangement", "width": 150},
        {"label": _("Extracted"), "fieldname": "extracted", "fieldtype": "Check", "width": 80},
        {"label": _("Entity Summary"), "fieldname": "summary", "fieldtype": "Small Text", "width": 300},
        {"label": _("Status"), "fieldname": "status", "fieldtype": "Data", "width": 100},
    ]

    values = {}
    conditions = apply_scope("{scope:da}", values)
    if filters:
        if filters.get("from_date"):
            conditions += " AND da.start_of_event >= %(from_date)s"
            values["from_date"] = filters["from_date"]
        if filters.get("to_date"):
            conditions += " AND da.start_of_event <= %(to_date)s"
            values["to_date"] = filters["to_date"]
        if filters.get("unit"):
            conditions += " AND da.military_division = %(unit)s"
            values["unit"] = filters["unit"]
        if filters.get("extracted") is not None:
            conditions += " AND da.entity_extraction_done = %(extracted)s"
            values["extracted"] = int(filters["extracted"])

    query = f"""
        SELECT
            da.name AS activity,
            da.start_of_event AS date,
            da.military_division AS unit,
            da.entity_extraction_done AS extracted,
            da.extraction_summary AS summary,
            da.workflow_state AS status
        FROM `tabDaily Activities` da
        WHERE {conditions}
        ORDER BY da.start_of_event DESC
        LIMIT 500
    """

    data = frappe.db.sql(query, values, as_dict=True)
    return columns, data
