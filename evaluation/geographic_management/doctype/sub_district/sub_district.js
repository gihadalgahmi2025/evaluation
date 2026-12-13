// Copyright (c) 2026, Aljahmi and contributors
// For license information, please see license.txt
frappe.ui.form.on("Sub-district", {
	setup(frm) {
		if (window.evaluation && window.evaluation.geographic) window.evaluation.geographic.setup(frm);
	},
	refresh(frm) {
		if (window.evaluation && window.evaluation.geographic) window.evaluation.geographic.refresh(frm);
	},
	directorate_name(frm) {
		if (window.evaluation && window.evaluation.geographic) window.evaluation.geographic.changed(frm, "directorate_name");
	},
});
