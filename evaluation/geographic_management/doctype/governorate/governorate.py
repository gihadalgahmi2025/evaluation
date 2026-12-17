# Copyright (c) 2026, Aljahmi and contributors
# For license information, please see license.txt
from evaluation.geographic_management.controller import GeographicRecord


class Governorate(GeographicRecord):
	"""Governorate reference record; Country remains owned by Frappe."""

	title_field = "governorate_name"
