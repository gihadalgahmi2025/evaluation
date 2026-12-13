# Copyright (c) 2026, Aljahmi and contributors
# For license information, please see license.txt
"""Shared controller for the four app-owned civil reference DocTypes."""

from __future__ import annotations

from evaluation.evaluation.mixins import MasterRecord
from evaluation.geographic_management.service import validate_document


class GeographicRecord(MasterRecord):
	"""Preserve MasterRecord behaviour while enforcing civil relationships."""

	def validate(self):
		super().validate()
		validate_document(self)
