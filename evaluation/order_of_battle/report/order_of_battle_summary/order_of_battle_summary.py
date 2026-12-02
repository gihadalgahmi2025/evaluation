# Copyright (c) 2026, Aljahmi and contributors
# For license information, please see license.txt
"""Order of Battle Summary - Script Report controller.

The desk only sends filters the user actually sets, so this report runs
through :func:`evaluation.report_builder.execute_report`, which fills every
declared filter with ``None`` before executing the SQL.  That keeps the
``(%(key)s IS NULL OR ...)`` clauses in the query valid when a filter is
left unset.
"""

from __future__ import annotations

import frappe

from evaluation.report_builder import execute_report


def execute(filters):
	return execute_report("Order of Battle Summary", filters)
