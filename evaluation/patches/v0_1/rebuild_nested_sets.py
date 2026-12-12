# Copyright (c) 2026, Aljahmi and contributors
# For license information, please see license.txt
"""v0.1 - build lft / rgt for the app's tree doctypes.

The tree controllers did not extend ``NestedSet`` before, so every node was
stored with ``lft = rgt = 0``.  Descendant queries (row-level scope of parent
units, unit propagation in Force Arrangement) silently returned nothing.
"""

from __future__ import annotations


def execute():
	from evaluation.setup import rebuild_trees

	rebuild_trees()
