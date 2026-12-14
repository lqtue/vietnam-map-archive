/**
 * catalogFilters.ts — the pure row tests behind the catalog's facets, apart from
 * `catalogSearch` (which imports `$app` and so cannot run in the browser-less checks).
 *
 * A facet is a test on one row. Every group's selection lives in one `Selected` record, and the
 * year range is two strings under `year` — `[from, to]`, either of which may be empty.
 */
import { canonicalMapType } from '$lib/core/mapTaxonomy';
import { matchesCoverageArea } from '$lib/core/catalogAreas';
import { matchesGeographicRegion } from '$lib/core/catalogRegions';
import { institutionFor } from '$lib/data/maps/institutionRegistry';

export type Row = Record<string, any>;
export type Selected = Record<string, string[]>;

/** A survey sheet carries a series key; a city plan or a one-off does not. */
export const isSurvey = (r: Row) => !!r.series_key;

/** Area is `maps.regions` — every province the sheet covers, derived from the bbox (mig 111;
 *  `region` is the dominant one). `location` is the hand-written place and is filled on the
 *  one-off plans only, so it filters nothing on a survey. */
export const passArea = (r: Row, sel: Selected) => matchesCoverageArea(r, sel.area ?? []);
export const passRegion = (r: Row, sel: Selected) => matchesGeographicRegion(r, sel.region ?? []);
export const passType = (r: Row, sel: Selected) =>
  !sel.type?.length ||
  sel.type.some((value) => canonicalMapType(value) === canonicalMapType(r.map_type));
export const passInstitution = (r: Row, sel: Selected) =>
  !sel.institution?.length || sel.institution.includes(String(r.holding_institution ?? ''));

/** `kind` is `surveys` or `plans` (everything that is not a survey sheet); empty means both. */
export const passKind = (r: Row, sel: Selected) => {
  const k = sel.kind?.[0];
  return !k || (k === 'surveys' ? isSurvey(r) : !isSurvey(r));
};

/** The selected range as numbers, open ends as ±Infinity; null when no range is set. */
export function yearRange(sel: Selected): [number, number] | null {
  const [a, b] = sel.year ?? [];
  const from = a ? Number(a) : -Infinity;
  const to = b ? Number(b) : Infinity;
  if (Number.isNaN(from) || Number.isNaN(to)) return null;
  return from === -Infinity && to === Infinity ? null : [from, to];
}

/** A row with no year cannot be inside a range, so a range excludes it. */
export const passYear = (r: Row, sel: Selected) => {
  const range = yearRange(sel);
  if (!range) return true;
  return r.year != null && r.year >= range[0] && r.year <= range[1];
};

/** Rows per decade, oldest first — the histogram under the year range. Decades with none are kept
 *  between the first and last, so a gap in the archive shows as a gap. */
export function decadeBins(rows: Row[]): { decade: number; count: number }[] {
  const counts = new Map<number, number>();
  for (const r of rows) {
    if (r.year == null) continue;
    const d = Math.floor(r.year / 10) * 10;
    counts.set(d, (counts.get(d) ?? 0) + 1);
  }
  if (!counts.size) return [];
  const ds = [...counts.keys()];
  const out: { decade: number; count: number }[] = [];
  for (let d = Math.min(...ds); d <= Math.max(...ds); d += 10)
    out.push({ decade: d, count: counts.get(d) ?? 0 });
  return out;
}

/** Sheet number, with the half when the sheet is cut in two ("5929-3 E"). */
export const sheetLabel = (r: Row) =>
  r.sheet_number
    ? `${r.sheet_number}${r.sheet_half && r.sheet_half !== 'whole' ? ' ' + r.sheet_half : ''}`
    : '';

/** The year a sheet shows in its Info tab. `year` is the surveyed or depicted year and `year_label`
 *  the item's own date (BnF "1937" on the Hanoï plan of 1873), so when the label is a plain, different
 *  year both are shown: "1873 (print 1937)". Any other label is free text ("c. 1882", "1898–1902") and
 *  is shown as it is, which is what the tab did before. */
export function yearLine(year?: number | null, label?: string | null, printWord = 'print'): string {
  if (!year) return label ?? '';
  if (!label) return String(year);
  return /^\d{4}$/.test(label) && label !== String(year)
    ? `${year} (${printWord} ${label})`
    : label;
}

/** A survey's name short enough for a table cell: "L7014 1:50,000", "Indochine 1:100,000". The
 *  head of the collection name (before " — " or " (") with its scale appended when the head lacks
 *  one. ponytail: derived from the collection string, so a new series with an odd name falls back
 *  to its head; a `series.short_name` column is the upgrade. */
export function seriesShort(collection?: string | null): string {
  if (!collection) return '';
  const scale = collection.match(/\b1:\d[\d,]*/)?.[0];
  const head = collection.split(/ — | \(/)[0].replace(/^Series /, '');
  return scale && !head.includes(scale) ? `${head} ${scale}` : head;
}

/** The surveys present in `rows` as `{ value: series_key, label: collection }`, most sheets first.
 *  What a caller with no `map_series` read (the /explore rail, the /scan picker) offers as Series. */
export function seriesOptions(rows: Row[]): { value: string; label: string }[] {
  const seen = new Map<string, { label: string; n: number }>();
  for (const r of rows) {
    if (!r.series_key) continue;
    const e = seen.get(r.series_key) ?? { label: String(r.collection || r.series_key), n: 0 };
    e.n++;
    seen.set(r.series_key, e);
  }
  return [...seen].sort((a, b) => b[1].n - a[1].n).map(([value, { label }]) => ({ value, label }));
}

/** A holder's name short enough for a phone row: the registry's short name, else the name up to its
 *  first comma or bracket ("Bibliothèque nationale de France", "Cartomundi"). Empty when none is set. */
export function holderShort(holder?: string | null): string {
  if (!holder?.trim()) return '';
  return institutionFor(holder).short ?? holder.trim().split(/ \(|, /)[0];
}
