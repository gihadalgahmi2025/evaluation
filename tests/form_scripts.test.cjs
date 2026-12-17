const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const vm = require("node:vm");

const root = path.resolve(__dirname, "..");

function loadFormScript(file) {
	const handlers = {};
	const context = {
		__: (message) => message,
		frappe: {
			ui: {
				form: {
					on(doctype, events) {
						handlers[doctype] = events;
					},
				},
			},
			utils: {
				escape_html(value) {
					return String(value).replace(/[&<>"']/g, (character) => ({
						"&": "&amp;",
						"<": "&lt;",
						">": "&gt;",
						'"': "&quot;",
						"'": "&#39;",
					})[character]);
				},
			},
		},
	};
	vm.runInNewContext(fs.readFileSync(path.join(root, file), "utf8"), context, { filename: file });
	return handlers;
}

test("Personality refresh uses the supported form intro API and escapes status text", () => {
	const handlers = loadFormScript("evaluation/public/js/personality.js");
	const introductions = [];
	const frm = {
		doc: { verification_status: "<img src=x onerror=alert(1)>" },
		set_intro: (...args) => introductions.push(args),
		is_new: () => true,
	};

	handlers.Personality.refresh(frm);

	assert.deepEqual(introductions, [["Verification Status: &lt;img src=x onerror=alert(1)&gt;", "blue"]]);
});

test("Daily Activities refresh displays its escaped extraction summary with the supported form intro API", () => {
	const handlers = loadFormScript("evaluation/public/js/daily_activities.js");
	const introductions = [];
	const frm = {
		doc: { entity_extraction_done: 1, extraction_summary: "<script>alert('x')</script>" },
		set_df_property() {},
		set_intro: (...args) => introductions.push(args),
		is_new: () => true,
	};

	handlers["Daily Activities"].refresh(frm);

	assert.deepEqual(introductions, [["Entities extracted: &lt;script&gt;alert(&#39;x&#39;)&lt;/script&gt;", "blue"]]);
});
