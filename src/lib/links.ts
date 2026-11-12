import { site } from "./content";

const whatsappDigits = site.contact.whatsappE164.replace(/\D/g, "");

/**
 * Single source of truth for the WhatsApp deep link.
 * Pass a trip title to prefill the booking message.
 */
export function waLink(tripTitle?: string): string {
  const base = site.contact.whatsappMessage.trim();
  const message = tripTitle ? `${base}\nالرحلة: ${tripTitle}` : base;
  return `https://wa.me/${whatsappDigits}?text=${encodeURIComponent(message)}`;
}
