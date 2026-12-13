# Copyright (c) 2026, Aljahmi and contributors
# For license information, please see license.txt
"""Compatibility import for sites being migrated from Insulation."""

from evaluation.geographic_management.doctype.sub_district.sub_district import Subdistrict

Insulation = Subdistrict

__all__ = ["Insulation"]
