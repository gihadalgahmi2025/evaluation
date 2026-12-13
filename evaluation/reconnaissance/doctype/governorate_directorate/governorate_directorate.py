# Copyright (c) 2026, Aljahmi and contributors
# For license information, please see license.txt
"""Compatibility import for sites being migrated from Governorate Directorate."""

from evaluation.geographic_management.doctype.district.district import District

GovernorateDirectorate = District

__all__ = ["GovernorateDirectorate"]
