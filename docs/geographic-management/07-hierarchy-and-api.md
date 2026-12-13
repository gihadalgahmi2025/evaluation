# 07 — التسلسل وواجهات API / Hierarchy and API

## 1. مستويات وأسماء مقبولة

| المستوى | DocType | أسماء توافق في API |
|---|---|---|
| `country` | `Country` | `country` |
| `governorate` | `Governorate` | `governorate` |
| `district` | `District` | `district`, `Governorate Directorate`, `governorate_directorate` |
| `sub_district` | `Sub-district` | `sub_district`, `subdistrict`, `Sub-district`, `Insulation` |
| `village` | `Village` | `village` |

الأسماء القديمة مقبولة كتوافق فقط؛ لا توجد تعريفات DocType مكررة. أسماء السجلات تُمرَّر كما هي (حساسة لقيمة `name`)، وليست أسماء عرض أو أكواداً تلقائية.

## 2. الواجهات العامة

جميعها تتطلب جلسة مسجلة وصلاحية قراءة للنوع/السجل. لا تكتب أي وثيقة. المسار HTTP هو `/api/method/<method>`؛ أمثلة `frappe.call` أدناه تستخدم أسماء الطرق نفسها.

| Method | المعاملات | النتيجة |
|---|---|---|
| `evaluation.geographic_management.api.search` | `level`, `parent?`, `query?`, `start=0`, `page_length=20`, `parent_level?`, `filters?` | قائمة نتائج |
| `evaluation.geographic_management.api.get_children` | `level`, `parent`, `query?`, `start=0`, `page_length=20` | قائمة أبناء الأب المباشر فقط |
| `evaluation.geographic_management.api.get_ancestors` | `level`, `name` | كائن يضم المستويات الخمسة؛ المفقود `null` |
| `evaluation.geographic_management.api.resolve_selection` | `selection?`, `changed?` | `{selection, cleared}` |
| `evaluation.geographic_management.api.validate_selection` | `selection?` | `true` أو خطأ تحقق |
| `evaluation.geographic_management.api.search_link` | محَوّل Frappe Link: `doctype`, `txt`, `searchfield`, `start`, `page_len`/`page_length`, `filters`, `as_dict?` | tuples أو كائنات Link |
| `evaluation.geographic_management.migration.integrity_report` | بلا معاملات؛ GET فقط | تقرير مجمّع؛ `System Manager`/`Administrator` فقط |

مثال بحث:

```javascript
frappe.call({
  method: "evaluation.geographic_management.api.search",
  args: { level: "district", parent: "Amanat Al Asimah", query: "صنع", start: 0, page_length: 20 },
});
```

مثال نتيجة واحدة:

```json
{
  "level": "district",
  "doctype": "District",
  "name": "District record name",
  "title": "District title",
  "name_ar": "الاسم العربي",
  "name_en": "English name",
  "administrative_code": "D-01",
  "parent": "Governorate record name"
}
```

`Country` يعرض `name_ar` من ترجمة Frappe و`name_en` من عنوان السجل؛ لا تُضاف حقول محلية إليه. البحث العربي في Country يطابق ترجمة Frappe في الذاكرة على مجموعة الدول المحدودة، دون تعديل تعريفه.

## 3. البحث والفلاتر والصفحات

- البحث جزئي وآمن على الخادم في `name`، العنوان الأصلي، `name_ar`, `name_en`, `administrative_code` وحقل الأب؛ في Sub-district يُبحث أيضاً في المحافظة التاريخية.
- `%` و`_` و`\` تُعامل كأحرف حرفية، وليست Wildcards من المستخدم.
- `parent` يحدد الأب المباشر فقط. إذا أُرسل `parent_level` يجب أن يطابق المستوى الأب الصحيح.
- فلاتر Frappe المقبولة: كائن، أو قائمة من أشكال 3/4/5 عناصر، أو JSON string. الحقول المسموحة: `name`, `name_ar`, `name_en`, `administrative_code`, وحقل الأب. الأسماء البديلة للأب مقبولة (`governorate`, `district`, `sub_district`, `governorate_directorate` حيث ينطبق).
- `filters` المتعارض مع `parent` يُرفض. الفلاتر غير المعروفة تُرفض؛ لا تُمرَّر إلى قاعدة البيانات مباشرة.
- `start` غير سالب؛ `page_length` من 1 إلى 100 (الافتراضي 20، والقيم الأعلى تُقيَّد إلى 100). النص الرقمي مقبول من HTTP؛ boolean والأعداد غير الصحيحة تُرفض.
- فلاتر `parent: null` أو `["is", "not set"]` يمكن أن تطلب سجلات بلا أب؛ عدم إرسال الفلتر يعني البحث دون تقييد أب.

## 4. حل الاختيار

```javascript
frappe.call({
  method: "evaluation.geographic_management.api.resolve_selection",
  args: {
    selection: { country: null, governorate: null, district: null, sub_district: "S1", village: null },
    changed: "sub_district",
  },
});
```

- اختيار مستوى أدنى يملأ الآباء المعروفين فقط.
- تغيير أب أعلى يزيل التوابع التي يثبت تسلسلها أنها غير متوافقة؛ يحفظ المتوافق والناقص.
- مسح أب صراحةً يزيل التوابع المرتبطة به فقط إذا كانت العلاقة معروفة. إرسال كائن فارغ يسمح بمسح النموذج كاملاً.
- إذا لم يُرسل `changed`، أعمق اختيار هو المرجع.
- `validate_selection` يرفض التناقض المعروف فقط؛ السلاسل الناقصة صالحة.
- إذا كانت مديرية العزلة موجودة وتملك محافظة، فهذه المحافظة لها الأولوية. إذا لم تكن العلاقة معروفة، يمكن استعمال `Sub-district.governorate_name` التاريخي فقط عندما يشير إلى سجل Governorate موجود.

## 5. التكرار والتحقق على الخادم

- `Governorate` و`District`: الاسم المطبع فريد عالمياً؛ التسمية الأصلية محفوظة.
- `Sub-district` و`Village`: الاسم المطبع فريد داخل الأب نفسه أو بين السجلات بلا أب؛ يمكن تكرار الاسم تحت آباء مختلفة.
- `administrative_code`: فريد داخل كل نوع بعد `NFKC` وإزالة الحواف وتوحيد حالة الأحرف. لا يُفترض أو يُولَّد كود.
- التكرارات التاريخية لا تُدمج أو تُحذف. تعديل حقل غير مرتبط لا يُرفض بسبب تكرار عنوان/كود تاريخي؛ تغيير العنوان/الكود أو الأب يخضع للتحقق الجديد.
- وجود الأب وصلاحية قراءته يُفحصان عند حفظ علاقة. Country يبقى اختيارياً ولا يُفترض.

## 6. الأخطاء والسلوك

| الحالة | السلوك |
|---|---|
| مستوى غير مسموح | `ValidationError` |
| اختيار ليس كائنًا أو اسم سجل غير نصي | `ValidationError` |
| أب غير موجود/غير مسموح | `ValidationError` أو `PermissionError` حسب الحالة |
| فلاتر غير معروفة/متعارضة | `ValidationError` |
| تناقض معروف في التسلسل | `ValidationError` |
| اسم/كود مكرر جديد | `DuplicateEntryError` |
| تعريف قديم وجديد موجودان معاً | خطأ إداري؛ لا دمج تلقائي |
| Guest أو مستخدم بلا قراءة | `PermissionError` |

رسائل الأخطاء الموجهة للمستخدم مترجمة في `evaluation/translations/ar.csv`. لا تُعرض أسماء سجلات المستخدم في تقرير الترحيل؛ التقرير يعرض أعداداً فقط.
