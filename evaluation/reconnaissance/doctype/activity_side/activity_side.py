# Copyright (c) 2026, Aljahmi and contributors
# For license information, please see license.txt
from evaluation.evaluation.mixins import MasterRecord, TreeMixin


class ActivitySide(TreeMixin, MasterRecord):
	"""Controller for Activity Side."""

	title_field = "side_name"
