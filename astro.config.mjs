import { defineConfig } from "astro/config";
import tailwindcss from "@tailwindcss/vite";
import sitemap from "@astrojs/sitemap";

/**
 * TODO(P8): عيّن SITE_URL قبل النشر، مثال:
 *   SITE_URL=https://al-iman-travels.com
 * بدونه: لا canonical مطلق، لا sitemap.xml، وصورة المشاركة قد لا تظهر على واتساب.
 */
const site = process.env.SITE_URL;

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
