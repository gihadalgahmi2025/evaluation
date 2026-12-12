// Copyright (c) 2026, Aljahmi and contributors
// For license information, please see license.txt
// Client script for Daily Activities — رابط محرك استخراج الكيانات والمراهنة المركزية

frappe.ui.form.on("Daily Activities", {
	refresh: function (frm) {
		// إظهار ملخص الاستخراج إذا كان قد تم معالجته
		if (frm.doc.entity_extraction_done) {
			frm.set_df_property("extraction_summary", "hidden", 0);
			if (frm.doc.extraction_summary) {
				frm.dashboard.set_message(
					`<span class="indicator indicator-info">${__("Entities extracted")}:</span> ${frappe.utils.escape_html(frm.doc.extraction_summary)}`,
					true
				);
			}
		}

		// زر استخراج الكيانات يدوياً (للأدوار المسموحة)
		if (!frm.is_new() && frm.doc.docstatus === 1) {
			frm.add_custom_button(__("Extract and Review Entities"), function () {
				frappe.call({
					method: "evaluation.activity_processing_engine.reprocess_activity",
					args: { activity: frm.doc.name },
					freeze: true,
					freeze_message: __("Extracting entities from the activity..."),
					callback: function (r) {
						if (r.message) {
							frm.reload_doc();
							frappe.msgprint({
								title: __("Extraction Complete"),
								message: r.message.summary || __("Entities extracted successfully."),
								indicator: "green"
							});
						}
					}
				});
			}, __("Processing"));
		}

		// زر عرض السجلات المرتبطة بالشخص
		if (frm.doc.military_division) {
			frm.add_custom_button(__("View Linked Formation"), function () {
				frappe.set_route("Form", "Force Arrangement", frm.doc.military_division);
			}, __("Formations"));
		}
	},

	before_save: function (frm) {
		// منع المستقبل
		if (frm.doc.start_of_event && frappe.datetime.get_date_diff(frm.doc.start_of_event, frappe.datetime.now_date()) > 0) {
			frappe.throw(__("The date cannot be in the future."));
		}
	},

	military_division: function (frm) {
		if (frm.doc.military_division) {
			frappe.call({
				method: "frappe.client.get_value",
				args: {
					doctype: "Force Arrangement",
					fieldname: ["current_posture", "governorate_name", "directorate_name", "evaluation_unit"],
					filters: { name: frm.doc.military_division }
				},
				callback: function (r) {
					if (r.message) {
						if (!frm.doc.governorate_name) frm.set_value("governorate_name", r.message.governorate_name);
						if (!frm.doc.directorate_name) frm.set_value("directorate_name", r.message.directorate_name);
						if (!frm.doc.evaluation_unit) frm.set_value("evaluation_unit", r.message.evaluation_unit);
					}
				}
			});
		}
	}
});
