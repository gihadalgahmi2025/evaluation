# Copyright (c) 2026, Aljahmi and contributors
# For license information, please see license.txt
"""Intel Source Reliability - Script Report controller.

The desk only sends filters the user actually sets, so this report runs
through :func:`evaluation.report_builder.execute_report`, which fills every
declared filter with ``None`` before executing the SQL.  That keeps the
``(%(key)s IS NULL OR ...)`` clauses in the query valid when a filter is
left unset, and restricts the rows to the user's Evaluation Units (the same
row-level scope the list views use).
"""

from __future__ import annotations

from evaluation.report_builder import execute_report


def execute(filters=None):
	return execute_report("Intel Source Reliability", filters)
