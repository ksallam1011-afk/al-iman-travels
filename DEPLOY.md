# النشر — الإيمان للرحلات

**تم النشر ✅**

| العنصر | القيمة |
|---|---|
| الموقع | <https://al-iman-travels.netlify.app> |
| لوحة التحكم | <https://al-iman-travels.netlify.app/admin/> |
| المستودع | `ksallam1011-afk/al-iman-travels` (Private) |
| الاستضافة | Netlify — نشر تلقائي عند كل Push على `main` |
| تسجيل الدخول | DecapBridge (بريد/Google/Microsoft) — العميل لا يحتاج GitHub |

## المعمارية

```
العميل → /admin (Decap CMS)
        → DecapBridge (تسجيل دخول + دعوة بالبريد)
        → Commit على GitHub (main)
        → Netlify Build تلقائي (npm run build)
        → نشر dist/ على CDN
```

لا يوجد Backend ولا قاعدة بيانات للزائر. كل المحتوى ملفات في المستودع.

---

## 1) إدارة العميل

1. افتح <https://decapbridge.com/dashboard/sites> → **الإيمان للرحلات** → **Manage collaborators**.
2. اكتب بريد العميل → **Send invitation email**.
3. العميل يفتح الرابط من بريده ويضع كلمة مرور (أو يدخل بحساب Google).
4. يدخل بعدها على <https://al-iman-travels.netlify.app/admin/> ويعدّل المحتوى.
5. عند **Publish** → Commit على GitHub → Netlify يعيد البناء خلال دقيقة–3 دقائق.

> العميل لا يحتاج حساب GitHub. يمكنه دعوة غيره؟ لا — الدور الافتراضي `collaborator` (تحرير فقط). ترقية الأدوار متاحة في خطط Pro.

### إيقاف عميل

نفس الصفحة → **Manage collaborators** → حذف/إيقاف العضو. لا حاجة لتغيير أي شيء في الكود.

---

## 2) تفاصيل الربط (للمرجع)

### Netlify

- **Site ID:** `abbe1ae1-e62f-474e-8684-8abf0a472b9d`
- **Build command:** `npm run build` · **Publish directory:** `dist` · **Node:** 22
- الربط بالمستودع عبر **Deploy Key** (وليس GitHub App) + Webhook على المستودع.
- `netlify.toml` يضبط البناء، كاش `/_astro/*`، ومنع فهرسة `/admin/*`.

### DecapBridge

- **Site ID:** `e7b6d042-da74-417a-a4ce-2ffd4d287cfb`
- النوع: **PKCE** (يدعم Google/Microsoft/كلمة مرور).
- التوكن المستخدم: Fine-grained PAT باسم «DecapBridge CMS» — صلاحية **Contents: Read and write** على هذا المستودع فقط، بلا تاريخ انتهاء.
- إن أردت إبطال التوكن: GitHub → Settings → Developer settings → Fine-grained tokens → حذفه، ثم أنشئ واحداً جديداً وحدّثه في DecapBridge.

### الدومين

- `astro.config.mjs` يستخدم `SITE_URL` إن وُجد، وإلا `URL` الذي يوفّره Netlify تلقائياً.
- لربط دومين مخصص: Netlify → **Domain settings** → أضف الدومين وحدّث DNS.
- بعد الربط يمكنك تعيين `SITE_URL=https://your-domain.com` في Netlify → Environment variables (اختياري لكن يثبّت canonical).

---

## 3) الاختبارات التي تمّت

- [x] Push → Netlify build تلقائي ✅
- [x] الموقع اللايف يفتح، `canonical` و`og:image` على الدومين الصحيح.
- [x] الموقع عام: `https://al-iman-travels.netlify.app` يرجّع 200 لزائر غير مسجّل (بدون شاشة «This site is private»).
- [x] `/admin/` يفتح، تسجيل الدخول عبر DecapBridge يعمل.
- [x] تعديل سعر رحلة من `/admin` → **Publish now** → Commit على GitHub باسم المحرّر → Netlify build ✅
- [x] 5 مجموعات تظهر في لوحة التحكم.

## 4) قبل تسليم العميل (مطلوب)

- [ ] حذف/استبدال المحتوى التجريبي: 3 رحلات، 3 آراء، 3 لقطات `demo-*`.
- [ ] موافقات مكتوبة من أصحاب الآراء واللقطات.
- [ ] الشعار النهائي (الحالي حرف «إ»).
- [ ] رابط صفحة فيسبوك الدائم (الحالي رابط مشاركة منشور).
- [x] دعوة العميل بالبريد — أُرسلت إلى `yousef.beek50100@gmail.com` (بانتظار قبوله).

## 5) ملاحظات

- **الصور:** تُرفع إلى `src/assets/uploads` وتُحسَّن تلقائياً (WebP/AVIF + srcset).
- **الفيديو:** يوتيوب أو مسار MP4 يدوي في `public/videos/`.
- **OneDrive:** المشروع داخل OneDrive؛ Git شغال، لكن يُفضّل نسخة خارج OneDrive لتجنّب تعارض المزامنة أثناء البناء.
- **التراجع:** أي تعديل غلط = Revert من GitHub، أو `git revert` — النشر السابق يرجع.
- **`/admin` محجوب عن الفهرسة** عبر `X-Robots-Tag` و`robots.txt`.

---

## 6) مشكلة: الموقع يطلب تسجيل دخول Netlify

**الأعراض:** فتح الموقع يعرض «This site is private — Sign in with an invited Netlify account to view it» أو يحوّلك إلى `app.netlify.com/edge-access`.

**السبب:** خيار **Edge Access / Site protection** مفعّل على الموقع (`sso_login = true`)، وهو الافتراضي لحسابات الفريق الجديدة على Netlify. هذا يمنع الزوار والعميل من رؤية الموقع.

**الحل (تم ✅):** تعطيله على مستوى الموقع:

```powershell
$h = @{ Authorization = "Bearer $env:NETLIFY_TOKEN"; "Content-Type" = "application/json" }
Invoke-RestMethod -Method Patch `
  -Uri "https://api.netlify.com/api/v1/sites/abbe1ae1-e62f-474e-8684-8abf0a472b9d" `
  -Headers $h -Body '{"sso_login": false}'
```

أو من الواجهة: Netlify → الموقع → **Site configuration → Access & security → Edge Access** → إيقاف الحماية.

**تحقق سريع:** طلب غير مسجّل يجب أن يرجّع `200`:

```powershell
(Invoke-WebRequest "https://al-iman-travels.netlify.app/" -UseBasicParsing).StatusCode
```

> إعداد الفريق العام (`site_sso_login`) لا يمكن تغييره في الخطة الحالية (422: Account is not eligible). التجاوز على مستوى الموقع كافٍ ويثبت بعد إعادة النشر.
> لو تكرّرت المشكلة بعد إنشاء موقع جديد: كرّر الأمر أعلاه على الـ Site ID الجديد.

### 6.2) مشكلة: النشر من `/admin` يفشل — `Permission denied (publickey)`

**الأعراض:** تعديل من لوحة التحكم → Publish → الـ Commit يظهر على GitHub، لكن Netlify build يفشل عند `preparing repo`:

```
git@github.com: Permission denied (publickey).
fatal: Could not read from remote repository.
```

**السبب:** مفتاح **Deploy Key** الخاص بـ Netlify اتشال من إعدادات المستودع على GitHub، فبقى Netlify مش قادر يقرأ الكود الخاص (Private repo). الموقع يظل شغّالاً لكنه يعرض آخر نسخة ناجحة فقط، وكل تعديلات العميل لا تظهر.

**الحل (تم ✅):**

1. هات المفتاح العام من Netlify:

```powershell
$h = @{ Authorization = "Bearer $env:NETLIFY_TOKEN" }
Invoke-RestMethod "https://api.netlify.com/api/v1/deploy_keys" -Headers $h |
  Select-Object id, public_key
```

2. GitHub → المستودع → **Settings → Deploy keys → Add deploy key** → الصق `public_key` → **Allow write access: بدون تحديد** (قراءة فقط كافية) → **Add key**.
3. أعد بناء الموقع: Netlify → Deploys → **Trigger deploy → Deploy project** (أو API `POST /sites/{id}/builds`).

**تحقق:** حالة آخر Deploy = `Published`، و`commit_ref` يساوي آخر commit على `main`.

> لا تحذف هذا المفتاح — بدونه يتوقف النشر التلقائي من لوحة التحكم. لو اتحذف بالخطأ، كرّر الخطوات أعلاه بنفس المفتاح.
