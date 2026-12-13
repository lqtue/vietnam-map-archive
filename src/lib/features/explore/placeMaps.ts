/**
 * placeMaps.ts — "other maps of this place", by date.
 *
 * The reader opens one plan of a city and wants the same city in another
 * year. The archive already answers "which maps cover this point"
 * (`/api/explore/maps?point=`, a GiST lookup on `maps.bbox`), so this is one
 * request per place, kept for the session, narrowed here to sheets that show
 * the same *kind* of thing: a 1:100,000 survey sheet also contains the centre
 * of a city plan, but stepping from a plan to a sheet forty times its area is a
 * jump in scale, not in time. Sheets of a similar size qualify; surveys only
 * when they are no bigger than a few plans.
 *
 * No migration and no new route: the point lookup is the existing one.
 */
import { writable } from 'svelte/store';
import type { MapListItem } from '$lib/data/maps/types';
import { looksValidBbox, type Bbox } from '$lib/core/geo/mapBounds';
import { bboxContainsPoint } from './spatialLookup';

/** A candidate may be this many times smaller / larger than the open sheet. */
const SMALLER = 16;
const LARGER = 30;
/** A survey sheet counts only when it is no more than this many times the plan's area. */
const SURVEY_LARGER = 4;
/** Cache key resolution: ~1 km, so panning inside a city reuses the answer. */
const KEY_DECIMALS = 2;
/** With no sheet open, "a city" is a box under this many square degrees (~12,000 km²). */
const CITY_MAX_AREA = 1;

const area = (b: Bbox) => Math.max(0, b[2] - b[0]) * Math.max(0, b[3] - b[1]);

export function sheetBbox(
  map: Pick<MapListItem, 'bbox' | 'bounds'> | null | undefined
): Bbox | null {
  if (!map) return null;
  if (looksValidBbox(map.bbox)) return map.bbox as Bbox;
  if (looksValidBbox(map.bounds)) return map.bounds as Bbox;
  return null;
}

export function bboxCentre(b: Bbox): [number, number] {
  return [(b[0] + b[2]) / 2, (b[1] + b[3]) / 2];
}

/**
 * Keep the sheets that cover the same place as `current`, oldest first.
 * `current` stays in the list (the stepper needs its position). With no
 * `current` (a spot, not a sheet) city plans and series sheets are kept.
 */
export function narrowToPlace(rows: MapListItem[], current: MapListItem | null): MapListItem[] {
  const own = sheetBbox(current);
  const ownArea = own ? area(own) : 0;
  const kept = rows.filter((row) => {
    if (current && row.id === current.id) return true;
    const box = sheetBbox(row);
    if (!box) return false;
    // A bare spot: the plans of a city and the series sheets that cover it (a
    // series is many maps, owner 13 Dec); only a whole-country general map drops.
    if (!ownArea) return !!row.series_key || area(box) < CITY_MAX_AREA;
    const ratio = area(box) / ownArea;
    if (ratio < 1 / SMALLER || ratio > LARGER) return false;
    return !row.series_key || ratio <= SURVEY_LARGER || !!current?.series_key;
  });
  return kept.sort(
    (a, b) =>
      (a.year ?? Infinity) - (b.year ?? Infinity) || (a.name ?? '').localeCompare(b.name ?? '')
  );
}

/**
 * The dated sheet before / after `currentId` in `places`, or null at either end.
 * With `at` (the camera centre) only sheets whose box holds that point count:
 * the list is anchored on the first sheet's centre, so a neighbour may hold
 * that spot yet miss the part of the city the reader is now looking at.
 */
export function neighbours(places: MapListItem[], currentId: string | null, at?: [number, number]) {
  const near = at
    ? places.filter((m) => {
        if (m.id === currentId) return true;
        const box = sheetBbox(m);
        return !!box && bboxContainsPoint(box, at[0], at[1]);
      })
    : places;
  const i = near.findIndex((m) => m.id === currentId);
  if (i === -1) return { previous: null, next: null };
  const dated = (m: MapListItem | undefined) => (m && m.year != null ? m : null);
  return { previous: dated(near[i - 1]), next: dated(near[i + 1]) };
}

export const placeKey = (point: [number, number]) =>
  point.map((n) => n.toFixed(KEY_DECIMALS)).join(',');

/** One request for the sheets whose bbox holds `point`; failures throw. */
async function fetchSheetsAt(
  point: [number, number],
  fetcher: typeof fetch,
  signal: AbortSignal
): Promise<MapListItem[]> {
  const params = new URLSearchParams({
    point: JSON.stringify(point),
    limit: '100',
    sources: '1',
  });
  const response = await fetcher(`/api/explore/maps?${params}`, { signal });
  if (!response.ok) throw new Error('Place lookup failed');
  return ((await response.json()) as { maps: MapListItem[] }).maps;
}

export interface PlaceMapsState {
  /** Sheets of the place, oldest first, including the open one. */
  maps: MapListItem[];
  loading: boolean;
  failed: boolean;
}

/**
 * The sheets of one place, loaded on demand. `load(current)` follows an open
 * sheet (its own centre, its own size); `loadAt(point)` follows a bare spot.
 * Answers are cached per ~1 km cell, so stepping through the years asks once.
 */
export function createPlaceMaps(fetcher: typeof fetch = fetch) {
  const state = writable<PlaceMapsState>({ maps: [], loading: false, failed: false });
  const cache = new Map<string, Promise<MapListItem[]>>();
  let latest = '';
  let disposed = false;
  const abort = new AbortController();

  async function run(point: [number, number], current: MapListItem | null) {
    const key = placeKey(point);
    // The open sheet changes the narrowing, not the request.
    const token = `${key}|${current?.id ?? ''}`;
    latest = token;
    let pending = cache.get(key);
    if (!pending) {
      pending = fetchSheetsAt(point, fetcher, abort.signal);
      cache.set(key, pending);
      pending.catch(() => cache.delete(key));
    }
    state.update((s) => ({ ...s, loading: true, failed: false }));
    try {
      const rows = await pending;
      if (disposed || latest !== token) return;
      state.set({ maps: narrowToPlace(rows, current), loading: false, failed: false });
    } catch {
      if (disposed || latest !== token) return;
      state.set({ maps: [], loading: false, failed: true });
    }
  }

  return {
    subscribe: state.subscribe,
    /** Follow an open sheet. Without a usable bbox there is no place to ask about. */
    load(current: MapListItem) {
      const box = sheetBbox(current);
      if (!box) return;
      void run(bboxCentre(box), current);
    },
    loadAt(point: [number, number]) {
      void run(point, null);
    },
    clear() {
      latest = '';
      state.set({ maps: [], loading: false, failed: false });
    },
    destroy() {
      disposed = true;
      abort.abort();
    },
  };
}
