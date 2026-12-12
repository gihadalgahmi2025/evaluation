# Discovery, safety backlog and proposed learning architecture

This is a source-level index and design, **not** an installation audit or evidence of runtime behavior. No application modules are imported by the inventory generator, and no site or database is accessed.

## Reproduce the inventory

```sh
python tools/source_inventory.py
python -m unittest discover -s tests -v
```

`source-inventory.json` contains all JSON definitions verbatim, including every DocType field, flags, options, required/default/dependency properties, permissions, naming configuration, report definitions and navigation metadata. Find an entry under `metadata` by `definition.doctype` and `definition.name`. For Link, Dynamic Link and Table fields, consult each field's `fieldtype` and `options`; Dynamic Link options identify another field, not necessarily a fixed DocType. JSON definitions include layout fields as well as stored data fields. Standard Frappe fields, installed customizations, property setters and runtime schema are **not** included. The `doctype_index` maps definitions to controller files, statically declared methods and nearby client files. Controller method listings are a starting point for validation review, not an extraction of all validation logic. They exclude inherited and dynamically installed behavior.

The inventory also lists source workflow specifications, role declarations, selected hook expressions, report-builder filters/columns and SQL table names, statically decorated whitelisted functions, test methods, and the translation catalog's size and hash. It embeds complete chart, card, dashboard, workspace, sidebar and onboarding JSON definitions, including their declared references. Python query-report table extraction recognizes backtick-quoted `tab...` names only. Script reports, client registrations, runtime permissions and hooks require manual review; test names do not prove coverage. Hook expressions and decorators are extracted as source text using AST locations; they are not evaluated runtime settings. The workflow extractor handles the currently used literal row constructors only; it intentionally rejects arbitrary code. Review changes to source expressions rather than assuming inference is complete.

## Architecture and dependencies

- `modules.txt` declares eight modules. Standard Frappe metadata lives inside each module; `hooks.py` registers desk assets, document hooks, scope hooks and schedules.
- `setup.py`, `setup_data.py`, `bootstrap.py` and the builders prepare roles, custom fields, workflows, reference records and standard UI objects. `patches.txt` identifies migration scripts. These are site-mutating; none was run here.
- DocType controller modules and their clients depend on Frappe APIs. Existing row-scope behavior is implemented in `permissions.py` and registered in hooks. Metadata permissions alone do not prove effective access control.
- The review and processing components have their own Python packages and Frappe metadata; static names do not establish their data flow, authorization or failure recovery.
- Report metadata and builder specifications declare references; chart/card/dashboard metadata declares additional dependencies. These declarations do not prove that queries are correct, scoped, or consistent.
- Arabic messages are in `evaluation/translations/ar.csv`; `babel_extractors.csv` and `gettext_extractors.py` supplement extraction, and `evaluation/tests/test_translations.py` uses Frappe's catalog. The inventory reports catalog size, not translation quality or coverage.
- Native onboarding currently consists of one Module Onboarding and eight Onboarding Step JSON files. This is not complete DocType education.

## Verified source findings and implementation backlog

| Priority | Finding | Status / next verification |
| --- | --- | --- |
| Critical | Legacy demo cleanup trusted a name-only registry and used forced deletion with permissions bypassed, without proving provenance or checking changes. | Cleanup now fails closed before reading or changing anything. Verify on a disposable Frappe site; do not restore the old deletion logic. |
| High | Generation commits each stage separately and continues after errors; the in-memory registry can contain entries for work rolled back in a failed stage. | Existing generator is unchanged; never run it on production. Design a transactional replacement and test rollback on a disposable site. |
| High | Effective access control cannot be established from metadata alone. | Test role, unit scope, API, report, export and child access with actual users on an isolated site. No bypass is asserted without a reproducer. |
| High | Full controller validation, dynamic links and installed customizations are not captured semantically by the inventory. | Review actual controller code and compare against installed metadata; validate data without altering records. |
| Medium | Existing training material is not a field-by-field bilingual learning system. | Create reviewed curricula, accessible contextual help and completion evidence; do not infer educational content automatically from labels. |
| Medium | Translation catalog count cannot establish accuracy or coverage; RTL/LTR and print rendering are untested. | Run extraction and review translations with domain and language experts; exercise actual UI and PDF output. |
| Medium | Static test methods cannot establish runtime test count or coverage. | Run Bench tests with coverage in the specified environment; document all skips and errors. |
| Medium | Documentation had conflicting analytics counts and an unqualified historical test claim. | Corrected source counts and qualified test claim in README. Review remaining historical claims against an actual test site. |

## Proposed demo-data safety design — not implemented

Only fictional, non-operational data should be considered. Do not encode real people, actual coordinates, operational observations, targeting, weapons, attack planning or tactical scenarios. Existing legacy data must not be presumed safe or generated automatically.

1. Use a dedicated disposable site, explicit environment allowlist and administrator confirmation, with a verified restorable backup. A configuration flag alone is not proof that a site is disposable. Never operate on a production site.
2. Define a versioned manifest of intentionally synthetic, bilingual, non-operational records with a fixed seed and fixed reference clock. Preview produces a dependency-ordered plan, counts, links, collisions, warnings and content-policy validation without writes. A preview cannot establish database safety.
3. Preflight checks schema, mandatory fields, parent-child rules, cycles and references, and rejects collisions or unapproved mutations. Child rows are written through their parent. Validate the actual transaction before committing; any failure rolls back both records and provenance. Avoid per-stage partial commits and process-global registries.
4. Record provenance transactionally using an immutable dataset instance identifier, creation identity, document creation metadata and a canonical post-insert snapshot/hash. Names alone, an editable comment or the registry alone are insufficient. Consider generated side effects and child documents explicitly; unknown side effects block cleanup.
5. A future cleanup preview must compare provenance, owner, creation metadata, version history and current content, inspect incoming references, detect name reuse, and fail closed for missing or uncertain evidence, modifications, external links or absent audit history. Lock and recheck within the same transaction to reduce races. Do not use forced deletion or ignore permissions. Submitted documents, lifecycle hooks, cascading effects and the framework's transaction semantics need dedicated site tests. Even a matching hash is not a guarantee of ownership.
6. Default to retaining records; restore a disposable-site snapshot or destroy the disposable site via an authorized environment administrator rather than implementing automatic deletion. The legacy cleanup entry point now refuses all cleanup.
7. Tests must cover determinism, collisions, rollback, injected failure, renamed/recreated/edited records, registry tampering, references, concurrent edits, permissions and cross-site isolation. Arabic and English examples require human review. This is a proposal, not a claim that such tests or functionality exist.

## Proposed onboarding architecture — not implemented

A searchable help center can map a module and DocType to reviewed, versioned source content. Metadata may list field names, types, constraints and links, but must not invent meanings or validation rules. Every lesson requires an author, reviewer, version, language, last-verified schema version and evidence links to controllers and UI. Changes in schema should flag lessons for review, not silently publish generic explanations.

Each record guide should cover actual navigation, required inputs, relationship prerequisites, lifecycle actions only when verified, safe error recovery, search/report access, fictional non-operational exercises and an assessment with explicit expected outcomes. Child tables should explain the parent context; hidden/layout fields should be distinguished from editable input. Publish Arabic and English as independently reviewed content, preserve technical identifiers, and test RTL/LTR, accessibility and mixed-direction text. Do not expose help content or links that bypass the user's document and field permissions.

Progress must be scoped to the signed-in user, separately store last visited and completed states, and require explicit exercise or assessment evidence before completion. Support reset/review without changing business records; minimize retained assessment data and test unauthorized read/write access. Use native Frappe UI and permission primitives where verified, but do not assume any particular API works before a compatible runtime test. No progress store, lessons, assessments or UI are implemented here.

## Runtime blockers

Python 3.11.2 and Node 22.22.3 are available here, not the declared Python 3.14 / Node 24 stack. Frappe and Bench are absent. Installation, migration, assets, report data, translations against Frappe, permission isolation, workflow behavior, database integrity, browser navigation, RTL/LTR, and all application integration tests remain unverified. No production or test site was touched.
