frappe.treeview_settings["Force Arrangement"] = {
	breadcrumb: "Order Of Battle",
	get_tree_root: false,
	filters: [{ fieldname: "evaluation_unit", label: __("Evaluation Unit"),
				fieldtype: "Link", options: "Evaluation Unit" }],
	fields: [
		{ fieldtype: "Data", fieldname: "name_div", label: __("Observed Unit Name"), reqd: true },
		{ fieldtype: "Link", fieldname: "size_div", label: __("Echelon"),
		  options: "Division Size" },
		{ fieldtype: "Int", fieldname: "estimated_strength", label: __("Estimated Strength") },
		{ fieldtype: "Link", fieldname: "evaluation_unit", label: __("Evaluation Unit"),
		  options: "Evaluation Unit",
		  description: __("Leave empty to inherit it from the parent unit.") },
	],
	extend_toolbar: false,
};
