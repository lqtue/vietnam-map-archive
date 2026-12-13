/**
 * savedMaps.ts — the rows of the phone's "Saved maps" pane.
 *
 * The reader's favorites are ids (`favoriteIds`). Rows come from what the page
 * already holds, and only the ids nobody holds are fetched.
 */
import type { MapListItem } from '$lib/data/maps/types';

/** The favorite ids none of `pools` holds a row for: the ones still to fetch. */
export function missingSavedIds(ids: Iterable<string>, ...pools: MapListItem[][]): string[] {
  const held = new Set(pools.flatMap((pool) => pool.map((m) => m.id)));
  return [...new Set(ids)].filter((id) => !held.has(id));
}

/** The favorites as rows, oldest first (no year last). An id with no row is left out. */
export function savedMapRows(ids: Iterable<string>, ...pools: MapListItem[][]): MapListItem[] {
  const wanted = new Set(ids);
  const byId = new Map<string, MapListItem>();
  // Earlier pools win: the page's own rows over a fetched copy.
  for (const pool of pools)
    for (const m of pool) if (wanted.has(m.id) && !byId.has(m.id)) byId.set(m.id, m);
  return [...byId.values()].sort(
    (a, b) => (a.year ?? Infinity) - (b.year ?? Infinity) || a.name.localeCompare(b.name)
  );
}
