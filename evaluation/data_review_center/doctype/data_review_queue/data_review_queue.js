// Copyright (c) 2026, Aljahmi and contributors
// For license information, please see license.txt
// مركز المراجعة: اعتماد / رفض / دمج / أرشفة العناصر المستخرجة من الأنشطة اليومية

frappe.ui.form.on("Data Review Queue", {
	refresh(frm) {
		if (frm.is_new() || frm.doc.status !== "Pending Review" || !frm.perm[0].write) return;

		const decide = (decision, extra_fields = []) => {
			const fields = [
				{
					fieldname: "final_value",
					fieldtype: "Small Text",
					label: __("Final Value"),
					default: frm.doc.proposed_value,
				},
				...extra_fields,
				{ fieldname: "notes", fieldtype: "Small Text", label: __("Notes") },
			];
			frappe.prompt(
				fields,
				(values) => {
					frm.call("decide", { decision, ...values }).then(() => frm.reload_doc());
				},
				__(decision),
				__("Confirm")
			);
		};

		frm.add_custom_button(__("Approve"), () => decide("Approved"), __("Decision"));
		frm.add_custom_button(__("Reject"), () => decide("Rejected"), __("Decision"));
		if (frm.doc.item_type === "Personality") {
			frm.add_custom_button(
				__("Merge"),
				() =>
					decide("Merged", [
						{
							fieldname: "merge_into",
							fieldtype: "Link",
							options: "Personality",
							label: __("Merge Into"),
							reqd: 1,
						},
					]),
				__("Decision")
			);
		}
		frm.add_custom_button(__("Archive"), () => decide("Archived"), __("Decision"));
	},
});
