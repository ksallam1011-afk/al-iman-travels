import { cp, mkdir } from "node:fs/promises";
import { existsSync } from "node:fs";
import path from "node:path";

// Decap previews media from `public_folder` (/src/assets/uploads).
// Astro optimizes images from src/, so we mirror the originals into dist
// to keep /admin thumbnails working in production. Visitors never load these.
const source = path.join("src", "assets", "uploads");
const target = path.join("dist", "src", "assets", "uploads");

if (!existsSync(source)) {
  console.log("[postbuild] لا توجد وسائط مرفوعة بعد — تم التخطي.");
  process.exit(0);
}

await mkdir(path.dirname(target), { recursive: true });
await cp(source, target, { recursive: true });
console.log("[postbuild] نُسخت وسائط /admin إلى dist/src/assets/uploads");
