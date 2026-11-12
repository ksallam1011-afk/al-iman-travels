import { copyFile, mkdir } from "node:fs/promises";
import { existsSync } from "node:fs";
import path from "node:path";

const source = path.join("node_modules", "decap-cms-app", "dist", "decap-cms.js");
const targetDir = path.join("public", "admin");
const target = path.join(targetDir, "decap-cms.js");

if (!existsSync(source)) {
  console.warn("[vendor-cms] decap-cms-app غير مثبت — تم تخطي نسخ الحزمة.");
  process.exit(0);
}

await mkdir(targetDir, { recursive: true });
await copyFile(source, target);
console.log("[vendor-cms] public/admin/decap-cms.js محدّث");
