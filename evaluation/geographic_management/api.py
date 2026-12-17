# Copyright (c) 2026, Aljahmi and contributors
# For license information, please see license.txt
"""Read-only, permission-checked APIs for civil administrative forms."""

from __future__ import annotations

import frappe
from evaluation.geographic_management import service


@frappe.whitelist(methods=["GET", "POST"])
def search(level, parent=None, query=None, start=0, page_length=20, parent_level=None, filters=None):
	"""Search one level; parent is optional for top-level/independent selection."""
	return service.search(level, parent, query, start, page_length, parent_level=parent_level, filters=filters)


@frappe.whitelist(methods=["GET", "POST"])
def get_children(level, parent, query=None, start=0, page_length=20):
	"""Return only children of the specified immediate parent."""
	return service.children(level, parent, query, start, page_length)


@frappe.whitelist(methods=["GET", "POST"])
def get_ancestors(level, name):
	"""Return known ancestors of one record; missing links are null."""
	return service.ancestors(level, name)


@frappe.whitelist(methods=["GET", "POST"])
def resolve_selection(selection=None, changed=None):
	"""Resolve a civil form selection without writing any document."""
	return service.resolve(selection, changed)


@frappe.whitelist(methods=["GET", "POST"])
def validate_selection(selection=None):
	"""Reject explicit known contradictions; incomplete chains remain valid."""
	return service.validate(selection)


@frappe.whitelist(methods=["GET", "POST"])
def search_link(doctype, txt, searchfield=None, start=0, page_length=20, filters=None, **kwargs):
	"""Standard Frappe Link query adapter (also used by existing reference fields)."""
	page_length = kwargs.pop("page_len", page_length)
	return service.standard_search(doctype, txt, searchfield, start, page_length, filters, **kwargs)
