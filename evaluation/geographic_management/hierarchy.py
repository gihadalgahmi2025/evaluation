# Copyright (c) 2026, Aljahmi and contributors
# For license information, please see license.txt
"""Pure, reusable civil hierarchy rules; independent of Frappe and operational data."""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass

LEVEL_ORDER = ("country", "governorate", "district", "sub_district", "village")


class HierarchyError(ValueError):
	"""A caller supplied an invalid level, selection or reference."""


@dataclass(frozen=True)
class Level:
	key: str
	doctype: str
	parent: str | None
	parent_field: str | None
	title_field: str
	code_field: str
	legacy_doctype: str | None = None
	legacy_title_field: str | None = None

	@property
	def fields(self) -> tuple[str, ...]:
		fields = ["name", self.title_field, self.code_field]
		if self.parent_field:
			fields.append(self.parent_field)
		if self.key != "country":
			fields.extend(("name_ar", "name_en"))
		if self.key == "sub_district":
			fields.append("governorate_name")  # historical derived Data field
		return tuple(dict.fromkeys(fields))


LEVELS = {
	"country": Level("country", "Country", None, None, "country_name", "code"),
	"governorate": Level("governorate", "Governorate", "country", "country", "governorate_name", "administrative_code"),
	"district": Level(
		"district", "District", "governorate", "governorate_name", "directorate_name", "administrative_code",
		legacy_doctype="Governorate Directorate", legacy_title_field="directorate_name",
	),
	"sub_district": Level(
		"sub_district", "Sub-district", "district", "directorate_name", "insulation", "administrative_code",
		legacy_doctype="Insulation", legacy_title_field="insulation",
	),
	"village": Level("village", "Village", "sub_district", "sub_district", "village_name", "administrative_code"),
}

_ALIASES = {
	"country": "country",
	"governorate": "governorate",
	"district": "district",
	"governorate_directorate": "district",
	"sub_district": "sub_district",
	"subdistrict": "sub_district",
	"insulation": "sub_district",
	"village": "village",
}

_ARABIC_MARKS = re.compile(r"[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed\u0640]")
_ARABIC_EQUIVALENTS = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ى": "ي"})


def level_key(value) -> str:
	"""Accept canonical, hyphenated and documented legacy level names only."""
	if not isinstance(value, str):
		raise HierarchyError("Invalid administrative level.")
	key = value.strip().lower().replace("-", "_").replace(" ", "_")
	if key not in _ALIASES:
		raise HierarchyError("Invalid administrative level.")
	return _ALIASES[key]


def get_level(value) -> Level:
	return LEVELS[level_key(value)]


def normalize_name(value) -> str:
	"""Comparable name for duplicate checks; never used to rename a record."""
	if not isinstance(value, str):
		return ""
	value = unicodedata.normalize("NFKC", value).strip().casefold()
	value = _ARABIC_MARKS.sub("", value).translate(_ARABIC_EQUIVALENTS)
	return " ".join(value.split())


def normalize_code(value) -> str:
	if not isinstance(value, str):
		return ""
	return unicodedata.normalize("NFKC", value).strip().casefold()


def normalize_selection(selection=None) -> dict[str, str | None]:
	if selection is None:
		selection = {}
	if not isinstance(selection, dict):
		raise HierarchyError("Administrative selection must be an object.")
	result = dict.fromkeys(LEVEL_ORDER)
	seen = set()
	for key, value in selection.items():
		level = level_key(key)
		if level in seen:
			raise HierarchyError("Duplicate administrative level.")
		seen.add(level)
		if value is None or value == "":
			continue
		if not isinstance(value, str):
			raise HierarchyError("Administrative selections must be record names.")
		value = value.strip()
		if not value:
			continue
		if len(value) > 140:
			raise HierarchyError("Administrative record names are too long.")
		result[level] = value
	return result


def collect_ancestors(level, name, loader) -> dict[str, str | None]:
	"""Walk known links only. Unknown/missing parents are never fabricated."""
	level = level_key(level)
	result = dict.fromkeys(LEVEL_ORDER)
	seen = set()
	legacy_governorate = None
	current, current_name = level, name
	while current and current_name:
		if (current, current_name) in seen:
			raise HierarchyError("Administrative hierarchy contains a cycle.")
		seen.add((current, current_name))
		spec = LEVELS[current]
		record = loader(current, current_name)
		if not record:
			if current == level:
				raise HierarchyError("Administrative record does not exist.")
			# A historical dangling parent is reported by the integrity audit; it
			# is not invented or traversed by the selector.
			break
		result[current] = record.get("name") or current_name
		parent = record.get(spec.parent_field) if spec.parent_field else None
		if current == "sub_district":
			legacy_governorate = record.get("governorate_name")
		if not parent:
			break
		current, current_name = spec.parent, parent
	if not result["governorate"] and legacy_governorate:
		# The historical Data field is only a fallback when the District chain
		# cannot supply a Governorate; a real link in that chain always wins.
		governorate = loader("governorate", legacy_governorate)
		if governorate:
			result["governorate"] = governorate.get("name") or legacy_governorate
			if governorate.get("country"):
				country = loader("country", governorate["country"])
				if country:
					result["country"] = country.get("name") or governorate["country"]
	return result


def resolve_selection(selection=None, changed=None, loader=None) -> dict:
	"""Resolve a selection without mutating its input.

	A changed higher level clears only descendants whose known chain conflicts.
	A changed lower level fills known ancestors. With no changed level, the deepest
	selection is authoritative. Unknown links are preserved, never guessed.
	"""
	if loader is None:
		raise HierarchyError("Administrative record loader is required.")
	values = normalize_selection(selection)
	changed = level_key(changed) if changed else None
	if changed and changed not in LEVEL_ORDER:
		raise HierarchyError("Invalid administrative level.")
	memo = {}

	def read(level, name):
		key = (level, name)
		if key not in memo:
			memo[key] = loader(level, name)
		return memo[key]

	chains = {}
	for level, name in values.items():
		if name:
			chains[level] = collect_ancestors(level, name, read)

	result = values.copy()
	cleared = []
	anchor = changed or next((key for key in reversed(LEVEL_ORDER) if values[key]), None)
	if not anchor:
		return {"selection": result, "cleared": cleared}
	anchor_index = LEVEL_ORDER.index(anchor)

	if not values[anchor]:
		# Explicitly clearing a level clears only descendants known to depend on it.
		for level in LEVEL_ORDER[anchor_index + 1 :]:
			if values[level] and chains[level].get(anchor):
				result[level] = None
				cleared.append(level)
		return {"selection": result, "cleared": cleared}

	for level in LEVEL_ORDER[:anchor_index]:
		if chains[anchor].get(level):
			result[level] = chains[anchor][level]

	for level in LEVEL_ORDER[anchor_index + 1 :]:
		if not values[level]:
			continue
		for ancestor in LEVEL_ORDER[: LEVEL_ORDER.index(level)]:
			known = chains[level].get(ancestor)
			if known and result[ancestor] and known != result[ancestor]:
				result[level] = None
				cleared.append(level)
				break
	return {"selection": result, "cleared": cleared}


def validate_selection(selection=None, loader=None) -> bool:
	"""Reject explicitly inconsistent known links; tolerate absent/unknown links."""
	if loader is None:
		raise HierarchyError("Administrative record loader is required.")
	values = normalize_selection(selection)
	for level, name in values.items():
		if not name:
			continue
		chain = collect_ancestors(level, name, loader)
		for ancestor in LEVEL_ORDER[: LEVEL_ORDER.index(level)]:
			known = chain.get(ancestor)
			if known and values[ancestor] and known != values[ancestor]:
				raise HierarchyError("Administrative selections are inconsistent.")
	return True


def search_terms(query) -> list[str]:
	"""Literal partial search terms; SQL wildcard characters are escaped by the adapter."""
	if query is None:
		return []
	if not isinstance(query, str):
		raise HierarchyError("Administrative search must be text.")
	query = query.strip()
	if len(query) > 140:
		raise HierarchyError("Administrative search is too long.")
	return list(dict.fromkeys(term for term in (query, normalize_name(query)) if term))


def pagination(start=0, page_length=20) -> tuple[int, int]:
	def integer(value, default):
		if value is None or value == "":
			return default
		if isinstance(value, bool) or not isinstance(value, (int, str)):
			raise HierarchyError("Invalid administrative pagination.")
		try:
			return int(value)
		except (TypeError, ValueError) as exc:
			raise HierarchyError("Invalid administrative pagination.") from exc

	start, page_length = integer(start, 0), integer(page_length, 20)
	if start < 0 or page_length < 1:
		raise HierarchyError("Invalid administrative pagination.")
	return start, min(page_length, 100)
