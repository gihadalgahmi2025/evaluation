# Copyright (c) 2026, Aljahmi and contributors
# For license information, please see license.txt
"""Evaluation - enemy reconnaissance app for Frappe Framework v16/v17.

Modules
-------
Evaluation                  Evaluation units, criteria, score cards, readiness & combat power
Geographic Management       Civil reference hierarchy (Country through Village)
Reconnaissance              Daily observations, geography, spread layers
Activity Processing Engine  Entity extraction from daily activities
Data Review Center          Review of extracted data before it reaches the central records
Order Of Battle             Force Arrangement (the enemy order of battle tree), logistics, fire support
Targeting                   Targets, CARVER/BDA analysis, target categories
Operations                  Operations orders, intel, situation reports, threat, casualties
Personnel                   Persons under evaluation, ranks, affiliations, dependents
"""

app_name = "evaluation"
app_title = "Evaluation"
app_publisher = "Aljahmi"
app_description = "Enemy reconnaissance: order of battle, daily observations, targets, and situation"
app_email = "gihadalgahmi@gmail.com"
app_license = "MIT"
app_version = "2.0.0"

required_apps = ["frappe"]

# ---------------------------------------------------------------------------
# Includes - loaded on every desk page
# ---------------------------------------------------------------------------
app_include_css = ["evaluation.bundle.css"]
app_include_js = ["evaluation.bundle.js"]
# soft module icons of the dock tiles and sidebar headers (`<name>-soft`)
app_include_icons = ["/assets/evaluation/icons/evaluation-icons.svg"]

# ---------------------------------------------------------------------------
# Desk navigation (Frappe v16)
# ---------------------------------------------------------------------------
# Each module ships a Sidebar (`<module>/sidebar/`) and a standard Workspace that
# is its landing page; the app's Dock (`dock/evaluation/`) lists the module
# sidebars in the order of the intelligence cycle.
# no `app_logo_url`: Navbar Settings picks the site logo from that hook, and one more
# entry would replace the ERPNext logo with the Frappe one on sites that run both
app_home = "/desk/evaluation"
add_to_apps_screen = [
	{
		"name": "evaluation",
		"logo": "/assets/evaluation/images/evaluation-logo.svg",
		"title": "Evaluation",
		"route": "/desk/evaluation",
		"has_permission": "evaluation.permissions.check_app_permission",
	}
]

doctype_js = {
	"Daily Activities": "public/js/daily_activities.js",
	"Force Arrangement": "public/js/force_arrangement.js",
	"Personality": "public/js/personality.js",
}

# tree view settings (filters, quick-add fields) of the app's tree DocTypes
doctype_tree_js = {
	"Activity Side": "public/js/tree/activity_side_tree.js",
	"Evaluation Unit": "public/js/tree/evaluation_unit_tree.js",
	"Force Arrangement": "public/js/tree/force_arrangement_tree.js",
	"Personality": "public/js/tree/personality_tree.js",
	"Target Category": "public/js/tree/target_category_tree.js",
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
	**{
		dt: {
			"on_update": "evaluation.geographic_management.service.invalidate",
			"after_delete": "evaluation.geographic_management.service.invalidate",
			"after_rename": "evaluation.geographic_management.service.invalidate",
		}
		for dt in ("Governorate", "District", "Sub-district", "Village")
	},
}

# The core Country is deliberately not registered here: it is never modified.
standard_queries = {
	dt: "evaluation.geographic_management.api.search_link"
	for dt in ("Governorate", "District", "Sub-district", "Village")
}
never_skip_patches = ["evaluation.geographic_management.migration"]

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
	"Data Review Queue": "evaluation.permissions.data_review_queue_query",
}

has_permission = {
	**{dt: "evaluation.permissions.has_unit_access" for dt in _SCOPED_DOCTYPES},
	"Evaluation Unit": "evaluation.permissions.has_evaluation_unit_access",
	"Data Review Queue": "evaluation.permissions.has_data_review_queue_access",
}

# ---------------------------------------------------------------------------
# Global search
# ---------------------------------------------------------------------------
global_search_doctypes = {
	"Default": [
		{"doctype": "Target", "index": 1},
		{"doctype": "Force Arrangement", "index": 2},
		{"doctype": "Daily Activities", "index": 3},
		{"doctype": "Intel Report", "index": 4},
		{"doctype": "Situation Report", "index": 5},
		{"doctype": "Operation Order", "index": 6},
		{"doctype": "Personality", "index": 7},
		{"doctype": "Evaluation Unit", "index": 8},
		{"doctype": "Threat Assessment", "index": 9},
	]
}

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------
# No ``fixtures``: roles, workflows, workspaces, reports, charts, cards,
# dashboards, notifications and print formats are created by
# ``evaluation.setup`` (idempotent) or shipped as standard module JSON.
# A fixtures list here would make ``bench export-fixtures`` dump records that
# belong to other apps (e.g. every Workflow State on the site).

# ---------------------------------------------------------------------------
# Boot, install, jinja
# ---------------------------------------------------------------------------
boot_session = ["evaluation.boot.boot_session"]

before_migrate = ["evaluation.geographic_management.migration.preflight"]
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
