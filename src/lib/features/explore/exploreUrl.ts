/**
 * exploreUrl.ts — the `?map=` deeplink contract for /explore.
 *
 * `?map=<ref>` (query, written here) is the inbound deep link: it is what
 * /catalog, /scan?mode=prepare and every share link point at. Since migration
 * 088 the reference written here is the sheet's readable `slug`, not its uuid —
 * this is the URL a visitor copies out of the address bar, and it is the one
 * place the archive gets to say what the sheet is. The reader
 * (`resolveMapRef`) still accepts a uuid and a legacy `allmaps_id`, so every
 * link minted before the slug existed still lands. The `&map=`
 * that urlStore used to append to the `#…` hash was a second, competing
 * mechanism for the same thing and was dropped — see `$lib/map/stores/urlStore.ts`.
 * The hash reader stays tolerant of `map=` so old links still land here.
 *
 * `?map=` holds the sheets on the stack, top first, as comma-separated refs
 * (at most four, historical sheets only): `?map=do-thanh-sai-gon,plan-…`. A
 * single ref is the old link and behaves exactly as it did. `&view=split` and
 * `&view=lens` carry the side-by-side and spy-glass modes; overlay has no value.
 */
import { pushState, replaceState } from '$app/navigation';
import type { SupabaseClient } from '@supabase/supabase-js';
import type { Database } from '$lib/data/supabase/types';
import type { MapListItem } from '$lib/data/maps/types';
import type { Story } from '$lib/features/stories/shared/types';
import type { ViewMode } from '$lib/map/types';
import { resolveMapRef } from '$lib/data/maps/resolveRef';
import { recordMapOpen } from '$lib/data/supabase/mapOpens';
export { hasHashCamera } from '$lib/features/explore/hashCamera';

export interface ExploreUrlOptions {
  supabase: SupabaseClient<Database>;
  /** Current viewer role — staff opens are not tallied. */
  role: () => 'user' | 'mod' | 'admin';
  /** Lets the page mark the deeplink as consumed before we push our own URL. */
  markApplied: () => void;
}

/** Most sheets a link carries: more than this is a stack nobody can read off a phone. */
export const MAX_LINK_SHEETS = 4;

/** `?map=a,b,c` → `['a','b','c']`: trimmed, empties and repeats dropped, capped at four. */
export function parseMapRefs(param: string | null | undefined): string[] {
  const refs = (param ?? '')
    .split(',')
    .map((r) => r.trim())
    .filter(Boolean);
  return [...new Set(refs)].slice(0, MAX_LINK_SHEETS);
}

/** The `&view=` word for a view mode; `null` for overlay, which is left out. */
export const viewParamOf = (mode: ViewMode): 'split' | 'lens' | null =>
  mode === 'dual' ? 'split' : mode === 'spy' ? 'lens' : null;

/** The view mode a `&view=` word names; `null` when it names none. */
export const viewModeOf = (view: string | null | undefined): ViewMode | null =>
  view === 'split' ? 'dual' : view === 'lens' ? 'spy' : null;

export interface ExploreUrl {
  /**
   * Writes the stack into `?map=` (refs top first; none clears it) and the view
   * mode into `&view=`. A new top sheet is a history entry; a change below the
   * top or of the view mode only replaces the current one.
   */
  syncMapParam(refs: string | string[] | null, view?: ViewMode): void;
  /** Writes (or clears) `?at=` so the spot the reader landed on is shareable. */
  syncAtParam(at: { lng: number; lat: number } | null): void;
  tallyMapOpen(mapId: string): void;
}

export function createExploreUrl({ role, markApplied }: ExploreUrlOptions): ExploreUrl {
  /**
   * Writes the stack into `?map=` so the selection is shareable and,
   * more importantly, so each opened map shows up as its own path+query in
   * Cloudflare Web Analytics. /explore was previously a single opaque URL, so
   * there was no way to tell which of the ~100 maps anyone actually looked at.
   */
  function syncMapParam(refs: string | string[] | null, view?: ViewMode) {
    // Read window.location, NOT $page.url: pushState() is shallow routing, so it
    // updates $page.state and leaves $page.url pinned at the last real
    // navigation ("/explore"). Building from $page.url meant the delete below hit
    // a URL that never had ?map= on it, so removal silently no-op'd.
    // MapShell's initUrlSync also owns the #@lat,lng,zoom hash — carrying the
    // live href over keeps its camera state instead of clobbering it.
    const url = new URL(window.location.href);
    const list = (Array.isArray(refs) ? refs : refs ? [refs] : []).slice(0, MAX_LINK_SHEETS);
    const before = parseMapRefs(url.searchParams.get('map'))[0] ?? null;
    if (list.length) url.searchParams.set('map', list.join(','));
    else url.searchParams.delete('map');
    if (view !== undefined) {
      const word = viewParamOf(view);
      if (word && list.length) url.searchParams.set('view', word);
      else url.searchParams.delete('view');
    }
    // URLSearchParams writes the commas as %2C; they are legal in a query and read better.
    url.search = url.search.replace(/%2C/gi, ',');
    if (url.href === window.location.href) return;
    // Belt-and-braces: $page.url doesn't currently see our writes, but if that
    // ever changes the deeplink block would fire on our own URL and force-zoom
    // a second time right after handlePickMap's soft zoom.
    markApplied();
    // A new top sheet is pushState (not replaceState) so the beacon registers a
    // new pageview and back/forward walks the maps the visitor opened. A change
    // below the top, or of the view mode, is the same page: replace it.
    if ((list[0] ?? null) === before) replaceState(url, {});
    else pushState(url, {});
  }

  /**
   * Staff opens are skipped. label_pins and footprint_submissions are both 100%
   * admin rows, which makes them useless as interest signals — cataloguing work
   * would drown out the handful of real visitors here too.
   */
  function tallyMapOpen(mapId: string) {
    if (role() !== 'user') return;
    recordMapOpen(mapId);
  }

  /**
   * `?at=` is the spot, `?map=` is the sheet. Written on a label pick so the
   * reader can copy the URL and hand someone the same place on the same map;
   * cleared when the overlay changes, because a coordinate from one sheet is
   * not a claim about another.
   */
  function syncAtParam(at: { lng: number; lat: number } | null) {
    const url = new URL(window.location.href);
    if (at) url.searchParams.set('at', `${at.lng.toFixed(6)},${at.lat.toFixed(6)}`);
    else url.searchParams.delete('at');
    if (url.href === window.location.href) return;
    markApplied();
    // replaceState, not pushState: the map param already made a history entry
    // for this pick, and a second one would make Back feel broken.
    replaceState(url, {});
  }

  return { syncMapParam, syncAtParam, tallyMapOpen };
}

export interface ApplyExploreUrlParams {
  /**
   * Whatever `?map=` carried: one ref (a slug, a uuid, or a legacy
   * `allmaps_id`) or several, comma-separated, top sheet first.
   */
  mapId: string | null;
  /** `&view=`: `split` or `lens`. Read only when the link carries two sheets or more. */
  view?: string | null;
  /** `?at=<lng>,<lat>` — a spot on the map to land on (a label hit); needs `mapId`. */
  at: string | null;
  storyId: string | null;
  maps: MapListItem[];
  stories: Story[];
  addMapOverlay: (map: MapListItem) => void;
  tallyMapOpen: (mapId: string) => void;
  zoomToMap: (map: MapListItem, options?: { force?: boolean }) => Promise<void>;
  setView: (view: { lng: number; lat: number; zoom: number }) => void;
  /** Make the stack read top first as `ids` (called only for a link with two sheets or more). */
  orderStack?: (mapIds: string[]) => void;
  setViewMode?: (mode: ViewMode) => void;
  startStory: (story: Story) => void;
  /**
   * The URL already carries a camera in its `#@lat,lng,zoomz` hash, so the
   * sender chose the view and `?map=` must not overrule it.
   */
  keepCamera?: boolean;
}

/** Zoom used when landing on a single label — a street name is legible here. */
export const LABEL_ZOOM = 17;

export function parseAt(at: string | null): { lng: number; lat: number } | null {
  const [lng, lat] = (at ?? '').split(',').map(Number);
  return Number.isFinite(lng) && Number.isFinite(lat) && Math.abs(lat) <= 90 && Math.abs(lng) <= 180
    ? { lng, lat }
    : null;
}

/** Applies `?map=` / `?story=` once both `maps` and `stories` have landed. */
export async function applyExploreUrlParams(p: ApplyExploreUrlParams): Promise<void> {
  const found = parseMapRefs(p.mapId)
    .map((ref) => resolveMapRef(p.maps, ref))
    .filter((m): m is MapListItem => !!m)
    // Two refs can name one sheet (slug and uuid).
    .filter((m, i, all) => all.findIndex((o) => o.id === m.id) === i);
  if (found.length) {
    const top = found[0];
    // The lowest sheet first, so each later add lands above it and the first ref ends on top.
    for (const m of [...found].reverse()) p.addMapOverlay(m);
    if (found.length > 1) {
      // A sheet already on the stack was not moved by the add above.
      p.orderStack?.(found.map((m) => m.id));
      p.setViewMode?.(viewModeOf(p.view) ?? 'overlay');
    }
    // Arriving on a shared ?map= link is an open too — and it's the one path
    // where the visitor never touches the browse panel. Only the top sheet counts.
    p.tallyMapOpen(top.id);
    if (!p.keepCamera) await p.zoomToMap(top, { force: true });
    const at = parseAt(p.at);
    if (at) p.setView({ ...at, zoom: LABEL_ZOOM });
  }
  if (p.storyId) {
    const story = p.stories.find((s) => s.id === p.storyId);
    if (story) p.startStory(story);
  }
}
