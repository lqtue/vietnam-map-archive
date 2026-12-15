/**
 * The address that opens Explore on a cited box: the current share link, the cited sheet on
 * top, the camera centred on the box. Pure (no `$app`), so a test can run it.
 */
import type { PixelBox } from '$lib/core/iiif/cropLink';

/** `#@<lat>,<lng>,<zoom>z`, keeping any `&base=` the link already carries. */
export function withCamera(
  hash: string,
  centre: { lng: number; lat: number },
  zoom: number
): string {
  const raw = hash.replace(/^#/, '');
  const rest = raw.startsWith('@') ? raw.replace(/^@[^&]*/, '') : raw ? `&${raw}` : '';
  const camera = `@${centre.lat.toFixed(5)},${centre.lng.toFixed(5)},${zoom.toFixed(2)}z`;
  return `#${camera}${rest}`;
}

/**
 * `href` with the cited sheet first in `?map=` and the camera on the box. `sheetRefs[0]` is what
 * gets written (the slug, its readable address); the others are its other spellings (the uuid),
 * dropped from the rest of the stack, which stays so the link shows what the reader saw.
 */
export function exploreBoxUrl(
  href: string,
  sheetRefs: string[],
  centre: { lng: number; lat: number },
  zoom: number
): string {
  const url = new URL(href);
  const others = (url.searchParams.get('map') ?? '')
    .split(',')
    .filter((ref) => ref && !sheetRefs.includes(ref));
  url.searchParams.set('map', [sheetRefs[0], ...others].slice(0, 4).join(','));
  url.search = url.search.replace(/%2C/gi, ',');
  url.searchParams.delete('at');
  url.hash = withCamera(url.hash, centre, zoom);
  return url.href;
}

/** A box drawn on a sheet, as `ExploreCiteBox` hands it to the Share pane. */
export interface CitedBox {
  sheetId: string;
  box: PixelBox;
  /** The crop, as large as the image server allows. */
  link: string;
  /** The same crop, small, for the pane's picture. */
  preview: string;
  text: string;
  /** Explore, opened on this box. */
  explore: string;
  /** The dragged rectangle on the ground, `west,south,east,north` in degrees. */
  ground: string;
  /** The drag ran past the scan's edge and was cut there. */
  cut: boolean;
}

/** What a citation is made from. Missing parts are left out, never guessed. */
export interface CiteSource {
  name: string;
  year?: number | null;
  yearLabel?: string | null;
  creator?: string | null;
  publisher?: string | null;
  holder?: string | null;
  slug?: string | null;
  sheetId: string;
}

/** The sheet's own page on VMA. */
export const sheetPage = (src: CiteSource, origin: string): string =>
  `${origin.replace(/\/$/, '')}/catalog/${src.slug || src.sheetId}`;

/**
 * One line a reader can paste into a paper or a note: who made the map, its title and date,
 * the box (none for a whole sheet), who holds the original, where VMA keeps it, the crop link, and
 * the day it was taken.
 * Plain text in a note-and-bibliography shape; the words that are not names come translated
 * through `words` so the line follows the reader's language.
 */
export function citationText(
  src: CiteSource,
  box: PixelBox | null,
  link: string | null,
  origin: string,
  accessed: Date,
  words: { detail: string; heldBy: string; via: string; accessed: string },
  locale = 'en'
): string {
  const date = src.yearLabel?.trim() || (src.year ? String(src.year) : '');
  const maker = [src.creator, src.publisher].map((s) => s?.trim()).find(Boolean);
  const title = `${src.name.trim()}${date ? ` (${date})` : ''}`;
  const day = accessed.toLocaleDateString(locale === 'vi' ? 'vi-VN' : 'en-GB', {
    day: 'numeric',
    month: 'long',
    year: 'numeric',
  });
  return [
    maker ? `${maker}.` : '',
    box ? `${title}, ${words.detail} ${box.x},${box.y},${box.w},${box.h}.` : `${title}.`,
    src.holder?.trim() ? `${words.heldBy} ${src.holder.trim()}.` : '',
    `${words.via}, ${sheetPage(src, origin)}.`,
    link ? `${link}.` : '',
    `${words.accessed} ${day}.`,
  ]
    .filter(Boolean)
    .join(' ');
}
