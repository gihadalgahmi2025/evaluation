# 08 — الترحيل والاختبارات واستكشاف الأخطاء / Migration, tests and troubleshooting

## 1. سياسة التنفيذ

لا يتم تشغيل أي ترحيل أو اتصال بقاعدة المستخدم من بيئة التطوير. الأوامر أدناه مخصصة لموقع تجريبي/تجهيز (`staging`) بعد أخذ نسخة احتياطية. لا تُستخدم على الإنتاج قبل مراجعة التقرير والنسخة التجريبية.

`evaluation.geographic_management.migration` مسجل في `[pre_model_sync]` و`never_skip_patches`؛ كما يُشغَّل فحص `before_migrate` على v16/v17 حتى مع `--skip-failing`. يعيد تسمية تعريفات DocType القديمة فقط عندما توجد دون تعريف/جدول هدف:

- `Governorate Directorate` → `District`
- `Insulation` → `Sub-district`

`Governorate` يُنقل إلى الوحدة دون تغيير اسمه. `Village` تعريف جديد فقط. لا تُعاد تسمية أسماء السجلات، ولا يُغيَّر `GDI.-.#####`، ولا تُدمج أو تُحذف بيانات تلقائياً. `Country` لا يُنشأ أو يُنقل أو يُعدَّل محلياً.

## 2. فحص ما قبل الترحيل

```bash
bench --site <staging-site> backup --with-files
bench --site <staging-site> execute evaluation.geographic_management.migration.report
```

التقرير يطبع JSON فقط، بلا أسماء سجلات المستخدم. يوضح:

- وجود التعريفات والجداول القديمة/الجديدة وأعداد السجلات؛
- تعارض التعريفات أو الجداول أو ملكية الوحدة؛
- أعداد السجلات بلا أب أو بأب مفقود؛ إذا كان حقل الأب جديداً وغير موجود في تعريف قديم (مثل `Governorate.country`)، تُحسب كل السجلات بلا أب؛
- مجموعات التكرار المحتملة للأسماء والأكواد؛
- مراجع تقنية قديمة/جديدة في DocField، Custom Field، Property Setter، روابط Desk، والتدقيق/التخصيصات المعروفة.

التعارضات التي توقف التنفيذ: وجود المصدر والهدف معاً، وجود الجدولين معاً، تعريف بلا جدول، جدول قديم/جديد بلا تعريف، أو تعريف مخصص/تابع لوحدة أخرى. على إصدارات Frappe التي تنقل وحدة مخصصة تلقائياً قبل الـ hook، يكشف الفحص الاسم المؤقت `(Custom)` ويوقف التنفيذ للمراجعة. لا يتخذ الترقيع قرار دمج أو حذف.

## 3. تنفيذ آمن وإعادة التشغيل

```bash
# بعد مراجعة تقرير ما قبل الترحيل والنسخة الاحتياطية
bench --site <staging-site> migrate
bench --site <staging-site> execute evaluation.geographic_management.migration.report
bench --site <staging-site> run-tests --app evaluation
bench build --app evaluation
bench restart
```

- Frappe يعيد تسمية الجدول ويحدّث Link options وDynamic Links و`Custom DocPerm`؛ الترقيع يكمّل مراجع Data المعروفة (`Data Change Log.source_doctype`, `Entity Match Candidate.matched_doctype`) وروابط Workspace/Sidebar/Shortcut عند الحاجة.
- الترقيع يُحمّل controller القانوني مؤقتاً قبل إعادة التسمية، ويمنع Frappe من نقل ملفات Git أثناء `rename_doc` عبر `in_patch` و`developer_mode=0`.
- Frappe قد ينفذ commit داخلياً عند إعادة تسمية جدول. إذا فشل التنفيذ بعد ذلك، لا تفترض rollback كاملاً؛ استعد النسخة الاحتياطية قبل إعادة المحاولة.
- إعادة تشغيل `migrate` آمنة عندما لا توجد تعريفات قديمة؛ الترحيل لا يعيد تسمية هدف موجود ولا يدمج.
- بعد الترحيل قارن الأعداد والأسماء (من نسخة احتياطية أو موقع تجريبي)، والمراجع القديمة المتبقية، والصلاحيات، و`track_changes`، و`naming_series`.

## 4. الاختبارات المتاحة

بدون Bench/Frappe أو قاعدة بيانات:

```bash
python -m unittest evaluation.geographic_management.test_hierarchy -v
npm test
ruff check evaluation
python - <<'PY'
import ast, json
from pathlib import Path
for p in Path('evaluation').rglob('*.py'):
    ast.parse(p.read_text(encoding='utf-8'), filename=str(p))
for p in Path('evaluation').rglob('*.json'):
    json.loads(p.read_text(encoding='utf-8'))
PY
node --check evaluation/public/js/geographic_management.js
git diff --check
```

على موقع Frappe تجريبي فقط:

```bash
bench --site <staging-site> set-config allow_tests true
bench --site <staging-site> run-tests --app evaluation
bench --site <staging-site> run-tests --module evaluation.tests.test_geographic_management
bench --site <staging-site> run-tests --module evaluation.tests.test_navigation
bench --site <staging-site> run-tests --module evaluation.tests.test_translations
```

- `evaluation/geographic_management/test_hierarchy.py`: اختبارات قواعد نقية، بما فيها الآباء، الفلاتر المنطقية، الأسماء البديلة، التكرار، والصفحات.
- `tests/geographic_management.test.cjs`: اختبارات Node للواجهة، بما فيها البيانات التاريخية والطلبات المتأخرة.
- `evaluation/tests/test_geographic_management.py`: اختبارات موقع للميتا، الصلاحيات، البحث، التكرار، الكاش والتقرير.
- `evaluation/tests/test_navigation.py`: التحقق من وجود وحدة/Sidebar/Workspace وCountry الخارجي.
- CI: v16 إلزامي؛ v17 `develop` تجريبي وغير حاجب لنجاح v16. لا يُعلن نجاح موقع حقيقي أو v17 بدون تشغيله.

## 5. استكشاف الأخطاء

| العرض | الإجراء |
|---|---|
| `Both ... definitions exist` | لا تحذف أو تدمج تلقائياً؛ راجع النسخة الاحتياطية والمراجع، ثم قرر يدوياً |
| `... physical table remains without its definition` | توقف؛ افحص الجدول والنسخة الاحتياطية قبل أي تغيير |
| `Module Def is custom or belongs to another app` | لا تستبدل الوحدة؛ راجع ملكية الموقع والتعارض |
| روابط قديمة باقية في تقرير المراجع | راجع نوع المرجع؛ لا تحذف سجلات التدقيق أو المراجع المخصصة تلقائياً |
| `Administrative parent does not exist` | صحح المرجع أو اترك الأب فارغاً؛ لا تُخترع قيمة |
| `Administrative selections are inconsistent` | اختر تسلسلاً متوافقاً أو امسح التوابع المتعارضة فقط |
| `Administrative code already exists` | استخدم كوداً مختلفاً أو راجع التكرار التاريخي في التقرير |
| `PermissionError` | تحقق من أدوار المستخدم وإذن قراءة النوع/الأب؛ لا تستخدم `ignore_permissions` في API |
| روابط Desk لا تظهر | بعد المراجعة فقط: `bench --site <staging-site> execute evaluation.workspace_builder.import_navigation --kwargs '{"force": 1}'` |
| v17 يفشل في CI | افحص سجل الوظيفة التجريبية؛ v16 يظل الأساس، ولا تدّع نجاح v17 قبل اختباره |

## 6. تحديث staging بعد رفع الفرع

```bash
cd ~/frappe-bench/apps/evaluation
git fetch origin
git checkout arena/33b22763-evaluation
git pull --ff-only origin arena/33b22763-evaluation
cd ~/frappe-bench
bench --site <staging-site> migrate
bench build --app evaluation
bench --site <staging-site> run-tests --app evaluation
bench restart
```

هذه أوامر مقترحة للمشغّل، ولم تُنفَّذ على أي موقع في هذه الجلسة.
