# Copyright (c) 2026, Aljahmi and contributors
# For license information, please see license.txt
"""Frappe adapter for civil hierarchy rules. No operational DocTypes are imported."""

from __future__ import annotations

import hashlib
import json

import frappe
from evaluation.geographic_management.hierarchy import (
	LEVELS,
	HierarchyError,
	collect_ancestors,
	get_level,
	level_key,
	normalize_code,
	normalize_name,
	pagination,
	search_terms,
)
from evaluation.geographic_management.hierarchy import resolve_selection as resolve_rules
from evaluation.geographic_management.hierarchy import validate_selection as validate_rules
from frappe import _

CACHE_PREFIX = "evaluation:geographic:record:"
CACHE_TTL = 300
# Governorate is deliberately not cached: its Country Link can be updated by
# Frappe's core Country rename without an Evaluation hook on the core DocType.
CACHEABLE = {"district", "sub_district", "village"}


def _throw(error: HierarchyError):
	frappe.throw(_(str(error)), frappe.ValidationError)


def actual_doctype(level) -> str:
	spec = get_level(level)
	current = frappe.db.exists("DocType", spec.doctype)
	legacy = spec.legacy_doctype and frappe.db.exists("DocType", spec.legacy_doctype)
	if current and legacy:
		raise HierarchyError("Conflicting administrative DocTypes exist; administrator review is required.")
	if current:
		return spec.doctype
	if legacy:
		return spec.legacy_doctype
	return spec.doctype


def _fields(level, doctype) -> list[str]:
	meta = frappe.get_meta(doctype)
	return [field for field in get_level(level).fields if field == "name" or meta.has_field(field)]


def _cache_key(doctype, name) -> str:
	digest = hashlib.sha256(name.encode("utf-8")).hexdigest()
	return f"{CACHE_PREFIX}{doctype}:{digest}"


def invalidate(doc=None, method=None, *args, **kwargs):
	"""Clear shared record caches after an app-owned relation changes."""
	frappe.cache.delete_keys(CACHE_PREFIX)


def get_record(level, name, *, check_permission=True):
	level = level_key(level)
	if not name:
		return None
	doctype = actual_doctype(level)
	if check_permission:
		frappe.has_permission(doctype, "read", throw=True)
	key = _cache_key(doctype, name) if level in CACHEABLE else None
	cached = frappe.cache.get_value(key) if key else None
	if cached is not None:
		if check_permission:
			# The cache is shared, but access is always checked for this user.
			frappe.has_permission(doctype, "read", doc=cached.get("name"), throw=True)
		return cached
	fields = _fields(level, doctype)
	if check_permission:
		rows = frappe.get_list(doctype, fields=fields, filters={"name": name}, limit=1)
		row = rows[0] if rows else None
		if row:
			frappe.has_permission(doctype, "read", doc=row.get("name"), throw=True)
	else:
		row = frappe.db.get_value(doctype, name, fields, as_dict=True)
	if not row:
		return None
	row = dict(row)
	if key:
		frappe.cache.set_value(key, row, expires_in_sec=CACHE_TTL)
	return row


def _loader():
	memo = {}

	def load(level, name):
		key = (level, name)
		if key not in memo:
			memo[key] = get_record(level, name)
		return memo[key]

	return load


def _parse_object(value):
	if isinstance(value, str):
		try:
			return json.loads(value)
		except (TypeError, ValueError) as exc:
			raise HierarchyError("Administrative selection must be an object.") from exc
	return value


def ancestors(level, name):
	try:
		return collect_ancestors(level, name, _loader())
	except HierarchyError as exc:
		_throw(exc)


def resolve(selection=None, changed=None):
	try:
		return resolve_rules(_parse_object(selection), changed, _loader())
	except HierarchyError as exc:
		_throw(exc)


def validate(selection=None):
	try:
		return validate_rules(_parse_object(selection), _loader())
	except HierarchyError as exc:
		_throw(exc)


def _filter_dict(filters, spec) -> dict:
	if not filters:
		return {}
	filters = _parse_object(filters)
	if isinstance(filters, dict):
		return filters
	if not isinstance(filters, list):
		raise HierarchyError("Invalid administrative filters.")
	result = {}
	for item in filters:
		if not isinstance(item, (list, tuple)) or len(item) not in (3, 4, 5):
			raise HierarchyError("Invalid administrative filters.")
		if len(item) >= 4:
			doctype, field, operator, value = item[:4]
			if doctype not in (spec.doctype, spec.legacy_doctype):
				raise HierarchyError("Invalid administrative filters.")
			if len(item) == 5 and item[4] not in (False, True, 0, 1):
				raise HierarchyError("Invalid administrative filters.")
		else:
			field, operator, value = item
		if not isinstance(field, str) or field in result:
			raise HierarchyError("Invalid administrative filters.")
		result[field] = value if operator == "=" else [operator, value]
	return result


def _filters_for(level, filters):
	spec = get_level(level)
	filters = _filter_dict(filters, spec)
	allowed = {"name", spec.code_field}
	if level != "country":
		allowed.update(("name_ar", "name_en"))
	if spec.parent_field:
		allowed.add(spec.parent_field)
	aliases = {spec.parent: spec.parent_field} if spec.parent_field else {}
	if level == "sub_district":
		aliases.update({"governorate_directorate": "directorate_name"})
	result = {}
	for field, value in filters.items():
		if not isinstance(field, str):
			raise HierarchyError("Invalid administrative filters.")
		field = aliases.get(field, field)
		if field not in allowed or field in result:
			raise HierarchyError("Invalid administrative filters.")
		if isinstance(value, (list, tuple)):
			if len(value) != 2 or value[0] not in ("=", "!=", "is") or not isinstance(value[1], str):
				raise HierarchyError("Invalid administrative filters.")
			if field == spec.parent_field and value[0] not in ("=", "is"):
				raise HierarchyError("Invalid administrative parent filter.")
			if value[0] == "is" and (field != spec.parent_field or value[1] != "not set"):
				raise HierarchyError("Invalid administrative filters.")
			result[field] = list(value)
		elif value is None or isinstance(value, str):
			if value:
				result[field] = value
			elif field == spec.parent_field and value is None:
				result[field] = ["is", "not set"]
		else:
			raise HierarchyError("Invalid administrative filters.")
	return result


def _parent_filter(level, parent, parent_level, filters):
	spec = get_level(level)
	filters = _filters_for(level, filters)
	if parent_level:
		parent_level = level_key(parent_level)
		if parent_level != spec.parent:
			raise HierarchyError("Invalid administrative parent level.")
	if parent:
		if not spec.parent_field:
			raise HierarchyError("Country has no administrative parent.")
		if not isinstance(parent, str):
			raise HierarchyError("Invalid administrative parent.")
		parent = parent.strip()
		if not parent:
			raise HierarchyError("Invalid administrative parent.")
		if not get_record(spec.parent, parent):
			raise HierarchyError("Administrative parent does not exist.")
		if spec.parent_field in filters:
			value = filters[spec.parent_field]
			if isinstance(value, (list, tuple)):
				if value[0] == "is":
					raise HierarchyError("Administrative parent filters conflict.")
				value = value[1]
			if value != parent:
				raise HierarchyError("Administrative parent filters conflict.")
		filters[spec.parent_field] = parent
	elif spec.parent_field in filters:
		value = filters[spec.parent_field]
		if isinstance(value, (list, tuple)):
			if value[0] == "is":
				return filters
			value = value[1]
		if value and not get_record(spec.parent, value):
			raise HierarchyError("Administrative parent does not exist.")
	return filters


def _like(term):
	term = term.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
	return f"%{term}%"


def _row(level, row):
	spec = get_level(level)
	title = row.get(spec.title_field) or row.get("name")
	return {
		"level": level,
		"doctype": spec.doctype,
		"name": row.get("name"),
		"title": title,
		"name_ar": _(title, lang="ar") if level == "country" and title else row.get("name_ar"),
		"name_en": title if level == "country" else row.get("name_en"),
		"administrative_code": row.get(spec.code_field),
		"parent": row.get(spec.parent_field) if spec.parent_field else None,
	}


def search(level, parent=None, query=None, start=0, page_length=20, *, parent_level=None, filters=None):
	try:
		level = level_key(level)
		start, page_length = pagination(start, page_length)
		terms = search_terms(query)
		filters = _parent_filter(level, parent, parent_level, filters)
		spec = LEVELS[level]
		doctype = actual_doctype(level)
		frappe.has_permission(doctype, "read", throw=True)
		fields = _fields(level, doctype)
		search_fields = [field for field in ("name", spec.title_field, spec.code_field, "name_ar", "name_en", spec.parent_field) if field in fields]
		if level == "sub_district" and "governorate_name" in fields:
			search_fields.append("governorate_name")
		search_fields = list(dict.fromkeys(search_fields))
		or_filters = [[field, "like", _like(term)] for field in search_fields for term in terms]
		if level == "country" and terms and any("\u0600" <= char <= "\u06ff" for char in terms[0]):
			# Country is Frappe-owned and translated; no local fields or changes.
			rows = frappe.get_list(doctype, fields=fields, filters=filters, order_by="country_name asc, name asc", limit=0)
			def matches(row):
				name = row.get("country_name") or ""
				candidates = (normalize_name(name), normalize_name(_(name, lang="ar")), normalize_name(row.get("code") or ""))
				return any(normalize_name(term) in value for term in terms for value in candidates)
			rows = [row for row in rows if matches(row)]
			return [_row(level, row) for row in rows[start : start + page_length]]
		rows = frappe.get_list(
			doctype,
			fields=fields,
			filters=filters,
			or_filters=or_filters or None,
			order_by=f"{spec.title_field} asc, name asc",
			limit=page_length,
			offset=start,
		)
		return [_row(level, row) for row in rows]
	except HierarchyError as exc:
		_throw(exc)


def children(level, parent, query=None, start=0, page_length=20):
	if not parent:
		_throw(HierarchyError("Administrative parent is required."))
	return search(level, parent=parent, query=query, start=start, page_length=page_length)


def validate_document(doc):
	"""Controller validation: existence, duplicate names/codes and derived data."""
	spec = get_level(doc.doctype)
	if spec.parent_field:
		parent = doc.get(spec.parent_field)
		if parent:
			parent_doctype = actual_doctype(spec.parent)
			if not frappe.db.exists(parent_doctype, parent):
				frappe.throw(_("Administrative parent does not exist."), frappe.ValidationError)
			if not doc.flags.ignore_permissions and not frappe.flags.in_migrate and not frappe.flags.in_patch:
				frappe.has_permission(parent_doctype, "read", doc=parent, throw=True)
			if spec.key == "sub_district":
				governorate = frappe.db.get_value(parent_doctype, parent, "governorate_name")
				if governorate and (not doc.governorate_name or doc.is_new() or doc.has_value_changed(spec.parent_field)):
					doc.governorate_name = governorate
				elif governorate and doc.governorate_name != governorate and doc.has_value_changed("governorate_name"):
					frappe.throw(_("Administrative selections are inconsistent."), frappe.ValidationError)
				elif not governorate and doc.get_doc_before_save() and doc.has_value_changed(spec.parent_field):
					old = doc.get_doc_before_save().get(spec.parent_field)
					old_governorate = frappe.db.get_value(parent_doctype, old, "governorate_name") if old else None
					if old_governorate and doc.governorate_name == old_governorate:
						doc.governorate_name = None
		elif spec.key == "sub_district" and doc.get_doc_before_save() and doc.has_value_changed(spec.parent_field):
			old = doc.get_doc_before_save().get(spec.parent_field)
			if old:
				old_governorate = frappe.db.get_value(actual_doctype(spec.parent), old, "governorate_name")
				if old_governorate and doc.governorate_name == old_governorate:
					doc.governorate_name = None
	_validate_code(doc, spec)
	_validate_title(doc, spec)


def _validate_code(doc, spec):
	code = doc.get(spec.code_field)
	if not code:
		return
	code = code.strip() if isinstance(code, str) else str(code).strip()
	if not code:
		doc.set(spec.code_field, None)
		return
	doc.set(spec.code_field, code)
	if not doc.is_new() and not doc.has_value_changed(spec.code_field):
		return  # do not reject unrelated edits of a historically duplicated code
	filters = {spec.code_field: ["is", "set"]}
	if not doc.is_new() and doc.name:
		filters["name"] = ["!=", doc.name]
	rows = frappe.get_all(doc.doctype, fields=["name", spec.code_field], filters=filters, limit=0)
	if any(normalize_code(row.get(spec.code_field)) == normalize_code(code) for row in rows):
		frappe.throw(_("Administrative code already exists."), frappe.DuplicateEntryError)


def _validate_title(doc, spec):
	if not doc.is_new() and not (
		doc.has_value_changed(spec.title_field) or (spec.parent_field and doc.has_value_changed(spec.parent_field))
	):
		return  # historical duplicates are reported, not deleted or revalidated on unrelated edits
	title = normalize_name(doc.get(spec.title_field))
	if not title:
		return
	filters = {}
	if spec.key in ("sub_district", "village"):
		parent = doc.get(spec.parent_field)
		filters = {spec.parent_field: parent} if parent else {spec.parent_field: ["is", "not set"]}
	rows = frappe.get_all(doc.doctype, fields=["name", spec.title_field], filters=filters, limit=0)
	for row in rows:
		if row.name == doc.name and not doc.is_new():
			continue
		if normalize_name(row.get(spec.title_field)) == title:
			message = (
				"Administrative name already exists under this parent."
				if spec.key in ("sub_district", "village")
				else "Administrative name already exists."
			)
			frappe.throw(_(message), frappe.DuplicateEntryError)


def standard_search(doctype, txt, searchfield, start, page_len, filters, **kwargs):
	"""Frappe Link search adapter; returns tuples or dictionaries as requested."""
	try:
		level = level_key(doctype)
		rows = search(level, query=txt, start=start, page_length=page_len, filters=filters)
		if str(kwargs.get("as_dict", "")).lower() in ("1", "true", "yes"):
			return [
				{"name": row["name"], "value": row["name"], "label": row["title"], "description": row["administrative_code"] or row["parent"] or ""}
				for row in rows
			]
		return [(row["name"], row["title"], row["administrative_code"], row["parent"]) for row in rows]
	except HierarchyError as exc:
		_throw(exc)
