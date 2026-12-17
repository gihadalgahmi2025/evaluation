// Copyright (c) 2026, Aljahmi and contributors
// For license information, please see license.txt
// Client script for Personality — ملف الشخص مع الأنشطة المرتبطة

frappe.ui.form.on("Personality", {
	refresh: function (frm) {
		// إظهار حالة التحقق
		if (frm.doc.verification_status) {
			let status_color = {
				"Unverified": "orange",
				"Under Review": "blue",
				"Verified": "green"
			}[frm.doc.verification_status] || "blue";
			frm.set_intro(
				`${frappe.utils.escape_html(__("Verification Status"))}: ${frappe.utils.escape_html(
					__(frm.doc.verification_status)
				)}`,
				status_color
			);
		}

		// زر عرض الأنشطة المرتبطة
		if (!frm.is_new()) {
			frm.add_custom_button(__("Activities Linked to This Person"), function () {
				frappe.set_route("List", "Daily Activities", {
					"person_links.personality": frm.doc.name
				});
			}, __("Activities"));
		}
	}
});
