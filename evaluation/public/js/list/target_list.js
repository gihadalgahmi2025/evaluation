frappe.listview_settings["Target"] = {
	add_fields: ["priority_range", "workflow_state", "target_type", "priority_score", "no_strike", "is_tst"],
	get_indicator(doc) {
		if (doc.no_strike) return [__("No Strike"), "gray", "no_strike,=,1"];
		if (["Rejected", "Closed"].includes(doc.workflow_state)) {
			return [__(doc.workflow_state), "darkgrey", `workflow_state,=,${doc.workflow_state}`];
		}
		const colors = { Critical: "red", High: "orange", Medium: "yellow", Low: "blue" };
		const priority = doc.priority_range || "Low";
		return [__(priority), colors[priority] || "gray", `priority_range,=,${priority}`];
	},
	onload(listview) {
		const managers = ["System Manager", "Evaluation Manager", "Evaluation Commander", "Evaluation Intel Officer"];
		if (!managers.some((role) => frappe.user.has_role(role))) return;
		listview.page.add_action_item(__("Recompute Priorities"), () => {
			frappe.call({
				method: "evaluation.targeting.doctype.target.target.recompute_priorities_now",
				freeze: true,
				callback: (r) => {
					frappe.show_alert({ message: __("{0} targets updated", [r.message || 0]), indicator: "green" });
					listview.refresh();
				},
			});
		});
	},
};
