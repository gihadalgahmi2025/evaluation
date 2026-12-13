// Copyright (c) 2026, Aljahmi and contributors
// For license information, please see license.txt
// Civil hierarchy UI helper. It never writes documents or calls operational APIs.
/* global frappe */

function evaluation_geographic_setup(frm) {
	if (!frm || !frm.set_query) return;
	const parents = { District: "governorate_name", "Sub-district": "directorate_name", Village: "sub_district" };
	const field = parents[frm.doctype];
	if (field) frm.set_query(field, () => ({ query: "evaluation.geographic_management.api.search_link" }));
	evaluation_geographic_refresh(frm);
}

function evaluation_geographic_lookup(frm, district, initial = false) {
	const request = (frm._evaluation_geographic_request || 0) + 1;
	frm._evaluation_geographic_request = request;
	if (!district) return;
	return frappe.call({
		method: "evaluation.geographic_management.api.get_ancestors",
		args: { level: "district", name: district },
	}).then((response) => {
		if (request !== frm._evaluation_geographic_request || frm.doc.directorate_name !== district) return;
		const governorate = response && response.message && response.message.governorate;
		if (initial) {
			// Loaded historical text is not assumed to have been derived from the
			// district. Only mark it as derived if the server confirms a match.
			if (governorate && (!frm.doc.governorate_name || frm.doc.governorate_name === governorate)) {
				frm._evaluation_previous_governorate = governorate;
				if (!frm.doc.governorate_name) frm.set_value("governorate_name", governorate);
			}
			return;
		}
		frm._evaluation_previous_governorate = governorate || null;
		if (governorate && frm.doc.governorate_name !== governorate) frm.set_value("governorate_name", governorate);
	}, () => {
		// Frappe reports the request error; never clear or invent historical data on failure.
	});
}

function evaluation_geographic_refresh(frm) {
	if (!frm || frm.doctype !== "Sub-district" || !frm.doc) return;
	const document = frm.doc.name || frm.doc.__name || null;
	if (frm._evaluation_geographic_document === document && (document || frm._evaluation_geographic_doc === frm.doc)) return;
	frm._evaluation_geographic_document = document;
	frm._evaluation_geographic_doc = frm.doc;
	frm._evaluation_previous_district = frm.doc.directorate_name || null;
	frm._evaluation_previous_governorate = null;
	frm._evaluation_geographic_request = (frm._evaluation_geographic_request || 0) + 1;
	if (frm.doc.directorate_name) return evaluation_geographic_lookup(frm, frm.doc.directorate_name, true);
}

function evaluation_geographic_changed(frm, field) {
	if (!frm || frm.doctype !== "Sub-district" || field !== "directorate_name" || !frm.doc) return;
	evaluation_geographic_refresh(frm);
	const district = frm.doc[field] || null;
	const previousDistrict = frm._evaluation_previous_district;
	const previousGovernorate = frm._evaluation_previous_governorate;
	if (previousDistrict && previousGovernorate && frm.doc.governorate_name === previousGovernorate && district !== previousDistrict) {
		// Clear only a value previously confirmed to come from the old parent.
		frm.set_value("governorate_name", null);
	}
	frm._evaluation_previous_district = district;
	frm._evaluation_previous_governorate = null;
	return evaluation_geographic_lookup(frm, district);
}

frappe.provide("evaluation.geographic");
window.evaluation.geographic.setup = evaluation_geographic_setup;
window.evaluation.geographic.refresh = evaluation_geographic_refresh;
window.evaluation.geographic.changed = evaluation_geographic_changed;
