// Copyright (c) 2026, Aljahmi and contributors
// For license information, please see license.txt
frappe.ui.form.on("District", {
	setup(frm) {
		if (window.evaluation && window.evaluation.geographic) window.evaluation.geographic.setup(frm);
	},
});
