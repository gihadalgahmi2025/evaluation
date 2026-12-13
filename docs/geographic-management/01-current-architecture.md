# 01 — البنية الحالية / Current architecture audit

التاريخ: 2026-12-12. نقطة البداية: `cd1b7be75179c808c55119b274d6ff0d96f76d49`، الفرع الفعلي `arena/33b22763-evaluation`. الطلب النصي يذكر `arena/3f40f915-evaluation`؛ ملاحظة الفرع الأحدث و`git status` و`git branch -vv` تُثبت أن العمل هنا على `arena/33b22763-evaluation`. لم يتم تبديل الفرع. كانت شجرة العمل نظيفة عند البداية (`git status --short --branch`).

## 1. حدود الفحص

تم فحص كل ملفات التطبيق والمستودع، وليس فقط التعريفات الجغرافية: 637 ملفاً متتبَّعاً في البداية؛ داخل `evaluation/` 628 ملفاً، منها 349 Python و173 JSON و93 JavaScript وملف ترجمة عربي واحد (1073 سطراً) وملف CSS واحد وملفّا SVG. تحليل JSON شمل القوائم أيضاً (`test_records.json` ليست تعريف DocType). لم تتوفر قاعدة بيانات أو Bench أو Python 3.14 محلياً عند الفحص؛ هذا جرد ملفات وليس تأكيداً لمحتوى موقع المستخدم.

## 2. التطبيق والاعتماديات

- `evaluation/__init__.py`: الإصدار `2.0.0`.
- `pyproject.toml`: Python `>=3.14,<3.15`; Frappe `>=16.0.0,<17.0.0` قبل التغيير؛ Frappe يأتي من Bench وليس PyPI. `flit_core >=3.4,<4`; لا توجد اعتماديات تشغيل خارج Frappe ولا استيرادات ERPNext في الوحدة الجغرافية.
- `package.json`: Node 24 في CI، لا اعتماديات npm؛ أوامر البناء تستدعي Frappe esbuild في `../frappe`.
- `.github/workflows/ci.yml`: Ruff وفحص JSON، ثم Frappe `version-16` مع Python 3.14 وNode 24 وMariaDB 11.8 وRedis؛ لا يوجد اختبار v17 قبل التغيير.
- `evaluation/hooks.py`: `required_apps=["frappe"]`; CSS/JS عام، Dock، JavaScript خاص بالأنشطة/القوات/الشخصيات، أحداث عامة للصلاحيات، مهام مجدولة، لا Fixtures، و`after_install`/`after_migrate`.
- `evaluation/setup.py`: إنشاء أدوار، حقول مخصصة، سير عمل، بيانات مرجعية، Workspace/تقارير/لوحات؛ `EVALUATION_MODULES` يحدد نطاق تنظيف روابط DocType غير الصالحة. `evaluation/workspace_builder.py` يستورد Workspace/Sidebar/Dock من JSON؛ `evaluation/permissions.py` يطبق صلاحيات على مستوى وحدة التقييم ويفرض أدوار التطبيق؛ `evaluation/boot.py` يرسل بيانات التشغيل إلى Desk.
- `evaluation/modules.txt`: Reconnaissance، Personnel، Targeting، Order Of Battle، Evaluation، Operations، Activity Processing Engine، Data Review Center. لا يوجد `Geographic Management` ولا JSON مستقل لـ`Module Def`؛ Frappe ينشئ Module Def من `modules.txt` عبر التثبيت/الترحيل.

## 3. الوحدات والسطوح

| الوحدة | DocTypes | Workspaces | Sidebars | Reports | Dashboards | Charts | Cards | ملاحظات |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| Reconnaissance | 16 | 1 | 1 | 2 | 0 | 0 | 0 | تحوي الجغرافيا الحالية والأنشطة؛ تبقى مستقلة |
| Personnel | 9 | 1 | 1 | 2 | 0 | 0 | 0 | مراجع جغرافية قديمة في Personality |
| Targeting | 6 | 1 | 1 | 3 | 0 | 0 | 0 | مراجع جغرافية قديمة في Target |
| Order Of Battle | 15 | 1 | 1 | 3 | 0 | 0 | 0 | مراجع جغرافية قديمة وChild Tables |
| Evaluation | 11 | 1 | 1 | 3 | 6 | 12 | 20 | Onboarding و4 Notifications و5 Print Formats |
| Operations | 15 | 1 | 1 | 4 | 0 | 0 | 0 | مراجع جغرافية في Intel Report |
| Activity Processing Engine | 0 | 1 | 1 | 1 | 0 | 0 | 0 | محرك Python، لا DocTypes خاصة |
| Data Review Center | 4 | 1 | 1 | 1 | 1 | 1 | 1 | سجلات تدقيق ومراجعة مستقلة |

الإجمالي: 76 DocType (بما فيها Child Tables)، 8 Workspaces، 8 Sidebars، 19 تقريراً، 7 Dashboards، 13 Chart، 21 Number Card، 8 Onboarding Steps، 1 Module Onboarding، 4 Notifications، 5 Print Formats، 1 Dock. جميعها من تطبيق Evaluation، باستثناء Country من Frappe. لا توجد `fixtures` في hooks؛ `evaluation/setup_data.py` يحدد بيانات مرجعية، بينما `test_records.json` في Force Arrangement وPersonality بيانات اختبارات وليست Fixtures جغرافية.

## 4. ما الذي يوجد فعلاً؟

| الاسم المطلوب | الواقع في المستودع | المسار الأصلي | القرار الموثّق |
|---|---|---|---|
| Country | لا تعريف محلي؛ Frappe core `Geo` | لا ملف محلي | لا إنشاء ولا نقل ولا تعديل؛ Link فقط |
| Governorate | موجود | `evaluation/reconnaissance/doctype/governorate/` | نقل التعريف مع الاسم نفسه وتحديث `module` |
| District | غير موجود | — | الاسم التقني `Governorate Directorate` موجود ويقابل المديرية؛ إعادة تسمية التعريف في المواقع القديمة فقط، لا تعريف مكرر |
| Sub-district | غير موجود | — | الاسم التقني `Insulation` موجود ويقابل العزلة؛ إعادة تسمية التعريف في المواقع القديمة فقط، لا تعريف مكرر |
| Village | غير موجود | — | إنشاء DocType جديد واحد؛ لا تعريف قديم مكافئ |

لا توجد جداول بيانات في المستودع يمكن فحصها؛ تحديد وجود التعريفات في موقع قديم يتم في مرحلة ما قبل الترحيل. إذا كان الموقع يحتوي بالفعل على أسماء الهدف والتعريفات القديمة معاً، الترحيل يتوقف ولا يدمج تلقائياً. الأسماء التقنية القديمة تُحفظ كأسماء توافق في الكود/الوثائق، وليس كتعريفات DocType مكررة.

## 5. الصلاحيات والتدقيق

- Governorate وGovernorate Directorate وInsulation: `System Manager` و`Evaluation Manager` إنشاء/قراءة/تعديل/حذف/تصدير/طباعة/تقارير/مشاركة؛ `Evaluation User` و`Evaluation` قراءة/تصدير/طباعة/تقارير/مشاركة فقط. `Evaluation Manager` له `import` في Governorate وGovernorate Directorate؛ `Insulation` لا يملك أي دور `import` في permissions رغم `allow_import=1`.
- الثلاثة `track_changes=1`. Insulation أيضاً `track_seen=1`. `MasterRecord` يمنع حذف سجل مرتبط؛ لا توجد أدوار جغرافية جديدة مطلوبة. لا تُضاف الوحدة إلى `SCOPED_DOCTYPES` الخاصة بالعمليات.
- `Data Change Log`، `Version`، `Comment`، `File`، `ToDo`، `DocShare`، `User Permission` ليست بيانات جغرافية جديدة؛ يجب تحديث المراجع التقنية لها عند تغيير تعريفات موجودة دون حذف السجلات.

## 6. الأدلة التفصيلية

- [02 — جرد التعريفات والحقول والصلاحيات والمراجع](02-doctype-inventory.md)
- [03 — خريطة الحقول والعلاقات](03-field-and-relationship-mapping.md)
- [04 — مخاطر سلامة البيانات](04-data-integrity-risks.md)
- [05 — خطة التنفيذ](05-implementation-plan.md)
- [06 — البنية ودمج DocTypes](06-architecture-and-doctype-integration.md)
- [07 — التسلسل وواجهات API](07-hierarchy-and-api.md)
- [08 — الترحيل والاختبارات واستكشاف الأخطاء](08-migration-testing-and-troubleshooting.md)

لم يبدأ نقل أي تعريف قبل إنشاء هذا الجرد. الملفات الفعلية الأصلية موثقة أعلاه؛ التفاصيل الكاملة في الملفات المرتبطة.
