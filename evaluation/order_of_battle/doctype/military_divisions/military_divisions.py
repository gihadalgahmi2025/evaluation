# Copyright (c) 2026, Aljahmi and contributors
# For license information, please see license.txt
from evaluation.evaluation.mixins import MasterRecord, TreeMixin


class MilitaryDivisions(TreeMixin, MasterRecord):
	"""Controller for Military Divisions."""

	title_field = "military_divisions_name"
