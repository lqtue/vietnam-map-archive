/**
 * The plan /explore opens on for a first visit, and the early hints that go with it.
 * No imports: the server hook builds the hints from here, and the page reads the constants.
 */

/** The plan a first visitor sees already on the map: Đô thành Sài Gòn, 1959. By id, because a
 *  slug can be re-minted (migration 129 did) and the id cannot. */
export const FEATURED_ID = '34d4edb2-f7df-4c47-a65a-f6b471400396';

/** Where the location explainer keeps its answer; a stored choice means no featured sheet. */
export const WELCOME_KEY = 'vma-explore-welcome-ack-v2';

/** Where the IIIF images live; the featured plan's id is also its image id there. */
export const IIIF_ORIGIN = 'https://iiif.maparchive.vn';

/** The annotation address the layer fetches, as `toHistoricalRef` and `annotationUrlForSource` build it. */
export function annotationAddress(id: string, localOrigin?: string): string {
  return `${localOrigin ?? 'https://maparchive.vn'}/api/maps/${id}/annotation`;
}

/**
 * `<link rel="preload">` tags for the two small, cacheable files the featured plan needs
 * (its annotation and its IIIF info.json), so they start with the HTML instead of waiting for
 * the scripts. Only for the address that opens the featured plan: browse mode, no sheet, story
 * or survey in the query. A visitor whose browser holds a saved stack or a camera in the
 * address (both invisible to the server) fetches two files it will not use; the layer's own
 * fetch finds them in the cache otherwise. Empty for anything else.
 */
export function exploreHeadHints(url: URL): string {
  const q = url.searchParams;
  const mode = q.get('mode');
  if ((mode && mode !== 'browse') || q.has('map') || q.has('story') || q.has('series')) return '';
  const local = ['localhost', '127.0.0.1'].includes(url.hostname) ? url.origin : undefined;
  const links = [
    annotationAddress(FEATURED_ID, local),
    `${IIIF_ORIGIN}/iiif/${FEATURED_ID}/info.json`,
  ];
  return links
    .map((href) => `<link rel="preload" as="fetch" crossorigin="anonymous" href="${href}" />`)
    .join('\n');
}
