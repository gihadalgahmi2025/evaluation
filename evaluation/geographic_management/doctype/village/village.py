# Copyright (c) 2026, Aljahmi and contributors
# For license information, please see license.txt
from evaluation.geographic_management.controller import GeographicRecord


class Village(GeographicRecord):
	"""Civil village reference record."""

	title_field = "village_name"
