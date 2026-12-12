frappe.treeview_settings["Personality"] = {
	breadcrumb: "Personnel",
	get_tree_root: false,
	fields: [
		{ fieldtype: "Data", fieldname: "personality_name", label: __("Full Name"), reqd: true },
		{ fieldtype: "Link", fieldname: "evaluation_unit", label: __("Evaluation Unit"),
		  options: "Evaluation Unit", reqd: true },
	],
	extend_toolbar: false,
};
