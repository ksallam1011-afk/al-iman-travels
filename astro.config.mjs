import { defineConfig } from "astro/config";
import tailwindcss from "@tailwindcss/vite";
import sitemap from "@astrojs/sitemap";

/**
 * أولوية الدومين:
 *   1) SITE_URL — يُعيّن يدوياً في إعدادات الاستضافة.
 *   2) URL — يوفّره Netlify تلقائياً (يشمل الدومين المخصص بعد ربطه).
 *   3) الدومين الرسمي — احتياطي حتى لا يضيع canonical/sitemap على أي استضافة
 *      لا توفّر متغير بيئة (مثل Cloudflare Pages).
 */
const FALLBACK_SITE = "https://al-iman-travels.lozan.com";
const site = process.env.SITE_URL || process.env.URL || FALLBACK_SITE;

if (!process.env.SITE_URL && !process.env.URL) {
  console.log(`[build] لا يوجد SITE_URL/URL — استُخدم الدومين الرسمي: ${FALLBACK_SITE}`);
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
