/**
 * rank.ts — best match first, for a map search that has no order of its own.
 *
 * The server search (`/api/search`) took Postgres's full-text matches in the order it read them,
 * which is by id: "Tonkin" opened on whichever sheet came first. This orders them by where the
 * query was found, in this order:
 *
 *   0  the name is the query (any spelling, `queryAlternatives`)
 *   1  the name starts with it
 *   2  every word of it is in the name
 *   3  found only in another field (publisher, province, collection…)
 *
 * Within a tier a single map comes before a series sheet (a reader who types a city usually wants
 * its plan, not one of five hundred 1:50,000 sheets), then oldest first, then by name.
 */
import { foldForSearch } from '$lib/core/utils/unaccent';
import { plainWords, queryAlternatives } from './query';

interface Rankable {
  name?: unknown;
  short_name?: unknown;
  series_key?: unknown;
  year?: unknown;
}

const words = (s: unknown) =>
  foldForSearch(String(s ?? ''))
    .split(/[^\p{L}\p{N}]+/u)
    .filter(Boolean);

export function matchTier(row: Rankable, alts: string[][]): number {
  let best = 3;
  for (const field of [row.name, row.short_name]) {
    const w = words(field);
    if (!w.length) continue;
    for (const a of alts) {
      if (w.join(' ') === a.join(' ')) return 0;
      if (a.every((t, i) => w[i]?.startsWith(t))) best = Math.min(best, 1);
      else if (a.every((t) => w.some((x) => x.startsWith(t)))) best = Math.min(best, 2);
    }
  }
  return best;
}

/** A new array, best match first. Rows that tie keep a stable, readable order. */
export function rankMaps<T extends Rankable>(rows: T[], q: string): T[] {
  const alts = queryAlternatives(q).map(plainWords);
  if (!alts.length) return rows.slice();
  const keyed = rows.map((r) => ({ r, tier: matchTier(r, alts) }));
  keyed.sort(
    (a, b) =>
      a.tier - b.tier ||
      Number(!!a.r.series_key) - Number(!!b.r.series_key) ||
      ((a.r.year as number) ?? 9999) - ((b.r.year as number) ?? 9999) ||
      String(a.r.name ?? '').localeCompare(String(b.r.name ?? ''))
  );
  return keyed.map((k) => k.r);
}
