# النشر — الإيمان للرحلات

الهدف: الموقع يبقى لايف على دومين، والعميل يدخل `/admin` ويضيف/يعدّل المحتوى، وكل حفظ يعمل Commit على GitHub → إعادة نشر تلقائية.

## المعمارية

```
العميل → /admin (Decap CMS)
        → DecapBridge (تسجيل الدخول بـ GitHub)
        → Commit على GitHub (main)
        → Netlify Build تلقائي (npm run build)
        → نشر dist/ على CDN
```

لا يوجد Backend ولا قاعدة بيانات للزائر. كل المحتوى ملفات في المستودع.

---

## 0) المتطلبات

| العنصر | مين يعمله |
|---|---|
| Git for Windows | تثبيت على الجهاز |
| حساب GitHub + مستودع | صاحب المشروع |
| حساب Netlify (أو Cloudflare Pages) | صاحب المشروع |
| حساب DecapBridge | صاحب المشروع (تسجيل بـ GitHub) |
| حساب GitHub للعميل بصلاحية **Write** على المستودع | العميل |

> **مهم:** Decap CMS بيعدّل ملفات في GitHub، فالعميل محتاج حساب GitHub وصلاحية كتابة على المستودع. مفيش تسجيل دخول بالإيميل فقط في هذا المسار.

---

## 1) تثبيت Git (مرة واحدة)

```powershell
winget install --id Git.Git -e --source winget
```

أغلق الطرفية وافتحها تاني، ثم تأكد:

```powershell
git --version
```

---

## 2) إنشاء المستودع ودفع الكود

1. اعمل مستودع جديد على GitHub — **Private** أفضل (المحتوى والصور مش لازم يكونوا عامين).
2. من مجلد المشروع:

```powershell
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/<USER>/<REPO>.git
git push -u origin main
```

> `.gitignore` موجود بالفعل ويستبعد `node_modules` و`dist` و`.astro`.

---

## 3) النشر على Netlify

1. <https://app.netlify.com> → **Add new site → Import an existing project** → GitHub → اختر المستودع.
2. الإعدادات (موجودة في `netlify.toml` لكن أكّدها):
   - **Build command:** `npm run build`
   - **Publish directory:** `dist`
   - **Node version:** `22`
3. **Site settings → Environment variables** أضف:
   - `SITE_URL` = `https://<الدومين>` (مثال: `https://aliman-travels.netlify.app` أو الدومين المخصص)
4. Deploy. أول نشر هياخد دقيقة–دقيقتين.
5. بعد النشر: **Domain settings** اربط الدومين المخصص (لو موجود).

> `netlify.toml` فيه كاش طويل لأصول `/_astro/*` ومنع فهرسة `/admin`.

---

## 4) ربط DecapBridge (تسجيل دخول العميل)

1. <https://decapbridge.com> → Sign up بـ GitHub.
2. **Create site** → اربطه بالمستودع `<USER>/<REPO>` والفرع `main`.
3. هيطلع لك رابط أساسي بالشكل: `https://<site>.decapbridge.com`.
4. عدّل `public/admin/config.yml`:

```yaml
backend:
  name: github
  repo: <USER>/<REPO>
  branch: main
  base_url: https://<site>.decapbridge.com
  auth_endpoint: auth
```

5. عدّل كذلك:

```yaml
site_url: https://<الدومين>
display_url: https://<الدومين>
```

6. اعمل Commit + Push → Netlify هيعيد النشر تلقائياً.

---

## 5) صلاحية العميل

1. GitHub → المستودع → **Settings → Collaborators → Add people** → أضف حساب العميل بصلاحية **Write**.
2. ابعت للعميل:
   - رابط لوحة التحكم: `https://<الدومين>/admin/`
   - يقول له: يسجّل دخول بـ GitHub (زر Login with GitHub) → يختار المستودع → يبدأ يعدّل.
3. أول تجربة: يعدّل سعر رحلة → **Publish → Publish now** → خلال دقيقة–3 دقائق الموقع يتحدّث.

> واجهة Decap إنجليزية، لكن أسماء الأقسام والحقول عربية. دليل الاستخدام في `README.md`.

---

## 6) اختبار ما بعد النشر

- [ ] الموقع يفتح على الدومين بدون أخطاء Console.
- [ ] `https://<الدومين>/robots.txt` فيه `Disallow: /admin` و`Sitemap`.
- [ ] `https://<الدومين>/sitemap-index.xml` يفتح.
- [ ] `og:image` يفتح: `https://<الدومين>/og/cover.jpg`.
- [ ] `/admin/` يفتح ويعرض الأقسام الخمسة بعد تسجيل الدخول.
- [ ] تعديل تجريبي → Publish → الموقع يتحدّث.
- [ ] رفع صورة من `/admin` → تظهر في الموقع (التحسين عبر Astro).
- [ ] حذف/استبدال المحتوى التجريبي قبل تسليم العميل.

---

## 7) ملاحظات

- **المحتوى التجريبي:** 3 رحلات، 3 آراء، 3 لقطات `demo-*` — تُحذف قبل الإطلاق.
- **الصور:** تُرفع إلى `src/assets/uploads` وتُحسَّن تلقائياً (WebP/AVIF + srcset).
- **الفيديو:** يوتيوب أو مسار MP4 يدوي في `public/videos/`.
- **`SITE_URL`:** لو نسيته، الـ canonical وOG هيشاوروا على localhost ومفيش sitemap.
- **OneDrive:** المشروع داخل OneDrive؛ Git شغال، لكن يُفضّل نسخة خارج OneDrive لتجنّب تعارض المزامنة أثناء البناء.
- **التراجع:** أي تعديل غلط = Revert من GitHub، أو `git revert` — النشر السابق يرجع.
