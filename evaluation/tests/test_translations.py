# Copyright (c) 2026, Aljahmi and contributors
# For license information, please see license.txt
"""Arabic translation coverage and integrity.

* every user-visible string of the app (DocType / Report / Workspace / Chart /
  Number Card JSON, ``_()`` / ``__()`` calls and the Python specs read by
  ``gettext_extractors``) has an Arabic translation, either in
  ``translations/ar.csv`` or in Frappe's own catalogue;
* the CSV is well formed and translations keep their ``{0}`` placeholders and
  HTML tags.
"""

from __future__ import annotations

import csv
import os
import re
from pathlib import Path

import frappe
from evaluation.tests.compat import FrappeTestCase

APP_ROOT = Path(frappe.get_app_path("evaluation"))
AR_CSV = APP_ROOT / "translations" / "ar.csv"

#: strings that are intentionally not translated: codes / symbols that read the
#: same in Arabic, hidden tree columns, ERPNext core terms the app must not
#: override site-wide (translations are global per language), and a babel false
#: positive from ``_(row["doctype"])``.
NOT_TRANSLATED = {
	"A", "B", "C", "D", "E", "F",
	"A+", "A-", "AB+", "AB-", "B+", "B-", "O+", "O-",
	"lft", "rgt", "doctype",
	"Company", "Engineer",
}  # fmt: skip

PLACEHOLDER = re.compile(r"\{\d*\}|<[^>]+>")


def _read_csv() -> list[list[str]]:
	with open(AR_CSV, encoding="utf-8", newline="") as f:
		return list(csv.reader(f))


def _catalog():
	"""Extract the app's messages the way ``bench generate-pot-file`` does."""
	from babel.messages.extract import extract_from_dir

	from frappe.gettext.translate import PYTHON_KEYWORDS, get_method_map

	# the navbar extractor needs the app inside the bench directory (fails for
	# symlinked apps) and this app defines no navbar items
	method_map = [
		(pattern, method)
		for pattern, method in get_method_map("evaluation") + get_method_map("frappe")
		if not method.endswith(".navbar.extract")
	]

	def directory_filter(dirpath: str | os.PathLike[str]) -> bool:
		name = os.path.basename(dirpath)
		return not (name.startswith((".", "_")) or name in ("node_modules", "dist", "tests"))

	messages = {}
	for filename, lineno, message, _comments, context in extract_from_dir(
		APP_ROOT.parent, method_map, directory_filter=directory_filter, keywords=PYTHON_KEYWORDS
	):
		msgid = message if isinstance(message, str) else (message[0] if message else None)
		if msgid:
			messages.setdefault((msgid, context), f"{filename}:{lineno}")
	return messages


def _frappe_translations() -> set[tuple[str, str | None]]:
	from babel.messages.pofile import read_po

	po = Path(frappe.get_app_path("frappe")) / "locale" / "ar.po"
	if not po.exists():
		return set()
	with open(po, "rb") as f:
		return {
			(m.id, m.context)
			for m in read_po(f, locale="ar")
			if isinstance(m.id, str) and m.id and isinstance(m.string, str) and m.string.strip()
		}


class TestArabicTranslations(FrappeTestCase):
	def test_csv_is_well_formed(self):
		seen = set()
		for lineno, row in enumerate(_read_csv(), 1):
			self.assertIn(len(row), (2, 3), f"ar.csv:{lineno} must have 2 or 3 columns: {row}")
			source, translated = row[0], row[1]
			context = row[2] if len(row) == 3 else ""
			self.assertTrue(source.strip() and translated.strip(), f"ar.csv:{lineno} has an empty cell")
			self.assertNotIn((source, context), seen, f"ar.csv:{lineno} duplicates {source!r}")
			seen.add((source, context))
			self.assertEqual(
				sorted(PLACEHOLDER.findall(source)),
				sorted(PLACEHOLDER.findall(translated)),
				f"ar.csv:{lineno} placeholders / HTML tags differ for {source!r}",
			)

	def test_sources_are_english(self):
		"""Source strings must be English; Arabic belongs in ar.csv only."""
		arabic = re.compile(r"[\u0600-\u06FF]")
		offenders = [row[0] for row in _read_csv() if arabic.search(row[0])]
		self.assertFalse(offenders, f"Arabic source strings in ar.csv: {offenders}")
		messages = _catalog()
		offenders = [f"{loc}: {msgid}" for (msgid, _ctx), loc in messages.items() if arabic.search(msgid)]
		self.assertFalse(offenders, "Arabic source strings (wrap English in _()/__() instead):\n" + "\n".join(offenders))

	def test_every_message_is_translated(self):
		app = {(row[0], row[2] if len(row) == 3 and row[2] else None) for row in _read_csv()}
		core = _frappe_translations()
		missing = []
		for (msgid, context), location in sorted(_catalog().items()):
			if msgid in NOT_TRANSLATED:
				continue
			keys = {(msgid, context), (msgid, None)}
			if keys & app or keys & core:
				continue
			missing.append(f"{location}: {msgid!r}")
		self.assertFalse(missing, f"{len(missing)} untranslated strings:\n" + "\n".join(missing))
