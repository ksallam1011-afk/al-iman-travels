import { defineConfig } from "astro/config";
import tailwindcss from "@tailwindcss/vite";
import sitemap from "@astrojs/sitemap";

/**
 * أولوية الدومين:
 *   1) SITE_URL — يُعيّن يدوياً للدومين المخصص.
 *   2) URL — يوفّره Netlify تلقائياً (يشمل الدومين المخصص بعد ربطه).
 * بدونهما: لا canonical مطلق، لا sitemap.xml، وصورة المشاركة قد لا تظهر على واتساب.
 */
const site = process.env.SITE_URL || process.env.URL || undefined;

if (!site) {
  console.log(
    "[build] SITE_URL غير معيّن — تم تخطي sitemap.xml. عيّنه قبل النشر ليعمل canonical ومشاركة الصور.",
  );
}

export default defineConfig({
  site,
  output: "static",
  trailingSlash: "ignore",
  build: {
    inlineStylesheets: "auto",
  },
  integrations: site ? [sitemap()] : [],
  vite: {
    plugins: [tailwindcss()],
  },
});
