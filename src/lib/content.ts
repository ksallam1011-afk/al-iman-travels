import { z } from "astro/zod";
import homeData from "../content/pages/home.json";
import siteData from "../content/settings/site.json";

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

const siteSchema = z.object({
  brand: z.object({
    name: z.string().min(2),
    tagline: z.string().min(5),
  }),
  seasonLabel: z.string().min(3),
  contact: z.object({
    whatsappE164: z
      .string()
      .regex(/^20\d{10}$/, "whatsappE164 يجب أن يبدأ بـ 20 ويتكون من 12 رقماً"),
    whatsappMessage: z.string().min(5),
    facebookUrl: z.url(),
    phoneDisplay: z.string().min(6),
  }),
});

const homeSchema = z.object({
  hero: z.object({
    title: z.string().min(5),
    subtitle: z.string().min(10),
    primaryCta: z.string().min(2),
    secondaryCta: z.string().min(2),
    image: z.string().optional(),
    features: lines,
  }),
  trips: z.object({
    eyebrow: z.string(),
    title: z.string(),
    subtitle: z.string(),
    empty: z.string(),
  }),
  testimonials: z.object({
    eyebrow: z.string(),
    title: z.string(),
    subtitle: z.string(),
    empty: z.string(),
    galleryTitle: z.string(),
    gallerySubtitle: z.string(),
    galleryEmpty: z.string(),
  }),
});

/** Build-time validation: content errors fail the build, never ship. */
export const site = siteSchema.parse(siteData);
export const home = homeSchema.parse(homeData);
