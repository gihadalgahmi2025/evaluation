# 02 — جرد DocTypes والحقول والصلاحيات / DocType inventory

لقطة أصلية قبل النقل؛ أسماء المسارات أدناه هي مسارات Git الأصلية. روابط `Link/Table/Table MultiSelect` تُذكر عند وجودها داخل التطبيق؛ روابط Frappe الخارجية تُذكر بالأسماء دون ادعاء وجود ملفات لها في Evaluation. `—` يعني لا قيمة في JSON. يُعدّ Child Table جزءاً من المستهلك الأب، والصلاحيات الفعلية له من الأب.

## الملخص

- 76 DocType في 7 وحدات ذات تعريفات؛ Activity Processing Engine بلا DocTypes.
- 8 وحدات مسجلة قبل التغيير؛ لا `Geographic Management` أو `Country` محلي.
- النسخ التاريخية للتعريفات المدنية الثلاثة: [Governorate](legacy/governorate.json)، [Governorate Directorate](legacy/governorate_directorate.json)، [Insulation](legacy/insulation.json). هذه نسخ جرد خارج مجلد التطبيق وليست تعريفات نشطة.

## تعريفات geography الحالية

- **Governorate** — `evaluation/reconnaissance/doctype/governorate/governorate.json`؛ module `Reconnaissance`؛ `autoname=field:governorate_name`؛ `title_field=governorate_name`؛ `track_changes=1`؛ `allow_rename=1`؛ مراجع داخلة: Intel Report.governorate, Force Arrangement.governorate_name, Personality.governorate_name, Personality.governorates_name, Daily Activities.governorate_name, Daily Activity Spread Line.governorate_name, Geographic Spread.governorate_name, Governorate Directorate.governorate_name, Management spread.governorate_name, Movement Method.governorate_name, Tactic spread.governorate_name, Target.governorate.
- **Governorate Directorate** — `evaluation/reconnaissance/doctype/governorate_directorate/governorate_directorate.json`؛ module `Reconnaissance`؛ `autoname=field:directorate_name`؛ `title_field=directorate_name`؛ `track_changes=1`؛ `allow_rename=1`؛ مراجع داخلة: Intel Report.directorate, Force Arrangement.directorate_name, Personality.directorate_name, Personality.directorates_name, Daily Activities.directorate_name, Daily Activity Spread Line.directorate_name, Geographic Spread.directorate_name, Insulation.directorate_name, Management spread.directorate_name, Movement Method.directorate_name, Tactic spread.directorate_name, Target.directorate.
- **Insulation** — `evaluation/reconnaissance/doctype/insulation/insulation.json`؛ module `Reconnaissance`؛ `autoname=naming_series:`؛ `title_field=insulation`؛ `track_changes=1`؛ `allow_rename=1`؛ مراجع داخلة: Intel Report.insulation, Force Arrangement.insulation, Personality.insulation, Personality.insulations, Daily Activities.insulation, Target.insulation.
- **Geolocation** — `evaluation/reconnaissance/doctype/geolocation/geolocation.json`؛ module `Reconnaissance`؛ `autoname=field:name1`؛ `title_field=—`؛ `track_changes=1`؛ `allow_rename=1`؛ مراجع داخلة: Target.geolocation.
- **Geographic Spread** — `evaluation/reconnaissance/doctype/geographic_spread/geographic_spread.json`؛ module `Reconnaissance`؛ `autoname=—`؛ `title_field=—`؛ `track_changes=0`؛ `allow_rename=1`؛ مراجع داخلة: Force Arrangement.geographice_spread.

## الجرد الكامل حسب الوحدة

### Reconnaissance

DocTypes: 16. المسار الأساسي: `evaluation/reconnaissance/`.

#### Activity Reporter

- المسار: `evaluation/reconnaissance/doctype/activity_reporter/activity_reporter.json`
- module: `Reconnaissance`؛ controller: `evaluation/reconnaissance/doctype/activity_reporter/activity_reporter.py`؛ JS: `evaluation/reconnaissance/doctype/activity_reporter/activity_reporter.js`؛ child: `0`؛ `autoname=field:the_employee_name`؛ `title_field=—`؛ `track_changes=1`
- مراجع صادرة: —
- مراجع داخلة من التطبيق: Daily Activities.activity_reporter
- صلاحيات JSON: System Manager (create, delete, email, export, print, read, report, share, write); Evaluation Manager (create, delete, email, export, print, read, report, share, write); Evaluation User (email, export, print, read, report, share); Evaluation (email, export, print, read, report, share)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `the_employee_name` | Data | The Employee Name |  | reqd=1, unique=1, in_list_view=1 |

#### Activity Side

- المسار: `evaluation/reconnaissance/doctype/activity_side/activity_side.json`
- module: `Reconnaissance`؛ controller: `evaluation/reconnaissance/doctype/activity_side/activity_side.py`؛ JS: `evaluation/reconnaissance/doctype/activity_side/activity_side.js`؛ child: `0`؛ `autoname=field:side_name`؛ `title_field=side_name`؛ `track_changes=1`
- مراجع صادرة: old_parent → Activity Side; parent_activity_side → Activity Side
- مراجع داخلة من التطبيق: Situation Activity Link.activity_side; Activity Side.old_parent; Activity Side.parent_activity_side; Daily Activities.activity_side
- صلاحيات JSON: System Manager (create, delete, email, export, print, read, report, share, write); Evaluation Manager (create, delete, email, export, print, read, report, share, write); Evaluation User (email, export, print, read, report, share); Evaluation (email, export, print, read, report, share)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `side_name` | Data | Activity Side Name |  | reqd=1, unique=1, in_list_view=1 |
| `lft` | Int | Left |  | read_only=1, hidden=1 |
| `rgt` | Int | Right |  | read_only=1, hidden=1 |
| `is_group` | Check | Is Group |  | default=0 |
| `old_parent` | Link | Old Parent | Activity Side | hidden=1 |
| `parent_activity_side` | Link | Parent Activity Side | Activity Side |  |

#### Activity Worker

- المسار: `evaluation/reconnaissance/doctype/activity_worker/activity_worker.json`
- module: `Reconnaissance`؛ controller: `evaluation/reconnaissance/doctype/activity_worker/activity_worker.py`؛ JS: `evaluation/reconnaissance/doctype/activity_worker/activity_worker.js`؛ child: `0`؛ `autoname=field:worker_name`؛ `title_field=—`؛ `track_changes=1`
- مراجع صادرة: —
- مراجع داخلة من التطبيق: Daily Activities.activity_worker
- صلاحيات JSON: System Manager (create, delete, email, export, print, read, report, share, write); Evaluation Manager (create, delete, email, export, print, read, report, share, write); Evaluation User (email, export, print, read, report, share); Evaluation (email, export, print, read, report, share)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `worker_name` | Data | Worker Name |  | reqd=1, unique=1, in_list_view=1 |

#### Daily Activities

- المسار: `evaluation/reconnaissance/doctype/daily_activities/daily_activities.json`
- module: `Reconnaissance`؛ controller: `evaluation/reconnaissance/doctype/daily_activities/daily_activities.py`؛ JS: `evaluation/reconnaissance/doctype/daily_activities/daily_activities.js`؛ child: `0`؛ `autoname=naming_series:`؛ `title_field=the_topic`؛ `track_changes=1`
- مراجع صادرة: activity_side → Activity Side; evaluation_unit → Evaluation Unit; activity_worker → Activity Worker; activity_reporter → Activity Reporter; public_activity → Public Activity; military_division → Force Arrangement; readiness_changes → Daily Activity Readiness Line; spread_changes → Daily Activity Spread Line; operation_order → Operation Order; linked_target → Target; situation_report → Situation Report; inferred_posture → Combat Posture; auto_intel_report → Intel Report; operation_task_links → Daily Activity Task Link; governorate_name → Governorate; directorate_name → Governorate Directorate; insulation → Insulation; amended_from → Daily Activities; workflow_state → Workflow State
- مراجع داخلة من التطبيق: Data Change Log.source_activity; Data Review Decision.source_activity; Data Review Queue.source_activity; Entity Match Candidate.source_activity; Intel Report.source_daily_activity; Situation Activity Link.linked_activity; Force Arrangement.last_daily_activity; Daily Activities.amended_from; Target Bda Line.linked_activity
- صلاحيات JSON: System Manager (amend, cancel, create, delete, email, export, print, read, report, share, submit, write); Evaluation Manager (create, delete, email, export, import, print, read, report, share, submit, write); Evaluation User (create, email, export, import, print, read, report, share, write); Evaluation (create, email, export, print, read, report, share, write); Evaluation Intel Officer (amend, cancel, create, email, export, print, read, report, share, submit, write)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `section_break_bzunl` | Section Break |  |  |  |
| `naming_series` | Select | Series | DA-ACTIV.-.##### | hidden=1, default=DA-ACTIV.-.##### |
| `activity_side` | Link | Collection Side | Activity Side | reqd=1, in_list_view=1, in_standard_filter=1 |
| `evaluation_unit` | Link | Evaluation Unit | Evaluation Unit | reqd=1, search_index=1, in_standard_filter=1 |
| `date` | Datetime | Date and Time of Registration |  | search_index=1, default=Today |
| `column_break_pbqfm` | Column Break |  |  |  |
| `activity_worker` | Link | Observer | Activity Worker | in_list_view=1, in_standard_filter=1 |
| `today` | Select | Weekday | Saturday / Sunday / Monday / Tuesday / Wednesday / Thursday / Friday | read_only=1 |
| `column_break_srqz` | Column Break |  |  |  |
| `activity_reporter` | Link | Reporting Source | Activity Reporter | in_list_view=1, in_standard_filter=1 |
| `start_of_event` | Date | Observation Date |  | in_list_view=1, in_standard_filter=1 |
| `column_break_gmgf` | Column Break |  |  |  |
| `creator_of_the_report` | Data | Creator of the report |  | read_only=1 |
| `text_and_note_section` | Section Break | Text and Notes |  |  |
| `the_topic` | Small Text | Observation Topic |  | reqd=1, in_list_view=1 |
| `notes` | Small Text | Notes |  |  |
| `column_break_uwcne` | Column Break |  |  |  |
| `text_summary` | Small Text | Additional details |  |  |
| `text` | Small Text | Text |  | hidden=1 |
| `detailed_classifications_section` | Section Break | Detailed Classifications |  |  |
| `public_activity` | Link | Observed Activity Type | Public Activity |  |
| `column_break_xky5l` | Column Break |  |  |  |
| `military_division` | Link | Observed Enemy Unit | Force Arrangement | reqd=1, search_index=1, in_list_view=1, in_standard_filter=1 |
| `column_break_xchy` | Column Break |  |  |  |
| `readiness_changes_section` | Section Break | Readiness Changes |  |  |
| `readiness_changes` | Table | Readiness Changes | Daily Activity Readiness Line |  |
| `spread_changes_section` | Section Break | Spread Changes |  |  |
| `spread_map` | Geolocation | Spread Map |  |  |
| `spread_changes` | Table | Spread Changes | Daily Activity Spread Line |  |
| `c2_links_section` | Section Break | Intelligence Links |  |  |
| `operation_order` | Link | Observed Enemy Operation | Operation Order | search_index=1 |
| `column_break_c2l1` | Column Break |  |  |  |
| `operation_task` | Data | Operation Task Code |  | read_only=1 |
| `column_break_c2l2` | Column Break |  |  |  |
| `linked_target` | Link | Linked Target | Target | search_index=1, read_only=1 |
| `situation_report` | Link | Situation Report | Situation Report | search_index=1, read_only=1 |
| `generates_intel` | Check | Create Intel Report |  | default=1 |
| `generates_target` | Check | Nominate Target |  | default=0 |
| `inferred_posture` | Link | Inferred Posture | Combat Posture | search_index=1, read_only=1 |
| `auto_intel_report` | Link | Auto Intel Report | Intel Report | search_index=1, read_only=1 |
| `operation_task_links` | Table | Operation Task Links | Daily Activity Task Link |  |
| `geographic_dependency` | Section Break | Geographic Dependency |  |  |
| `governorate_name` | Link | Governorate Name | Governorate | search_index=1, fetch_from=directorate_name.governorate_name |
| `column_break_txcb` | Column Break |  |  |  |
| `directorate_name` | Link | Directorate Name | Governorate Directorate | search_index=1, fetch_from=insulation.directorate_name |
| `column_break_ryvq` | Column Break |  |  |  |
| `insulation_name` | Data | Insulation Name |  | read_only=1, fetch_from=insulation.insulation |
| `insulation` | Link | Insulation | Insulation | search_index=1 |
| `section_break_zduu` | Section Break | Getting Ready |  |  |
| `augmentation_and_reduction_div` | Select | Observed Strength Change |  / Enhanced / Reduced / Normal | in_list_view=1, in_standard_filter=1 |
| `amended_from` | Link | Amended From | Daily Activities | search_index=1, read_only=1 |
| `workflow_state` | Link | Workflow State | Workflow State | read_only=1, hidden=1 |

#### Daily Activity Readiness Line

- المسار: `evaluation/reconnaissance/doctype/daily_activity_readiness_line/daily_activity_readiness_line.json`
- module: `Reconnaissance`؛ controller: `evaluation/reconnaissance/doctype/daily_activity_readiness_line/daily_activity_readiness_line.py`؛ JS: `evaluation/reconnaissance/doctype/daily_activity_readiness_line/daily_activity_readiness_line.js`؛ child: `1`؛ `autoname=—`؛ `title_field=—`؛ `track_changes=0`
- مراجع صادرة: readiness_metric → Readiness Metric
- مراجع داخلة من التطبيق: Daily Activities.readiness_changes
- صلاحيات JSON: — (Child Table أو لا permissions)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `readiness_metric` | Link | Readiness Metric | Readiness Metric |  |
| `item_name` | Data | Item Name |  | reqd=1, in_list_view=1 |
| `item_group` | Select | Item Group |  / Personnel / Equipment / General | in_list_view=1 |
| `baseline` | Float | Baseline |  | in_list_view=1, read_only=1 |
| `adjustment` | Float | Adjustment |  | in_list_view=1 |
| `resulting` | Float | Resulting |  | in_list_view=1, read_only=1 |
| `notes` | Small Text | Notes |  |  |

#### Daily Activity Spread Line

- المسار: `evaluation/reconnaissance/doctype/daily_activity_spread_line/daily_activity_spread_line.json`
- module: `Reconnaissance`؛ controller: `evaluation/reconnaissance/doctype/daily_activity_spread_line/daily_activity_spread_line.py`؛ JS: `evaluation/reconnaissance/doctype/daily_activity_spread_line/daily_activity_spread_line.js`؛ child: `1`؛ `autoname=—`؛ `title_field=—`؛ `track_changes=0`
- مراجع صادرة: governorate_name → Governorate; directorate_name → Governorate Directorate
- مراجع داخلة من التطبيق: Daily Activities.spread_changes
- صلاحيات JSON: — (Child Table أو لا permissions)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `spread_type` | Select | Spread Type |  / Geographic / Tactic / Management | reqd=1, in_list_view=1 |
| `latitude` | Data | Latitude |  | in_list_view=1 |
| `longitude` | Data | Longitude |  | in_list_view=1 |
| `category` | Data | Category |  | in_list_view=1 |
| `governorate_name` | Link | Governorate Name | Governorate | search_index=1 |
| `directorate_name` | Link | Directorate Name | Governorate Directorate | search_index=1 |
| `notes` | Small Text | Notes |  |  |

#### Daily Activity Task Link

- المسار: `evaluation/reconnaissance/doctype/daily_activity_task_link/daily_activity_task_link.json`
- module: `Reconnaissance`؛ controller: `evaluation/reconnaissance/doctype/daily_activity_task_link/daily_activity_task_link.py`؛ JS: `evaluation/reconnaissance/doctype/daily_activity_task_link/daily_activity_task_link.js`؛ child: `1`؛ `autoname=—`؛ `title_field=—`؛ `track_changes=1`
- مراجع صادرة: —
- مراجع داخلة من التطبيق: Daily Activities.operation_task_links
- صلاحيات JSON: — (Child Table أو لا permissions)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `operation_task_row` | Data | Operation Task Row |  |  |
| `task_code` | Data | Task Code |  | in_list_view=1 |
| `task_description` | Small Text | Task Description |  | read_only=1 |
| `contribution_pct` | Percent | Contribution % |  | in_list_view=1, default=25 |

#### Geographic Spread

- المسار: `evaluation/reconnaissance/doctype/geographic_spread/geographic_spread.json`
- module: `Reconnaissance`؛ controller: `evaluation/reconnaissance/doctype/geographic_spread/geographic_spread.py`؛ JS: `evaluation/reconnaissance/doctype/geographic_spread/geographic_spread.js`؛ child: `1`؛ `autoname=—`؛ `title_field=—`؛ `track_changes=0`
- مراجع صادرة: governorate_name → Governorate; directorate_name → Governorate Directorate
- مراجع داخلة من التطبيق: Force Arrangement.geographice_spread
- صلاحيات JSON: — (Child Table أو لا permissions)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `governorate_name` | Link | Governorate Name | Governorate | search_index=1, in_list_view=1, fetch_from=directorate_name.governorate_name |
| `directorate_name` | Link | Directorate Name | Governorate Directorate | search_index=1, in_list_view=1 |
| `latitude` | Data | Latitude |  | in_list_view=1 |
| `longitude` | Data | Longitude |  | in_list_view=1 |
| `category` | Data | Category |  | in_list_view=1 |

#### Geolocation

- المسار: `evaluation/reconnaissance/doctype/geolocation/geolocation.json`
- module: `Reconnaissance`؛ controller: `evaluation/reconnaissance/doctype/geolocation/geolocation.py`؛ JS: `evaluation/reconnaissance/doctype/geolocation/geolocation.js`؛ child: `0`؛ `autoname=field:name1`؛ `title_field=—`؛ `track_changes=1`
- مراجع صادرة: —
- مراجع داخلة من التطبيق: Target.geolocation
- صلاحيات JSON: System Manager (create, delete, email, export, print, read, report, share, write)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `name1` | Data | Name |  | reqd=1, unique=1, in_list_view=1, in_standard_filter=1 |
| `address` | Data | Address |  | in_list_view=1, in_standard_filter=1 |
| `map` | Geolocation | Map |  |  |
| `column_break_zblr` | Column Break |  |  |  |
| `date` | Date | Date |  | search_index=1, in_list_view=1, in_standard_filter=1, default=Today |
| `section_break_bepc` | Section Break |  |  |  |

#### Governorate

- المسار: `evaluation/reconnaissance/doctype/governorate/governorate.json`
- module: `Reconnaissance`؛ controller: `evaluation/reconnaissance/doctype/governorate/governorate.py`؛ JS: `evaluation/reconnaissance/doctype/governorate/governorate.js`؛ child: `0`؛ `autoname=field:governorate_name`؛ `title_field=governorate_name`؛ `track_changes=1`
- مراجع صادرة: —
- مراجع داخلة من التطبيق: Intel Report.governorate; Force Arrangement.governorate_name; Personality.governorate_name; Personality.governorates_name; Daily Activities.governorate_name; Daily Activity Spread Line.governorate_name; Geographic Spread.governorate_name; Governorate Directorate.governorate_name; Management spread.governorate_name; Movement Method.governorate_name; Tactic spread.governorate_name; Target.governorate
- صلاحيات JSON: System Manager (create, delete, email, export, print, read, report, share, write); Evaluation Manager (create, delete, email, export, import, print, read, report, share, write); Evaluation User (email, export, print, read, report, share); Evaluation (email, export, print, read, report, share)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `governorate_name` | Data | Governorate Name |  | reqd=1, unique=1, in_list_view=1, in_standard_filter=1 |

#### Governorate Directorate

- المسار: `evaluation/reconnaissance/doctype/governorate_directorate/governorate_directorate.json`
- module: `Reconnaissance`؛ controller: `evaluation/reconnaissance/doctype/governorate_directorate/governorate_directorate.py`؛ JS: `evaluation/reconnaissance/doctype/governorate_directorate/governorate_directorate.js`؛ child: `0`؛ `autoname=field:directorate_name`؛ `title_field=directorate_name`؛ `track_changes=1`
- مراجع صادرة: governorate_name → Governorate
- مراجع داخلة من التطبيق: Intel Report.directorate; Force Arrangement.directorate_name; Personality.directorate_name; Personality.directorates_name; Daily Activities.directorate_name; Daily Activity Spread Line.directorate_name; Geographic Spread.directorate_name; Insulation.directorate_name; Management spread.directorate_name; Movement Method.directorate_name; Tactic spread.directorate_name; Target.directorate
- صلاحيات JSON: System Manager (create, delete, email, export, print, read, report, share, write); Evaluation Manager (create, delete, email, export, import, print, read, report, share, write); Evaluation User (email, export, print, read, report, share); Evaluation (email, export, print, read, report, share)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `directorate_name` | Data | Directorate Name |  | reqd=1, unique=1, in_list_view=1, in_standard_filter=1 |
| `governorate_name` | Link | Governorate Name | Governorate | reqd=1, search_index=1, in_list_view=1, in_standard_filter=1 |

#### Insulation

- المسار: `evaluation/reconnaissance/doctype/insulation/insulation.json`
- module: `Reconnaissance`؛ controller: `evaluation/reconnaissance/doctype/insulation/insulation.py`؛ JS: `evaluation/reconnaissance/doctype/insulation/insulation.js`؛ child: `0`؛ `autoname=naming_series:`؛ `title_field=insulation`؛ `track_changes=1`
- مراجع صادرة: directorate_name → Governorate Directorate
- مراجع داخلة من التطبيق: Intel Report.insulation; Force Arrangement.insulation; Personality.insulation; Personality.insulations; Daily Activities.insulation; Target.insulation
- صلاحيات JSON: System Manager (create, delete, email, export, print, read, report, share, write); Evaluation Manager (create, delete, email, export, print, read, report, share, write); Evaluation User (email, export, print, read, report, share); Evaluation (email, export, print, read, report, share)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `naming_series` | Select | Naming Series | GDI.-.##### | default=GDI.-.##### |
| `insulation` | Data | Insulation |  | reqd=1, in_list_view=1, in_standard_filter=1 |
| `column_break_iglm` | Column Break |  |  |  |
| `directorate_name` | Link | Directorate Name | Governorate Directorate | search_index=1, in_list_view=1, in_standard_filter=1 |
| `governorate_name` | Data | Governorate Name |  | in_list_view=1, in_standard_filter=1, fetch_from=directorate_name.governorate_name |

#### Management spread

- المسار: `evaluation/reconnaissance/doctype/management_spread/management_spread.json`
- module: `Reconnaissance`؛ controller: `evaluation/reconnaissance/doctype/management_spread/management_spread.py`؛ JS: `evaluation/reconnaissance/doctype/management_spread/management_spread.js`؛ child: `1`؛ `autoname=hash`؛ `title_field=—`؛ `track_changes=0`
- مراجع صادرة: governorate_name → Governorate; directorate_name → Governorate Directorate
- مراجع داخلة من التطبيق: Force Arrangement.management_spread
- صلاحيات JSON: — (Child Table أو لا permissions)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `governorate_name` | Link | Governorate Name | Governorate | search_index=1, in_list_view=1, fetch_from=directorate_name.governorate_name |
| `directorate_name` | Link | Directorate Name | Governorate Directorate | search_index=1, in_list_view=1 |
| `latitude` | Data | Latitude |  | in_list_view=1 |
| `longitude` | Data | Longitude |  | in_list_view=1 |
| `category` | Data | Category |  | in_list_view=1 |

#### Movement Method

- المسار: `evaluation/reconnaissance/doctype/movement_method/movement_method.json`
- module: `Reconnaissance`؛ controller: `evaluation/reconnaissance/doctype/movement_method/movement_method.py`؛ JS: `evaluation/reconnaissance/doctype/movement_method/movement_method.js`؛ child: `1`؛ `autoname=hash`؛ `title_field=—`؛ `track_changes=0`
- مراجع صادرة: governorate_name → Governorate; directorate_name → Governorate Directorate
- مراجع داخلة من التطبيق: Force Arrangement.moves_methods_used
- صلاحيات JSON: — (Child Table أو لا permissions)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `name_road` | Data | Name Road |  | in_list_view=1 |
| `governorate_name` | Link | Governorate Name | Governorate | search_index=1, in_list_view=1, fetch_from=directorate_name.governorate_name |
| `directorate_name` | Link | Directorate Name | Governorate Directorate | search_index=1, in_list_view=1 |
| `latitude` | Data | Latitude |  | in_list_view=1 |
| `longitude` | Data | Longitude |  | in_list_view=1 |
| `category` | Data | Category |  | in_list_view=1 |

#### Public Activity

- المسار: `evaluation/reconnaissance/doctype/public_activity/public_activity.json`
- module: `Reconnaissance`؛ controller: `evaluation/reconnaissance/doctype/public_activity/public_activity.py`؛ JS: `evaluation/reconnaissance/doctype/public_activity/public_activity.js`؛ child: `0`؛ `autoname=field:activity_name`؛ `title_field=activity_name`؛ `track_changes=1`
- مراجع صادرة: infers_posture → Combat Posture
- مراجع داخلة من التطبيق: Daily Activities.public_activity
- صلاحيات JSON: System Manager (create, delete, email, export, print, read, report, share, write); Evaluation Manager (create, delete, email, export, print, read, report, share, write); Evaluation User (create, email, export, print, read, report, share, write); Evaluation (email, export, print, read, report, share)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `activity_name` | Data | Activity Name |  | reqd=1, unique=1, in_list_view=1 |
| `infers_posture` | Link | Infers Posture | Combat Posture | search_index=1, in_list_view=1 |
| `generates_target` | Check | Nominates Target |  | default=0 |
| `generates_intel` | Check | Creates Intel |  | default=1 |

#### Tactic spread

- المسار: `evaluation/reconnaissance/doctype/tactic_spread/tactic_spread.json`
- module: `Reconnaissance`؛ controller: `evaluation/reconnaissance/doctype/tactic_spread/tactic_spread.py`؛ JS: `evaluation/reconnaissance/doctype/tactic_spread/tactic_spread.js`؛ child: `1`؛ `autoname=hash`؛ `title_field=—`؛ `track_changes=0`
- مراجع صادرة: governorate_name → Governorate; directorate_name → Governorate Directorate
- مراجع داخلة من التطبيق: Force Arrangement.tactic_spread
- صلاحيات JSON: — (Child Table أو لا permissions)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `note` | Small Text | Note |  |  |
| `governorate_name` | Link | Governorate Name | Governorate | search_index=1, in_list_view=1, fetch_from=directorate_name.governorate_name |
| `directorate_name` | Link | Directorate Name | Governorate Directorate | search_index=1, in_list_view=1 |
| `latitude` | Data | Latitude |  | in_list_view=1 |
| `longitude` | Data | Longitude |  | in_list_view=1 |
| `category` | Data | Category |  | in_list_view=1 |
### Personnel

DocTypes: 9. المسار الأساسي: `evaluation/personnel/`.

#### Army Chief

- المسار: `evaluation/personnel/doctype/army_chief/army_chief.json`
- module: `Personnel`؛ controller: `evaluation/personnel/doctype/army_chief/army_chief.py`؛ JS: `evaluation/personnel/doctype/army_chief/army_chief.js`؛ child: `1`؛ `autoname=hash`؛ `title_field=employee_name`؛ `track_changes=1`
- مراجع صادرة: gender → Gender; evaluation_unit → Evaluation Unit; designation → Evaluation Designation; reports_to → Personality; branch → Evaluation Branch; army_commander → Force Arrangement
- مراجع داخلة من التطبيق: Evaluation Score Card.army_chief; Force Arrangement.army_chief
- صلاحيات JSON: — (Child Table أو لا permissions)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `basic_details_tab` | Tab Break | Overview |  |  |
| `basic_information` | Section Break |  |  |  |
| `employee` | Data | Employee |  | hidden=1 |
| `first_name` | Data | First Name |  | reqd=1, unique=1 |
| `middle_name` | Data | Middle Name |  |  |
| `last_name` | Data | Last Name |  |  |
| `employee_name` | Data | Full Name |  | in_list_view=1, in_standard_filter=1, read_only=1 |
| `column_break_9` | Column Break |  |  |  |
| `gender` | Link | Gender | Gender |  |
| `date_of_joining` | Date | Date of Joining |  |  |
| `date_of_birth` | Date | Date of Birth |  |  |
| `image` | Attach Image | Image |  |  |
| `status` | Select | Status | Active / Inactive / Suspended / Left | reqd=1, search_index=1, default=Active |
| `evaluation_unit_details_section` | Section Break | Evaluation Unit Details |  |  |
| `evaluation_unit` | Link | Evaluation Unit | Evaluation Unit | reqd=1, search_index=1 |
| `employee_number` | Data | Employee Number |  |  |
| `column_break_25` | Column Break |  |  |  |
| `designation` | Link | Evaluation Designation | Evaluation Designation | search_index=1, in_list_view=1 |
| `reports_to` | Link | Reports to | Personality | search_index=1 |
| `column_break_18` | Column Break |  |  |  |
| `branch` | Link | Evaluation Branch | Evaluation Branch |  |
| `employment_details` | Tab Break | Joining |  |  |
| `scheduled_confirmation_date` | Date | Offer Date |  |  |
| `column_break_32` | Column Break |  |  |  |
| `final_confirmation_date` | Date | Confirmation Date |  |  |
| `contract_end_date` | Date | Contract End Date |  |  |
| `col_break_22` | Column Break |  |  |  |
| `notice_number_of_days` | Int | Notice (days) |  |  |
| `date_of_retirement` | Date | Date Of Retirement |  |  |
| `personal_details` | Tab Break | Personal |  |  |
| `valid_upto` | Date | Valid Upto |  |  |
| `column_break_73` | Column Break |  |  |  |
| `date_of_issue` | Date | Date of Issue |  |  |
| `place_of_issue` | Data | Place of Issue |  |  |
| `profile_tab` | Tab Break | Profile |  |  |
| `bio` | Text Editor | Bio / Cover Letter |  |  |
| `exit` | Tab Break | Exit |  |  |
| `resignation_letter_date` | Date | Resignation Letter Date |  |  |
| `relieving_date` | Date | Relieving Date |  |  |
| `exit_interview_details` | Column Break |  |  |  |
| `held_on` | Date | Exit Interview Held On |  |  |
| `new_workplace` | Data | New Workplace |  |  |
| `column_break_99` | Column Break |  |  |  |
| `feedback_section` | Section Break | Feedback |  |  |
| `reason_for_leaving` | Small Text | Reason for Leaving |  |  |
| `column_break_104` | Column Break |  |  |  |
| `feedback` | Small Text | Feedback |  |  |
| `lft` | Int | lft |  | read_only=1, hidden=1 |
| `rgt` | Int | rgt |  | read_only=1, hidden=1 |
| `old_parent` | Data | Old Parent |  | hidden=1 |
| `connections_tab` | Tab Break | Connections |  |  |
| `army_commander` | Link | Army Commander | Force Arrangement | search_index=1, in_standard_filter=1 |

#### Evaluation Branch

- المسار: `evaluation/personnel/doctype/evaluation_branch/evaluation_branch.json`
- module: `Personnel`؛ controller: `evaluation/personnel/doctype/evaluation_branch/evaluation_branch.py`؛ JS: `evaluation/personnel/doctype/evaluation_branch/evaluation_branch.js`؛ child: `0`؛ `autoname=field:branch`؛ `title_field=branch`؛ `track_changes=1`
- مراجع صادرة: —
- مراجع داخلة من التطبيق: Army Chief.branch
- صلاحيات JSON: System Manager (create, delete, email, export, print, read, report, share, write); Evaluation Manager (create, delete, email, export, print, read, report, share, write); Evaluation User (email, export, print, read, report, share, write)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `branch` | Data | Evaluation Branch |  | reqd=1, unique=1, in_list_view=1 |

#### Evaluation Designation

- المسار: `evaluation/personnel/doctype/evaluation_designation/evaluation_designation.json`
- module: `Personnel`؛ controller: `evaluation/personnel/doctype/evaluation_designation/evaluation_designation.py`؛ JS: `evaluation/personnel/doctype/evaluation_designation/evaluation_designation.js`؛ child: `0`؛ `autoname=field:designation_name`؛ `title_field=designation_name`؛ `track_changes=1`
- مراجع صادرة: —
- مراجع داخلة من التطبيق: Army Chief.designation
- صلاحيات JSON: System Manager (create, delete, email, export, print, read, report, share, write); Evaluation Manager (create, delete, email, export, print, read, report, share, write); Evaluation User (email, export, print, read, report, share, write)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `designation_name` | Data | Evaluation Designation Name |  | reqd=1, unique=1, in_list_view=1 |

#### Evaluation Salutation

- المسار: `evaluation/personnel/doctype/evaluation_salutation/evaluation_salutation.json`
- module: `Personnel`؛ controller: `evaluation/personnel/doctype/evaluation_salutation/evaluation_salutation.py`؛ JS: `evaluation/personnel/doctype/evaluation_salutation/evaluation_salutation.js`؛ child: `0`؛ `autoname=field:salutation`؛ `title_field=salutation`؛ `track_changes=1`
- مراجع صادرة: —
- مراجع داخلة من التطبيق: Personality.salutation
- صلاحيات JSON: System Manager (create, delete, email, export, print, read, report, share, write); All (read); Administrator (create, delete, email, export, print, read, report, share, write)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `salutation` | Data | Evaluation Salutation |  | reqd=1, unique=1, in_list_view=1, in_standard_filter=1 |

#### Military Rank

- المسار: `evaluation/personnel/doctype/military_rank/military_rank.json`
- module: `Personnel`؛ controller: `evaluation/personnel/doctype/military_rank/military_rank.py`؛ JS: `evaluation/personnel/doctype/military_rank/military_rank.js`؛ child: `0`؛ `autoname=field:rank_name`؛ `title_field=rank_name`؛ `track_changes=1`
- مراجع صادرة: —
- مراجع داخلة من التطبيق: Personality.rank_name
- صلاحيات JSON: System Manager (create, delete, email, export, print, read, report, share, write); Evaluation Manager (create, delete, email, export, print, read, report, share, write); Evaluation User (create, delete, email, export, print, read, report, share, write); Evaluation (read, select)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `rank_name` | Data | Military Rank Name |  | reqd=1, unique=1, in_list_view=1 |

#### Personality

- المسار: `evaluation/personnel/doctype/personality/personality.json`
- module: `Personnel`؛ controller: `evaluation/personnel/doctype/personality/personality.py`؛ JS: `evaluation/personnel/doctype/personality/personality.js`؛ child: `0`؛ `autoname=naming_series:`؛ `title_field=personality_name`؛ `track_changes=1`
- مراجع صادرة: gender → Gender; salutation → Evaluation Salutation; evaluation_unit → Evaluation Unit; user_id → User; reports_to → Personality; branch → Force Arrangement; salary_currency → Currency; education → Personality Education; external_work_history → Personality Work History; new_workplace → Force Arrangement; rank_name → Military Rank; insulation → Insulation; directorate_name → Governorate Directorate; governorate_name → Governorate; insulations → Insulation; directorates_name → Governorate Directorate; governorates_name → Governorate; boys_personality → Personality Dependent
- مراجع داخلة من التطبيق: Evaluation Score Card.personality; Casualty Personnel Line.personality; Army Chief.reports_to; Personality.reports_to; Target Bda Line.assessed_by
- صلاحيات JSON: System Manager (create, delete, email, export, print, read, report, share, write); Evaluation Manager (create, delete, email, export, print, read, report, share, write); Evaluation User (create, email, export, print, read, report, share, write); Evaluation Intel Officer (create, email, export, print, read, report, share, write); Evaluation Commander (email, export, print, read, report, share)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `basic_details_tab` | Tab Break | Overview |  |  |
| `basic_information` | Section Break | Information |  |  |
| `naming_series` | Select | Series | PRS-.##### | hidden=1, default=PRS-.##### |
| `first_name` | Data | First Name |  |  |
| `middle_name` | Data | Middle Name |  |  |
| `last_name` | Data | Last Name |  |  |
| `column_break_9` | Column Break |  |  |  |
| `gender` | Link | Gender | Gender |  |
| `date_of_birth` | Date | Date of Birth |  |  |
| `salutation` | Link | Evaluation Salutation | Evaluation Salutation |  |
| `column_break1` | Column Break |  |  |  |
| `date_of_joining` | Date | Date of Joining |  |  |
| `image` | Attach Image | Image |  | hidden=1 |
| `status` | Select | Status | Active / Inactive / Suspended / Left | reqd=1, search_index=1, default=Active |
| `evaluation_unit` | Link | Evaluation Unit | Evaluation Unit | reqd=1, search_index=1 |
| `user_id` | Link | User ID | User | search_index=1 |
| `reports_to` | Link | Direct Supervisor | Personality | search_index=1 |
| `is_group` | Check | Is Group |  | default=0 |
| `branch` | Link | Military Division | Force Arrangement | search_index=1 |
| `employment_details` | Tab Break | Joining |  |  |
| `scheduled_confirmation_date` | Date | Offer Date |  |  |
| `column_break_32` | Column Break |  |  |  |
| `final_confirmation_date` | Date | Confirmation Date |  |  |
| `contract_end_date` | Date | Contract End Date |  |  |
| `col_break_22` | Column Break |  |  |  |
| `notice_number_of_days` | Int | Notice (days) |  |  |
| `date_of_retirement` | Date | Date Of Retirement |  |  |
| `contact_details` | Tab Break | Address & Contacts |  |  |
| `cell_number` | Data | Mobile | Phone |  |
| `column_break_40` | Column Break |  |  |  |
| `personal_email` | Data | Personal Email | Email |  |
| `address_section` | Section Break | Address |  |  |
| `current_address` | Small Text | Current Address |  |  |
| `current_accommodation_type` | Select | Current Address Is |  / Rented / Owned |  |
| `column_break_46` | Column Break |  |  |  |
| `permanent_address` | Small Text | Permanent Address |  |  |
| `permanent_accommodation_type` | Select | Permanent Address Is |  / Rented / Owned |  |
| `emergency_contact_details` | Section Break | Emergency Contact |  |  |
| `person_to_be_contacted` | Data | Emergency Contact Name |  |  |
| `column_break_55` | Column Break |  |  |  |
| `emergency_phone_number` | Data | Emergency Phone | Phone |  |
| `column_break_19` | Column Break |  |  |  |
| `relation` | Data | Relation |  |  |
| `salary_information` | Tab Break | Salary |  | hidden=1 |
| `ctc` | Currency | Cost to Company (CTC) | salary_currency |  |
| `salary_currency` | Link | Salary Currency | Currency |  |
| `salary_mode` | Select | Salary Mode |  / Bank / Cash / Cheque |  |
| `bank_details_section` | Section Break | Bank Details |  |  |
| `bank_name` | Data | Bank Name |  |  |
| `column_break_heye` | Column Break |  |  |  |
| `bank_ac_no` | Data | Bank A/C No. |  |  |
| `iban` | Data | IBAN |  |  |
| `personal_details` | Tab Break | Personal |  |  |
| `marital_status` | Select | Marital Status |  / Single / Married / Divorced / Widowed |  |
| `family_background` | Small Text | Family Background |  |  |
| `column_break6` | Column Break |  |  |  |
| `blood_group` | Select | Blood Group |  / A+ / A- / B+ / B- / AB+ / AB- / O+ / O- |  |
| `health_details` | Small Text | Health Details |  |  |
| `passport_details_section` | Section Break | Passport Details |  |  |
| `passport_number` | Data | Passport Number |  |  |
| `valid_upto` | Date | Valid Upto |  |  |
| `column_break_73` | Column Break |  |  |  |
| `date_of_issue` | Date | Date of Issue |  |  |
| `place_of_issue` | Data | Place of Issue |  |  |
| `profile_tab` | Tab Break | Profile |  |  |
| `bio` | Text Editor | Bio / Cover Letter |  |  |
| `educational_qualification` | Section Break | Educational Qualification |  |  |
| `education` | Table | Education | Personality Education |  |
| `previous_work_experience` | Section Break | Previous Work Experience | Simple |  |
| `external_work_history` | Table | External Work History | Personality Work History |  |
| `exit` | Tab Break | Exit |  | hidden=1 |
| `resignation_letter_date` | Date | Resignation Letter Date |  |  |
| `relieving_date` | Date | Relieving Date |  |  |
| `exit_interview_details` | Column Break |  |  |  |
| `held_on` | Date | Exit Interview Held On |  |  |
| `new_workplace` | Link | New Workplace | Force Arrangement | search_index=1 |
| `feedback_section` | Section Break | Feedback |  |  |
| `reason_for_leaving` | Small Text | Reason for Leaving |  |  |
| `column_break_104` | Column Break |  |  |  |
| `feedback` | Small Text | Feedback |  |  |
| `lft` | Int | lft |  | read_only=1, hidden=1 |
| `rgt` | Int | rgt |  | read_only=1, hidden=1 |
| `old_parent` | Data | Old Parent |  | hidden=1 |
| `connections_tab` | Tab Break | Connections |  |  |
| `personality_name` | Data | Full Name |  | in_list_view=1, in_standard_filter=1, read_only=1 |
| `personality` | Data | Personality |  | hidden=1 |
| `personality_number` | Data | Personality Number |  |  |
| `column_break_rqxk` | Column Break |  |  |  |
| `rank_name` | Link | Military Rank Name | Military Rank |  |
| `section_break_fhmm` | Section Break | Date of Birth & Date of Joining |  |  |
| `insulation` | Link | Insulation | Insulation | search_index=1 |
| `directorate_name` | Link | Directorate Name | Governorate Directorate | search_index=1, fetch_from=insulation.directorate_name |
| `governorate_name` | Link | Governorate Name | Governorate | search_index=1, fetch_from=directorate_name.governorate_name |
| `insulation_name` | Data | Insulation Name | Insulation | read_only=1, fetch_from=insulation.insulation |
| `financial_number` | Data | Financial Number |  |  |
| `column_break_csdn` | Column Break |  |  |  |
| `insulations` | Link | Insulations | Insulation | search_index=1 |
| `insulations_name` | Data | Insulations Name |  | read_only=1, fetch_from=insulations.insulation |
| `directorates_name` | Link | Directorates Name | Governorate Directorate | search_index=1, fetch_from=insulations.directorate_name |
| `governorates_name` | Link | Governorates Name | Governorate | search_index=1, fetch_from=directorates_name.governorate_name |
| `boys_personality` | Table | Personality Dependent | Personality Dependent |  |
| `column_break_pycq` | Column Break |  |  |  |
| `section_break_nuoh` | Section Break |  |  |  |

#### Personality Dependent

- المسار: `evaluation/personnel/doctype/personality_dependent/personality_dependent.json`
- module: `Personnel`؛ controller: `evaluation/personnel/doctype/personality_dependent/personality_dependent.py`؛ JS: `evaluation/personnel/doctype/personality_dependent/personality_dependent.js`؛ child: `1`؛ `autoname=—`؛ `title_field=—`؛ `track_changes=0`
- مراجع صادرة: —
- مراجع داخلة من التطبيق: Personality.boys_personality
- صلاحيات JSON: — (Child Table أو لا permissions)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `name1` | Data | Name |  | in_list_view=1, in_standard_filter=1 |
| `school_location` | Data | School Location |  | in_list_view=1, in_standard_filter=1 |
| `means_of_transport` | Data | Means of Transport |  | in_list_view=1, in_standard_filter=1 |
| `note` | Data | Note |  | in_list_view=1, in_standard_filter=1 |
| `date_of_birth` | Date | Date of Birth |  | in_list_view=1, in_standard_filter=1 |
| `the_line` | Data | The Line |  | in_list_view=1, in_standard_filter=1 |
| `workplace` | Data | Workplace |  | in_list_view=1, in_standard_filter=1 |
| `column_break_msij` | Column Break |  |  |  |

#### Personality Education

- المسار: `evaluation/personnel/doctype/personality_education/personality_education.json`
- module: `Personnel`؛ controller: `evaluation/personnel/doctype/personality_education/personality_education.py`؛ JS: `evaluation/personnel/doctype/personality_education/personality_education.js`؛ child: `1`؛ `autoname=—`؛ `title_field=—`؛ `track_changes=0`
- مراجع صادرة: —
- مراجع داخلة من التطبيق: Personality.education
- صلاحيات JSON: — (Child Table أو لا permissions)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `school_univ` | Small Text | School/University |  | in_list_view=1, in_standard_filter=1 |
| `qualification` | Data | Qualification |  | in_list_view=1, in_standard_filter=1 |
| `level` | Select | Level | Graduate / Post Graduate / Under Graduate | in_list_view=1, in_standard_filter=1 |
| `year_of_passing` | Int | Year of Passing |  | in_list_view=1, in_standard_filter=1 |
| `class_per` | Data | Class / Percentage |  | in_list_view=1, in_standard_filter=1 |
| `maj_opt_subj` | Text | Major/Optional Subjects |  | in_list_view=1, in_standard_filter=1 |

#### Personality Work History

- المسار: `evaluation/personnel/doctype/personality_work_history/personality_work_history.json`
- module: `Personnel`؛ controller: `evaluation/personnel/doctype/personality_work_history/personality_work_history.py`؛ JS: `evaluation/personnel/doctype/personality_work_history/personality_work_history.js`؛ child: `1`؛ `autoname=—`؛ `title_field=—`؛ `track_changes=0`
- مراجع صادرة: —
- مراجع داخلة من التطبيق: Personality.external_work_history
- صلاحيات JSON: — (Child Table أو لا permissions)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `company_name` | Data | Company |  | in_list_view=1 |
| `designation` | Data | Evaluation Designation |  | in_list_view=1 |
| `salary` | Currency | Salary |  | in_list_view=1 |
| `address` | Small Text | Address |  | in_list_view=1 |
| `contact` | Data | Contact |  | in_list_view=1 |
| `total_experience` | Data | Total Experience |  | in_list_view=1 |
### Targeting

DocTypes: 6. المسار الأساسي: `evaluation/targeting/`.

#### Target

- المسار: `evaluation/targeting/doctype/target/target.json`
- module: `Targeting`؛ controller: `evaluation/targeting/doctype/target/target.py`؛ JS: `evaluation/targeting/doctype/target/target.js`؛ child: `0`؛ `autoname=naming_series:`؛ `title_field=target_name`؛ `track_changes=1`
- مراجع صادرة: target_category → Target Category; target_type → Target Type; evaluation_unit → Evaluation Unit; assigned_unit → Force Arrangement; operation_order → Operation Order; intel_source → Intel Report; geolocation → Geolocation; governorate → Governorate; directorate → Governorate Directorate; insulation → Insulation; carver_lines → Target Carver Line; bda_lines → Target Bda Line; status_log → Target Status Log; workflow_state → Workflow State; amended_from → Target
- مراجع داخلة من التطبيق: Intel Report.linked_target; Operation Target Link.target; Daily Activities.linked_target; Target.amended_from
- صلاحيات JSON: System Manager (create, delete, email, export, print, read, report, share, write); Evaluation Manager (create, delete, email, export, print, read, report, share, write); Evaluation User (create, delete, email, export, print, read, report, share, write); Evaluation Intel Officer (email, export, print, read, report, share); Evaluation Fires Officer (create, delete, email, export, print, read, report, share, write); Evaluation Commander (create, delete, email, export, print, read, report, share, write)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `naming_series` | Select | Series | TGT-.YYYY.##### | hidden=1, default=TGT-.YYYY.##### |
| `target_name` | Data | Target Name |  | reqd=1, search_index=1, in_list_view=1 |
| `target_category` | Link | Target Category | Target Category | in_list_view=1 |
| `target_type` | Link | Target Type | Target Type | in_list_view=1 |
| `is_tst` | Check | Time Sensitive Target (TST) |  | default=0 |
| `column_break_target` | Column Break |  |  |  |
| `evaluation_unit` | Link | Evaluation Unit | Evaluation Unit | in_standard_filter=1 |
| `assigned_unit` | Link | Enemy Unit | Force Arrangement | in_standard_filter=1 |
| `operation_order` | Link | Operation Order | Operation Order |  |
| `intel_source` | Link | Intelligence Source | Intel Report |  |
| `section_break_location` | Section Break | Location |  |  |
| `geolocation` | Link | Geolocation | Geolocation |  |
| `latitude` | Data | Latitude |  |  |
| `longitude` | Data | Longitude |  |  |
| `mgrs` | Data | MGRS Coordinates |  |  |
| `column_break_location` | Column Break |  |  |  |
| `governorate` | Link | Governorate | Governorate |  |
| `directorate` | Link | Directorate | Governorate Directorate |  |
| `insulation` | Link | Insulation | Insulation |  |
| `section_break_analysis` | Section Break | Priority Analysis |  |  |
| `priority_score` | Float | Priority Score |  | in_list_view=1, read_only=1 |
| `priority_range` | Select | Priority Range |  / Low / Medium / High / Critical | in_list_view=1, in_standard_filter=1, read_only=1 |
| `confidence` | Select | Confidence Level |  / High / Medium / Low | default=Medium |
| `source_reliability` | Select | Source Reliability |  / A / B / C / D / E / F |  |
| `column_break_analysis` | Column Break |  |  |  |
| `no_strike` | Check | No Strike |  |  |
| `restrike_recommended` | Check | Restrike Recommended |  |  |
| `section_break_validity` | Section Break | Validity |  |  |
| `valid_from` | Datetime | Valid From |  |  |
| `column_break_validity` | Column Break |  |  |  |
| `valid_until` | Datetime | Valid Until |  |  |
| `section_break_carver` | Section Break | CARVER Analysis |  |  |
| `carver_lines` | Table | CARVER Analysis Lines | Target Carver Line |  |
| `section_break_bda` | Section Break | Battle Damage Assessment |  |  |
| `bda_lines` | Table | BDA Assessment Lines | Target Bda Line |  |
| `section_break_status` | Section Break | Status History |  |  |
| `status_log` | Table | Status Change Log | Target Status Log | read_only=1 |
| `workflow_state` | Link | Workflow State | Workflow State | read_only=1, hidden=1 |
| `amended_from` | Link | Amended From | Target | read_only=1, hidden=1 |

#### Target Bda Line

- المسار: `evaluation/targeting/doctype/target_bda_line/target_bda_line.json`
- module: `Targeting`؛ controller: `evaluation/targeting/doctype/target_bda_line/target_bda_line.py`؛ JS: `evaluation/targeting/doctype/target_bda_line/target_bda_line.js`؛ child: `1`؛ `autoname=—`؛ `title_field=—`؛ `track_changes=1`
- مراجع صادرة: assessed_by → Personality; linked_activity → Daily Activities
- مراجع داخلة من التطبيق: Target.bda_lines
- صلاحيات JSON: — (Child Table أو لا permissions)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `assessment_datetime` | Datetime | Assessment Datetime |  | in_list_view=1 |
| `damage_level` | Select | Damage Level |  / No Damage / Light / Moderate / Severe / Destroyed | in_list_view=1 |
| `assessed_by` | Link | Assessed By | Personality | search_index=1 |
| `linked_activity` | Link | Linked Activity | Daily Activities | search_index=1 |
| `restrike_needed` | Check | Restrike Needed |  |  |
| `notes` | Small Text | Notes |  |  |

#### Target Carver Line

- المسار: `evaluation/targeting/doctype/target_carver_line/target_carver_line.json`
- module: `Targeting`؛ controller: `evaluation/targeting/doctype/target_carver_line/target_carver_line.py`؛ JS: `evaluation/targeting/doctype/target_carver_line/target_carver_line.js`؛ child: `1`؛ `autoname=—`؛ `title_field=—`؛ `track_changes=1`
- مراجع صادرة: —
- مراجع داخلة من التطبيق: Target.carver_lines
- صلاحيات JSON: — (Child Table أو لا permissions)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `criterion` | Select | Criterion |  / Criticality / Accessibility / Recuperability / Vulnerability / Effect / Recognizability | reqd=1, in_list_view=1 |
| `score` | Int | Score (1-5) |  | reqd=1, in_list_view=1 |
| `notes` | Small Text | Notes |  |  |

#### Target Category

- المسار: `evaluation/targeting/doctype/target_category/target_category.json`
- module: `Targeting`؛ controller: `evaluation/targeting/doctype/target_category/target_category.py`؛ JS: `evaluation/targeting/doctype/target_category/target_category.js`؛ child: `0`؛ `autoname=field:category_name`؛ `title_field=category_name`؛ `track_changes=1`
- مراجع صادرة: parent_target_category → Target Category; old_parent → Target Category
- مراجع داخلة من التطبيق: Target.target_category; Target Category.parent_target_category; Target Category.old_parent
- صلاحيات JSON: System Manager (create, delete, email, export, print, read, report, share, write); Evaluation Manager (create, delete, email, export, print, read, report, share, write); Evaluation User (create, email, export, print, read, report, share, write); Evaluation (email, export, print, read, report, share); Evaluation Fires Officer (email, export, print, read, report, share)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `category_name` | Data | Category Name |  | reqd=1, unique=1, in_list_view=1 |
| `is_group` | Check | Is Group |  | default=0 |
| `parent_target_category` | Link | Parent Target Category | Target Category | search_index=1 |
| `lft` | Int | Left |  | read_only=1, hidden=1 |
| `rgt` | Int | Right |  | read_only=1, hidden=1 |
| `old_parent` | Link | Old Parent | Target Category | search_index=1, hidden=1 |

#### Target Status Log

- المسار: `evaluation/targeting/doctype/target_status_log/target_status_log.json`
- module: `Targeting`؛ controller: `evaluation/targeting/doctype/target_status_log/target_status_log.py`؛ JS: `evaluation/targeting/doctype/target_status_log/target_status_log.js`؛ child: `1`؛ `autoname=—`؛ `title_field=—`؛ `track_changes=1`
- مراجع صادرة: changed_by → User
- مراجع داخلة من التطبيق: Target.status_log
- صلاحيات JSON: — (Child Table أو لا permissions)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `changed_on` | Datetime | Changed On |  | in_list_view=1, read_only=1 |
| `from_status` | Data | From Status |  | read_only=1 |
| `to_status` | Data | To Status |  | in_list_view=1, read_only=1 |
| `changed_by` | Link | Changed By | User | read_only=1 |
| `remarks` | Small Text | Remarks |  |  |

#### Target Type

- المسار: `evaluation/targeting/doctype/target_type/target_type.json`
- module: `Targeting`؛ controller: `evaluation/targeting/doctype/target_type/target_type.py`؛ JS: `evaluation/targeting/doctype/target_type/target_type.js`؛ child: `0`؛ `autoname=field:type_name`؛ `title_field=type_name`؛ `track_changes=1`
- مراجع صادرة: —
- مراجع داخلة من التطبيق: Target.target_type
- صلاحيات JSON: System Manager (create, delete, email, export, print, read, report, share, write); Evaluation Manager (create, delete, email, export, print, read, report, share, write); Evaluation User (create, email, export, print, read, report, share, write); Evaluation (email, export, print, read, report, share); Evaluation Fires Officer (create, delete, email, export, print, read, report, share, write)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `type_name` | Data | Type Name |  | reqd=1, unique=1, in_list_view=1 |
| `description` | Small Text | Description |  |  |
| `is_tst` | Check | Time Sensitive Target |  | default=0 |
| `sort_order` | Int | Sort Order |  | default=0 |
| `is_active` | Check | Is Active |  | default=1 |
### Order Of Battle

DocTypes: 15. المسار الأساسي: `evaluation/order_of_battle/`.

#### Ammunition Line

- المسار: `evaluation/order_of_battle/doctype/ammunition_line/ammunition_line.json`
- module: `Order Of Battle`؛ controller: `evaluation/order_of_battle/doctype/ammunition_line/ammunition_line.py`؛ JS: `evaluation/order_of_battle/doctype/ammunition_line/ammunition_line.js`؛ child: `1`؛ `autoname=—`؛ `title_field=—`؛ `track_changes=1`
- مراجع صادرة: fire_support_unit_type → Fire Support Unit Type
- مراجع داخلة من التطبيق: Force Arrangement.ammunition_lines
- صلاحيات JSON: — (Child Table أو لا permissions)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `fire_support_unit_type` | Link | Fire Support Unit Type | Fire Support Unit Type | in_list_view=1 |
| `on_hand` | Float | On Hand |  | in_list_view=1 |
| `daily_consumption` | Float | Daily Consumption |  | in_list_view=1 |
| `critical_level` | Float | Critical Level |  | in_list_view=1 |
| `days_of_supply` | Float | Days of Supply |  | in_list_view=1, read_only=1 |
| `notes` | Small Text | Notes |  |  |

#### Combat Posture

- المسار: `evaluation/order_of_battle/doctype/combat_posture/combat_posture.json`
- module: `Order Of Battle`؛ controller: `evaluation/order_of_battle/doctype/combat_posture/combat_posture.py`؛ JS: `evaluation/order_of_battle/doctype/combat_posture/combat_posture.js`؛ child: `0`؛ `autoname=field:posture_name`؛ `title_field=posture_name`؛ `track_changes=1`
- مراجع صادرة: —
- مراجع داخلة من التطبيق: Situation Snapshot Line.posture; Situation Snapshot Line.previous_posture; Force Arrangement.current_posture; Daily Activities.inferred_posture; Public Activity.infers_posture
- صلاحيات JSON: System Manager (create, delete, email, export, print, read, report, share, write); Evaluation Manager (create, delete, email, export, print, read, report, share, write); Evaluation User (create, email, export, print, read, report, share, write); Evaluation (email, export, print, read, report, share); Evaluation Ops Officer (create, delete, email, export, print, read, report, share, write)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `posture_name` | Data | Posture Name |  | reqd=1, unique=1, in_list_view=1 |
| `posture_name_ar` | Data | Posture Name (Arabic) |  |  |
| `affects_readiness` | Check | Affects Readiness |  | default=0 |
| `readiness_modifier` | Percent | Readiness Modifier |  |  |
| `default_spread_type` | Select | Default Spread Type |  / Geographic / Tactic / Management | in_list_view=1 |
| `map_color` | Color | Map Color |  |  |
| `symbol_code` | Data | Symbol Code |  |  |
| `sort_order` | Int | Sort Order |  | default=0 |
| `is_active` | Check | Is Active |  | default=1 |

#### Division Size

- المسار: `evaluation/order_of_battle/doctype/division_size/division_size.json`
- module: `Order Of Battle`؛ controller: `evaluation/order_of_battle/doctype/division_size/division_size.py`؛ JS: `evaluation/order_of_battle/doctype/division_size/division_size.js`؛ child: `0`؛ `autoname=field:size_div`؛ `title_field=size_div`؛ `track_changes=1`
- مراجع صادرة: —
- مراجع داخلة من التطبيق: Force Arrangement.size_div; Force Arrangement.dependency_size_div
- صلاحيات JSON: System Manager (create, delete, email, export, print, read, report, share, write); Evaluation Manager (create, delete, email, export, print, read, report, share, write); Evaluation User (email, export, print, read, report, share); Evaluation (email, export, print, read, report, share)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `size_div` | Data | Division Size |  | reqd=1, unique=1, in_list_view=1 |

#### Division Type

- المسار: `evaluation/order_of_battle/doctype/division_type/division_type.json`
- module: `Order Of Battle`؛ controller: `evaluation/order_of_battle/doctype/division_type/division_type.py`؛ JS: `evaluation/order_of_battle/doctype/division_type/division_type.js`؛ child: `0`؛ `autoname=field:type_div`؛ `title_field=type_div`؛ `track_changes=1`
- مراجع صادرة: —
- مراجع داخلة من التطبيق: Division Type Row.type_div_name
- صلاحيات JSON: System Manager (create, delete, email, export, print, read, report, share, write); Evaluation Manager (create, delete, email, export, print, read, report, share, write); Evaluation User (email, export, print, read, report, share); Evaluation (email, export, print, read, report, share)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `type_div` | Data | Division Type |  | reqd=1, unique=1, in_list_view=1, in_standard_filter=1 |

#### Division Type Row

- المسار: `evaluation/order_of_battle/doctype/division_type_row/division_type_row.json`
- module: `Order Of Battle`؛ controller: `evaluation/order_of_battle/doctype/division_type_row/division_type_row.py`؛ JS: `evaluation/order_of_battle/doctype/division_type_row/division_type_row.js`؛ child: `1`؛ `autoname=hash`؛ `title_field=—`؛ `track_changes=0`
- مراجع صادرة: type_div_name → Division Type
- مراجع داخلة من التطبيق: Force Arrangement.type_div
- صلاحيات JSON: — (Child Table أو لا permissions)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `type_div_name` | Link | Division Type Name | Division Type | reqd=1, in_list_view=1, in_standard_filter=1 |

#### Engagement Force

- المسار: `evaluation/order_of_battle/doctype/engagement_force/engagement_force.json`
- module: `Order Of Battle`؛ controller: `evaluation/order_of_battle/doctype/engagement_force/engagement_force.py`؛ JS: `evaluation/order_of_battle/doctype/engagement_force/engagement_force.js`؛ child: `0`؛ `autoname=field:engagement_forces_name`؛ `title_field=engagement_forces_name`؛ `track_changes=1`
- مراجع صادرة: —
- مراجع داخلة من التطبيق: Engagement Force Row.engagement_forces_name
- صلاحيات JSON: System Manager (create, delete, email, export, print, read, report, share, write); Evaluation Manager (create, delete, email, export, print, read, report, share, write); Evaluation User (email, export, print, read, report, share); Evaluation (email, export, print, read, report, share)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `engagement_forces_name` | Data | Engagement Force Name |  | reqd=1, unique=1, in_list_view=1, in_standard_filter=1 |

#### Engagement Force Row

- المسار: `evaluation/order_of_battle/doctype/engagement_force_row/engagement_force_row.json`
- module: `Order Of Battle`؛ controller: `evaluation/order_of_battle/doctype/engagement_force_row/engagement_force_row.py`؛ JS: `evaluation/order_of_battle/doctype/engagement_force_row/engagement_force_row.js`؛ child: `1`؛ `autoname=hash`؛ `title_field=—`؛ `track_changes=0`
- مراجع صادرة: engagement_forces_name → Engagement Force
- مراجع داخلة من التطبيق: Force Arrangement.engagement_forces
- صلاحيات JSON: — (Child Table أو لا permissions)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `engagement_forces_name` | Link | Engagement Force Name | Engagement Force | reqd=1, in_list_view=1, in_standard_filter=1 |

#### Fire Support Unit

- المسار: `evaluation/order_of_battle/doctype/fire_support_unit/fire_support_unit.json`
- module: `Order Of Battle`؛ controller: `evaluation/order_of_battle/doctype/fire_support_unit/fire_support_unit.py`؛ JS: `evaluation/order_of_battle/doctype/fire_support_unit/fire_support_unit.js`؛ child: `1`؛ `autoname=—`؛ `title_field=—`؛ `track_changes=0`
- مراجع صادرة: fire_support_unit_type → Fire Support Unit Type
- مراجع داخلة من التطبيق: Force Arrangement.fire_support_units
- صلاحيات JSON: — (Child Table أو لا permissions)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `fire_support_unit_type` | Link | Fire Support Unit Type | Fire Support Unit Type | in_list_view=1 |
| `unit_name` | Data | Unit Name |  | reqd=1, in_list_view=1 |
| `number` | Float | Number |  | in_list_view=1 |
| `notes` | Small Text | Notes |  |  |
| `standby_type` | Select | Standby Type |  / Tank / Trucks / Troop Carriers / Radar / Launchers / Missile Platforms / Self-Propelled Guns / Guided Missile Fists | hidden=1 |

#### Fire Support Unit Type

- المسار: `evaluation/order_of_battle/doctype/fire_support_unit_type/fire_support_unit_type.json`
- module: `Order Of Battle`؛ controller: `evaluation/order_of_battle/doctype/fire_support_unit_type/fire_support_unit_type.py`؛ JS: `evaluation/order_of_battle/doctype/fire_support_unit_type/fire_support_unit_type.js`؛ child: `0`؛ `autoname=field:unit_name`؛ `title_field=unit_name`؛ `track_changes=1`
- مراجع صادرة: —
- مراجع داخلة من التطبيق: Ammunition Line.fire_support_unit_type; Fire Support Unit.fire_support_unit_type
- صلاحيات JSON: System Manager (create, delete, email, export, print, read, report, share, write); Evaluation Manager (create, delete, email, export, print, read, report, share, write); Evaluation User (create, email, export, print, read, report, share, write)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `unit_name` | Data | Unit Name |  | reqd=1, unique=1, in_list_view=1 |
| `sort_order` | Int | Sort Order |  | in_list_view=1, default=0 |
| `is_active` | Check | Is Active |  | in_list_view=1, default=1 |

#### Force Arrangement

- المسار: `evaluation/order_of_battle/doctype/force_arrangement/force_arrangement.json`
- module: `Order Of Battle`؛ controller: `evaluation/order_of_battle/doctype/force_arrangement/force_arrangement.py`؛ JS: `evaluation/order_of_battle/doctype/force_arrangement/force_arrangement.js`؛ child: `0`؛ `autoname=field:name_div`؛ `title_field=name_div`؛ `track_changes=1`
- مراجع صادرة: size_div → Division Size; type_div → Division Type Row; dependency_size_div → Division Size; moves_methods_used → Movement Method; geographice_spread → Geographic Spread; tactic_spread → Tactic spread; management_spread → Management spread; engagement_forces → Engagement Force Row; reinforcement_forces → Reinforcement Force Row; fire_support_units → Fire Support Unit; training → Training; evaluation_unit → Evaluation Unit; parent_force_arrangement → Force Arrangement; army_chief → Army Chief; readiness_lines → Readiness Line; combat_effectiveness_lines → Combat Effectiveness Line; logistics_lines → Logistics Line; ammunition_lines → Ammunition Line; current_posture → Combat Posture; last_sitrep → Situation Report; last_daily_activity → Daily Activities; governorate_name → Governorate; directorate_name → Governorate Directorate; insulation → Insulation
- مراجع داخلة من التطبيق: Evaluation Score Card.force_arrangement; Casualty Report.force_arrangement; Intel Report.observed_force; Operation Force Assignment.force_arrangement; Operation Order.commanding_unit; Operation Task.assigned_unit; Situation Report.sector; Situation Snapshot Line.force_arrangement; Threat Assessment.sector; Threat Assessment Line.affected_unit; Force Arrangement.parent_force_arrangement; Army Chief.army_commander; Personality.branch; Personality.new_workplace; Daily Activities.military_division; Target.assigned_unit
- صلاحيات JSON: System Manager (create, delete, email, export, import, print, read, report, share, write); Evaluation Manager (create, delete, email, export, import, print, read, report, share, write); Evaluation User (create, email, export, import, print, read, report, share, write); Evaluation (create, email, export, print, read, report, share, write)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `basic_details_tab` | Tab Break | Observed Unit |  |  |
| `basic_information` | Section Break | Enemy Unit Identity |  |  |
| `size_div` | Link | Estimated Size | Division Size | in_list_view=1, in_standard_filter=1 |
| `name_div` | Data | Observed Unit Name |  | reqd=1, unique=1, in_list_view=1, in_standard_filter=1 |
| `type_div` | Table MultiSelect | Unit Type | Division Type Row |  |
| `notes_div` | Small Text | Notes |  |  |
| `column_break_95so` | Column Break |  |  |  |
| `augmentation_and_reduction_div` | Select | Observed Strength Change |  / Enhanced / Reduced / Normal | in_standard_filter=1 |
| `dependency_size_div` | Link | Dependency Division Size | Division Size |  |
| `dependency_type_div` | Select | Dependency Division Type |  / Operational / Administrative |  |
| `estimated_strength` | Int | Estimated Strength |  |  |
| `capability_status` | Select | Capability Status |  / Full / Degraded / Destroyed | in_standard_filter=1 |
| `spread_tab` | Tab Break | Spread |  |  |
| `moves_methods_used_section` | Section Break | Movement and Roads |  |  |
| `moves_methods_used` | Table | Road and Movement Waypoints | Movement Method |  |
| `geographic_spread_section` | Section Break | Geographic Spread |  |  |
| `geographice_spread` | Table | Geographic Spread Points | Geographic Spread |  |
| `tactice_spread_section` | Section Break | Tactical Spread |  |  |
| `tactic_spread` | Table | Tactical Spread Points | Tactic spread |  |
| `management_spread` | Table | Administrative Spread Points | Management spread |  |
| `getting_ready_tab` | Tab Break | Estimated Readiness |  |  |
| `getting_ready_units_section` | Section Break | Observed Combat Elements |  |  |
| `engagement_forces` | Table MultiSelect | Observed Engagement Elements | Engagement Force Row |  |
| `reinforcement_forces` | Table MultiSelect | Observed Reinforcements | Reinforcement Force Row |  |
| `fire_support_units` | Table | Fire Support Units | Fire Support Unit |  |
| `trainings_tab` | Tab Break | Trainings |  |  |
| `evidence_of_the_level_of_training_section` | Section Break | Evidence of the level of training |  |  |
| `training` | Table | Training | Training |  |
| `combat_effectiveness_tab` | Tab Break | Combat Effectiveness |  |  |
| `combat_effectiveness_section` | Section Break | Combat Effectiveness |  |  |
| `naming_series` | Select | Series | EV-AOF- | hidden=1 |
| `connections_tab` | Tab Break | Connections |  |  |
| `is_group` | Check | Is Group |  | in_list_view=1, in_standard_filter=1, default=0 |
| `evaluation_unit` | Link | Evaluation Unit | Evaluation Unit | reqd=1, search_index=1, in_standard_filter=1 |
| `date` | Date | Date |  | search_index=1, in_standard_filter=1, default=Today |
| `parent_force_arrangement` | Link | Parent Unit | Force Arrangement | search_index=1, in_list_view=1, in_standard_filter=1 |
| `lft` | Int | Left |  | read_only=1, hidden=1 |
| `rgt` | Int | Right |  | read_only=1, hidden=1 |
| `old_parent` | Data | Old Parent |  | hidden=1 |
| `army_chief` | Table | Observed Commanders | Army Chief |  |
| `column_break_vvpr` | Column Break |  |  |  |
| `readiness_metrics_section` | Section Break | Readiness Metrics |  |  |
| `readiness_lines` | Table | Readiness Lines | Readiness Line |  |
| `combat_effectiveness_lines` | Table | Combat Effectiveness Lines | Combat Effectiveness Line |  |
| `sustainment_tab` | Tab Break | Sustainment |  |  |
| `sustainment_section` | Section Break | Logistics and Ammunition |  |  |
| `logistics_lines` | Table | Logistics Lines | Logistics Line |  |
| `ammunition_lines` | Table | Ammunition Lines | Ammunition Line |  |
| `c2_status_section` | Section Break | Observed Status |  |  |
| `current_posture` | Link | Current Posture | Combat Posture | search_index=1, in_list_view=1, in_standard_filter=1 |
| `column_break_c2a` | Column Break |  |  |  |
| `combat_power_index` | Percent | Combat Power Index |  | in_list_view=1, read_only=1 |
| `strength_pct` | Percent | Strength % |  | in_list_view=1, default=100 |
| `column_break_c2b` | Column Break |  |  |  |
| `committed_pct` | Percent | Observed Commitment % |  | read_only=1 |
| `last_sitrep` | Link | Last Situation Report | Situation Report | search_index=1, read_only=1 |
| `last_daily_activity` | Link | Last Daily Activity | Daily Activities | search_index=1, read_only=1 |
| `last_observed` | Datetime | Last Observed |  | in_list_view=1, in_standard_filter=1, read_only=1 |
| `observation_confidence` | Select | Observation Confidence |  / Confirmed / Probable / Doubtful | in_list_view=1, in_standard_filter=1, default=Probable |
| `unit_image` | Attach Image | Unit Image |  |  |
| `latitude` | Float | Latitude |  | read_only=1, hidden=1 |
| `location_section` | Section Break | Location |  |  |
| `governorate_name` | Link | Governorate | Governorate | search_index=1, in_list_view=1 |
| `directorate_name` | Link | Directorate | Governorate Directorate | search_index=1 |
| `insulation` | Link | Insulation | Insulation | search_index=1 |
| `mgrs` | Data | MGRS |  |  |
| `col_break_location` | Column Break |  |  |  |
| `location` | Geolocation | Location on Map |  |  |
| `longitude` | Float | Longitude |  | read_only=1, hidden=1 |

#### Logistics Line

- المسار: `evaluation/order_of_battle/doctype/logistics_line/logistics_line.json`
- module: `Order Of Battle`؛ controller: `evaluation/order_of_battle/doctype/logistics_line/logistics_line.py`؛ JS: `evaluation/order_of_battle/doctype/logistics_line/logistics_line.js`؛ child: `1`؛ `autoname=—`؛ `title_field=—`؛ `track_changes=1`
- مراجع صادرة: supply_class → Supply Class
- مراجع داخلة من التطبيق: Force Arrangement.logistics_lines
- صلاحيات JSON: — (Child Table أو لا permissions)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `supply_class` | Link | Supply Class | Supply Class | in_list_view=1 |
| `on_hand` | Float | On Hand |  | in_list_view=1 |
| `critical_level` | Float | Critical Level |  | in_list_view=1 |
| `days_of_supply` | Float | Days of Supply |  | in_list_view=1 |
| `status` | Select | Status |  / Green / Yellow / Red | in_list_view=1 |
| `notes` | Small Text | Notes |  |  |

#### Reinforcement Force

- المسار: `evaluation/order_of_battle/doctype/reinforcement_force/reinforcement_force.json`
- module: `Order Of Battle`؛ controller: `evaluation/order_of_battle/doctype/reinforcement_force/reinforcement_force.py`؛ JS: `evaluation/order_of_battle/doctype/reinforcement_force/reinforcement_force.js`؛ child: `0`؛ `autoname=field:reinforcement_forces_name`؛ `title_field=reinforcement_forces_name`؛ `track_changes=1`
- مراجع صادرة: —
- مراجع داخلة من التطبيق: Reinforcement Force Row.reinforcement_forces_name
- صلاحيات JSON: System Manager (create, delete, email, export, print, read, report, share, write); Evaluation Manager (create, delete, email, export, print, read, report, share, write); Evaluation User (email, export, print, read, report, share); Evaluation (email, export, print, read, report, share)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `reinforcement_forces_name` | Data | Reinforcement Force Name |  | reqd=1, unique=1, in_list_view=1, in_standard_filter=1 |

#### Reinforcement Force Row

- المسار: `evaluation/order_of_battle/doctype/reinforcement_force_row/reinforcement_force_row.json`
- module: `Order Of Battle`؛ controller: `evaluation/order_of_battle/doctype/reinforcement_force_row/reinforcement_force_row.py`؛ JS: `evaluation/order_of_battle/doctype/reinforcement_force_row/reinforcement_force_row.js`؛ child: `1`؛ `autoname=hash`؛ `title_field=—`؛ `track_changes=0`
- مراجع صادرة: reinforcement_forces_name → Reinforcement Force
- مراجع داخلة من التطبيق: Force Arrangement.reinforcement_forces
- صلاحيات JSON: — (Child Table أو لا permissions)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `reinforcement_forces_name` | Link | Reinforcement Force Name | Reinforcement Force | reqd=1, in_list_view=1, in_standard_filter=1 |

#### Supply Class

- المسار: `evaluation/order_of_battle/doctype/supply_class/supply_class.json`
- module: `Order Of Battle`؛ controller: `evaluation/order_of_battle/doctype/supply_class/supply_class.py`؛ JS: `evaluation/order_of_battle/doctype/supply_class/supply_class.js`؛ child: `0`؛ `autoname=field:class_name`؛ `title_field=class_name`؛ `track_changes=1`
- مراجع صادرة: —
- مراجع داخلة من التطبيق: Logistics Line.supply_class
- صلاحيات JSON: System Manager (create, delete, email, export, print, read, report, share, write); Evaluation Manager (create, delete, email, export, print, read, report, share, write); Evaluation User (create, email, export, print, read, report, share, write); Evaluation (email, export, print, read, report, share); Evaluation Logistics Officer (create, delete, email, export, print, read, report, share, write)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `class_name` | Data | Class Name |  | reqd=1, unique=1, in_list_view=1 |
| `class_code` | Data | Class Code |  | in_list_view=1 |
| `sort_order` | Int | Sort Order |  | default=0 |
| `is_active` | Check | Is Active |  | default=1 |

#### Training

- المسار: `evaluation/order_of_battle/doctype/training/training.json`
- module: `Order Of Battle`؛ controller: `evaluation/order_of_battle/doctype/training/training.py`؛ JS: `evaluation/order_of_battle/doctype/training/training.js`؛ child: `1`؛ `autoname=hash`؛ `title_field=—`؛ `track_changes=0`
- مراجع صادرة: —
- مراجع داخلة من التطبيق: Force Arrangement.training
- صلاحيات JSON: — (Child Table أو لا permissions)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `type_train` | Select | Type Train |  / Individual / Unit-based / Special / Specialized / Moral and Political Guidance | in_list_view=1 |
| `note` | Data | Note |  | in_list_view=1 |
### Evaluation

DocTypes: 11. المسار الأساسي: `evaluation/evaluation/`.

#### Combat Effectiveness Line

- المسار: `evaluation/evaluation/doctype/combat_effectiveness_line/combat_effectiveness_line.json`
- module: `Evaluation`؛ controller: `evaluation/evaluation/doctype/combat_effectiveness_line/combat_effectiveness_line.py`؛ JS: `evaluation/evaluation/doctype/combat_effectiveness_line/combat_effectiveness_line.js`؛ child: `1`؛ `autoname=—`؛ `title_field=—`؛ `track_changes=0`
- مراجع صادرة: combat_effectiveness_type → Combat Effectiveness Type
- مراجع داخلة من التطبيق: Force Arrangement.combat_effectiveness_lines
- صلاحيات JSON: — (Child Table أو لا permissions)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `combat_effectiveness_type` | Link | Combat Effectiveness Type | Combat Effectiveness Type | in_list_view=1 |
| `factor_name` | Data | Factor Name |  | reqd=1, in_list_view=1 |
| `factor_group` | Select | Factor Group |  / Combat / Spiritual / Other | reqd=1, in_list_view=1 |
| `value` | Small Text | Value |  | in_list_view=1 |
| `notes` | Small Text | Notes |  | in_list_view=1 |

#### Combat Effectiveness Type

- المسار: `evaluation/evaluation/doctype/combat_effectiveness_type/combat_effectiveness_type.json`
- module: `Evaluation`؛ controller: `evaluation/evaluation/doctype/combat_effectiveness_type/combat_effectiveness_type.py`؛ JS: `evaluation/evaluation/doctype/combat_effectiveness_type/combat_effectiveness_type.js`؛ child: `0`؛ `autoname=field:type_combat_effectiveness`؛ `title_field=—`؛ `track_changes=1`
- مراجع صادرة: —
- مراجع داخلة من التطبيق: Combat Effectiveness Line.combat_effectiveness_type
- صلاحيات JSON: System Manager (create, delete, email, export, print, read, report, share, write); Evaluation Manager (create, delete, email, export, print, read, report, share, write); Evaluation User (create, email, export, print, read, report, share, write)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `type_combat_effectiveness` | Data | Type Combat Effectiveness |  | reqd=1, unique=1, in_list_view=1, in_standard_filter=1 |
| `factor_group` | Select | Factor Group |  / Combat / Spiritual / Other | reqd=1, in_list_view=1 |
| `sort_order` | Int | Sort Order |  | in_list_view=1, default=0 |
| `is_active` | Check | Is Active |  | in_list_view=1, default=1 |
| `add_to_transit` | Check | Add to Transit |  | default=0 |

#### Combat Power Weight

- المسار: `evaluation/evaluation/doctype/combat_power_weight/combat_power_weight.json`
- module: `Evaluation`؛ controller: `evaluation/evaluation/doctype/combat_power_weight/combat_power_weight.py`؛ JS: `evaluation/evaluation/doctype/combat_power_weight/combat_power_weight.js`؛ child: `0`؛ `autoname=field:factor`؛ `title_field=factor`؛ `track_changes=1`
- مراجع صادرة: —
- مراجع داخلة من التطبيق: —
- صلاحيات JSON: System Manager (create, delete, email, export, print, read, report, share, write); Evaluation Manager (create, delete, email, export, print, read, report, share, write); Evaluation User (create, email, export, print, read, report, share, write); Evaluation (email, export, print, read, report, share)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `factor` | Select | Factor |  / readiness / logistics / ammunition / strength | reqd=1, unique=1, in_list_view=1 |
| `weight` | Float | Weight |  | reqd=1, in_list_view=1 |
| `description` | Small Text | Description |  |  |

#### Evaluation Criteria

- المسار: `evaluation/evaluation/doctype/evaluation_criteria/evaluation_criteria.json`
- module: `Evaluation`؛ controller: `evaluation/evaluation/doctype/evaluation_criteria/evaluation_criteria.py`؛ JS: `evaluation/evaluation/doctype/evaluation_criteria/evaluation_criteria.js`؛ child: `0`؛ `autoname=field:criterion_name`؛ `title_field=criterion_name`؛ `track_changes=1`
- مراجع صادرة: —
- مراجع داخلة من التطبيق: Evaluation Criteria Group Line.criterion; Evaluation Score Line.criterion
- صلاحيات JSON: System Manager (create, delete, email, export, print, read, report, share, write); Evaluation Manager (create, delete, email, export, print, read, report, share, write); Evaluation User (read, report)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `criterion_name` | Data | Criterion Name |  | reqd=1, unique=1, in_list_view=1 |
| `criterion_type` | Select | Criterion Type | Numeric / Boolean / Percentage / Formula | reqd=1, in_list_view=1, default=Numeric |
| `applies_to` | Select | Applies To | Personality / Evaluation Unit / Army Chief / Force Arrangement / Daily Activities | reqd=1, in_list_view=1, default=Personality |
| `column_break_1` | Column Break |  |  |  |
| `weight` | Float | Weight |  | reqd=1, in_list_view=1, default=1 |
| `max_value` | Float | Max Value (normalization) |  | default=100 |
| `is_active` | Check | Is Active |  | in_list_view=1, default=1 |
| `section_break_1` | Section Break |  |  |  |
| `description` | Small Text | Description |  |  |
| `formula_expression` | Data | Formula Expression |  |  |

#### Evaluation Criteria Group

- المسار: `evaluation/evaluation/doctype/evaluation_criteria_group/evaluation_criteria_group.json`
- module: `Evaluation`؛ controller: `evaluation/evaluation/doctype/evaluation_criteria_group/evaluation_criteria_group.py`؛ JS: `evaluation/evaluation/doctype/evaluation_criteria_group/evaluation_criteria_group.js`؛ child: `0`؛ `autoname=field:group_name`؛ `title_field=group_name`؛ `track_changes=1`
- مراجع صادرة: criteria_lines → Evaluation Criteria Group Line
- مراجع داخلة من التطبيق: Evaluation Score Card.criteria_group
- صلاحيات JSON: System Manager (create, delete, email, export, print, read, report, share, write); Evaluation Manager (create, delete, email, export, print, read, report, share, write); Evaluation User (read, report)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `group_name` | Data | Group Name |  | reqd=1, unique=1, in_list_view=1 |
| `applies_to` | Select | Applies To | Personality / Evaluation Unit / Army Chief / Force Arrangement / Daily Activities | reqd=1, in_list_view=1 |
| `is_active` | Check | Is Active |  | in_list_view=1, default=1 |
| `section_break_1` | Section Break |  |  |  |
| `criteria_lines` | Table | Criteria | Evaluation Criteria Group Line | reqd=1 |
| `description` | Small Text | Description |  |  |

#### Evaluation Criteria Group Line

- المسار: `evaluation/evaluation/doctype/evaluation_criteria_group_line/evaluation_criteria_group_line.json`
- module: `Evaluation`؛ controller: `evaluation/evaluation/doctype/evaluation_criteria_group_line/evaluation_criteria_group_line.py`؛ JS: `evaluation/evaluation/doctype/evaluation_criteria_group_line/evaluation_criteria_group_line.js`؛ child: `1`؛ `autoname=—`؛ `title_field=—`؛ `track_changes=0`
- مراجع صادرة: criterion → Evaluation Criteria
- مراجع داخلة من التطبيق: Evaluation Criteria Group.criteria_lines
- صلاحيات JSON: — (Child Table أو لا permissions)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `criterion` | Link | Criterion | Evaluation Criteria | reqd=1, in_list_view=1 |
| `weight_override` | Float | Weight Override |  | in_list_view=1 |
| `notes` | Small Text | Notes |  |  |

#### Evaluation Score Card

- المسار: `evaluation/evaluation/doctype/evaluation_score_card/evaluation_score_card.json`
- module: `Evaluation`؛ controller: `evaluation/evaluation/doctype/evaluation_score_card/evaluation_score_card.py`؛ JS: `evaluation/evaluation/doctype/evaluation_score_card/evaluation_score_card.js`؛ child: `0`؛ `autoname=format:ESC-{#####}`؛ `title_field=score_card_title`؛ `track_changes=1`
- مراجع صادرة: evaluation_unit → Evaluation Unit; personality → Personality; army_chief → Army Chief; force_arrangement → Force Arrangement; criteria_group → Evaluation Criteria Group; score_lines → Evaluation Score Line
- مراجع داخلة من التطبيق: —
- صلاحيات JSON: System Manager (create, delete, email, export, print, read, report, share, write); Evaluation Manager (create, delete, email, export, print, read, report, share, write); Evaluation User (create, email, export, print, read, report, share, write); Evaluation Intel Officer (create, delete, email, export, print, read, report, share, write); Evaluation Commander (create, delete, email, export, print, read, report, share, write)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `score_card_title` | Data | Score Card Title |  | reqd=1, in_list_view=1 |
| `evaluation_unit` | Link | Evaluation Unit | Evaluation Unit | reqd=1, search_index=1, in_list_view=1, fetch_from=force_arrangement.evaluation_unit |
| `subject_type` | Select | Subject Type | Personality / Evaluation Unit / Army Chief / Force Arrangement | reqd=1, in_list_view=1, default=Personality |
| `column_break_subj` | Column Break |  |  |  |
| `personality` | Link | Personality | Personality | search_index=1 |
| `army_chief` | Link | Army Chief | Army Chief |  |
| `force_arrangement` | Link | Force Arrangement | Force Arrangement | search_index=1 |
| `column_break_1` | Column Break |  |  |  |
| `period_from` | Date | Period From |  |  |
| `period_to` | Date | Period To |  |  |
| `status` | Select | Status | Draft / Reviewed / Approved | in_list_view=1, default=Draft |
| `section_break_1` | Section Break | Scoring |  |  |
| `criteria_group` | Link | Criteria Group | Evaluation Criteria Group |  |
| `score_lines` | Table | Score Lines | Evaluation Score Line | reqd=1 |
| `section_break_2` | Section Break |  |  |  |
| `total_score` | Float | Total Score |  | in_list_view=1, read_only=1 |
| `rank` | Int | Rank |  | read_only=1 |
| `notes` | Text Editor | Notes |  |  |

#### Evaluation Score Line

- المسار: `evaluation/evaluation/doctype/evaluation_score_line/evaluation_score_line.json`
- module: `Evaluation`؛ controller: `evaluation/evaluation/doctype/evaluation_score_line/evaluation_score_line.py`؛ JS: `evaluation/evaluation/doctype/evaluation_score_line/evaluation_score_line.js`؛ child: `1`؛ `autoname=—`؛ `title_field=—`؛ `track_changes=0`
- مراجع صادرة: criterion → Evaluation Criteria
- مراجع داخلة من التطبيق: Evaluation Score Card.score_lines
- صلاحيات JSON: — (Child Table أو لا permissions)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `criterion` | Link | Criterion | Evaluation Criteria | reqd=1, in_list_view=1 |
| `criterion_weight` | Float | Weight |  | in_list_view=1, read_only=1 |
| `value` | Float | Value |  | reqd=1, in_list_view=1 |
| `weighted_score` | Float | Weighted Score |  | in_list_view=1, read_only=1 |
| `notes` | Small Text | Notes |  |  |

#### Evaluation Unit

- المسار: `evaluation/evaluation/doctype/evaluation_unit/evaluation_unit.json`
- module: `Evaluation`؛ controller: `evaluation/evaluation/doctype/evaluation_unit/evaluation_unit.py`؛ JS: `evaluation/evaluation/doctype/evaluation_unit/evaluation_unit.js`؛ child: `0`؛ `autoname=field:unit_name`؛ `title_field=—`؛ `track_changes=1`
- مراجع صادرة: old_parent → Evaluation Unit; parent_evaluation_unit → Evaluation Unit
- مراجع داخلة من التطبيق: Evaluation Score Card.evaluation_unit; Evaluation Unit.old_parent; Evaluation Unit.parent_evaluation_unit; Casualty Report.evaluation_unit; Intel Report.evaluation_unit; Operation Order.evaluation_unit; Situation Report.evaluation_unit; Threat Assessment.evaluation_unit; Force Arrangement.evaluation_unit; Army Chief.evaluation_unit; Personality.evaluation_unit; Daily Activities.evaluation_unit; Target.evaluation_unit
- صلاحيات JSON: System Manager (create, delete, email, export, print, read, report, share, write); Evaluation Manager (create, delete, email, export, print, read, report, share, write); Evaluation (create, email, export, print, read, report, share, write)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `unit_name` | Data | Unit Name |  | reqd=1, unique=1, in_list_view=1 |
| `abbreviation` | Data | Abbreviation |  | in_list_view=1 |
| `is_default` | Check | Is Default |  | default=0 |
| `lft` | Int | Left |  | read_only=1, hidden=1 |
| `rgt` | Int | Right |  | read_only=1, hidden=1 |
| `is_group` | Check | Is Group |  |  |
| `old_parent` | Link | Old Parent | Evaluation Unit | hidden=1 |
| `parent_evaluation_unit` | Link | Parent Evaluation Unit | Evaluation Unit |  |

#### Readiness Line

- المسار: `evaluation/evaluation/doctype/readiness_line/readiness_line.json`
- module: `Evaluation`؛ controller: `evaluation/evaluation/doctype/readiness_line/readiness_line.py`؛ JS: `evaluation/evaluation/doctype/readiness_line/readiness_line.js`؛ child: `1`؛ `autoname=—`؛ `title_field=—`؛ `track_changes=0`
- مراجع صادرة: readiness_metric → Readiness Metric
- مراجع داخلة من التطبيق: Force Arrangement.readiness_lines
- صلاحيات JSON: — (Child Table أو لا permissions)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `readiness_metric` | Link | Readiness Metric | Readiness Metric | in_list_view=1 |
| `item_name` | Data | Item Name |  | reqd=1, in_list_view=1 |
| `item_group` | Select | Item Group |  / Personnel / Equipment / General | reqd=1, in_list_view=1 |
| `typical` | Float | Typical |  | in_list_view=1 |
| `detective` | Float | Detective |  | in_list_view=1 |
| `influencer` | Float | Influencer |  | in_list_view=1 |
| `realist` | Float | Realist |  | in_list_view=1 |
| `detective_rate` | Percent | Detective Rate |  | in_list_view=1, read_only=1 |
| `influencer_rate` | Percent | Influencer Rate |  | read_only=1 |
| `realist_rate` | Percent | Realist Rate |  | read_only=1 |
| `notes` | Small Text | Notes |  |  |

#### Readiness Metric

- المسار: `evaluation/evaluation/doctype/readiness_metric/readiness_metric.json`
- module: `Evaluation`؛ controller: `evaluation/evaluation/doctype/readiness_metric/readiness_metric.py`؛ JS: `evaluation/evaluation/doctype/readiness_metric/readiness_metric.js`؛ child: `0`؛ `autoname=field:metric_name`؛ `title_field=metric_name`؛ `track_changes=1`
- مراجع صادرة: —
- مراجع داخلة من التطبيق: Readiness Line.readiness_metric; Casualty Equipment Line.readiness_metric; Daily Activity Readiness Line.readiness_metric
- صلاحيات JSON: System Manager (create, delete, email, export, print, read, report, share, write); Evaluation Manager (create, delete, email, export, print, read, report, share, write); Evaluation User (create, email, export, print, read, report, share, write)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `metric_name` | Data | Metric Name |  | reqd=1, unique=1, in_list_view=1, in_standard_filter=1 |
| `item_group` | Select | Item Group |  / Personnel / Equipment / General | reqd=1, in_list_view=1, in_standard_filter=1 |
| `sort_order` | Int | Sort Order |  | in_list_view=1, in_standard_filter=1, default=0 |
| `is_active` | Check | Is Active |  | in_list_view=1, in_standard_filter=1, default=1 |
### Operations

DocTypes: 15. المسار الأساسي: `evaluation/operations/`.

#### Casualty Equipment Line

- المسار: `evaluation/operations/doctype/casualty_equipment_line/casualty_equipment_line.json`
- module: `Operations`؛ controller: `evaluation/operations/doctype/casualty_equipment_line/casualty_equipment_line.py`؛ JS: `evaluation/operations/doctype/casualty_equipment_line/casualty_equipment_line.js`؛ child: `1`؛ `autoname=—`؛ `title_field=—`؛ `track_changes=1`
- مراجع صادرة: readiness_metric → Readiness Metric
- مراجع داخلة من التطبيق: Casualty Report.equipment_lines
- صلاحيات JSON: — (Child Table أو لا permissions)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `readiness_metric` | Link | Readiness Metric | Readiness Metric | in_list_view=1 |
| `item_name` | Data | Item Name |  | reqd=1, in_list_view=1 |
| `quantity_lost` | Float | Quantity Lost |  | reqd=1, in_list_view=1 |
| `notes` | Small Text | Notes |  |  |

#### Casualty Personnel Line

- المسار: `evaluation/operations/doctype/casualty_personnel_line/casualty_personnel_line.json`
- module: `Operations`؛ controller: `evaluation/operations/doctype/casualty_personnel_line/casualty_personnel_line.py`؛ JS: `evaluation/operations/doctype/casualty_personnel_line/casualty_personnel_line.js`؛ child: `1`؛ `autoname=—`؛ `title_field=—`؛ `track_changes=1`
- مراجع صادرة: personality → Personality
- مراجع داخلة من التطبيق: Casualty Report.personnel_lines
- صلاحيات JSON: — (Child Table أو لا permissions)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `casualty_type` | Select | Type |  / KIA / WIA / MIA / POW | reqd=1, in_list_view=1 |
| `count` | Int | Count |  | reqd=1, in_list_view=1 |
| `personality` | Link | Personality | Personality | search_index=1 |
| `notes` | Small Text | Notes |  |  |

#### Casualty Report

- المسار: `evaluation/operations/doctype/casualty_report/casualty_report.json`
- module: `Operations`؛ controller: `evaluation/operations/doctype/casualty_report/casualty_report.py`؛ JS: `evaluation/operations/doctype/casualty_report/casualty_report.js`؛ child: `0`؛ `autoname=naming_series:`؛ `title_field=—`؛ `track_changes=1`
- مراجع صادرة: force_arrangement → Force Arrangement; personnel_lines → Casualty Personnel Line; equipment_lines → Casualty Equipment Line; evaluation_unit → Evaluation Unit; workflow_state → Workflow State; amended_from → Casualty Report
- مراجع داخلة من التطبيق: Casualty Report.amended_from
- صلاحيات JSON: System Manager (create, delete, email, export, print, read, report, share, write); Evaluation Manager (create, delete, email, export, print, read, report, share, write); Evaluation User (create, email, export, print, read, report, share, write); Evaluation (email, export, print, read, report, share); Evaluation Commander (amend, cancel, create, email, export, print, read, report, share, submit, write); Evaluation Logistics Officer (amend, cancel, create, delete, email, export, print, read, report, share, submit, write)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `naming_series` | Select | Series | CAS-.YYYY.##### | hidden=1, default=CAS-.YYYY.##### |
| `report_datetime` | Datetime | Report Datetime |  | reqd=1, search_index=1, in_list_view=1, default=Now |
| `force_arrangement` | Link | Observed Enemy Unit | Force Arrangement | reqd=1, search_index=1, in_list_view=1 |
| `personnel_lines` | Table | Personnel Casualties | Casualty Personnel Line |  |
| `equipment_lines` | Table | Equipment Losses | Casualty Equipment Line |  |
| `total_kia` | Int | Total KIA |  | read_only=1 |
| `total_wia` | Int | Total WIA |  | read_only=1 |
| `strength_pct_after` | Percent | Strength % After |  | read_only=1 |
| `notes` | Text Editor | Notes |  |  |
| `evaluation_unit` | Link | Evaluation Unit | Evaluation Unit | reqd=1, search_index=1, in_standard_filter=1 |
| `workflow_state` | Link | Workflow State | Workflow State | read_only=1, hidden=1 |
| `amended_from` | Link | Amended From | Casualty Report | read_only=1, hidden=1 |

#### Intel Report

- المسار: `evaluation/operations/doctype/intel_report/intel_report.json`
- module: `Operations`؛ controller: `evaluation/operations/doctype/intel_report/intel_report.py`؛ JS: `evaluation/operations/doctype/intel_report/intel_report.js`؛ child: `0`؛ `autoname=naming_series:`؛ `title_field=subject`؛ `track_changes=1`
- مراجع صادرة: governorate → Governorate; directorate → Governorate Directorate; insulation → Insulation; source_daily_activity → Daily Activities; observed_force → Force Arrangement; linked_target → Target; evaluation_unit → Evaluation Unit; workflow_state → Workflow State; amended_from → Intel Report
- مراجع داخلة من التطبيق: Intel Report.amended_from; Daily Activities.auto_intel_report; Target.intel_source
- صلاحيات JSON: System Manager (create, delete, email, export, print, read, report, share, write); Evaluation Manager (create, delete, email, export, print, read, report, share, write); Evaluation User (create, email, export, print, read, report, share, write); Evaluation (email, export, print, read, report, share); Evaluation Commander (amend, cancel, create, email, export, print, read, report, share, submit, write); Evaluation Intel Officer (amend, cancel, create, delete, email, export, print, read, report, share, submit, write)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `naming_series` | Select | Series | INT-.YYYY.##### | hidden=1, default=INT-.YYYY.##### |
| `report_datetime` | Datetime | Report Datetime |  | reqd=1, search_index=1, in_list_view=1 |
| `source_type` | Select | Source Type |  / HUMINT / SIGINT / IMINT / OSINT / Field Recon | reqd=1, in_list_view=1 |
| `reliability` | Select | Reliability |  / A / B / C / D / E / F |  |
| `credibility` | Select | Credibility |  / 1 / 2 / 3 / 4 / 5 / 6 |  |
| `subject` | Data | Subject |  | reqd=1, in_list_view=1 |
| `latitude` | Float | Latitude |  | in_list_view=1 |
| `longitude` | Float | Longitude |  | in_list_view=1 |
| `mgrs` | Data | MGRS |  | read_only=1 |
| `section_break_map` | Section Break | Location Map |  |  |
| `location` | Geolocation | Location Map |  |  |
| `governorate` | Link | Governorate | Governorate | search_index=1, in_standard_filter=1, fetch_from=directorate.governorate_name |
| `directorate` | Link | Directorate | Governorate Directorate | search_index=1, in_standard_filter=1, fetch_from=insulation.directorate_name |
| `insulation` | Link | Insulation | Insulation | search_index=1, in_standard_filter=1 |
| `details` | Text Editor | Details |  |  |
| `source_daily_activity` | Link | Source Daily Activity | Daily Activities | search_index=1, read_only=1 |
| `observed_force` | Link | Observed enemy unit | Force Arrangement | search_index=1 |
| `generates_target` | Check | Generates Target |  | default=0 |
| `linked_target` | Link | Linked Target | Target | search_index=1, read_only=1 |
| `evaluation_unit` | Link | Evaluation Unit | Evaluation Unit | reqd=1, search_index=1, in_standard_filter=1, fetch_from=observed_force.evaluation_unit |
| `workflow_state` | Link | Workflow State | Workflow State | read_only=1, hidden=1 |
| `amended_from` | Link | Amended From | Intel Report | search_index=1, read_only=1, hidden=1 |
| `column_break_yqfq` | Column Break |  |  |  |
| `column_break_urcm` | Column Break |  |  |  |

#### Operation Force Assignment

- المسار: `evaluation/operations/doctype/operation_force_assignment/operation_force_assignment.json`
- module: `Operations`؛ controller: `evaluation/operations/doctype/operation_force_assignment/operation_force_assignment.py`؛ JS: `evaluation/operations/doctype/operation_force_assignment/operation_force_assignment.js`؛ child: `1`؛ `autoname=—`؛ `title_field=—`؛ `track_changes=1`
- مراجع صادرة: force_arrangement → Force Arrangement
- مراجع داخلة من التطبيق: Operation Order.assigned_forces
- صلاحيات JSON: — (Child Table أو لا permissions)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `force_arrangement` | Link | Enemy Unit | Force Arrangement | reqd=1, search_index=1, in_list_view=1 |
| `role` | Select | Role |  / Main / Support / Reserve | in_list_view=1 |
| `command_relationship` | Select | Command Relationship |  / OPCON / TACON / Support |  |
| `commitment_pct` | Percent | Commitment % |  | in_list_view=1 |

#### Operation Order

- المسار: `evaluation/operations/doctype/operation_order/operation_order.json`
- module: `Operations`؛ controller: `evaluation/operations/doctype/operation_order/operation_order.py`؛ JS: `evaluation/operations/doctype/operation_order/operation_order.js`؛ child: `0`؛ `autoname=naming_series:`؛ `title_field=operation_name`؛ `track_changes=1`
- مراجع صادرة: commanding_unit → Force Arrangement; phases → Operation Phase; tasks → Operation Task; assigned_forces → Operation Force Assignment; linked_targets → Operation Target Link; evaluation_unit → Evaluation Unit; workflow_state → Workflow State; amended_from → Operation Order
- مراجع داخلة من التطبيق: Operation Order.amended_from; Daily Activities.operation_order; Target.operation_order
- صلاحيات JSON: System Manager (create, delete, email, export, print, read, report, share, write); Evaluation Manager (create, delete, email, export, print, read, report, share, write); Evaluation User (create, email, export, print, read, report, share, write); Evaluation (email, export, print, read, report, share); Evaluation Commander (amend, cancel, create, email, export, print, read, report, share, submit, write); Evaluation Ops Officer (amend, cancel, create, delete, email, export, print, read, report, share, submit, write)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `naming_series` | Select | Series | OPORD-.YYYY.##### | hidden=1, default=OPORD-.YYYY.##### |
| `operation_name` | Data | Operation Name |  | reqd=1, in_list_view=1, in_standard_filter=1 |
| `operation_type` | Select | Operation Type |  / Offensive / Defensive / Transition / Stabilization / Reconnaissance | in_list_view=1, in_standard_filter=1 |
| `commanding_unit` | Link | Observed Enemy Command | Force Arrangement | reqd=1, search_index=1 |
| `start_datetime` | Datetime | Start Datetime |  | search_index=1, in_list_view=1 |
| `end_datetime` | Datetime | End Datetime |  |  |
| `status` | Select | Status |  / Planned / Approved / Active / Completed / Cancelled / Deferred | in_list_view=1, default=Planned |
| `objective` | Text Editor | Objective (Mission) |  |  |
| `commander_intent` | Text Editor | Commander Intent |  |  |
| `concept_of_ops` | Text Editor | Concept of Operations |  |  |
| `phases` | Table | Phases | Operation Phase |  |
| `tasks` | Table | Tasks | Operation Task |  |
| `assigned_forces` | Table | Assigned Enemy Units | Operation Force Assignment |  |
| `linked_targets` | Table | Linked Targets | Operation Target Link |  |
| `evaluation_unit` | Link | Evaluation Unit | Evaluation Unit | reqd=1, search_index=1, in_standard_filter=1, fetch_from=commanding_unit.evaluation_unit |
| `workflow_state` | Link | Workflow State | Workflow State | read_only=1, hidden=1 |
| `amended_from` | Link | Amended From | Operation Order | search_index=1, read_only=1, hidden=1 |
| `column_break_apjm` | Column Break |  |  |  |
| `section_break_yosg` | Section Break |  |  |  |
| `column_break_ynlg` | Column Break |  |  |  |
| `section_break_lmlm` | Section Break |  |  |  |
| `column_break_liyz` | Column Break |  |  |  |

#### Operation Phase

- المسار: `evaluation/operations/doctype/operation_phase/operation_phase.json`
- module: `Operations`؛ controller: `evaluation/operations/doctype/operation_phase/operation_phase.py`؛ JS: `evaluation/operations/doctype/operation_phase/operation_phase.js`؛ child: `1`؛ `autoname=—`؛ `title_field=—`؛ `track_changes=1`
- مراجع صادرة: —
- مراجع داخلة من التطبيق: Operation Order.phases
- صلاحيات JSON: — (Child Table أو لا permissions)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `phase_name` | Data | Phase Name |  | reqd=1, in_list_view=1 |
| `phase_order` | Int | Phase Order |  | in_list_view=1 |
| `start_datetime` | Datetime | Start |  | search_index=1 |
| `end_datetime` | Datetime | End |  |  |
| `objective` | Small Text | Objective |  |  |
| `trigger_condition` | Small Text | Trigger Condition |  |  |

#### Operation Target Link

- المسار: `evaluation/operations/doctype/operation_target_link/operation_target_link.json`
- module: `Operations`؛ controller: `evaluation/operations/doctype/operation_target_link/operation_target_link.py`؛ JS: `evaluation/operations/doctype/operation_target_link/operation_target_link.js`؛ child: `1`؛ `autoname=—`؛ `title_field=—`؛ `track_changes=1`
- مراجع صادرة: target → Target
- مراجع داخلة من التطبيق: Operation Order.linked_targets
- صلاحيات JSON: — (Child Table أو لا permissions)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `target` | Link | Target | Target | reqd=1, search_index=1, in_list_view=1 |
| `desired_effect` | Select | Desired Effect |  / Destroy / Neutralize / Disrupt / Deceive | in_list_view=1 |
| `priority` | Select | Priority |  / Critical / High / Medium / Low |  |

#### Operation Task

- المسار: `evaluation/operations/doctype/operation_task/operation_task.json`
- module: `Operations`؛ controller: `evaluation/operations/doctype/operation_task/operation_task.py`؛ JS: `evaluation/operations/doctype/operation_task/operation_task.js`؛ child: `1`؛ `autoname=—`؛ `title_field=—`؛ `track_changes=1`
- مراجع صادرة: assigned_unit → Force Arrangement
- مراجع داخلة من التطبيق: Operation Order.tasks
- صلاحيات JSON: — (Child Table أو لا permissions)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `task_code` | Data | Task Code |  | in_list_view=1 |
| `task_description` | Small Text | Task Description |  | reqd=1, in_list_view=1 |
| `assigned_unit` | Link | Assigned Unit | Force Arrangement | search_index=1, in_list_view=1 |
| `task_type` | Select | Task Type |  / Attack / Seize / Support / Secure / Reserve / Reconnaissance | in_list_view=1 |
| `priority` | Select | Priority |  / Critical / High / Medium / Low |  |
| `start_datetime` | Datetime | Start |  | search_index=1 |
| `due_datetime` | Datetime | Due |  |  |
| `progress` | Percent | Progress |  | in_list_view=1 |
| `status` | Select | Status |  / Not Started / In Progress / Completed / Stalled / Cancelled | in_list_view=1, default=Not Started |
| `depends_on` | Data | Depends On Task Code |  |  |

#### Situation Activity Link

- المسار: `evaluation/operations/doctype/situation_activity_link/situation_activity_link.json`
- module: `Operations`؛ controller: `evaluation/operations/doctype/situation_activity_link/situation_activity_link.py`؛ JS: `evaluation/operations/doctype/situation_activity_link/situation_activity_link.js`؛ child: `1`؛ `autoname=—`؛ `title_field=—`؛ `track_changes=1`
- مراجع صادرة: linked_activity → Daily Activities; activity_side → Activity Side
- مراجع داخلة من التطبيق: Situation Report.linked_activities
- صلاحيات JSON: — (Child Table أو لا permissions)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `linked_activity` | Link | Linked Activity | Daily Activities | reqd=1, search_index=1, in_list_view=1 |
| `activity_side` | Link | Activity Side | Activity Side | read_only=1 |
| `the_topic` | Data | Topic |  | read_only=1 |

#### Situation Layer

- المسار: `evaluation/operations/doctype/situation_layer/situation_layer.json`
- module: `Operations`؛ controller: `evaluation/operations/doctype/situation_layer/situation_layer.py`؛ JS: `evaluation/operations/doctype/situation_layer/situation_layer.js`؛ child: `0`؛ `autoname=field:layer_name`؛ `title_field=layer_name`؛ `track_changes=1`
- مراجع صادرة: —
- مراجع داخلة من التطبيق: —
- صلاحيات JSON: System Manager (create, delete, email, export, print, read, report, share, write); Evaluation Manager (create, delete, email, export, print, read, report, share, write); Evaluation User (create, email, export, print, read, report, share, write); Evaluation (email, export, print, read, report, share); Evaluation Ops Officer (create, delete, email, export, print, read, report, share, write)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `layer_name` | Data | Layer Name |  | reqd=1, unique=1, in_list_view=1 |
| `layer_key` | Data | Layer Key |  | reqd=1, unique=1, in_list_view=1 |
| `color` | Color | Color |  |  |
| `icon` | Data | Icon |  |  |
| `z_index` | Int | Z-Index |  | default=0 |
| `default_visible` | Check | Default Visible |  | default=1 |
| `sort_order` | Int | Sort Order |  | default=0 |
| `is_active` | Check | Is Active |  | default=1 |

#### Situation Report

- المسار: `evaluation/operations/doctype/situation_report/situation_report.json`
- module: `Operations`؛ controller: `evaluation/operations/doctype/situation_report/situation_report.py`؛ JS: `evaluation/operations/doctype/situation_report/situation_report.js`؛ child: `0`؛ `autoname=naming_series:`؛ `title_field=—`؛ `track_changes=1`
- مراجع صادرة: sector → Force Arrangement; snapshot_lines → Situation Snapshot Line; linked_activities → Situation Activity Link; evaluation_unit → Evaluation Unit; workflow_state → Workflow State; amended_from → Situation Report
- مراجع داخلة من التطبيق: Situation Report.amended_from; Force Arrangement.last_sitrep; Daily Activities.situation_report
- صلاحيات JSON: System Manager (create, delete, email, export, print, read, report, share, write); Evaluation Manager (create, delete, email, export, print, read, report, share, write); Evaluation User (create, email, export, print, read, report, share, write); Evaluation (email, export, print, read, report, share); Evaluation Commander (amend, cancel, create, email, export, print, read, report, share, submit, write); Evaluation Ops Officer (amend, cancel, create, delete, email, export, print, read, report, share, submit, write)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `naming_series` | Select | Series | SITREP-.YYYY.##### | hidden=1, default=SITREP-.YYYY.##### |
| `report_datetime` | Datetime | Report Datetime |  | reqd=1, search_index=1, in_list_view=1 |
| `sector` | Link | Observed Sector | Force Arrangement | reqd=1, search_index=1, in_list_view=1 |
| `overall_status` | Select | Overall Status |  / Quiet / Limited Contact / Heavy Contact / Critical | in_list_view=1 |
| `friendly_summary` | Text Editor | Collection Notes |  |  |
| `enemy_summary` | Text Editor | Enemy Summary |  |  |
| `weather` | Small Text | Weather |  |  |
| `snapshot_lines` | Table | Snapshot Lines | Situation Snapshot Line |  |
| `linked_activities` | Table | Linked Activities | Situation Activity Link |  |
| `map_snapshot_hash` | Data | Map Snapshot Hash |  | read_only=1, hidden=1 |
| `evaluation_unit` | Link | Evaluation Unit | Evaluation Unit | reqd=1, search_index=1, in_standard_filter=1 |
| `workflow_state` | Link | Workflow State | Workflow State | read_only=1, hidden=1 |
| `amended_from` | Link | Amended From | Situation Report | search_index=1, read_only=1, hidden=1 |

#### Situation Snapshot Line

- المسار: `evaluation/operations/doctype/situation_snapshot_line/situation_snapshot_line.json`
- module: `Operations`؛ controller: `evaluation/operations/doctype/situation_snapshot_line/situation_snapshot_line.py`؛ JS: `evaluation/operations/doctype/situation_snapshot_line/situation_snapshot_line.js`؛ child: `1`؛ `autoname=—`؛ `title_field=—`؛ `track_changes=1`
- مراجع صادرة: force_arrangement → Force Arrangement; posture → Combat Posture; previous_posture → Combat Posture
- مراجع داخلة من التطبيق: Situation Report.snapshot_lines
- صلاحيات JSON: — (Child Table أو لا permissions)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `force_arrangement` | Link | Observed Enemy Unit | Force Arrangement | reqd=1, search_index=1, in_list_view=1 |
| `posture` | Link | Posture | Combat Posture | search_index=1, in_list_view=1 |
| `readiness_snapshot` | Percent | Readiness Snapshot |  | in_list_view=1, read_only=1 |
| `latitude` | Float | Latitude |  |  |
| `longitude` | Float | Longitude |  |  |
| `strength_pct` | Percent | Strength % |  | in_list_view=1 |
| `contact_status` | Select | Contact Status |  / Out of Contact / In Contact / Encircled / Surrounded | in_list_view=1 |
| `notes` | Small Text | Notes |  |  |
| `previous_posture` | Link | Previous Posture | Combat Posture | search_index=1, read_only=1, hidden=1 |

#### Threat Assessment

- المسار: `evaluation/operations/doctype/threat_assessment/threat_assessment.json`
- module: `Operations`؛ controller: `evaluation/operations/doctype/threat_assessment/threat_assessment.py`؛ JS: `evaluation/operations/doctype/threat_assessment/threat_assessment.js`؛ child: `0`؛ `autoname=naming_series:`؛ `title_field=—`؛ `track_changes=1`
- مراجع صادرة: sector → Force Arrangement; threat_lines → Threat Assessment Line; evaluation_unit → Evaluation Unit; workflow_state → Workflow State; amended_from → Threat Assessment
- مراجع داخلة من التطبيق: Threat Assessment.amended_from
- صلاحيات JSON: System Manager (create, delete, email, export, print, read, report, share, write); Evaluation Manager (create, delete, email, export, print, read, report, share, write); Evaluation User (create, email, export, print, read, report, share, write); Evaluation (email, export, print, read, report, share); Evaluation Commander (amend, cancel, create, email, export, print, read, report, share, submit, write); Evaluation Intel Officer (amend, cancel, create, delete, email, export, print, read, report, share, submit, write)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `naming_series` | Select | Series | THR-.YYYY.##### | hidden=1, default=THR-.YYYY.##### |
| `sector` | Link | Sector | Force Arrangement | reqd=1, search_index=1, in_list_view=1 |
| `assessment_date` | Date | Assessment Date |  | reqd=1, search_index=1, in_list_view=1 |
| `overall_threat_level` | Select | Overall Threat Level |  / Low / Medium / High / Critical | in_list_view=1 |
| `most_likely_coa` | Text Editor | Most Likely COA (MLCOA) |  |  |
| `most_dangerous_coa` | Text Editor | Most Dangerous COA (MDCOA) |  |  |
| `threat_lines` | Table | Threat Lines | Threat Assessment Line |  |
| `evaluation_unit` | Link | Evaluation Unit | Evaluation Unit | reqd=1, search_index=1, in_standard_filter=1 |
| `workflow_state` | Link | Workflow State | Workflow State | read_only=1, hidden=1 |
| `amended_from` | Link | Amended From | Threat Assessment | read_only=1, hidden=1 |

#### Threat Assessment Line

- المسار: `evaluation/operations/doctype/threat_assessment_line/threat_assessment_line.json`
- module: `Operations`؛ controller: `evaluation/operations/doctype/threat_assessment_line/threat_assessment_line.py`؛ JS: `evaluation/operations/doctype/threat_assessment_line/threat_assessment_line.js`؛ child: `1`؛ `autoname=—`؛ `title_field=—`؛ `track_changes=1`
- مراجع صادرة: affected_unit → Force Arrangement
- مراجع داخلة من التطبيق: Threat Assessment.threat_lines
- صلاحيات JSON: — (Child Table أو لا permissions)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `threat_factor` | Data | Threat Factor |  | reqd=1, in_list_view=1 |
| `capability` | Int | Capability (1-5) |  | in_list_view=1 |
| `intent` | Int | Intent (1-5) |  | in_list_view=1 |
| `opportunity` | Int | Opportunity (1-5) |  | in_list_view=1 |
| `threat_score` | Int | Threat Score |  | in_list_view=1, read_only=1 |
| `affected_unit` | Link | Affected Unit | Force Arrangement | search_index=1 |
### Activity Processing Engine

DocTypes: 0. المسار الأساسي: `evaluation/activity_processing_engine/`.
### Data Review Center

DocTypes: 4. المسار الأساسي: `evaluation/data_review_center/`.

#### Data Change Log

- المسار: `evaluation/data_review_center/doctype/data_change_log/data_change_log.json`
- module: `Data Review Center`؛ controller: `evaluation/data_review_center/doctype/data_change_log/data_change_log.py`؛ JS: `evaluation/data_review_center/doctype/data_change_log/data_change_log.js`؛ child: `0`؛ `autoname=DCL-.YYYY.#####`؛ `title_field=action`؛ `track_changes=1`
- مراجع صادرة: source_activity → Daily Activities; changed_by → User
- مراجع داخلة من التطبيق: —
- صلاحيات JSON: System Manager (create, email, export, print, read, report, share, write); Evaluation Manager (create, email, export, print, read, report, share, write); Evaluation User (email, export, print, read, report, share); Evaluation Intel Officer (email, export, print, read, report, share); Evaluation Commander (email, export, print, read, report, share)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `entity_type` | Select | Entity Type |  / Personality / Location / Force Unit / Force Arrangement / Daily Activities / Organization / Event / Other | reqd=1, in_list_view=1 |
| `entity_name` | Data | Entity Name |  | reqd=1, search_index=1, in_list_view=1 |
| `action` | Select | Action |  / created_pending / linked / linked_activity / processed / queued_for_review / review_approved / review_rejected / review_merged / review_archived / updated | reqd=1, in_list_view=1 |
| `source_activity` | Link | Source Activity | Daily Activities |  |
| `source_doctype` | Data | Source Document Type |  |  |
| `source_name` | Data | Source Document Name |  |  |
| `old_value` | Small Text | Old Value |  |  |
| `new_value` | Small Text | New Value |  |  |
| `changed_by` | Link | Changed By | User | read_only=1 |
| `decision` | Select | Approval Decision |  / Approved / Rejected / Merged / Archived / Pending |  |
| `notes` | Small Text | Notes |  |  |
| `timestamp` | Datetime | Timestamp |  | read_only=1 |

#### Data Review Decision

- المسار: `evaluation/data_review_center/doctype/data_review_decision/data_review_decision.json`
- module: `Data Review Center`؛ controller: `evaluation/data_review_center/doctype/data_review_decision/data_review_decision.py`؛ JS: `evaluation/data_review_center/doctype/data_review_decision/data_review_decision.js`؛ child: `0`؛ `autoname=DRD-.YYYY.#####`؛ `title_field=decision`؛ `track_changes=1`
- مراجع صادرة: review_queue → Data Review Queue; source_activity → Daily Activities; decided_by → User
- مراجع داخلة من التطبيق: Data Review Queue.review_decision
- صلاحيات JSON: System Manager (create, delete, email, export, print, read, report, share, write); Evaluation Manager (create, delete, email, export, print, read, report, share, write); Evaluation Intel Officer (create, email, export, print, read, report, share, write); Evaluation Commander (create, email, export, print, read, report, share, write)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `review_queue` | Link | Review Item | Data Review Queue | reqd=1, in_list_view=1, read_only=1 |
| `item_type` | Data | Item Type |  | read_only=1 |
| `entity_name` | Data | Entity Name |  | read_only=1 |
| `source_activity` | Link | Source Activity | Daily Activities | read_only=1 |
| `proposed_value` | Small Text | Proposed Value |  | read_only=1 |
| `decision` | Select | Decision |  / Approved / Rejected / Merged / Archived | reqd=1, in_list_view=1 |
| `final_value` | Small Text | Final Value |  |  |
| `decided_by` | Link | Decided By | User | read_only=1 |
| `decided_on` | Datetime | Decided On |  | read_only=1 |
| `notes` | Small Text | Notes |  |  |

#### Data Review Queue

- المسار: `evaluation/data_review_center/doctype/data_review_queue/data_review_queue.json`
- module: `Data Review Center`؛ controller: `evaluation/data_review_center/doctype/data_review_queue/data_review_queue.py`؛ JS: `evaluation/data_review_center/doctype/data_review_queue/data_review_queue.js`؛ child: `0`؛ `autoname=DRQ-.YYYY.#####`؛ `title_field=entity_name`؛ `track_changes=1`
- مراجع صادرة: source_activity → Daily Activities; decided_by → User; review_decision → Data Review Decision
- مراجع داخلة من التطبيق: Data Review Decision.review_queue
- صلاحيات JSON: System Manager (create, delete, email, export, print, read, report, share, write); Evaluation Manager (create, delete, email, export, print, read, report, share, write); Evaluation User (create, email, export, print, read, report, share); Evaluation Intel Officer (create, email, export, print, read, report, share, write); Evaluation Commander (create, email, export, print, read, report, share, write)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `item_type` | Select | Item Type |  / Personality / Location / Force Unit / Organization / Event / Other | reqd=1, in_list_view=1 |
| `entity_name` | Data | Entity Name |  | reqd=1, search_index=1, in_list_view=1 |
| `source_activity` | Link | Source Activity | Daily Activities | reqd=1, in_list_view=1 |
| `proposed_value` | Small Text | Proposed Value |  | reqd=1 |
| `confidence` | Percent | Confidence |  | default=50 |
| `status` | Select | Status |  / Pending Review / Approved / Rejected / Merged / Archived | reqd=1, in_list_view=1, default=Pending Review |
| `created_on` | Datetime | Created On |  | read_only=1 |
| `decided_by` | Link | Decided By | User | read_only=1 |
| `decided_on` | Datetime | Decided On |  | read_only=1 |
| `final_value` | Small Text | Final Value After Approval |  |  |
| `section_decision` | Section Break | Review Decision |  |  |
| `review_decision` | Link | Decision Record | Data Review Decision | read_only=1 |
| `notes` | Small Text | Reviewer Notes |  |  |

#### Entity Match Candidate

- المسار: `evaluation/data_review_center/doctype/entity_match_candidate/entity_match_candidate.json`
- module: `Data Review Center`؛ controller: `evaluation/data_review_center/doctype/entity_match_candidate/entity_match_candidate.py`؛ JS: `evaluation/data_review_center/doctype/entity_match_candidate/entity_match_candidate.js`؛ child: `0`؛ `autoname=EMC-.YYYY.#####`؛ `title_field=extracted_value`؛ `track_changes=1`
- مراجع صادرة: source_activity → Daily Activities; matched_name → matched_doctype; reviewed_by → User
- مراجع داخلة من التطبيق: —
- صلاحيات JSON: System Manager (create, delete, email, export, print, read, report, share, write); Evaluation Manager (create, delete, email, export, print, read, report, share, write); Evaluation User (create, email, export, print, read, report, share, write); Evaluation Intel Officer (create, email, export, print, read, report, share, write)

| Field | Type | Label | Options | Flags |
|---|---|---|---|---|
| `source_activity` | Link | Source Activity | Daily Activities | reqd=1, in_list_view=1 |
| `entity_type` | Select | Entity Type |  / Personality / Location / Force Unit / Organization | reqd=1 |
| `extracted_value` | Data | Extracted Value |  | reqd=1 |
| `matched_doctype` | Data | Matched Record Type |  |  |
| `matched_name` | Dynamic Link | Matched Record | matched_doctype |  |
| `score` | Percent | Match Score |  |  |
| `status` | Select | Status |  / Pending / Accepted / Rejected / No Match | default=Pending |
| `reviewed_by` | Link | Reviewed By | User | read_only=1 |
| `reviewed_on` | Datetime | Reviewed On |  | read_only=1 |

## مراجع إضافية

- الروابط العامة إلى Country: غير موجودة في ملفات المصدر قبل إضافة الوحدة؛ Country ليس تعريفاً محلياً.
- روابط Workspace وSidebar الجغرافية: `evaluation/reconnaissance/workspace/reconnaissance/reconnaissance.json` و`evaluation/reconnaissance/sidebar/reconnaissance/reconnaissance.json`.
- تقارير ولوحات وملاحق: `evaluation/report_builder.py`, `evaluation/dashboard_builder.py`, `evaluation/workspace_builder.py`, `evaluation/print_builder.py`؛ التفاصيل في 01 و03.
- Permissions: `evaluation/permissions.py`، `evaluation/setup.py`، و`evaluation/hooks.py`؛ لا ربط للوحدة المدنية بالأنشطة/الأفراد/القوات.
