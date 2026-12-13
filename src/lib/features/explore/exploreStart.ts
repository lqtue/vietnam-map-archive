/**
 * exploreStart.ts — the requests /explore needs to show its first old map, issued
 * from the route's `load` instead of from deep inside the page.
 *
 * Before: HTML → scripts → `__data.json` → the page mounts → *then* the sheet's
 * metadata, then the Allmaps library, then its annotation, then the IIIF info.json,
 * one after the other. Each step waited for the one before it, though none of them
 * needs the one before it to be asked. `load` runs as soon as the page's own script
 * has arrived, which is the earliest the browser code can ask anything, so every
 * request that can be known from the address goes out there, side by side:
 *
 *   - the sheet's metadata (`/api/explore/map`), kept here until the runtime reads it;
 *   - the Allmaps chunk, the one lazy import `createWarpedLayer` makes;
 *   - the sheet's annotation and its IIIF `info.json`, which both answer with
 *     `Cache-Control: public`, so the layer's own fetch later finds them in the cache.
 *
 * What counts as "the opening sheet" mirrors the page: the `?map=` sheets of a link,
 * or, for a first visit with no link, no camera in the address and no saved stack,
 * the featured plan (`ExplorePage.openFeaturedSheet`). Nothing here changes what the
 * page shows or whether a visit counts as a map open; it only asks sooner.
 */
import { browser } from '$app/environment';
import { resolveExploreMode } from '$lib/core/routeModes';
import { hasSavedLayers } from '$lib/map/stores/layersStore';
import { annotationUrlForSource } from '$lib/core/iiif/annotationUrl';
import { preloadWarpedLayer } from '$lib/map/shell/warpedOverlay';
import { readText } from '$lib/core/utils/persistence/storage';
import { hasHashCamera } from './hashCamera';
import { parseMapRefs } from './exploreUrl';
import { exploreMapUrl, hasEarlyMap, keepEarlyMap } from './exploreEarly';
import { FEATURED_ID, IIIF_ORIGIN, WELCOME_KEY, annotationAddress } from './exploreFeatured';

const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
const warmed = new Set<string>();
function warmInfo(imageId: string, fetcher: typeof fetch): void {
  const url = `${imageId.replace(/\/$/, '')}/info.json`;
  if (warmed.has(url)) return;
  warmed.add(url);
  void fetcher(url).catch(() => {});
}

/** Fetch a sheet's annotation and the IIIF info.json it names, so both sit in the HTTP cache. */
async function warmAnnotation(url: string, fetcher: typeof fetch): Promise<void> {
  try {
    const response = await fetcher(url);
    if (!response.ok) return;
    const body = (await response.json()) as {
      items?: { target?: { source?: { id?: string } } }[];
    };
    const sources = new Set(
      (body.items ?? [])
        .map((item) => item.target?.source?.id)
        .filter((id): id is string => typeof id === 'string' && id.startsWith('http'))
    );
    for (const id of sources) warmInfo(id, fetcher);
  } catch {
    // A warm-up that fails changes nothing: the layer asks for these itself.
  }
}

/** The refs this visit opens on, or none when the page will not open a sheet by itself. */
export function openingRefs(url: URL): string[] {
  if (resolveExploreMode(url.searchParams.get('mode')) !== 'browse') return [];
  const linked = parseMapRefs(url.searchParams.get('map'));
  if (linked.length) return linked;
  // A story or a survey link opens its own thing; a stored location choice skips the default sheet.
  if (url.searchParams.get('story') || url.searchParams.get('series')) return [];
  if (readText(WELCOME_KEY) || hasSavedLayers() || hasHashCamera(url.hash)) return [];
  return [FEATURED_ID];
}

/**
 * Start everything the opening sheet will need. Safe to call more than once and safe to
 * waste: every request here is one the page would make a moment later anyway.
 */
export function startExplore(url: URL, fetcher: typeof fetch = fetch): void {
  if (!browser) return;
  const refs = openingRefs(url);
  if (!refs.length) return;
  warmed.clear();
  void preloadWarpedLayer().catch(() => {});
  for (const ref of refs) {
    if (!hasEarlyMap(ref)) {
      keepEarlyMap(
        ref,
        fetcher(exploreMapUrl(ref))
          .then((r) => (r.ok ? r : null))
          .catch(() => null)
      );
    }
    // The featured plan's image address is known, so its info.json need not wait for the annotation.
    if (ref === FEATURED_ID) warmInfo(`${IIIF_ORIGIN}/iiif/${ref}`, fetcher);
    if (UUID.test(ref)) {
      void warmAnnotation(annotationUrlForSource(annotationAddress(ref)), fetcher);
    }
  }
}
