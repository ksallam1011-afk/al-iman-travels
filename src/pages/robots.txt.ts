import type { APIRoute } from "astro";

/** robots.txt يُبنى من `site` — لو SITE_URL غير معيّن، نكتفي بقواعد الزحف. */
export const GET: APIRoute = ({ site }) => {
  const lines = [
    "User-agent: *",
    "Allow: /",
    "Disallow: /admin",
    "Disallow: /admin/",
    "",
  ];

  if (site) {
    lines.push(`Sitemap: ${new URL("sitemap-index.xml", site).href}`, "");
  }

  return new Response(lines.join("\n"), {
    headers: { "content-type": "text/plain; charset=utf-8" },
  });
};
