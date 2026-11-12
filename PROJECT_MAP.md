# PROJECT_MAP — الإيمان للرحلات

> الحالة: **منشور على Netlify ✅ — M1–M5 منفّذة ومُتحقَّقة، M6 ينتظر المحتوى الحقيقي**. المسار: Astro + Decap CMS + DecapBridge + Netlify.
> تاريخ النشر: 2026-11-12 | المنطقة الزمنية للنظام: +02:00 | Node: v24.22.2 | npm: 11.19.1

---

## 1) [TECH_STACK]

| الطبقة | الاختيار | الإصدار المثبت | ملاحظة |
|---|---|---|---|
| Runtime | Node.js | 24.22.2 (LTS) | مثبت على الجهاز |
| Package manager | npm | 11.19.1 | استخدم `npm.cmd` (سياسة PowerShell تحجب `npm.ps1`) |
| Framework | Astro | 7.4.11 | `output: 'static'` — صفر JS افتراضياً |
| Styling | Tailwind CSS + `@tailwindcss/vite` | 4.3.5 | CSS-first عبر `@theme` (لا `tailwind.config.js`) |
| Language | TypeScript | 6.0.3 | `strict: true` — **7.0.2 مستبعد**: `@astrojs/check@0.9.12` يقبل `^5 \|\| ^6` فقط |
| Content validation | Zod | 4.6.7 | devDependency — يمنع نشر محتوى فاسد |
| Images | sharp | 0.35.5 | عبر خدمة صور Astro (AVIF/WebP + srcset) |
| CMS | Decap CMS (CDN مثبت الإصدار) | 3.17.3 | يُحمّل من `unpkg` على `/admin` فقط — لا يدخل حزمة الموقع |
| CMS محلي | `decap-server` | 3.11.6 | proxy على `localhost:8081` — يكتب على القرص بلا GitHub/OAuth |
| CMS auth | DecapBridge (PKCE) + `git-gateway` | — | دعوة بالبريد/Google — العميل لا يحتاج GitHub |
| Sitemap | `@astrojs/sitemap` | 3.7.4 | |
| Deploy | **Netlify** | — | نشر `dist/` فقط + Deploy Key + Webhook |
| Icons | Inline SVG | — | لا مكتبة أيقونات (3 أيقونات فقط) |
| Motion | CSS transitions | — | لا Framer Motion / لا React |

**مرفوض صراحةً:** Next.js 16 (SSR غير مطلوب)، React 19 (لا جزر تفاعلية تستدعيه)، أي قاعدة بيانات، أي Backend، أي i18n، مكتبات أنيميشن، مكتبات أيقونات، Sentry/Analytics.

---

## 2) [SYSTEM_FLOW]

### رحلة الزائر (أهداف قابلة للتحقق)
| # | الخطوة | معيار النجاح القابل للقياس |
|---|---|---|
| U1 | يفتح الصفحة على موبايل 4G | LCP < 2.0s، HTML أولي ≤ 60KB، بلا تمرير أفقي عند 320px |
| U2 | يقرأ العرض (Hero) | اسم البراند + الوعد + زر واتساب ظاهر فوق الطية |
| U3 | يستعرض جدول صيف 2027 | صفوف مرتبة تصاعدياً بتاريخ السفر، السعر منسق `ar-EG` بأرقام لاتينية |
| U4 | يفتح تفاصيل رحلة | بطاقة تعرض: الوجهة، التواريخ، الليالي، السعر/الفرد، المشمول، فيديو يوتيوب (Facade) |
| U5 | يضغط «احجز واتساب» من رحلة | يفتح `wa.me` برسالة مُشفّرة تتضمن اسم الرحلة والتاريخ |
| U6 | يشاهد آراء العملاء | بطاقات بصور اختيارية؛ الفيديو لا يُحمّل قبل النقر (لا iframe/video في HTML الأولي) |
| U7 | يضغط زر فيسبوك | يفتح صفحة الشركة في تاب جديد (`rel="noopener"`) |
| U8 | المالك يعدّل سعراً | `/admin` → حفظ → commit → إعادة نشر تلقائية ≤ 3 دقائق |

### تدفق البيانات
```
محلياً:  /admin  --HTTP-->  decap-server:8081  --كتابة-->  src/content/*  (بلا Git)
الإنتاج: /admin  --commit--> GitHub (main) --webhook--> Netlify Build
                                                        |
                              astro:content + Zod (content.config.ts, lib/content.ts)
                                                        |
                                    dist/ (HTML+CSS+صور محسّنة+admin)
                                                        |
                                                   CDN + HTTPS
```
لا اتصال بين متصفح الزائر وأي API؛ الأزرار روابط خارجية فقط. `/admin` صفحة منفصلة لا تُحمَّل للزائر.

---

## 3) [ARCHITECTURE]

### 3.1 الشجرة (ملفات مسطّحة — لا micro-files)
```
/
├─ astro.config.mjs
├─ tsconfig.json
├─ package.json
├─ PROJECT_MAP.md
├─ README.md                                           # دليل المالك
├─ public/
│  ├─ admin/{index.html, config.yml}                  # Decap: config + entry (script CDN مثبت)
│  ├─ og/cover.jpg                                    # صورة المشاركة 1200×630
│  └─ favicon.svg
├─ src/
│  ├─ assets/uploads/                                 # Decap media_folder (رفع الصور)
│  ├─ content.config.ts                               # collections + Zod
│  ├─ content/
│  │  ├─ trips/*.md                                   # رحلة = ملف
│  │  ├─ testimonials/*.md                            # رأي = ملف
│  │  ├─ screenshots/*.md                             # لقطة شاشة = ملف
│  │  ├─ pages/home.json                              # نصوص الصفحة (قابلة للتعديل من CMS)
│  │  └─ settings/site.json                           # براند + تواصل
│  ├─ components/
│  │  ├─ Header.astro
│  │  ├─ Hero.astro
│  │  ├─ TripsSection.astro
│  │  ├─ Testimonials.astro
│  │  ├─ ScreenshotsGallery.astro # معرض اللقطات + شريط جانبي
│  │  ├─ CtaBar.astro             # شريط واتساب ثابت على الموبايل
│  │  ├─ StructuredData.astro     # JSON-LD (TravelAgency + Offers)
│  │  ├─ MediaDialog.astro        # <dialog> موحّد للفيديو/الصورة
│  │  └─ Footer.astro
│  ├─ layouts/Base.astro         # RTL + SEO + الخطوط
│  ├─ pages/index.astro          # صفحة واحدة + anchors
│  ├─ pages/robots.txt.ts        # robots.txt (يمنع /admin)
│  ├─ lib/{content.ts, links.ts, media.ts, video.ts}
│  └─ styles/global.css          # @theme tokens
└─ scripts/{postbuild.mjs, make-demo-shots.mjs, og.html}
```

### 3.2 نموذج المحتوى (مصدر الحقيقة الوحيد)
- `site.json`: `brand.name`, `brand.tagline`, `seasonLabel: "صيف 2027"`, `contact.{whatsappE164, whatsappMessage, facebookUrl, phoneDisplay}`.
- `pages/home.json`: نصوص كل الأقسام (`hero.*`, `trips.*`, `testimonials.*` بما فيها `galleryTitle`, `gallerySubtitle`, `galleryEmpty`). `features` يُخزَّن كنص متعدد الأسطر من CMS ويُحوَّل لمصفوفة عبر Zod `preprocess`.
- `trips/*.md`: `title`, `destination`, `startDate`, `endDate`, `nights`, `priceEGP`, `priceNote?`, `includes[]`, `seatsLeft?`, `badge?`, `cover?`, `videoUrl?` (يوتيوب), `draft`.
- `testimonials/*.md`: `name`, `trip?`, `quote`, `rating` (1–5), `date`, `photo?`, `videoUrl?` (يوتيوب أو مسار MP4 يدوي), `consent: true` (إلزامي — لا يُعرض رأي بدون موافقة).
- `screenshots/*.md`: `image`, `alt` (إلزامي), `caption?`, `frame` (`portrait|square|landscape|auto`), `fit` (`contain|cover`), `order`, `consent: true` (إلزامي — لا تُعرض لقطة بدون موافقة). تُرتَّب بـ `order` ثم المعرّف.
- `content.config.ts`: Zod صارم + `z` من `astro/zod`. **قاعدة:** أي حقل غير معرّف = خطأ Build.

### 3.3 المسارات الحرجة
- **CTA:** `links.ts` يبني `https://wa.me/${digits}?text=${encodeURIComponent(msg)}`؛ لا رقم مكرر في أي مكوّن. `waLink(tripTitle)` يضيف اسم الرحلة للرسالة.
- **الصور:** Decap يرفع إلى `src/assets/uploads` (media_folder) ويكتب `/src/assets/uploads/<file>` (public_folder)؛ `media.ts` يحوّله إلى `ImageMetadata` عبر `import.meta.glob` ثم `astro:assets` للتحسين. `postbuild.mjs` ينسخ الأصل إلى `dist/src/assets/uploads` كي تعمل معاينات `/admin` بعد النشر (الزائر لا يحمّلها).
- **الفيديو:** يوتيوب → `youtube-nocookie.com/embed/{id}?autoplay=1` يُحقن عند فتح `<dialog>` فقط؛ MP4 → `<video controls>` يُحقن عند الفتح ويُفرَّغ عند الإغلاق. **لا يوجد iframe/video في HTML الأولي.**
- **معرض اللقطات:** شريط تمرير أفقي بـ `scroll-snap` + شريط مصغّرات (جانبي على `lg`، أفقي على الموبايل) + أسهم. الـ JS يحسّن فقط: `scrollTo` محسوب من `slide.left - track.left` (يعمل RTL/LTR)، وتعطيل `scroll-snap` مؤقتاً أثناء التمرير البرمجي (Chromium يلغي التمرير الناعم مع `snap-mandatory` في RTL)، ثم إعادته عند `scrollend`. اللقطة النشطة تُحسب من أقرب شريحة لمنتصف الشريط — لا `IntersectionObserver`.
- **SEO:** `Base.astro` يبني `canonical` وOG/Twitter؛ `StructuredData.astro` يبني JSON-LD (`TravelAgency` + `WebPage` + `Offer` لكل رحلة)؛ `robots.txt.ts` يمنع `/admin` ويضيف `Sitemap` فقط عند تعيين `SITE_URL`؛ `@astrojs/sitemap` يُفعَّل فقط عند `SITE_URL`.
- **الوصول:** `<dialog>` أصلي (focus trap مجاني)، `alt` إلزامي، تقييم النجوم بـ `role="img"` + `aria-label`.
- **حدود معروفة:** واجهة Decap تبقى إنجليزية — `decap-cms-app@3.17.3` لا يضم قاموس `ar` (وحزمة `decap-cms-locales@3.9.0` تُنزّل ملفاً فارغاً). لذلك `<html dir="ltr">` في `/admin` وتُعرَّب **التسميات فقط** (أسماء الحقول والمجموعات).

### 3.4 التحقق من المحتوى (بلا سكربت منفصل)
التحقق يتم في ثلاثة أماكن، بلا `validate-content.mjs`:
1. **`content.config.ts`** (Zod لكل مجموعة) — يفشل `astro build` عند: عنوان/وجهة ناقصة، تاريخ غير صالح، `priceEGP ≤ 0`، `includes` فارغة.
2. **`lib/content.ts`** — يفشل البناء عند: `whatsappE164` لا يطابق `^20\d{10}$`، `facebookUrl` ليس URL، أو نص مطلوب أقل من الحد.
3. **`decap config.yml`** — نفس القيود كـ `pattern`/`min` في الواجهة حتى لا يُدخل المالك قيمة تُفشل البناء.

**لا سكربتات تسجيل/مراقبة:** الموقع ثابت؛ أخطاء البناء هي نظام المراقبة.

---

## 4) [ORPHANS & PENDING] — نواقص حاجزة

| # | العنصر | الحالة | الأثر |
|---|---|---|---|
| P1 | رقم واتساب E164 + نص الرسالة الافتراضية | ✅ `201024805115` (2026-11-11) | مغلق |
| P2 | رابط صفحة فيسبوك | ✅ `facebook.com/share/p/1Lm3M35rU2` — **ملاحظة:** رابط مشاركة منشور وليس رابط صفحة دائم؛ يُفضّل رابط الصفحة | مغلق مؤقتاً |
| P3 | **تثبيت Git for Windows** | ✅ Git 2.56.0.4 (2026-11-12) | مغلق |
| P4 | مستودع GitHub + DecapBridge site/OAuth + تعبئة `backend` | ✅ `ksallam1011-afk/al-iman-travels` + DecapBridge site `e7b6d042…` | مغلق |
| P5 | الشعار + درجة الأزرق السماوي النهائية + الخط (Cairo/Tajawal) | PENDING | هوية بصرية |
| P6 | صور/فيديوهات حقيقية + **موافقة مكتوبة** من أصحاب الآراء | PENDING | قانوني/محتوى |
| P7 | جدول صيف 2027: وجهات، تواريخ، ليالي، أسعار، سياسة السعر والإلغاء | PENDING | قلب المحتوى — البيانات الحالية تجريبية |
| P8 | الدومين + حساب الاستضافة + بريد المالك | ✅ Netlify + دومين مخصص مجاني `al-iman-travels.lozan.com` (FreeDNS) | مغلق |
| P9 | قرار: إنستجرام/تيك توك ضمن الأزرار؟ | PENDING | نطاق |
| P10 | فيديوهات الآراء: لا رفع MP4 من CMS | ✅ قرار: رابط يوتيوب أو مسار MP4 يُنسخ يدوياً إلى `public/` | حد موثّق |
| P11 | حذف المحتوى التجريبي (`badge: "بيانات تجريبية"` + 3 آراء وهمية + 3 لقطات `demo-*`) قبل الإطلاق | PENDING | مصداقية |
| P12 | لقطات شاشة حقيقية للعملاء + موافقة على نشرها | PENDING | قسم الآراء |

---

## 5) [MILESTONES] — نجاح قابل للتحقق

| م | المخرج | معيار القبول |
|---|---|---|
| M0 | تجميع المحتوى والروابط | P1,P2,P5–P7 مُغلقة، البناء يمر بلا أخطاء Zod |
| M1 ✅ | هيكل Astro + Tailwind tokens + RTL + Base + Hero + روابط CTA | build أخضر، `astro check` 0 أخطاء، Lighthouse 100/100/100، خط Cairo محلي (JS أُضيف لاحقاً في M3) |
| M2 ✅ | Hero + جدول/كروت الرحلات من المحتوى | إضافة ملف رحلة جديد تظهر بلا تعديل كود |
| M3 ✅ | آراء + فيديو + `<dialog>` | صفر iframe/video في HTML الأولي؛ الفيديو يُحقن عند الفتح ويُفرَّغ عند الإغلاق |
| M4 ✅ | CTA واتساب/فيسبوك + SEO/JSON-LD | `wa.me` من كل بطاقة + canonical/OG/Twitter + JSON-LD (`TravelAgency` + 3 `Offer`) + `robots.txt` + sitemap عند `SITE_URL` |
| M5 ✅ | Decap `/admin` + DecapBridge + ربط الصور | محلياً: تعديل → حفظ على القرص. الإنتاج: تعديل سعر → **Publish now** → Commit باسم المحرّر → Netlify build ✅ |
| M6 🟡 | QA وتسليم | Lighthouse: A11y = 100، SEO = 100، Best Practices = 100؛ لا Overflow أفقي؛ معرض اللقطات مُتحقَّق. يتبقى المحتوى الحقيقي P6/P7/P11/P12 |

**التقدير:** 5–6 أيام عمل (M5 تعتمد على P3/P4).

---

## 6) [RISKS]

| الخطر | الاحتمال | التخفيف |
|---|---|---|
| Netlify Identity/Git Gateway موقوفة | مؤكد | DecapBridge PKCE + `git-gateway`؛ البديل: المطور يعدّل (نفس نموذج المحتوى، بلا إعادة عمل) |
| تعارض مسار صور Decap مع Astro | ✅ مُعالَج | `import.meta.glob` يطابق `public_folder` + `postbuild` ينسخ الأصل لمعاينات `/admin` |
| حزم Decap مهجورة (trim, @hapi/joi, react-waypoint, uuid@8) | مؤكد | الإصدار مثبت (3.17.3) عبر CDN؛ الترقية قرار واعٍ لا تلقائي؛ لا تدخل حزمة الزائر |
| واجهة `/admin` إنجليزية | مؤكد | التسميات عربية؛ شرح للمالك بخطوات مصوّرة |
| فيديو MP4 يستهلك الباندويث | متوسط | لا رفع MP4 عبر CMS؛ يوتيوب أولاً، وMP4 يدوي صغير عند الضرورة |
| المالك يُدخل تاريخاً/سعراً خاطئاً | متوسط | قيود Zod + قيود مطابقة في `config.yml`؛ فشل البناء يبقي آخر نشر ناجح |
| Git/GitHub غير مهيأ | ✅ مُعالَج | Git مثبت + مستودع GitHub + Deploy Key + Webhook؛ النشر التلقائي مُتحقَّق |

---

## 7) قرارات معمارية (ADR مختصرة)
1. **Astro بدل Next.js:** الموقع 100% محتوى ثابت؛ Next.js يضيف SSR/RSC بلا فائدة تشغيلية.
2. **بلا React:** التفاعل الوحيد (Dialog/Facade) يحل بـ `<dialog>` + ~40 سطر TS.
3. **صفحة واحدة:** كل الأقسام anchors؛ لا Routing ولا i18n.
4. **Decap CMS:** اختيار العميل؛ يُقيّد بـ GitHub backend لأن Git Gateway موقوفة. محلياً `local_backend` + `decap-server` يكتبان على القرص مباشرة (تحقق فعلي).
5. **مصدر محتوى واحد:** لا نصوص عربية مكررة داخل المكونات؛ كل نص في `home.json` أو `site.json` أو ملفات المحتوى.
6. **صور CMS داخل `src/`:** لتمر عبر تحسين Astro (AVIF/WebP + srcset) بدل خدمة الصور الأصلية؛ الثمن: نسخة أصلية في `dist` لمعاينات `/admin` فقط.
7. **لا رفع MP4 من CMS:** الفيديو يوتيوب افتراضاً؛ MP4 مسار يدوي — يحمي حجم المستودع والباندويث.

---

## 8) [BUILD LOG]

### 2026-11-11 — M1 ✅
- المنفّذ: `astro.config.mjs`, `tsconfig.json`, `package.json`, `src/styles/global.css` (tokens), `src/layouts/Base.astro`, `components/{Header,Hero,Footer}.astro`, `lib/links.ts`, `content/settings/site.json`, `public/favicon.svg`, `pages/index.astro`.
- الاعتماديات المثبتة فعلياً: 280 حزمة، Astro 7.4.11، Tailwind 4.3.5، Cairo Variable 5.3.0، sharp 0.35.5، TS 6.0.3.
- التحقق: `npm run build` ✅ (صفحة واحدة، 434ms) | `npm run check` ✅ 0/0/0 | `dist/index.html` = **6.24KB** | CSS = 22.3KB | **0 سكربتات** | خط عربي woff2 = 30.9KB.
- Lighthouse: Accessibility **100**، Best Practices **100**، SEO **100**. لا Overflow أفقي. `dir="rtl"` و`lang="ar"` مؤكدان. صفر أخطاء Console.
- الانحراف الوحيد: TypeScript 6.0.3 بدل 7.0.2 (سبب توافق `@astrojs/check` — موثق أعلاه).
- المتبقي في M1: لا شيء.

### 2026-11-11 — بيانات التواصل ✅
- `whatsappE164` = `201024805115` · `phoneDisplay` = `010 2480 5115` · `facebookUrl` = رابط مشاركة فيسبوك.
- أُعيد البناء: `wa.me/201024805115` موجود في HTML، ولا أثر للقيمة القديمة.
- حُذف كائن `placeholders` غير المستخدم من `site.json` و`SiteSettings` (Simplicity).

### 2026-11-11 — M2/M3 ✅ (أقسام المحتوى)
- المنفّذ: `content.config.ts` (مجموعتا `trips` و`testimonials` + Zod)، `content/pages/home.json`، `lib/{content,media,video}.ts`، `components/{TripsSection,Testimonials,MediaDialog}.astro`، `pages/index.astro`، 3 رحلات + 3 آراء تجريبية.
- الرحلات مرتبة تصاعدياً بتاريخ السفر؛ الأسعار `Intl.NumberFormat("ar-EG-u-nu-latn")`؛ المشمولات كشارات (3 + عدّاد).
- الفيديو: لا iframe/video في HTML الأولي؛ يُحقن داخل `<dialog>` عند النقر ويُفرَّغ عند الإغلاق (تم التحقق: يوتيوب + MP4).
- التحقق: `npm run build` ✅ صفحة واحدة | `astro check` ✅ 0/0/0 | Lighthouse **A11y 100 / Best Practices 100 / SEO 100** | `dir="rtl"`، `overflowX = 0` | 6 روابط `wa.me` | 0 أخطاء Console.

### 2026-11-11 — M5 محلياً ✅ (لوحة التحكم)
- `public/admin/{index.html, config.yml}`: Decap 3.17.3 من unpkg، `local_backend: true`، `media_folder: src/assets/uploads`، 4 مجموعات (إعدادات، نصوص الصفحة، الرحلات، الآراء) بتسميات عربية.
- التشغيل: `npm run dev` (4321) + `npm run cms` (`decap-server` على 8081). الرابط: `http://localhost:4321/admin/`.
- **اختبار كتابة حقيقي:** فتح رحلة شرم الشيخ → تعديل السعر 8500 → 8600 → Publish → Publish now → `persistEntry` (200) → الملف على القرص تغيّر فعلاً (`priceEGP: 8600`) → أُعيد إلى 8500 وأُعيد البناء.
- حد موثّق: واجهة Decap إنجليزية (لا قاموس `ar` في الحزمة)؛ `/admin` بـ `dir="ltr"` والتسميات وحدها عربية.
- غير مثبت بعد: commit/push إلى GitHub (P3/P4) — الحفظ محلي على القرص فقط.

### 2026-11-11 — M4 ✅ (CTA + SEO) والحزمة التقنية
- `CtaBar.astro`: شريط واتساب ثابت أسفل الموبايل (`md:hidden`)، والـ body عليه `pb-[5.75rem] md:pb-0`.
- `Base.astro`: `canonical` + OG/Twitter (`og:image` = `/og/cover.jpg` 1200×630)، و`site` من `SITE_URL`.
- `StructuredData.astro`: JSON-LD `TravelAgency` + `WebPage` + `Offer` لكل رحلة (سعر EGP + إتاحة حسب المقاعد).
- `robots.txt.ts`: `Disallow: /admin` + `Sitemap` فقط عند وجود `site`.
- `@astrojs/sitemap` يُفعَّل شرطياً؛ `astro.config.mjs` يطبع تنبيهاً عند غياب `SITE_URL`.
- التحقق: JSON-LD يُحلَّل (5 عقد، 3 أسعار) | `og:cover.jpg` 200 `image/jpeg` | `robots.txt` صحيح | Lighthouse **100/100/100**.

### 2026-11-12 — معرض لقطات العملاء ✅
- `content.config.ts`: مجموعة `screenshots` (`image`, `alt`, `caption?`, `frame`, `fit`, `order`, `consent`).
- `ScreenshotsGallery.astro`: عارض بـ `scroll-snap` + شريط مصغّرات (جانبي `lg` / أفقي موبايل) + أسهم + عدّاد + حالة فارغة + زر تكبير يفتح `MediaDialog` كصورة.
- `MediaDialog.astro`: يدعم `data-media-type="image"`.
- Decap: مجموعة «لقطات العملاء» + حقول `galleryTitle/gallerySubtitle/galleryEmpty` في «نصوص الصفحة».
- لقطات تجريبية: `scripts/make-demo-shots.mjs` يولّد 3 صور 720×1280 (SVG + sharp، بلا نص عربي) + 3 ملفات `demo-*.md` — **تُستبدل قبل الإطلاق**.
- **إصلاح RTL:** Chromium يلغي `scrollTo({behavior:'smooth'})` مع `scroll-snap-type: x mandatory` في RTL. الحل: تعطيل `scroll-snap` مؤقتاً أثناء التمرير البرمجي وإعادته عند `scrollend` (fallback 1.5s)، وحساب الهدف بـ `slide.left - track.left`، وتحديد النشط من أقرب شريحة لمنتصف الشريط بدل `IntersectionObserver`.
- التحقق: 9/9 اتجاهات تنقل (3 لقطات × 3 بدايات) تهبط على `0 / -843 / -1685` بدقة | الأزرار والكيبورد يعملان | حدّان معطّلان صحيحاً | السحب يُحدّث العدّاد | Lightbox يفتح/يغلق | `overflowX = 0` | 0 أخطاء Console | `astro check` 0/0/0.
- ملاحظة: أثناء اختبار CMS أُنشئ رأي تجريبي تالف (`quote: "."`) — حُذف، وأُعيدت الآراء التجريبية الثلاثة من ناتج البناء السابق.

### 2026-11-12 — النشر على Netlify + DecapBridge ✅
- Git 2.56.0.4 مثبت عبر winget؛ مستودع محلي + commit أولي.
- GitHub: `ksallam1011-afk/al-iman-travels` (Private) — push لفرع `main`.
- Netlify site `abbe1ae1-e62f-474e-8684-8abf0a472b9d` → `https://al-iman-travels.netlify.app` (الاحتياطي) و`https://al-iman-travels.lozan.com` (الدومين المخصص)، مربوط عبر **Deploy Key** + Webhook (`https://api.netlify.com/hooks/github`) على أحداث push/pull_request/delete.
- `astro.config.mjs`: `site = process.env.SITE_URL || process.env.URL` — الدومين يُلتقط تلقائياً من Netlify.
- DecapBridge site `e7b6d042-da74-417a-a4ce-2ffd4d287cfb` بنوع **PKCE**، وتوكن Fine-grained PAT بصلاحية Contents فقط على المستودع.
- `config.yml`: `backend.name: git-gateway` + `auth_type: pkce` + `base_url/auth_endpoint/auth_token_endpoint/gateway_url` + `commit_messages` + `auth` claims + `site_url/display_url`.
- **اختبار E2E:** تسجيل دخول من `/admin` اللايف عبر DecapBridge (Google) → تعديل سعر رحلة → Publish now → Commit `Update رحلة “dahab” … via DecapBridge` → Netlify build ✅ (ثم أُعيد السعر الأصلي عبر commit مباشر).
- العميل لا يحتاج GitHub: يُدعى بالبريد من لوحة DecapBridge.

### 2026-11-12 — إصلاح وصول الزوار + استعادة النشر ✅
- **الموقع كان خاصاً:** `sso_login = true` على مستوى الموقع (وضع Netlify الافتراضي الجديد **Edge Access**)، فكان الزوار والعميل يرون «This site is private — Sign in with an invited Netlify account». أُوقف بـ `PATCH /sites/{id} {"sso_login": false}`؛ إعداد الفريق العام لا يمكن تعديله على الخطة الحالية (422).
- **النشر توقف:** مفتاح Deploy Key اتشال من GitHub، فكل build يفشل بـ `Permission denied (publickey)` — 4 تعديلات من `/admin` لم تُنشر. أُعيد المفتاح (read-only) من `GET /api/v1/deploy_keys` → GitHub → Settings → Deploy keys، وأُعيد البناء بنجاح (`0788fc8`).
- تحقق: الموقع 200 لزائر غير مسجّل | `/admin/` 200 | `published_deploy` = آخر commit | `sso_login=false`.
- التوثيق: `DEPLOY.md` قسم 6 (6.1 الخاص بالوصول، 6.2 الخاص بالـ Deploy Key).

### 2026-11-12 — دومين مخصص مجاني (FreeDNS) ✅
- **المشكلة:** شبكات مصرية (Wi‑Fi) تحجب `*.netlify.app` نفسه — `www.netlify.com` و`app.netlify.com` يفتحان، لكن اسم `*.netlify.app` وIPs الـ AWS (`63.176.8.218`, `35.157.26.135`) لا يستجيبان (timeout). الحجب على الاسم/IPs لا على Netlify ككل.
- **الحل:** دومين فرعي مجاني من FreeDNS (afraid.org) — `al-iman-travels.lozan.com` (نطاق `lozan.com` عام على FreeDNS ومتاح على Netlify).
- **DNS:** سجل `A` واحد → `75.2.60.5` (Netlify Load Balancer العام) وليس IPs الـ AWS، لأن `75.2.60.5` قابل للوصول من شبكة المستخدم بينما الاثنان الآخران لا. سجلات FreeDNS العامة لا تسمح بـ CNAME على النطاق الجذر، لذا A record هو الخيار.
- **Netlify:** `custom_domain = al-iman-travels.lozan.com` عبر API؛ «DNS verification was successful» ظهر في الواجهة ثم بدأ إصدار شهادة Let's Encrypt.
- **درس API:** أثناء إصدار الشهادة يقفل Netlify تعديل `custom_domain` (422 «provisioning a certificate»)، لكن `domain_aliases` يظل قابلاً للتعديل. الحل: إزالة الـ alias ثم إزالة الـ primary من واجهة Netlify (تسمح بذلك أثناء القفل) ثم `PATCH` عادي.
- **CMS:** `site_url`/`display_url` في `public/admin/config.yml` → الدومين الجديد.
- **الشهادة:** Let's Encrypt صدرت فعلاً (`GET /sites/{id}/ssl` → `state: issued`, تنتهي 2027‑02‑10) وHTTPS يرجّع 200 بشهادة `CN=al-iman-travels.lozan.com`، وHTTP يتحوّل 301 إلى HTTPS.
- **بناء فاشل كان يخفي التحديث:** آخر 4 نشرات فشلت (`Build script returned non-zero exit code: 2`) بسبب لقطة أضافها العميل من CMS بـ `alt: "555"` (أقل من 5 أحرف) — أُصلح الـ alt، وحُذفت لقطة مكرّرة بنفس الصورة أُنشئت من CMS باسم عربي (كانت تظهر مرتين في المعرض).
- **ملاحظة تشغيلية:** `*.netlify.app` يظل يعمل كعنوان احتياطي، لكنه محجوب على شبكات معينة في مصر — استخدم الدومين المخصص دائماً في التواصل مع العميل.

### التالي
- استبدال المحتوى التجريبي (P6/P7/P11/P12): جدول صيف 2027 الحقيقي، صور/فيديوهات حقيقية، 3 آراء + 3 لقطات حقيقية بموافقات.
- دعوة العميل بالبريد من DecapBridge (يحتاج بريده).
- الشعار النهائي (P5) ومراجعة رابط فيسبوك الدائم (P2).

