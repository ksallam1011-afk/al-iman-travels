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
- [x] `/admin/` يفتح، تسجيل الدخول عبر DecapBridge يعمل.
- [x] تعديل سعر رحلة من `/admin` → **Publish now** → Commit على GitHub باسم المحرّر → Netlify build ✅
- [x] 5 مجموعات تظهر في لوحة التحكم.

## 4) قبل تسليم العميل (مطلوب)

- [ ] حذف/استبدال المحتوى التجريبي: 3 رحلات، 3 آراء، 3 لقطات `demo-*`.
- [ ] موافقات مكتوبة من أصحاب الآراء واللقطات.
- [ ] الشعار النهائي (الحالي حرف «إ»).
- [ ] رابط صفحة فيسبوك الدائم (الحالي رابط مشاركة منشور).
- [ ] دعوة العميل بالبريد.

## 5) ملاحظات

- **الصور:** تُرفع إلى `src/assets/uploads` وتُحسَّن تلقائياً (WebP/AVIF + srcset).
- **الفيديو:** يوتيوب أو مسار MP4 يدوي في `public/videos/`.
- **OneDrive:** المشروع داخل OneDrive؛ Git شغال، لكن يُفضّل نسخة خارج OneDrive لتجنّب تعارض المزامنة أثناء البناء.
- **التراجع:** أي تعديل غلط = Revert من GitHub، أو `git revert` — النشر السابق يرجع.
- **`/admin` محجوب عن الفهرسة** عبر `X-Robots-Tag` و`robots.txt`.
