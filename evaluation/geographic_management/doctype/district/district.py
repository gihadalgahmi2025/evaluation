# Copyright (c) 2026, Aljahmi and contributors
# For license information, please see license.txt
from evaluation.geographic_management.controller import GeographicRecord


class District(GeographicRecord):
	"""Civil district; legacy technical name was Governorate Directorate."""

	title_field = "directorate_name"
