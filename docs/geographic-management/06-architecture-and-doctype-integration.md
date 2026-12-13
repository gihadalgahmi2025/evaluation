# 06 — البنية ودمج DocTypes / Architecture and integration

## 1. حدود الملكية

`Geographic Management` وحدة مرجعية مدنية مستقلة. لا تملك `Country`: هذا تعريف `Geo` في Frappe ويُستخدم عبر Link فقط. التعريفات المحلية النشطة هي `Governorate`, `District`, `Sub-district`, `Village`؛ لا توجد نسخ مكررة بأسماء `Governorate Directorate` أو `Insulation`.

```text
Country (Frappe core)
  └── Governorate.country
        └── District.governorate_name
              └── Sub-district.directorate_name
                    └── Village.sub_district
```

كل علاقة اختيارية. لا تُفترض دولة أو محافظة أو مديرية أو عزلة عند غياب القيمة. `Sub-district.governorate_name` يبقى `Data` تاريخياً، مع `fetch_from=directorate_name.governorate_name` و`fetch_if_empty=1`؛ ليس Link بديلاً ولا يُستخدم لتجاوز علاقة مديرية معروفة.

## 2. طبقات التنفيذ

| الملف | الدور |
|---|---|
| `evaluation/geographic_management/hierarchy.py` | قواعد نقية بلا Frappe: المستويات، الأسماء البديلة، التطبيع، الآباء، حل الاختيار، التحقق، البحث والصفحات |
| `evaluation/geographic_management/service.py` | مواءمة Frappe: صلاحيات القراءة، اكتشاف التعريف القديم أثناء الترقية، البحث الآمن، الكاش، التكرار والتحقق من الآباء |
| `evaluation/geographic_management/api.py` | واجهات قراءة فقط مسجلة عبر `frappe.whitelist`، ومحَوّل Frappe Link |
| `evaluation/geographic_management/controller.py` | `GeographicRecord`: يحفظ `MasterRecord` ثم يطبق قواعد الوحدة على insert/save/import |
| `evaluation/geographic_management/migration.py` | فحص ما قبل الترحيل، إعادة تسمية آمنة، تحديث المراجع المعروفة وتقرير مجمّع |
| `evaluation/public/js/geographic_management.js` | إعداد استعلامات Link وتحديث المحافظة التاريخية للعزلة دون كتابة وثيقة |
| `evaluation/geographic_management/{doctype,workspace,sidebar}/` | أربعة DocTypes نشطة، مساحة عمل واحدة وشريط جانبي واحد |

لا تستورد الوحدة أي DocType تشغيلي. الروابط الحالية في الأنشطة والأفراد والقوات والأهداف تُحافظ على أسماء حقولها وقيمها؛ يُغيَّر فقط هدف Link التقني عند الحاجة. `Personality.insulation_name` يبقى `Data`؛ يُزال خيار `Insulation` غير الصالح من `options` دون تغيير قيمه.

## 3. التسمية والحقول

| DocType | الاسم/العنوان | التسلسل | الحقول المشتركة |
|---|---|---|---|
| `Governorate` | `governorate_name` | `field:governorate_name` | `country`, `name_ar`, `name_en`, `administrative_code` |
| `District` | `directorate_name` | `field:directorate_name` | `governorate_name`, `name_ar`, `name_en`, `administrative_code` |
| `Sub-district` | `insulation` | `naming_series:`, `GDI.-.#####` | `directorate_name`, `governorate_name` التاريخي، `name_ar`, `name_en`, `administrative_code` |
| `Village` | `village_name` | `naming_series:`, `VLG-.#####` | `sub_district`, `name_ar`, `name_en`, `administrative_code` |

`name_ar` و`name_en` اختياريان ولا يستبدلان الاسم الأصلي أو اسم السجل. `administrative_code` اختياري ومفهرس؛ التفرد المطبّع يتحقق منه Python ولا يُفرض فهرس فريد في قاعدة البيانات، حتى لا تمنع تكرارات تاريخية غير مرتبطة تعديل بقية الحقول. أسماء `Governorate` و`District` الأصلية تبقى فريدة عالمياً؛ أسماء `Sub-district` و`Village` تُفحص ضمن الأب نفسه أو ضمن مجموعة السجلات بلا أب.

## 4. التكامل مع Frappe وDesk

- `evaluation/modules.txt` يسجل الوحدة؛ `evaluation/setup.py` يضيفها إلى نطاق تنظيف الروابط.
- `evaluation/hooks.py` يسجل `standard_queries` للأنواع الأربعة فقط، وأحداث إبطال الكاش عند التحديث/الحذف/إعادة التسمية. لا Hook على Country.
- `evaluation/geographic_management/workspace/...` و`sidebar/...` يعرضان المستويات الخمسة؛ `Country` مدرج صراحةً كمرجع خارجي في اختبار التنقل.
- `evaluation/dock/evaluation/evaluation.json` يضيف الوحدة، و`evaluation/public/icons/evaluation-icons.svg` يضيف أيقونة الوحدة.
- `evaluation/public/js/evaluation.bundle.js` يحمّل المساعد العام؛ سكربتات DocType تستخدم `window.evaluation.geographic` فقط.
- `evaluation/translations/ar.csv` يضيف تسميات الوحدة والأسماء العربية/الإنجليزية والكود ورسائل التحقق. ترجمة `Country` تأتي من Frappe ولا تُستنسخ محلياً.

## 5. الصلاحيات

تُحفظ أدوار الأنواع الثلاثة القديمة كما هي: `System Manager` و`Evaluation Manager` إدارة؛ `Evaluation User` و`Evaluation` قراءة/تصدير/طباعة/تقارير/مشاركة حسب JSON الأصلي. `Village` يستخدم نفس مصفوفة القراءة والإدارة. لا تُضاف الوحدة إلى `SCOPED_DOCTYPES` التشغيلية ولا تُربط بوحدات التقييم.

كل API للبحث/الآباء يفحص إذن قراءة DocType والسجل عند الحاجة. روابط الآباء تُفحص قبل استخدامها كفلتر؛ لا يتم إرجاع سجلات خارج الأب المحدد. لا توجد واجهة كتابة جغرافية أو صلاحية Guest. Country يحتفظ بصلاحيات Frappe الأصلية.

## 6. التوافق

- Frappe v16: الأساس المستقر، مع دعم واجهات v16.0 حتى v16.65 التي فُحص مصدرها العام.
- Frappe v17: `develop` تجريبي؛ CI يحاول تشغيله ولا يحجب نجاح v16 عند فشله. لا يوجد فرع مستقر `version-17` وقت إنشاء هذه الوثيقة.
- Python 3.14 وNode 24 هما إصدارات CI. لا اعتماد على ERPNext أو أي تطبيق آخر.
- `evaluation/tests/compat.py` يحافظ على `FrappeTestCase` في v16 ويستعمل `IntegrationTestCase` عندما يزيل v17 الاسم القديم.

راجع [07 — التسلسل وواجهات API](07-hierarchy-and-api.md) و[08 — الترحيل والاختبارات واستكشاف الأخطاء](08-migration-testing-and-troubleshooting.md).
