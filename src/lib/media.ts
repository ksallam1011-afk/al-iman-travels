import type { ImageMetadata } from "astro";

const images = import.meta.glob<ImageMetadata>(
  "/src/assets/uploads/**/*.{jpg,jpeg,png,webp,avif}",
  { eager: true, import: "default" },
);

/**
 * Decap stores `/src/assets/uploads/<file>` (its public_folder).
 * Map that path back to the optimized ImageMetadata Astro imported.
 */
export function resolveImage(path?: string | null): ImageMetadata | undefined {
  if (!path) return undefined;
  const key = path.startsWith("/") ? path : `/${path}`;
  return images[key];
}
