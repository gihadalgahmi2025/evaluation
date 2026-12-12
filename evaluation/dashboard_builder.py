# Copyright (c) 2026, Aljahmi and contributors
# For license information, please see license.txt
"""Backwards compatible facade over :mod:`evaluation.workspace_builder`.

The dashboards, charts and number cards are shipped as JSON files; this module
keeps the old import path working.
"""

from evaluation.workspace_builder import (
	build_charts_and_cards,
	build_dashboards,
	build_number_cards,
	build_workspaces,
)

__all__ = [
	"build_charts_and_cards",
	"build_dashboards",
	"build_number_cards",
	"build_workspaces",
]
