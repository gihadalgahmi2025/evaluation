# Copyright (c) 2026, Aljahmi and contributors
# For license information, please see license.txt
"""توحيد الإحداثيات وتخزينها في Geolocation مع ربطها بالنشاط المصدر.

The app's ``Geolocation`` DocType is a small named-place register
(``name1`` = unique label, ``address``, ``map`` = GeoJSON, ``date``).  A
coordinate pair is stored as a GeoJSON point in ``map`` and labelled with the
rounded coordinates so the same place is never stored twice.
"""
from __future__ import annotations

import json

import frappe
from frappe import _
from frappe.utils import flt, nowdate

MAX_LABEL = 140


def _label(raw_text: str | None, latitude, longitude, mgrs: str | None) -> str:
	if latitude is not None and longitude is not None and (flt(latitude) or flt(longitude)):
		return f"{flt(latitude):.5f}, {flt(longitude):.5f}"
	if mgrs:
		return f"MGRS {mgrs.strip().upper()}"[:MAX_LABEL]
	return (raw_text or "").strip()[:MAX_LABEL] or _("Unspecified coordinate")


def _point(latitude, longitude) -> str | None:
	if latitude is None or longitude is None or not (flt(latitude) or flt(longitude)):
		return None
	if not (-90 <= flt(latitude) <= 90 and -180 <= flt(longitude) <= 180):
		return None
	return json.dumps(
		{
			"type": "FeatureCollection",
			"features": [
				{
					"type": "Feature",
					"properties": {},
					"geometry": {"type": "Point", "coordinates": [flt(longitude), flt(latitude)]},
				}
			],
		}
	)


def normalize_and_store(
	raw_text: str,
	latitude: float | None = None,
	longitude: float | None = None,
	mgrs: str | None = None,
	source_activity: str | None = None,
	coordinate_system: str = "degrees",
) -> str:
	"""ينشئ أو يُعيد سجل Geolocation للإحداثيات المحددة (idempotent)."""
	label = _label(raw_text, latitude, longitude, mgrs)
	if frappe.db.exists("Geolocation", label):
		return label

	doc = frappe.new_doc("Geolocation")
	doc.name1 = label
	address = (raw_text or "").strip()
	if source_activity:
		address = f"{address} [{source_activity}]".strip()
	doc.address = address[:MAX_LABEL]
	doc.map = _point(latitude, longitude)
	doc.date = nowdate()
	doc.insert(ignore_permissions=True)
	return doc.name
