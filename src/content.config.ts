import { defineCollection } from "astro:content";
import { glob } from "astro/loaders";
import { z } from "astro/zod";

/**
 * Decap's text widget stores one item per line.
 * Accept both a real array (JSON) and a newline string (CMS).
 */
const lines = z.preprocess(
  (value) => {
    if (typeof value === "string") {
      return value
        .split("\n")
        .map((line) => line.trim())
        .filter(Boolean);
    }
    return value;
  },
  z.array(z.string()).min(1),
);

const trips = defineCollection({
  loader: glob({ pattern: "**/*.md", base: "./src/content/trips" }),
  schema: z.object({
    title: z.string().min(3),
    destination: z.string().min(2),
    startDate: z.coerce.date(),
    endDate: z.coerce.date(),
    nights: z.number().int().positive(),
    priceEGP: z.number().int().positive(),
    priceNote: z.string().default("للفرد في غرفة مزدوجة"),
    includes: lines,
    seatsLeft: z.number().int().nonnegative().optional(),
    badge: z.string().optional(),
    cover: z.string().optional(),
    videoUrl: z.string().optional(),
    draft: z.boolean().default(false),
  }),
});

const testimonials = defineCollection({
  loader: glob({ pattern: "**/*.md", base: "./src/content/testimonials" }),
  schema: z.object({
    name: z.string().min(2),
    trip: z.string().optional(),
    quote: z.string().min(10),
    rating: z.number().min(1).max(5).default(5),
    date: z.coerce.date(),
    photo: z.string().optional(),
    videoUrl: z.string().optional(),
    consent: z.boolean().default(false),
  }),
});

/**
 * لقطات شاشة (واتساب/تقييمات) تُعرض في معرض داخل قسم الآراء.
 * `frame` يوحّد أبعاد العرض، و`fit` يحدد القص أو الاحتواء.
 */
const screenshots = defineCollection({
  loader: glob({ pattern: "**/*.md", base: "./src/content/screenshots" }),
  schema: z.object({
    image: z.string().min(1),
    alt: z
      .string()
      .min(5)
      .catch("لقطة من محادثة عميل — الوصف ناقص، عدّله من لوحة التحكم"),
    caption: z.string().optional(),
    frame: z.enum(["portrait", "square", "landscape", "auto"]).default("portrait"),
    fit: z.enum(["contain", "cover"]).default("contain"),
    order: z.number().int().default(99),
    consent: z.boolean().default(false),
  }),
});

export const collections = { trips, testimonials, screenshots };
