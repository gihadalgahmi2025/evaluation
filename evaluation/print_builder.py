# Copyright (c) 2026, Aljahmi and contributors
# For license information, please see license.txt
"""Print formats (WeasyPrint/HTML) shipped with the Evaluation app."""

from __future__ import annotations

import frappe

BASE_STYLE = """
<style>
	.print-format { font-family: "Inter", "Segoe UI", sans-serif; font-size: 10pt; }
	.print-format h1 { font-size: 18pt; border-bottom: 2px solid #333; padding-bottom: 4px; }
	.print-format h2 { font-size: 12pt; margin-top: 14px; color: #333; }
	.print-format table { width: 100%; border-collapse: collapse; margin: 8px 0; }
	.print-format th, .print-format td { border: 1px solid #bbb; padding: 4px 6px; text-align: start; }
	.print-format th { background: #f2f2f2; }
	.print-format .label { color: #666; font-size: 8pt; text-transform: uppercase; }
	.print-format .value { font-weight: 600; }
	.print-format .grid { display: flex; flex-wrap: wrap; gap: 12px; }
	.print-format .cell { min-width: 28%; }
	.print-format .footer { margin-top: 18px; font-size: 8pt; color: #888; }
	.classification { text-align:center; font-weight:700; letter-spacing:2px;
					  border:2px solid #b71c1c; color:#b71c1c; padding:4px; margin-bottom:10px; }
</style>
"""

CLASSIFICATION = '<div class="classification">{{ frappe.db.get_value("Evaluation Unit", doc.evaluation_unit, "name") or "SECRET" }} - HANDLE VIA SECURE CHANNELS</div>'


PRINT_FORMATS = [
	{
		"name": "Target Dossier",
		"doc_type": "Target",
		"html": """
			{{ classification_bar }}
			<h1>{{ doc.target_name }}</h1>
			<div class="grid">
				<div class="cell"><div class="label">{{ _("Target ID") }}</div><div class="value">{{ doc.name }}</div></div>
				<div class="cell"><div class="label">{{ _("Type") }}</div><div class="value">{{ _(doc.target_type) if doc.target_type else "-" }}</div></div>
				<div class="cell"><div class="label">{{ _("Priority") }}</div><div class="value">{{ _(doc.priority_range) if doc.priority_range else "-" }} ({{ doc.priority_score or 0 }})</div></div>
				<div class="cell"><div class="label">{{ _("Confidence") }}</div><div class="value">{{ _(doc.confidence) if doc.confidence else "-" }}</div></div>
				<div class="cell"><div class="label">{{ _("Easting / Northing") }}</div><div class="value">{{ doc.latitude or "-" }}, {{ doc.longitude or "-" }}</div></div>
				<div class="cell"><div class="label">{{ _("MGRS") }}</div><div class="value">{{ doc.mgrs or "-" }}</div></div>
				<div class="cell"><div class="label">{{ _("Governorate") }}</div><div class="value">{{ doc.governorate or "-" }}</div></div>
				<div class="cell"><div class="label">{{ _("Directorate") }}</div><div class="value">{{ doc.directorate or "-" }}</div></div>
			</div>

			<h2>{{ _("CARVER Analysis") }}</h2>
			<table>
				<tr><th>{{ _("Criterion") }}</th><th>{{ _("Score") }}</th><th>{{ _("Notes") }}</th></tr>
				{% for row in doc.carver_lines %}
				<tr><td>{{ _(row.criterion) if row.criterion else "" }}</td><td>{{ row.score }}</td><td>{{ row.notes or "" }}</td></tr>
				{% endfor %}
			</table>

			<h2>{{ _("Battle Damage Assessment") }}</h2>
			<table>
				<tr><th>{{ _("Date") }}</th><th>{{ _("Damage Level") }}</th><th>{{ _("Assessed By") }}</th><th>{{ _("Restrike") }}</th></tr>
				{% for row in doc.bda_lines %}
				<tr><td>{{ frappe.utils.format_datetime(row.assessment_datetime) }}</td>
					<td>{{ _(row.damage_level) if row.damage_level else "" }}</td><td>{{ row.assessed_by or "" }}</td>
					<td>{{ _("Yes") if row.restrike_needed else _("No") }}</td></tr>
				{% endfor %}
			</table>

			<div class="footer">{{ _("Generated {0} by {1}").format(frappe.utils.format_datetime(frappe.utils.now()), frappe.session.user) }}</div>
		""",
	},
	{
		"name": "Daily Observation Report",
		"doc_type": "Daily Activities",
		"html": """
			{{ classification_bar }}
			<h1>{{ _("Daily Observation") }} - {{ doc.name }}</h1>
			<div class="grid">
				<div class="cell"><div class="label">{{ _("Observation Date") }}</div><div class="value">{{ frappe.utils.format_date(doc.start_of_event) }}</div></div>
				<div class="cell"><div class="label">{{ _("Collection Side") }}</div><div class="value">{{ doc.activity_side }}</div></div>
				<div class="cell"><div class="label">{{ _("Observer") }}</div><div class="value">{{ doc.activity_worker or "-" }}</div></div>
				<div class="cell"><div class="label">{{ _("Observed Unit") }}</div><div class="value">{{ get_force_display_name(doc.military_division) if doc.military_division else "-" }}</div></div>
				<div class="cell"><div class="label">{{ _("Governorate") }}</div><div class="value">{{ doc.governorate_name or "-" }}</div></div>
				<div class="cell"><div class="label">{{ _("Inferred Posture") }}</div><div class="value">{{ _(doc.inferred_posture) if doc.inferred_posture else "-" }}</div></div>
			</div>

			<h2>{{ doc.the_topic }}</h2>
			<p>{{ doc.text_summary or doc.notes or "" }}</p>

			{% if doc.readiness_changes %}
			<h2>{{ _("Readiness Changes") }}</h2>
			<table>
				<tr><th>{{ _("Metric") }}</th><th>{{ _("Baseline") }}</th><th>{{ _("Adjustment") }}</th><th>{{ _("Resulting") }}</th></tr>
				{% for row in doc.readiness_changes %}
				<tr><td>{{ _(row.readiness_metric) if row.readiness_metric else "" }}</td><td>{{ row.baseline }}</td>
					<td>{{ row.adjustment }}</td><td>{{ row.resulting }}</td></tr>
				{% endfor %}
			</table>
			{% endif %}

			<div class="footer">{{ _("Reported by {0} on {1}").format(doc.creator_of_the_report or "-", frappe.utils.format_datetime(doc.date)) }}</div>
		""",
	},
	{
		"name": "Situation Report",
		"doc_type": "Situation Report",
		"html": """
			{{ classification_bar }}
			<h1>{{ _("SITREP") }} {{ doc.name }}</h1>
			<div class="grid">
				<div class="cell"><div class="label">{{ _("Reported") }}</div><div class="value">{{ frappe.utils.format_datetime(doc.report_datetime) }}</div></div>
				<div class="cell"><div class="label">{{ _("Sector") }}</div><div class="value">{{ doc.sector }}</div></div>
				<div class="cell"><div class="label">{{ _("Overall Status") }}</div><div class="value">{{ _(doc.overall_status) if doc.overall_status else "-" }}</div></div>
				<div class="cell"><div class="label">{{ _("Weather") }}</div><div class="value">{{ doc.weather or "-" }}</div></div>
			</div>
			<h2>{{ _("Enemy Summary") }}</h2>
			{{ doc.enemy_summary or "" }}
			<h2>{{ _("Collection Notes") }}</h2>
			{{ doc.friendly_summary or "" }}
			<h2>{{ _("Unit Snapshot") }}</h2>
			<table>
				<tr><th>{{ _("Unit") }}</th><th>{{ _("Posture") }}</th><th>{{ _("Strength") }}</th><th>{{ _("Contact") }}</th></tr>
				{% for row in doc.snapshot_lines %}
				<tr><td>{{ row.force_arrangement }}</td><td>{{ _(row.posture) if row.posture else "" }}</td>
					<td>{{ row.strength_pct or "" }}</td><td>{{ _(row.contact_status) if row.contact_status else "" }}</td></tr>
				{% endfor %}
			</table>
			<div class="footer">{{ _("Generated {0}").format(frappe.utils.format_datetime(frappe.utils.now())) }}</div>
		""",
	},
	{
		"name": "Intel Report",
		"doc_type": "Intel Report",
		"html": """
			{{ classification_bar }}
			<h1>{{ _("INTREP") }} {{ doc.name }}</h1>
			<div class="grid">
				<div class="cell"><div class="label">{{ _("DTG") }}</div><div class="value">{{ frappe.utils.format_datetime(doc.report_datetime) }}</div></div>
				<div class="cell"><div class="label">{{ _("Source") }}</div><div class="value">{{ _(doc.source_type) if doc.source_type else "" }}</div></div>
				<div class="cell"><div class="label">{{ _("Admiralty") }}</div><div class="value">{{ doc.reliability }}{{ doc.credibility }}</div></div>
				<div class="cell"><div class="label">{{ _("Eval Unit") }}</div><div class="value">{{ doc.evaluation_unit }}</div></div>
			</div>
			<h2>{{ doc.subject }}</h2>
			{{ doc.details or "" }}
			<div class="footer">{{ _("Generated {0}").format(frappe.utils.format_datetime(frappe.utils.now())) }}</div>
		""",
	},
	{
		"name": "Force Arrangement Summary",
		"doc_type": "Force Arrangement",
		"html": """
			{{ classification_bar }}
			<h1>{{ doc.name_div }}</h1>
			<div class="grid">
				<div class="cell"><div class="label">{{ _("Echelon") }}</div><div class="value">{{ doc.size_div or "-" }}</div></div>
				<div class="cell"><div class="label">{{ _("Posture") }}</div><div class="value">{{ _(doc.current_posture) if doc.current_posture else "-" }}</div></div>
				<div class="cell"><div class="label">{{ _("Strength") }}</div><div class="value">{{ doc.strength_pct }}%</div></div>
				<div class="cell"><div class="label">{{ _("Combat Power Index") }}</div><div class="value">{{ doc.combat_power_index }}</div></div>
				<div class="cell"><div class="label">{{ _("Confidence") }}</div><div class="value">{{ _(doc.observation_confidence) if doc.observation_confidence else "-" }}</div></div>
				<div class="cell"><div class="label">{{ _("Last Observation") }}</div><div class="value">{{ frappe.utils.format_date(doc.date) }}</div></div>
			</div>
			<h2>{{ _("Combat Effectiveness") }}</h2>
			<table>
				<tr><th>{{ _("Factor") }}</th><th>{{ _("Group") }}</th><th>{{ _("Value") }}</th></tr>
				{% for row in doc.combat_effectiveness_lines %}
				<tr><td>{{ row.factor_name or _(row.combat_effectiveness_type or "") }}</td>
					<td>{{ _(row.factor_group) if row.factor_group else "" }}</td><td>{{ row.value or "" }}</td></tr>
				{% endfor %}
			</table>
			<h2>{{ _("Logistics") }}</h2>
			<table>
				<tr><th>{{ _("Class") }}</th><th>{{ _("On Hand") }}</th><th>{{ _("Days of Supply") }}</th><th>{{ _("Status") }}</th></tr>
				{% for row in doc.logistics_lines %}
				<tr><td>{{ _(row.supply_class) if row.supply_class else "" }}</td><td>{{ row.on_hand }}</td>
					<td>{{ row.days_of_supply }}</td><td>{{ _(row.status) if row.status else "" }}</td></tr>
				{% endfor %}
			</table>
			<div class="footer">{{ _("Generated {0}").format(frappe.utils.format_datetime(frappe.utils.now())) }}</div>
		""",
	},
]


def _render_html(spec) -> str:
	return BASE_STYLE + spec["html"].replace(
		"{{ classification_bar }}",
		'<div class="classification">{{ _("HANDLE VIA SECURE CHANNELS") }}</div>',
	)


def build_print_formats():
	"""Create the app's print formats and refresh their HTML on migrate.

	These are standard formats owned by the app (to customise one, duplicate
	it); fixes to the templates therefore have to reach existing sites.
	"""
	created = updated = 0
	for spec in PRINT_FORMATS:
		html = _render_html(spec)
		try:
			if frappe.db.exists("Print Format", spec["name"]):
				doc = frappe.get_doc("Print Format", spec["name"])
				if doc.standard != "Yes" or doc.module != "Evaluation":
					continue
				if doc.html == html and doc.custom_format:
					continue
				doc.html = html
				doc.custom_format = 1
				doc.flags.ignore_permissions = True
				doc.save(ignore_permissions=True)
				updated += 1
				continue
			frappe.get_doc(
				{
					"doctype": "Print Format",
					"name": spec["name"],
					"doc_type": spec["doc_type"],
					"module": "Evaluation",
					"standard": "Yes",
					"print_format_type": "Jinja",
					"html": html,
					"custom_format": 1,
				}
			).insert(ignore_permissions=True, set_name=spec["name"])
			created += 1
		except Exception as exc:  # noqa: BLE001
			frappe.log_error(title=f"Evaluation print format {spec['name']}", message=str(exc))
	frappe.db.commit()
	return created + updated
