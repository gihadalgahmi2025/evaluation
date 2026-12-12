# Copyright (c) 2026, Aljahmi and contributors
# For license information, please see license.txt
from evaluation.evaluation.mixins import MasterRecord, TreeMixin


class TargetCategory(TreeMixin, MasterRecord):
	"""Controller for Target Category."""

	title_field = "category_name"
