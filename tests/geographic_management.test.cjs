const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const vm = require("node:vm");

const root = path.resolve(__dirname, "..");

function environment() {
	const calls = [];
	const handlers = {};
	const context = { console, Promise };
	context.window = context;
	context.frappe = {
		provide(name) {
			let target = context;
			for (const part of name.split(".")) target = target[part] ||= {};
		},
		call(options) {
			return new Promise((resolve, reject) => calls.push({ options, resolve, reject }));
		},
		ui: { form: { on(name, value) { handlers[name] = value; } } },
	};
	const load = (file) => vm.runInNewContext(fs.readFileSync(path.join(root, file), "utf8"), context, { filename: file });
	load("evaluation/public/js/geographic_management.js");
	return { context, calls, handlers, load };
}

function form(name = "S1", district = null, governorate = null) {
	const frm = {
		doctype: "Sub-district",
		doc: { name, directorate_name: district, governorate_name: governorate },
		changes: [],
		set_value(field, value) { this.changes.push([field, value]); this.doc[field] = value; },
		set_query(field, factory) { this.query = { field, value: factory() }; },
	};
	return frm;
}

const tick = () => Promise.resolve();

function resolve(call, governorate) {
	call.resolve({ message: { governorate } });
	return tick();
}

test("parent Link queries are configured only for the three app-owned child levels", () => {
	const { context } = environment();
	for (const [doctype, field] of [["District", "governorate_name"], ["Sub-district", "directorate_name"], ["Village", "sub_district"]]) {
		const frm = form();
		frm.doctype = doctype;
		context.evaluation.geographic.setup(frm);
		assert.equal(frm.query.field, field);
		assert.equal(frm.query.value.query, "evaluation.geographic_management.api.search_link");
	}
	const governorate = form();
	governorate.doctype = "Governorate";
	context.evaluation.geographic.setup(governorate);
	assert.equal(governorate.query, undefined);
});

test("initial lookup fills an empty governorate from a known district", async () => {
	const { context, calls } = environment();
	const frm = form("S1", "D1");
	context.evaluation.geographic.refresh(frm);
	assert.equal(calls[0].options.args.name, "D1");
	await resolve(calls[0], "G1");
	assert.equal(frm.doc.governorate_name, "G1");
	assert.equal(frm._evaluation_previous_governorate, "G1");
});

test("unrelated historical governorate is preserved on initial lookup and parent change", async () => {
	const { context, calls } = environment();
	const frm = form("S1", "D1", "historical");
	context.evaluation.geographic.refresh(frm);
	await resolve(calls[0], "G1");
	assert.equal(frm.doc.governorate_name, "historical");
	assert.equal(frm._evaluation_previous_governorate, null);
	frm.doc.directorate_name = "D2";
	context.evaluation.geographic.changed(frm, "directorate_name");
	await resolve(calls[1], null);
	assert.equal(frm.doc.governorate_name, "historical");
});

test("confirmed derived governorate is cleared only when changing away from its district", async () => {
	const { context, calls } = environment();
	const frm = form("S1", "D1", "G1");
	context.evaluation.geographic.refresh(frm);
	await resolve(calls[0], "G1");
	frm.doc.directorate_name = "D2";
	context.evaluation.geographic.changed(frm, "directorate_name");
	assert.equal(frm.doc.governorate_name, null);
	await resolve(calls[1], null);
	assert.equal(frm.doc.governorate_name, null);
});

test("a new known district updates the governorate", async () => {
	const { context, calls } = environment();
	const frm = form("S1", null, "historical");
	context.evaluation.geographic.refresh(frm);
	frm.doc.directorate_name = "D2";
	context.evaluation.geographic.changed(frm, "directorate_name");
	await resolve(calls[0], "G2");
	assert.equal(frm.doc.governorate_name, "G2");
});

test("stale district responses cannot overwrite newer choices", async () => {
	const { context, calls } = environment();
	const frm = form("S1");
	context.evaluation.geographic.refresh(frm);
	frm.doc.directorate_name = "D1";
	context.evaluation.geographic.changed(frm, "directorate_name");
	frm.doc.directorate_name = "D2";
	context.evaluation.geographic.changed(frm, "directorate_name");
	await resolve(calls[1], "G2");
	await resolve(calls[0], "G1");
	assert.equal(frm.doc.governorate_name, "G2");
});

test("switching documents invalidates an in-flight response", async () => {
	const { context, calls } = environment();
	const frm = form("S1", "D1");
	context.evaluation.geographic.refresh(frm);
	frm.doc = { name: "S2", directorate_name: "D2", governorate_name: "historical" };
	context.evaluation.geographic.refresh(frm);
	await resolve(calls[0], "G1");
	assert.equal(frm.doc.governorate_name, "historical");
	await resolve(calls[1], "G2");
	assert.equal(frm.doc.governorate_name, "historical");
});

test("a failed lookup leaves historical data untouched", async () => {
	const { context, calls } = environment();
	const frm = form("S1", "D1", "historical");
	context.evaluation.geographic.refresh(frm);
	calls[0].reject(new Error("network"));
	await tick();
	assert.equal(frm.doc.governorate_name, "historical");
});

test("canonical form scripts use the namespaced helper and register Sub-district change", () => {
	const { context, handlers, load } = environment();
	for (const name of ["governorate", "district", "sub_district", "village"]) {
		load(`evaluation/geographic_management/doctype/${name}/${name}.js`);
	}
	assert.deepEqual(Object.keys(handlers), ["Governorate", "District", "Sub-district", "Village"]);
	assert.equal(typeof handlers["Sub-district"].directorate_name, "function");
	assert.equal(typeof handlers["Sub-district"].refresh, "function");
	assert.equal(typeof context.evaluation.geographic.setup, "function");
});
