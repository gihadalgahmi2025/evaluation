# 05 — خطة التنفيذ / Implementation plan

هذه خطة مستندة إلى جرد الملفات، وليست بديلًا عن تنفيذ الشيفرة. لا يتم نقل التعريفات قبل إكمال 01–04 ومراجعة `git diff`.

## المراحل والتسلسل

1. **Audit** — فحص Git Status والفرع، ملفات Python/JSON/JS، Hooks، Modules، Workspaces، Sidebars، Permissions، Fixtures، Reports، Dashboards، Translations، Dependencies والاختبارات. تم في 01–04.
2. **Inventory** — جرد 76 DocType وحقولهم وروابطهم وصلاحياتهم في 02؛ تحديد الأسماء المفقودة والتعارضات.
3. **Relationships** — اعتماد Country → Governorate → District → Sub-district → Village؛ توثيق أسماء الحقول القديمة والحفاظ عليها.
4. **Module** — إضافة `Geographic Management` إلى `modules.txt` و`evaluation/geographic_management/__init__.py`؛ التسجيل عبر Frappe؛ لا تعريف منفصل لوحدة في التطبيق.
5. **Reorganize** — نقل Governorate فعلياً وتحديث metadata؛ تحويل `Governorate Directorate` و`Insulation` إلى تعريفات `District` و`Sub-district` مرة واحدة فقط مع shims قديمة بلا JSON؛ إنشاء Village حيث لا يوجد مكافئ. لا Country محلي.
6. **Metadata/refs** — تحديث options وnavigation وModule Definitions و`EVALUATION_MODULES`. لا ربط جديد بالأنشطة/الأفراد/القوات/الاستهداف.
7. **Hierarchy/filter/search** — خدمة مركزية `hierarchy.py` وAPI آمن، بحث عربي/إنجليزي/كود/جزئي، parent filters، pagination، استكمال الآباء، إزالة التوابع غير المتوافقة فقط، دعم الناقص.
8. **Validation** — Controllers مشتركة للأنواع الأربعة، وجود الأب، توافقه، التكرار، وحفظ البيانات القديمة. API لا يكتب بيانات.
9. **Workspace/permissions** — Workspace/Sidebar/Dock/Icon؛ لا تغيير لصلاحيات الأنواع القديمة، Village يستخدم مصفوفة قراءة/إدارة متطابقة مع المرجع المدني؛ Country يبقى Frappe.
10. **Tests** — Python على Frappe للسيناريوهات الـ18، واختبارات Python/JS مستقلة للمنطق حيث يمكن تشغيلها بدون Bench؛ فحص JSON ليس اختبار تكامل.
11. **Compatibility** — فحص APIs وCI، تكوين v16/v17؛ لا إعلان نجاح إصدار لم يُختبر فعلياً. لا تعديل Frappe أو ERPNext.
12. **Documentation** — 01–05 وREADME وarchitecture وdoctype integration وhierarchy وAPI وmigration وtesting وtroubleshooting.
13. **Git review** — بعد كل مرحلة `git diff --stat`, `git diff --check`, مراجعة التغييرات؛ فحص الأسرار قبل Commit.
14. **Commits** — commits منطقية على الفرع الفعلي `arena/33b22763-evaluation`؛ لا Force Push.
15. **Push** — `git push -u origin arena/33b22763-evaluation` إذا كان الوصول متاحاً، ثم التحقق عبر `git ls-remote` أو `gh`. لا دفع إلى main أو فرع آخر.

## معايير القبول

- تعريف نشط واحد لكل نوع، وCountry لا ملف له في التطبيق.
- أسماء السجلات الحالية محفوظة؛ روابط فنية قديمة تُحدّث، ولا حذف تلقائي للبيانات.
- البحث server-side مع حد، والأب المحدد يمنع النتائج غير التابعة.
- الصلاحيات داخل API والخادم؛ لا تعديل غير مصرح به.
- الحفظ عند نقص البيانات؛ لا افتراضات وطنية أو إدارية.
- الاختبارات المحلية تُفصل عن اختبارات موقع Frappe الحقيقي أو التجريبي.

## فحص الترحيل قبل التنفيذ على موقع تجريبي

1. نسخة احتياطية مع `bench --site <test-site> backup --with-files`.
2. تشغيل تقرير ما قبل الترحيل على الموقع التجريبي فقط؛ فحص التعريفات المتضاربة وأعداد السجلات والمراجع.
3. تنفيذ `bench --site <test-site> migrate` بعد مراجعة التقرير.
4. تشغيل تقرير ما بعد الترحيل؛ مقارنة الأعداد وأسماء السجلات والروابط والتدقيق.
5. تشغيل الاختبارات ثم إعادة تشغيل الخدمات عند الحاجة فقط.

لا يتم تنفيذ أي من هذه الأوامر على موقع المستخدم في هذه الجلسة.

راجع [06 — البنية ودمج DocTypes](06-architecture-and-doctype-integration.md)، [07 — التسلسل وواجهات API](07-hierarchy-and-api.md)، و[08 — الترحيل والاختبارات واستكشاف الأخطاء](08-migration-testing-and-troubleshooting.md).
