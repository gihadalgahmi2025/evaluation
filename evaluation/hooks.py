# Copyright (c) 2026, Aljahmi and contributors
# For license information, please see license.txt
"""Evaluation - enemy reconnaissance app for Frappe Framework v16.

Modules
-------
Evaluation       Evaluation units, criteria, score cards, readiness & combat power
Reconnaissance   Daily observations, geography, spread layers
Order Of Battle  Enemy order of battle, force arrangement, logistics, fire support
Targeting        Targets, CARVER/BDA analysis, target categories
Operations       Operations orders, intel, situation reports, threat, casualties
Personnel        Persons under evaluation, ranks, affiliations, dependents
"""

app_name = "evaluation"
app_title = "Evaluation"
app_publisher = "Aljahmi"
app_description = "Enemy reconnaissance: order of battle, daily observations, targets, and situation"
app_email = "gihadalgahmi@gmail.com"
app_license = "MIT"
app_version = "0.1.0"

required_apps = ["frappe"]

# ---------------------------------------------------------------------------
# Includes - loaded on every desk page
# ---------------------------------------------------------------------------
app_include_css = ["evaluation.bundle.css"]
app_include_js = ["evaluation.bundle.js"]

doctype_js = {
	"Daily Activities": "public/js/daily_activities.js",
	"Force Arrangement": "public/js/force_arrangement.js",
	"Personality": "public/js/personality.js",
}

doctype_list_js = {
	"Target": "public/js/list/target_list.js",
	"Daily Activities": "public/js/list/daily_activities_list.js",
}

# ---------------------------------------------------------------------------
# Document events
# ---------------------------------------------------------------------------
# NOTE: every DocType controller already calls its own validate/submit helpers
# (e.g. DailyActivities.on_submit -> after_submit_activity).  Registering the
# same functions here as well made them run twice per save, so only the
# cross-cutting wildcard hook lives here.
doc_events = {
	"*": {
		"validate": [
			"evaluation.utils.validate_common_rules",
			"evaluation.permissions.validate_unit_scope",
		],
	},
	# the cached unit scope of users depends on these records
	"User": {"on_update": "evaluation.permissions.clear_scope_cache"},
	"Evaluation Unit": {
		"on_update": "evaluation.permissions.clear_scope_cache",
		"on_trash": "evaluation.permissions.clear_scope_cache",
	},
	"Personality": {"on_update": "evaluation.permissions.clear_scope_cache"},
}

# ---------------------------------------------------------------------------
# Scheduled tasks
# ---------------------------------------------------------------------------
scheduler_events = {
	"daily": [
		"evaluation.tasks.expire_targets",
		"evaluation.tasks.refresh_observation_freshness",
	],
	"weekly": [
		"evaluation.tasks.flag_stale_intel",
	],
	"hourly": ["evaluation.tasks.recompute_priority_scores"],
}

# ---------------------------------------------------------------------------
# Roles are declared per-DocType in the JSON permissions; the role set above
# is created by evaluation.setup.create_roles on install.
# ---------------------------------------------------------------------------

_SCOPED_DOCTYPES = (
	"Army Chief",
	"Casualty Report",
	"Daily Activities",
	"Enemy Order of Battle",
	"Evaluation Score Card",
	"Force Arrangement",
	"Intel Report",
	"Operation Order",
	"Personality",
	"Situation Report",
	"Target",
	"Threat Assessment",
)  # keep in sync with evaluation.permissions.SCOPED_DOCTYPES (checked by tests)

permission_query_conditions = {
	**{dt: "evaluation.permissions.scoped_query" for dt in _SCOPED_DOCTYPES},
	"Evaluation Unit": "evaluation.permissions.evaluation_unit_query",
}

has_permission = {
	**{dt: "evaluation.permissions.has_unit_access" for dt in _SCOPED_DOCTYPES},
	"Evaluation Unit": "evaluation.permissions.has_evaluation_unit_access",
}

# ---------------------------------------------------------------------------
# Global search
# ---------------------------------------------------------------------------
global_search_doctypes = {
	"Default": [
		{"doctype": "Target", "index": 1},
		{"doctype": "Enemy Order of Battle", "index": 2},
		{"doctype": "Force Arrangement", "index": 3},
		{"doctype": "Daily Activities", "index": 4},
		{"doctype": "Intel Report", "index": 5},
		{"doctype": "Situation Report", "index": 6},
		{"doctype": "Operation Order", "index": 7},
		{"doctype": "Personality", "index": 8},
		{"doctype": "Evaluation Unit", "index": 9},
		{"doctype": "Threat Assessment", "index": 10},
	]
}

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------
fixtures = [
	{"dt": "Role", "filters": [["name", "like", "Evaluation%"]]},
	{"dt": "Workflow", "filters": [["document_type", "in", [
		"Daily Activities", "Intel Report", "Target", "Operation Order",
		"Situation Report", "Casualty Report", "Threat Assessment"]]]},
	{"dt": "Workflow State"},
	{"dt": "Workflow Action Master"},
	{"dt": "Notification", "filters": [["module", "in", ["Evaluation", "Activity Processing Engine", "Data Review Center"]]]},
	{"dt": "Dashboard", "filters": [["module", "in", ["Evaluation", "Activity Processing Engine", "Data Review Center"]]]},
	{"dt": "Dashboard Chart", "filters": [["module", "in", ["Evaluation", "Activity Processing Engine", "Data Review Center"]]]},
	{"dt": "Number Card", "filters": [["module", "in", ["Evaluation", "Activity Processing Engine", "Data Review Center"]]]},
	{"dt": "Report", "filters": [["module", "in", ["Evaluation", "Activity Processing Engine", "Data Review Center"]], ["is_standard", "=", "Yes"]]},
	{"dt": "Print Format", "filters": [["module", "in", ["Evaluation", "Activity Processing Engine", "Data Review Center"]]]},
]

# ---------------------------------------------------------------------------
# Boot, install, jinja
# ---------------------------------------------------------------------------
boot_session = ["evaluation.boot.boot_session"]

after_install = ["evaluation.setup.after_install"]
after_migrate = ["evaluation.setup.after_migrate"]
before_uninstall = ["evaluation.setup.before_uninstall"]

jinja = {
	"methods": [
		"evaluation.utils.get_force_display_name",
		"evaluation.utils.get_readiness_color",
		"evaluation.utils.get_unit_strength",
	],
	"filters": [
		"evaluation.utils.mask_coordinates",
		"evaluation.utils.format_mgrs",
	],
}

extend_doctype_class = {}
