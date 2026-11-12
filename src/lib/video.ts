/** Accepts a raw YouTube ID, youtu.be link, /watch?v=, /shorts/ or /embed/. */
export function youtubeId(input?: string): string | null {
  if (!input) return null;
  const value = input.trim();
  if (/^[\w-]{11}$/.test(value)) return value;

  try {
    const url = new URL(value);
    if (url.hostname === "youtu.be") {
      const id = url.pathname.slice(1, 12);
      return id.length === 11 ? id : null;
    }
    if (url.hostname.endsWith("youtube.com") || url.hostname.endsWith("youtube-nocookie.com")) {
      const v = url.searchParams.get("v");
      if (v && v.length === 11) return v;
      const match = url.pathname.match(/\/(?:embed|shorts)\/([\w-]{11})/);
      if (match) return match[1];
    }
  } catch {
    return null;
  }
  return null;
}

export function isDirectVideo(input?: string): boolean {
  if (!input) return false;
  return /\.(mp4|webm|ogg)(\?|#|$)/i.test(input);
}
