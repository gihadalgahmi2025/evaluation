"""Clear stale DocType Link rows for the evaluation app's doctypes.

Frappe v16 validates every stored ``DocType Link`` row against its target
doctype whenever a Custom Field is created or a DocType is saved.  The
shipped doctypes no longer carry ``links`` metadata (Frappe regenerates it
on demand), but sites installed before this change may still have stale
rows in ``tabDocType Link`` that fail that validation and block
``install-app`` / ``bench migrate``.

This patch removes those rows for every doctype owned by the evaluation
app, matching the metadata the app now ships.
"""

from __future__ import annotations

import frappe


def execute():
	from evaluation.setup import clear_invalid_doctype_links

	clear_invalid_doctype_links()
