# سجل التغييرات — Changelog

## v2.0.0 — 2026-12-02

إصدار رئيسي: يتطلب **Frappe v16** و **Python 3.14**، ويغيّر بنية ترتيب المعركة والتنقل.

### تغييرات جذرية (Breaking)

- **حُذف نوعا المستند `Enemy Order of Battle` و `Military Divisions`** ودُمجا في **Force Arrangement**.
  الترقية `merge_duplicate_order_of_battle` تنقل السجلات القائمة وروابطها تلقائياً عند `bench migrate`.
  - حذف الحقل `linked_enemy_ob` من Force Arrangement والحقل `enemy_unit` من Intel Report.
  - أُضيف إلى Force Arrangement: **القوة المقدّرة** (تُجمَع من الوحدات الفرعية)، **حالة القدرة**، **إحداثي MGRS**.
- **التنقل يُشحن كملفات JSON (Frappe v16):** حُذف `config/desktop.py`، وأصبح `workspace_builder`
  يعيد استيراد الملفات القياسية بدلاً من بناء مساحات العمل برمجياً.
- نصوص المصدر كلها بالإنجليزية، والعربية تأتي من `translations/ar.csv`.

### جديد

- **8 وحدات** لكل منها شريط جانبي واحد ومساحة عمل واحدة: Evaluation · Reconnaissance ·
  Activity Processing Engine · Data Review Center · Order Of Battle · Targeting · Operations · Personnel.
- **Dock** للتطبيق، أيقونات مخصصة لكل وحدة، ومدخل في شاشة التطبيقات (`/desk/evaluation`)
  مع فحص صلاحية `check_app_permission`.
- عروض مصفّاة: الوحدات متدهورة القدرة، الوحدات غير المرصودة مؤخراً، الأهداف الحساسة للوقت،
  قائمة حظر الاستهداف، التقارير بانتظار الاعتماد، وغيرها.
- لوحتا معلومات جديدتان: **Order of Battle Overview** و **Personnel Overview**،
  وبطاقات أرقام: القوة المقدّرة للعدو، الوحدات المتدهورة، مراجعات الأنشطة المعلّقة، ورسم حالة القدرة.
- ترجمة عربية كاملة مع مستخرجات Babel للمواصفات البرمجية وملفات JSON، واختبار يمنع أي نص غير مترجم.
- اختبار `test_navigation` يتحقق من الروابط، حقول التصفية، البطاقات، الرسوم، وتوافق المخطط مع Frappe 16.62.
- ترقية `install_module_navigation` تثبّت التنقل الجديد على المواقع القائمة وتحذف البطاقات القديمة.

### إصلاحات

- التثبيت على Frappe v16: حقول الربط، صفوف DocType Link القديمة، Target قابل للاعتماد لسير العمل.
- إصلاحات منطقية وأمنية: نطاق الوحدة في التقارير، الصلاحيات في الواجهات البرمجية، الشجرات (nested sets).
- قوالب الطباعة، البطاقات والرسوم بأسماء حقول v16، سلسلة ترقيم مستقلة لـ Personality.
- عدم كتابة سجلات سطح المكتب في مجلد التطبيق في وضع المطوّر.

### الترقية من 0.1.0

```bash
bench --site <site> backup --with-files
cd apps/evaluation && git fetch origin --tags && git checkout v2.0.0 && cd ../..
bench --site <site> migrate
bench build --app evaluation
bench --site <site> clear-cache && bench restart
```

## v0.1.0

الإصدار الأول.
