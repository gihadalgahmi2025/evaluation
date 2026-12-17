# 03 — خريطة الحقول والعلاقات / Field and relationship mapping

## 1. التعريفات والأسماء التقنية

| المستوى / Level | DocType بعد التنفيذ | التعريف الأصلي | الحقل الأصلي للاسم | حقل الأب | ملاحظات |
|---|---|---|---|---|---|
| Country / الدولة | `Country` (Frappe، `Geo`) | لا تعريف محلي | `country_name` (core) | — | لا تعديل ولا إنشاء؛ الاسم هو اسم السجل الأساسي |
| Governorate / المحافظة | `Governorate` | `Governorate` | `governorate_name` (`Data`, required, unique) | `country` (جديد اختياري، Link إلى `Country`) | لا تغيير في `autoname=field:governorate_name` أو عنوان السجل |
| District / المديرية | `District` | `Governorate Directorate` | `directorate_name` (`Data`, required, unique) | `governorate_name` (Link قائم إلى `Governorate`) | الاسم القديم للتعريف يصبح اسم توافق، لا حقل مكرر؛ الحقل يبقى كما هو |
| Sub-district / العزلة | `Sub-district` | `Insulation` | `insulation` (`Data`, required) | `directorate_name` (Link قائم إلى `District`) | `naming_series=GDI.-.#####` يبقى؛ `insulation` يبقى اسم العزلة وليس تعريفاً آخر |
| Village / القرية | `Village` | غير موجود | `village_name` (`Data`, required) | `sub_district` (Link اختياري إلى `Sub-district`) | `naming_series=VLG-.#####`؛ لا إعادة تسمية سجلات موجودة |

## 2. الحقول الجديدة المبرَّرة

- `Governorate.country`: العلاقة الوحيدة غير الموجودة بين المحافظات والدولة. اختياري؛ لا قيمة افتراضية ولا افتراض دولة (مثل اليمن) لأن البيانات القديمة قد لا تعرفها.
- `name_ar` و`name_en`: اختياريان في الأنواع الأربعة؛ يفصلان الترجمات عن الاسم الأصلي القابل للتسمية ولا يستبدلان الحقول الحالية. إذا لم توجد ترجمة، يُبحث أيضاً في الحقل الأصلي. لا تُضاف إلى `Country`.
- `administrative_code`: اختياري وفريد داخل كل نوع. لا يُشتق من الاسم ولا يُخترع. لا يُطبق على `Country` لأن له `code` في Frappe.
- `Village.naming_series`, `village_name`, `sub_district`: تعريف جديد فقط؛ لا مكافئ موجود في المستودع.
- حقل `Sub-district.governorate_name` الأصلي من نوع `Data` و`fetch_from=directorate_name.governorate_name`: يُحفظ كما هو (ليس Link أو حقلاً بديلًا)؛ إذا كانت المديرية معروفة يكتمل من الخادم؛ إذا لم تكن معروفة لا يُحذف النص التاريخي تلقائياً.
- `District.governorate_name` كان `reqd=1`. يُصبح اختيارياً لدعم السجلات الناقصة التاريخية والجديدة غير المعروفة دون افتراض؛ لا تغيير للاسم أو نوع الحقل.

## 3. مراجع السجلات التي يجب تحديثها

الحقل نفسه يبقى كما هو في جميع المراجع التالية. يُغيَّر فقط `options` أو `link_to` من `Governorate Directorate` إلى `District` ومن `Insulation` إلى `Sub-district`، حيث كان الحقل Link أو Data له `options` قديم. لا تُضاف روابط أو سلوك جديد للأنشطة/الأفراد/القوات/الاستهداف؛ تُحفظ مراجعها القديمة فقط.

| المستهلك | الحقول | ملاحظة |
|---|---|---|
| `Daily Activities` | `governorate_name`, `directorate_name`, `insulation`, `insulation_name` (Data/fetch) | نقل قيم Link فقط؛ `insulation_name` يبقى Data ويُحفظ fetch من `insulation.insulation` |
| `Daily Activity Spread Line` | `governorate_name`, `directorate_name` | Child Table؛ لا تغيير للجدول أو المراجع الأخرى |
| `Geographic Spread` | `governorate_name`, `directorate_name` | fetch قديم نحو حقل محافظته محفوظ |
| `Management spread`, `Tactic spread`, `Movement Method` | `governorate_name`, `directorate_name` | Child Tables مستقلة؛ لا تغيير في وظائف الانتشار |
| `Force Arrangement` | `governorate_name`, `directorate_name`, `insulation` | مراجع موجودة فقط؛ لا دمج مع الوحدة |
| `Personality` | `insulation`, `directorate_name`, `governorate_name`, `insulation_name`, `insulations`, `insulations_name`, `directorates_name`, `governorates_name` | الاسم الأصلي للحقول يبقى؛ يُزال `options=Insulation` غير الصالح من `insulation_name` لأن نوعه Data وليس Link؛ لا يتغير الحقل أو بياناته |
| `Target` | `governorate`, `directorate`, `insulation` | روابط قائمة فقط |
| `Intel Report` | `governorate`, `directorate`, `insulation` | fetch قائم نحو الحقول القديمة المحفوظة |
| `Reconnaissance` Workspace/Sidebar | روابط Governorate/Directorate/Insulation | يبقى رابط واحد إلى الوحدة الجديدة بدلاً من تكرار قوائم التعريفات في Sidebar؛ Workspace يمكن أن يحتفظ بروابط توافق إلى الأسماء الجديدة |
| `evaluation/report_builder.py` و`reconnaissance/report/observation_coverage/…json` | `Daily Activities.governorate_name` | لا تغيير؛ التقرير يعمل على قيمة محفوظة |
| `evaluation/print_builder.py` وPrint Formats | `governorate`, `directorate`, `governorate_name` | نص/حقول محفوظة؛ لا تغييرات |
| `Daily Activities.py`, `Intel Report.py` | تمرير قيم `governorate` و`directorate` | أسماء الحقول محفوظة؛ لا وظيفة جديدة |
| `evaluation/patches/v0_2/merge_duplicate_order_of_battle.py` | `governorate` → `governorate_name`, `directorate` → `directorate_name` | لا تغيير؛ Patch قديم لا يلمس الجداول الجديدة |
| `activity_processing_engine` | اسم الموقع في النص / `governorate` كمعامل للبحث عن قوة | لا يربط بالوحدة الجديدة؛ لا استيراد أو ربط جديد |
| `evaluation/translations/ar.csv` | تسميات Governorate وGovernorate Directorate وInsulation وحقولها | الأسماء القديمة تُحفظ كترجمات توافق؛ تُضاف تسميات جديدة |

## 4. علاقات البيانات والتصفية

```text
Country (Frappe)
  └── Governorate.country
        └── District.governorate_name
              └── Sub-district.directorate_name
                    └── Village.sub_district
```

- علاقة مباشرة واحدة لكل مستوى؛ لا تسلسل بديل أو تكرار. لا تُفرض قيم افتراضية من دولة أو من أعلى مستوى.
- عند اختيار مستوى أدنى تُستكمل الآباء المعروفون فقط، ولا تُختلق روابط غائبة.
- عند تغيير أب معروف، تُزال فقط الاختيارات التابعة التي تُثبت العلاقة أنها غير متوافقة؛ تُحفظ الاختيارات المتوافقة والناقصة التي لا يُعرف تعارضها.
- عند مسح أب صراحةً، تُزال التوابع المرتبطة به إذا كانت علاقتها معروفة؛ السجلات التي لا تعرف أباً تُحفظ. يمكن للمستهلك إرسال اختيار فارغ بالكامل لمسح النموذج.
- التحقق على الخادم لا يسمح بربط سجل بأب غير موجود. التحقق من التوافق يتم أيضاً على روابط الأنواع الجغرافية نفسها؛ لا يُضاف hook عام إلى الأنشطة أو الأفراد أو القوات.

## 5. قواعد التكرار

- `Governorate.governorate_name` و`District.directorate_name`: تفرد عالمي قائم في JSON و`autoname`؛ يُحفظ.
- `Sub-district.insulation` و`Village.village_name`: تسمح بنفس الاسم في آباء مختلفين؛ يمنع الخادم التكرار في نفس الأب (أو عند غياب الأب) بعد تطبيع المسافات وحالة الأحرف، دون حذف التكرارات القديمة. عندما يتكرر اسم تاريخي لا يُمنع تعديل حقل غير مرتبط به.
- `administrative_code`: فريد داخل كل نوع، غير مطلوب؛ لا تُفترض أكواد إدارية أو أكواد دولة. الأسماء القديمة ليست أكواداً.

## 6. مراجع Frappe العامة

تُستعمل آلية `frappe.model.rename_doc.rename_doc` قبل مزامنة النماذج لتغيير تعريفات DocType القديمة فقط إذا وجدت دون هدف موجود. هي تعيد تسمية جدول البيانات وتحدث Link options وDynamic Links. يُستكمل تغيير المراجع العامة المعروفة: `Comment`, `File`, `Version`, `ToDo`, `DocShare`, `User Permission`, وحقول `DocType Link` و`Property Setter`/`Custom Field` عند الحاجة. يُحفظ `name` لكل سجل، و`naming_series` في العزلة، وصلاحيات DocType، و`track_changes`.
