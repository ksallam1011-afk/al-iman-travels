# Al-Iman Travels — Arabic travel booking site

**[Live demo](https://al-iman-travels.pages.dev)** · Astro 7 · Tailwind CSS 4 · Decap CMS · Cloudflare Pages

A production landing page for an Egyptian travel agency: a season-priced trip table, trip detail pages, customer reviews, and a WhatsApp-screenshot gallery — **all editable by the owner from `/admin`, with no code and no backend**. Visitors get static HTML with zero JavaScript by default.

**Highlights**

- **CMS-owned content** — trips, testimonials and screenshots are Markdown files validated by Zod, so a typo in the admin panel can't break the build.
- **Arabic first** — full RTL layout, `ar-EG` number formatting, readable Arabic typography, no horizontal scroll down to 320 px.
- **Fast** — images optimized to AVIF/WebP with `srcset`, YouTube videos loaded as click-to-play facades, no framework runtime.
- **Practical booking flow** — every trip button opens a prefilled `wa.me` message with the trip name and date.
- **Static delivery** — built output deployed to Cloudflare Pages; `/admin` is a separate entry and never ships to visitors.

---

# الإيمان للرحلات — موقع الحجز

صفحة هبوط عربية (RTL) ببراند أزرق سماوي، مبنية بـ **Astro** ومحتوى قابل للتعديل من **لوحة تحكم `/admin`** (Decap CMS) بدون أي Backend للزائر.

---

## 1) التشغيل محلياً

```powershell
npm.cmd install
```

في الطرفية الأولى:

```powershell
npm.cmd run dev
```

في الطرفية الثانية (لوحة التحكم فقط):

```powershell
npm.cmd run cms
```

ثم افتح:

- الموقع: <http://localhost:4321>
- لوحة التحكم: <http://localhost:4321/admin/>

> استخدم `npm.cmd` وليس `npm` (سياسة PowerShell على ويندوز تحجب `npm.ps1`).
> لوحة التحكم تعمل محلياً عبر `decap-server` على المنفذ `8081` وتكتب الملفات مباشرة على القرص — لا تحتاج GitHub أو تسجيل دخول في هذه المرحلة.

---

## 2) تعديل المحتوى من `/admin`

واجهة Decap إنجليزية، لكن أسماء الأقسام والحقول عربية. الأقسام:

| القسم | ماذا يعدّل |
|---|---|
| **إعدادات الموقع** | اسم الشركة، الوعد التسويقي، الموسم، رقم واتساب، رسالة واتساب، رابط فيسبوك، رقم الهاتف المعروض |
| **نصوص الصفحة** | عناوين ووصف الـ Hero، قسم الرحلات، قسم الآراء، ونصوص معرض اللقطات |
| **الرحلات** | رحلة = ملف: الوجهة، التواريخ، الليالي، السعر، المشمولات، المقاعد، صورة الغلاف، فيديو يوتيوب |
| **آراء العملاء** | اسم العميل، الرحلة، نص الرأي، التقييم، التاريخ، صورة، فيديو، موافقة النشر |
| **لقطات العملاء** | سكرين شوتس واتساب/تقييمات تُعرض في معرض داخل قسم الآراء |

### إضافة لقطة شاشة (سكرين شوت)

من **لقطات العملاء → New لقطة**:

1. **صورة اللقطة** — ارفع الصورة (تُحفظ في `src/assets/uploads`).
2. **وصف الصورة** — إلزامي لقارئ الشاشة (مثال: «لقطة واتساب من العميل محمد يشكره على تنظيم الرحلة»).
3. **تعليق يظهر أسفل اللقطة** — اختياري.
4. **إطار العرض** — يوحّد أبعاد كل اللقطات:
   - `طولي 9:16` — الأفضل لسكرين شوت الموبايل (الافتراضي)
   - `مربع 1:1`
   - `عرضي 4:3`
   - `حسب الصورة`
5. **طريقة الملء**:
   - `احتواء` — الصورة كاملة بلا قص (الأفضل للسكرين شوت)
   - `ملء الإطار` — قد يقص الحواف
6. **الترتيب** — الأصغر يظهر أولاً.
7. **موافقة العميل على نشر اللقطة** — **يجب تفعيلها**، وإلا لن تظهر اللقطة.

تظهر اللقطات في شريط جانبي (على الشاشات الكبيرة) أو شريط أفقي (على الموبايل) للتنقل بينها، مع أسهم وسحب ودعم لوحة المفاتيح.

> **مهم:** اللقطات الحالية (`demo-1` … `demo-3`) **نماذج تجريبية** مكتوب عليها «DEMO SCREENSHOT» — احذفها أو استبدلها بلقطات حقيقية قبل الإطلاق.

### إضافة فيديو

- **فيديو يوتيوب:** الصق الرابط في حقل `videoUrl` (يقبل رابط `watch` أو `youtu.be` أو `embed`).
- **فيديو MP4:** لا يوجد رفع MP4 من لوحة التحكم. ضع الملف يدوياً في `public/videos/` ثم اكتب مساره في `videoUrl` (مثال: `/videos/trip.mp4`).

الفيديو لا يُحمّل مع الصفحة؛ يُحقن فقط عند الضغط على زر التشغيل.

---

## 3) البناء والمعاينة

```powershell
npm.cmd run build
npm.cmd run preview
```

- `build` يبني `dist/` ثم ينسخ أصول `/admin` عبر `scripts/postbuild.mjs`.
- `preview` يعرض نسخة `dist` على <http://localhost:4321>.
- `npm.cmd run check` يشغّل فحص TypeScript/Astro.

---

## 4) النشر (تم ✅)

| العنصر | القيمة |
|---|---|
| الموقع اللايف | <https://al-iman-travels.lozan.com> |
| لوحة التحكم | <https://al-iman-travels.lozan.com/admin/> |
| المستودع | <https://github.com/ksallam1011-afk/al-iman-travels> (Private) |
| الاستضافة | Netlify — نشر تلقائي عند كل Push على `main` |
| تسجيل الدخول للوحة | DecapBridge (بريد إلكتروني أو Google/Microsoft) |

### كيف يدخل العميل؟

1. صاحب الموقع يضيف بريد العميل من [لوحة DecapBridge](https://decapbridge.com/dashboard/sites) → الموقع → **Manage collaborators** → إدخال البريد → **Send invitation email**.
2. العميل يفتح رابط الدعوة من بريده ويضع كلمة مرور (أو يدخل بحساب Google).
3. بعدها يدخل مباشرة على `https://al-iman-travels.lozan.com/admin/` ويعدّل المحتوى.
4. عند الضغط **Publish** يُعمل Commit على GitHub → Netlify يعيد البناء → الموقع يتحدّث خلال دقيقة–3 دقائق.

> لا يحتاج العميل حساب GitHub. الإدارة كلها بالبريد من DecapBridge.

> **مهم:** الموقع يجب أن يبقى **عاماً**. لو ظهرت شاشة «This site is private» فهذا خيار Edge Access في Netlify — راجع `DEPLOY.md` قسم 6 لإيقافه.

### الدومين

- Netlify يوفّر `URL` تلقائياً، و`astro.config.mjs` يستخدمه إن لم يوجد `SITE_URL`.
- لربط دومين مخصص: Netlify → Domain settings، ثم عيّن `SITE_URL` في Environment variables لو أردت تثبيته يدوياً.

### المحتوى قبل الإطلاق (مطلوب)

1. **المحتوى الحقيقي** — الجدول والأسعار والصور والفيديوهات الحالية تجريبية.
2. **الموافقات** — موافقة مكتوبة من أصحاب الآراء واللقطات.
3. **الشعار** — الشعار الحالي حرف «إ» مؤقت.
4. **حذف النماذج** — 3 رحلات و3 آراء و3 لقطات `demo-*` مكتوب عليها «نموذج تجريبي».

---

## 5) البنية

```
src/
├─ content.config.ts          # مخططات Zod للمحتوى
├─ content/
│  ├─ trips/*.md              # رحلة = ملف
│  ├─ testimonials/*.md       # رأي = ملف
│  ├─ screenshots/*.md        # لقطة شاشة = ملف
│  ├─ pages/home.json         # نصوص الصفحة
│  └─ settings/site.json      # البراند والتواصل
├─ components/
│  ├─ Header.astro  Hero.astro  TripsSection.astro
│  ├─ Testimonials.astro      # بطاقات الآراء + معرض اللقطات
│  ├─ ScreenshotsGallery.astro# العارض + الشريط الجانبي
│  ├─ MediaDialog.astro       # نافذة الفيديو/الصورة الموحّدة
│  ├─ CtaBar.astro            # شريط واتساب الثابت على الموبايل
│  ├─ StructuredData.astro    # JSON-LD
│  └─ Footer.astro
├─ layouts/Base.astro         # RTL + SEO + الخطوط
├─ pages/index.astro          # الصفحة الوحيدة
├─ pages/robots.txt.ts        # robots.txt
├─ lib/{content,links,media,video}.ts
└─ styles/global.css          # Tailwind tokens

public/
├─ admin/{index.html, config.yml}   # Decap CMS
├─ og/cover.jpg                     # صورة المشاركة
└─ favicon.svg

scripts/
├─ postbuild.mjs              # نسخ وسائط /admin إلى dist
├─ make-demo-shots.mjs        # توليد اللقطات التجريبية
└─ og.html                    # مصدر صورة OG
```

### ملاحظات تقنية

- كل الألوان والمسافات من `@theme` في `src/styles/global.css` (لا `tailwind.config.js`).
- روابط واتساب تُبنى في `src/lib/links.ts` فقط — لا تكرر الرقم في المكونات.
- الصور تمر عبر `astro:assets` (WebP/AVIF + srcset).
- النصوص كلها في ملفات المحتوى، لا داخل المكونات.
- أي حقل ناقص أو غير صالح يُفشل `build` عبر Zod — آخر نشر ناجح يبقى كما هو.
- لوحة التحكم `dir="ltr"` (Decap لا يوفر قاموساً عربياً)، والتسميات وحدها عربية.

---

## 6) أوامر سريعة

| الأمر | الوظيفة |
|---|---|
| `npm.cmd run dev` | خادم تطوير على 4321 |
| `npm.cmd run cms` | خادم Decap المحلي على 8081 |
| `npm.cmd run build` | بناء `dist/` + postbuild |
| `npm.cmd run preview` | معاينة `dist/` |
| `npm.cmd run check` | فحص Astro/TypeScript |
