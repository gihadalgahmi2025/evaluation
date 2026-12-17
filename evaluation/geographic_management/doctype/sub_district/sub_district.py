# Copyright (c) 2026, Aljahmi and contributors
# For license information, please see license.txt
from evaluation.geographic_management.controller import GeographicRecord


class Subdistrict(GeographicRecord):
	"""Civil sub-district; legacy technical name was Insulation."""

	title_field = "insulation"


# Convenience for Python callers; Frappe resolves the hyphen-free class name.
SubDistrict = Subdistrict
