# Source audit — 2026-12-12

This is a **partial static review**, not a complete audit or proof of installed-site behavior. Counts refer to the checkout, not an installed Frappe site. No database, demo generation, cleanup, migration, or bootstrap command was run.

## Environment and verification

- Python 3.11.2 and Node 22.22.3 were available; the project declares Python 3.14, Node 24 and Frappe v16. Frappe and Bench were not installed. Installation, assets, migrations, database integrity, permission behavior, UI, reports, and RTL/LTR were not verified.
- All 173 JSON files under `evaluation/` parsed successfully using Python's JSON parser. This does not validate their Frappe schema or runtime behavior.
- The source has 54 `test_*.py` files and 199 statically identified `test_*` functions/methods. These are not test-run totals. The Bench test suite could not be run; the README's historical claim of 196 passes was not independently verified.

## Static inventory summary

Eight modules are listed in `evaluation/modules.txt`: six business modules and two supporting modules. The 76 DocType JSON definitions contain 732 field definitions, including layout fields. Counts by module:

| Module | DocTypes |
| --- | ---: |
| Evaluation | 11 |
| Reconnaissance | 16 |
| Order Of Battle | 15 |
| Targeting | 6 |
| Operations | 15 |
| Personnel | 9 |
| Activity Processing Engine | 0 |
| Data Review Center | 4 |
| **Total** | **76** |

The 76 definitions comprise 34 child tables, 5 trees and 37 other DocTypes according to their JSON flags. The source also contains 19 distinct report JSON definitions, including all 17 named in `REPORT_SPECS`; 7 dashboard, 13 chart, 21 number-card, 8 workspace, 8 sidebar, 5 print-format and 4 notification JSON definitions. There are 6 workflow specifications and 2 email-template specifications in Python. These counts do not establish that any item is installed or working.

## Findings and discrepancies

1. **Data safety — legacy cleanup was not production-safe.** The previously existing `delete_demo_data` read a stored list of names, cancelled submitted documents and called forced deletion with permissions bypassed. It did not verify that a listed record had not subsequently been modified or repurposed. Cleanup now fails closed without touching the registry or records; Frappe runtime verification is pending. Do not run generation on production; use an isolated site and a verified restorable backup.
2. **Data integrity — partial creation is possible.** `evaluation/demo_data.py:517-527` commits each step separately, continues after exceptions and persists the in-memory registry even after a step rollback. Registry entries from rolled-back work may therefore remain. This is a static observation, not a reproduced database failure.
3. **Documentation — analytics counts conflicted.** The README overview previously stated 11 charts, 19 cards and 4 dashboards, while its bootstrap section stated 13, 21 and 7; the source has the latter counts. The source has 19 report JSON files, including 17 also described by the report builder, not merely 17 total. The README was updated to distinguish these counts.
4. **Tests — pass claim not reproducible here.** The previous unqualified claim of 196 passing tests was changed to identify it as historical. Static function counts cannot establish how many Frappe tests are discovered, pass, fail or skip.

## Scope remaining

The later [source inventory](source-inventory.json) contains the full JSON definitions, including field and permission declarations, and indexes other source artifacts. It does not establish effective validation rules, client events, permissions, or installed components. See [discovery and design](discovery-and-design.md) for methodology and the backlog. Security and permission isolation, translations, UX, workflow correctness, datasets, performance and integrations remain unverified. An authorized reviewer needs a disposable compatible Bench and test site to establish runtime results; do not use a production site for destructive testing.
