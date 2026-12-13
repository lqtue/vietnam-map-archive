// ---- Maps module — Supabase service ----
// Public-facing read functions for the catalog and map selector.
// Admin write operations live in adminApi.ts (server-side only).

import type { SupabaseClient } from '@supabase/supabase-js';
import type { Database } from '$lib/data/supabase/types';
import type { MapListItem, MapSeries, MapSourceType, MapStatus } from './types';
import { looksValidBbox } from '$lib/core/geo/mapBounds';
import { readAll } from '$lib/data/supabase/paged';
import { MAP_BASE_COLUMNS } from '$lib/data/maps/columns';
import { queryError } from '$lib/data/supabase/queryError';

export type DbRow = Database['public']['Tables']['maps']['Row'];

/**
 * Exactly the columns `toMapListItem` reads. `select('*')` sent 120 KB of row
 * for the catalog (37 KB over the wire), most of it `extra_metadata` and the
 * long source fields no list ever renders; this is 9 KB. `fetchMapRow` still
 * takes the whole row — the admin editor writes back columns no list carries.
 */
export const LIST_COLUMNS = `${MAP_BASE_COLUMNS},description,date_label,series_id,printing_id,is_georeferenced`;

// `MapListItem` keeps the pre-095 field names (`dc_description`, `year_label`,
// `georef_done`) — it is also what `/api/search` hands the browser, under
// those names, and that response shape is not changing here. Only the column
// each is read from moved (mig 095).
export function toMapListItem(row: DbRow): MapListItem {
  return {
    id: row.id,
    slug: row.slug,
    allmaps_id: row.allmaps_id ?? undefined,
    annotation_url: row.annotation_url ?? undefined,
    name: row.name,
    short_name: row.short_name ?? undefined,
    location: row.location ?? undefined,
    region: row.region,
    regions: row.regions,
    regions_2025: row.regions_2025,
    map_type: row.map_type ?? undefined,
    map_subjects: row.map_subjects,
    depicted_state: row.depicted_state,
    classification_status: row.classification_status,
    dc_description: row.description ?? undefined,
    thumbnail: row.thumbnail ?? undefined,
    isFeatured: row.status === 'featured',
    year: row.year ?? undefined,
    year_label: row.date_label ?? undefined,
    collection: row.collection ?? undefined,
    series_id: row.series_id ?? undefined,
    series_key: row.series_key ?? undefined,
    printing_id: row.printing_id ?? undefined,
    holding_institution: row.holding_institution ?? undefined,
    source_url: row.source_url ?? undefined,
    source_type: (row.source_type ?? undefined) as MapSourceType | undefined,
    status: (row.status ?? 'draft') as MapStatus,
    bbox: (row.bbox ?? undefined) as [number, number, number, number] | undefined,
    iiif_image: row.iiif_image ?? undefined,
    georef_done: row.is_georeferenced ?? false,
  };
}

/** PostgREST caps one response at `max_rows` (supabase/config.toml: 1000), silently. */
const PAGE = 1000;

/**
 * Every map this reader can read, in pages. One unpaged query stopped at row 1000 by name:
 * the day a staff reader's list passed that (drafts included) everything after "Polei Jar
 * Sieng" vanished from /explore, with nothing reporting it. The second sort key keeps pages
 * from overlapping when names repeat.
 */
export async function fetchMaps(
  supabase: SupabaseClient<Database>,
  options: { includeArchived?: boolean } = {}
): Promise<MapListItem[]> {
  const rows: DbRow[] = [];
  for (let from = 0; ; from += PAGE) {
    let query = supabase
      .from('maps')
      .select(LIST_COLUMNS)
      .order('name')
      .order('id')
      .range(from, from + PAGE - 1);
    if (!options.includeArchived) query = query.neq('status', 'archived');
    const { data, error } = await query;
    if (error) {
      console.error('fetchMaps:', error);
      return [];
    }
    rows.push(...(data as unknown as DbRow[]));
    if (data.length < PAGE) break;
  }
  return rows.map(toMapListItem);
}

/** Featured maps only, sorted by year. For home page hero. */
export async function fetchFeaturedMaps(
  supabase: SupabaseClient<Database>
): Promise<MapListItem[]> {
  const { data, error } = await supabase
    .from('maps')
    .select(LIST_COLUMNS)
    .eq('status', 'featured')
    .order('year', { ascending: true, nullsFirst: false });

  if (error) {
    console.error('fetchFeaturedMaps:', error);
    return [];
  }
  return (data as unknown as DbRow[]).map(toMapListItem);
}

/**
 * How many maps a reader can actually see. `head: true` asks for the count and
 * no rows at all — the front page quoted this number by fetching the whole
 * catalog and reading `.length`.
 */
export async function fetchPublishedMapCount(supabase: SupabaseClient<Database>): Promise<number> {
  const { count, error } = await supabase
    .from('maps')
    .select('id', { count: 'exact', head: true })
    .in('status', ['public', 'featured']);

  if (error) {
    console.error('fetchPublishedMapCount:', error);
    return 0;
  }
  return count ?? 0;
}

/**
 * What a front-page place collection is: the province as `maps.regions` spells
 * it (the strings `catalogAreas.ts` names), or — with no `area` — the survey
 * sheets, which are every map carrying a `series_key`.
 */
export interface PlaceSpec {
  /** Province, as in `CATALOG_AREAS[].name`. Absent for the survey set. */
  area?: string;
  /** A sheet named for the place wins its decade. */
  namePattern?: RegExp;
  /** Sheets we processed ourselves: they win their decade and survive the thinning. */
  prefer?: string[];
  /** Sheets that match the area but are not the place (a Long An sheet that clips the city's edge). */
  exclude?: string[];
}

export const SAIGON_PLACE: PlaceSpec = {
  area: 'Hồ Chí Minh',
  namePattern: /sa[iï]gon|sài gòn|cholon|hồ chí minh/i,
  prefer: [
    '1bce28f0-aa82-48eb-8e33-8f0b07182c2f', // Saigon – Cholon, 1923
    '3a446d85-25a8-4e81-9cfc-8de357c3a5df', // AMS L909 Sài Gòn, 1968
  ],
  exclude: ['8716b8cc-1ee3-4e4a-9026-e2995d466a49'], // Cần Giuộc, L7014 1970 — a Long An sheet
};

/**
 * A spread of one place's sheets for the front page: public, georeferenced,
 * with a picture, one per decade (a sheet named for the place wins its decade,
 * then a featured one), oldest first, thinned evenly to `limit`. `total` is the
 * number of sheets that qualified. The survey set also prefers a series not yet
 * shown, so the strip is not twelve cells of one mosaic.
 */
export async function fetchPlaceSpread(
  supabase: SupabaseClient<Database>,
  place: PlaceSpec,
  limit = 12
): Promise<{ maps: MapListItem[]; total: number }> {
  let query = supabase
    .from('maps')
    .select(LIST_COLUMNS, { count: 'exact' })
    .in('status', ['public', 'featured'])
    .eq('is_georeferenced', true)
    .not('thumbnail', 'is', null)
    .not('year', 'is', null);
  query = place.area
    ? query.contains('regions', [place.area])
    : query.not('series_key', 'is', null);
  const { data, error, count } = await query.order('year', { ascending: true }).order('name');

  if (error) {
    console.error('fetchPlaceSpread:', error);
    return { maps: [], total: 0 };
  }
  const rows = (data as unknown as DbRow[])
    .map(toMapListItem)
    .filter((m) => !place.exclude?.includes(m.id));
  const preferred = (m: MapListItem) => !!place.prefer?.includes(m.id);
  const rank = (m: MapListItem) =>
    (preferred(m) ? -4 : 0) + (place.namePattern?.test(m.name) ? 0 : 2) + (m.isFeatured ? 0 : 1);
  const byDecade = new Map<number, MapListItem>();
  const seen = new Set<string>();
  if (place.area) {
    for (const m of rows) {
      const decade = Math.floor((m.year as number) / 10);
      const held = byDecade.get(decade);
      if (!held || rank(m) < rank(held)) byDecade.set(decade, m);
    }
  } else {
    // Oldest decade first, so each decade's pick sees which series are taken.
    const decades = new Map<number, MapListItem[]>();
    for (const m of rows) {
      const decade = Math.floor((m.year as number) / 10);
      decades.set(decade, [...(decades.get(decade) ?? []), m]);
    }
    for (const [decade, group] of decades) {
      const fresh = (m: MapListItem) => (m.series_key && seen.has(m.series_key) ? 4 : 0);
      const best = group.reduce((a, b) => (rank(b) + fresh(b) < rank(a) + fresh(a) ? b : a));
      byDecade.set(decade, best);
      if (best.series_key) seen.add(best.series_key);
    }
  }
  const picks = [...byDecade.values()];
  let maps = picks;
  if (picks.length > limit) {
    // Thin evenly, but never drop a preferred sheet: thin the others to fill what is left.
    const kept = picks.filter(preferred);
    const rest = picks.filter((m) => !preferred(m));
    const room = Math.max(0, limit - kept.length);
    const thinned = Array.from(
      { length: Math.min(room, rest.length) },
      (_, i) => rest[Math.round((i * (rest.length - 1)) / Math.max(1, room - 1))]
    );
    maps = [...new Set([...kept, ...thinned])].sort(
      (a, b) => (a.year as number) - (b.year as number)
    );
  }
  // `count` is exact; `rows` stops at the API's 1000-row page.
  return { maps, total: count ?? rows.length };
}

/** The named maps, in one query. For a list of ids you already hold — favorites. */
export async function fetchMapsByIds(
  supabase: SupabaseClient<Database>,
  ids: string[]
): Promise<MapListItem[]> {
  if (!ids.length) return [];

  const { data, error } = await supabase
    .from('maps')
    .select(LIST_COLUMNS)
    .in('id', ids)
    .neq('status', 'archived');

  if (error) throw queryError('fetchMapsByIds', error);
  return (data as unknown as DbRow[]).map(toMapListItem);
}

/** Maps that have been georeferenced (have allmaps_id OR annotation_url). For view/overlay mode. */
export async function fetchGeoreferencedMaps(
  supabase: SupabaseClient<Database>
): Promise<MapListItem[]> {
  const { data, error } = await supabase
    .from('maps')
    .select(LIST_COLUMNS)
    .or('allmaps_id.not.is.null,annotation_url.not.is.null')
    .neq('status', 'archived')
    .order('year', { ascending: true, nullsFirst: false });

  if (error) {
    console.error('fetchGeoreferencedMaps:', error);
    return [];
  }
  return (data as unknown as DbRow[]).map(toMapListItem);
}

/**
 * One full `maps` row by id. Used where the list-item projection isn't enough
 * (the admin editor writes back columns the search result never carried).
 */
export async function fetchMapRow(
  supabase: SupabaseClient<Database>,
  id: string
): Promise<DbRow | null> {
  const { data, error } = await supabase.from('maps').select('*').eq('id', id).single();
  if (error || !data) {
    console.error('fetchMapRow:', error);
    return null;
  }
  return data as DbRow;
}

/** What a detail panel adds to a list row: the three fields too long to ship with every row. */
export interface MapLongFields {
  dc_description: string | null;
  physical_description: string | null;
  rights: string | null;
}

export async function fetchMapLongFields(
  supabase: SupabaseClient<Database>,
  id: string
): Promise<MapLongFields | null> {
  const { data, error } = await supabase
    .from('maps')
    .select('dc_description:description,physical_description,rights')
    .eq('id', id)
    .maybeSingle();
  if (error) console.error('fetchMapLongFields:', error);
  return data ?? null;
}

/** One printing of a sheet: what tells two rows of the same cell apart. */
export interface SheetEdition {
  id: string;
  name: string;
  year?: number;
  status: MapStatus;
  /** As printed on the sheet — "5-DMA", "2-AMS (29 ETB)", "3". */
  edition?: string;
  /** When the paper says it was printed, which is not always its content date. */
  printing?: string;
  /** Both carried so the row can go straight onto the layer stack. */
  allmaps_id?: string;
  annotation_url?: string;
  thumbnail?: string;
  /**
   * Whether the sheet can actually be drawn. Not `allmaps_id != null`: the
   * bulk uploader derives that id from the IIIF URL for every self-hosted
   * scan, georeferenced or not, so the loose test calls a sheet warped the
   * moment it is tiled and the layer draws nothing.
   */
  georef_done: boolean;
  /** A reviewed bibliographic identity; multiple map rows may scan this same printing. */
  printing_id?: string | null;
  unresolved_printing: boolean;
  /** One piece of a plan cut into sheets, not another printing of this cell (`extra_metadata.part_of`). */
  part?: boolean;
}

/** Group map scans by reviewed printing, keeping unresolved scans visibly separate. */
export function groupSheetScans<T extends { id: string; printing_id?: string | null }>(
  scans: T[]
): { printingId: string | null; unresolved: boolean; scans: T[] }[] {
  const groups = new Map<string, { printingId: string | null; unresolved: boolean; scans: T[] }>();
  for (const scan of scans) {
    const key = scan.printing_id ? `printing:${scan.printing_id}` : `unresolved:${scan.id}`;
    const group = groups.get(key) ?? {
      printingId: scan.printing_id ?? null,
      unresolved: !scan.printing_id,
      scans: [],
    };
    group.scans.push(scan);
    groups.set(key, group);
  }
  return [...groups.values()];
}

/**
 * The other printings of the same sheet.
 *
 * A sheet is `(series, sheet_number)` and an edition is a row, so this needs no
 * join table — the dropped `pipeline_sheets` (mig 012, `UNIQUE (series,
 * sheet_number)`) is the reminder of why not: it asserted one scan per cell,
 * which the corpus does not honour. Cell 6330-4 alone is SÀI GÒN 1965 and
 * THÀNH PHỐ HỒ CHÍ MINH 1984.
 *
 * The series half of that key is **`series_key`** (mig 104, generated from
 * `collection`), not `extra_metadata.series`. It is what `map_series` and
 * `series_cells` are keyed on, and the metadata
 * spelling is a second name for the same fact that only some rows carry: all
 * 62 Indochine 1:25,000 rows have a sheet number and none has a `series`, so
 * keying on it hid the three cells that survey holds in two editions.
 *
 * Two round trips because PostgREST has no subquery: the row's own key, then
 * its siblings. RLS decides what comes back, which is the whole visibility
 * story — anonymous readers see published editions, a signed-in one also sees
 * drafts (mig 063). Nothing here filters by status.
 */
export async function fetchSheetEditions(
  supabase: SupabaseClient<Database>,
  mapId: string
): Promise<SheetEdition[]> {
  const { data: self, error: selfError } = await supabase
    .from('maps')
    .select('sheet_number, series_key, printing_id, extra_metadata')
    .eq('id', mapId)
    .single();
  if (selfError || !self) return [];

  const sheet = self.sheet_number;
  const series = self.series_key;
  // A plan has no series or sheet number. When one is published as several sheets, each carries
  // the same `extra_metadata.part_of` key, and that is its only link to the others.
  const partOf = (self.extra_metadata as Record<string, unknown> | null)?.part_of;
  const isCell = Boolean(sheet && series);
  if (!isCell && typeof partOf !== 'string') return [];

  let query = supabase
    .from('maps')
    .select(
      'id,name,year,status,edition,extra_metadata,allmaps_id,annotation_url,thumbnail,is_georeferenced,printing_id'
    )
    .neq('id', mapId)
    .in('status', ['public', 'featured'])
    .order('year', { ascending: true });
  query = isCell
    ? query.eq('sheet_number', sheet!).eq('series_key', series!)
    : query.eq('extra_metadata->>part_of', partOf as string);
  const { data, error } = await query;
  if (error || !data) {
    console.error('fetchSheetEditions:', error);
    return [];
  }

  const linkedPrintingIds = [
    ...new Set(data.flatMap((row) => (row.printing_id ? [row.printing_id] : []))),
  ];
  const verifiedPrintingIds = new Set<string>();
  if (linkedPrintingIds.length) {
    const { data: linkedPrintings, error: printingError } = await supabase
      .from('sheet_printings')
      .select('id,review_status')
      .in('id', linkedPrintingIds);
    if (printingError) {
      console.error('fetchSheetEditions printing status:', printingError);
      return [];
    }
    for (const printing of linkedPrintings ?? []) {
      if (printing.review_status === 'verified') verifiedPrintingIds.add(printing.id);
    }
  }

  return data.map((row) => {
    const rowMeta = (row.extra_metadata ?? {}) as Record<string, unknown>;
    return {
      id: row.id,
      name: row.name,
      year: row.year ?? undefined,
      status: (row.status ?? 'draft') as MapStatus,
      edition: row.edition ?? undefined,
      printing: typeof rowMeta.printing === 'string' ? rowMeta.printing : undefined,
      allmaps_id: row.allmaps_id ?? undefined,
      annotation_url: row.annotation_url ?? undefined,
      thumbnail: row.thumbnail ?? undefined,
      georef_done: row.is_georeferenced ?? false,
      printing_id:
        row.printing_id && verifiedPrintingIds.has(row.printing_id) ? row.printing_id : null,
      unresolved_printing: !(row.printing_id && verifiedPrintingIds.has(row.printing_id)),
      part: !isCell,
    };
  });
}

/**
 * Every georeferenced sheet in one series, as annotation sources.
 *
 * A series row on the overlay stack stores only the collection name, so this is
 * what turns that into something drawable. `annotation_url` (the R2 mirror)
 * wins over the bare Allmaps id, the same precedence `toHistoricalRef` uses.
 *
 * RLS decides what comes back. A series still in `draft` resolves to its sheets
 * for a signed-in reader and to nothing at all for an anonymous one — which
 * draws an empty layer rather than an error, so the caller is the one that has
 * to decide whether to offer the row.
 *
 * A SHEET WE HOLD TWICE IS DRAWN ONCE. 58 cells of the Indochine 1:25,000 are
 * held both as a third-party join of the whole cell and as IGN's two original
 * halves, and drawing both stacks one atop the other: the opacity slider stops
 * meaning anything and every such cell costs two annotation fetches to draw one
 * square of ground. The originals win, which is why they were fetched.
 *
 * Supersession is read off the rows rather than worked out. Each mirrored half
 * carries `mirrors_original_for` — the id of the sheet it was fetched as the
 * original of — so nothing here has to reason about cell numbers, halves or
 * years, and no second copy of that grammar can drift from the one on the series
 * page. What it does check is COVER: a composite gives way only to a pair that
 * replaces all of it. Four cells have one half placed and the other unavailable
 * or unplaceable, and retiring the join for half a cell would quietly delete
 * ground from the layer.
 */
export async function fetchSeriesSheets(
  supabase: SupabaseClient<Database>,
  seriesKey: string,
  legacyCollection?: string
): Promise<
  {
    id: string;
    source: string;
    bbox?: [number, number, number, number];
    outline?: [number, number][];
  }[]
> {
  let { data, error } = await readAll((from, to) =>
    supabase
      .from('maps')
      .select('id, allmaps_id, annotation_url, bbox, extra_metadata, sheet_half')
      .eq('series_key', seriesKey)
      .neq('status', 'archived')
      .eq('is_georeferenced', true)
      .order('year', { ascending: true })
      .order('id')
      .range(from, to)
  );

  // Only old localStorage entries lack the durable key. If their saved key
  // cannot resolve, fall back to the collection label they carried.
  if (!error && !data?.length && legacyCollection && legacyCollection !== seriesKey) {
    ({ data, error } = await readAll((from, to) =>
      supabase
        .from('maps')
        .select('id, allmaps_id, annotation_url, bbox, extra_metadata, sheet_half')
        .eq('collection', legacyCollection)
        .neq('status', 'archived')
        .eq('is_georeferenced', true)
        .order('year', { ascending: true })
        .order('id')
        .range(from, to)
    ));
  }

  if (error || !data) {
    console.error('fetchSeriesSheets:', error);
    return [];
  }

  // Which halves have been placed for each superseded sheet, by the part of the
  // cell they cover. A half with no `sheet_half` covers the whole cell on one
  // piece of paper (the demi-format sheets), so it replaces the join on its own.
  const replacing = new Map<string, Set<string>>();
  for (const row of data) {
    const meta = (row.extra_metadata ?? {}) as Record<string, unknown>;
    const supersedes = meta.mirrors_original_for;
    if (typeof supersedes !== 'string') continue;
    const part = row.sheet_half ?? 'whole';
    if (!replacing.has(supersedes)) replacing.set(supersedes, new Set());
    replacing.get(supersedes)?.add(part);
  }
  const superseded = new Set(
    [...replacing.entries()]
      .filter(([, parts]) => (parts.has('W') && parts.has('E')) || parts.has('whole'))
      .map(([id]) => id)
  );

  // `bbox` comes along because it is what lets the layer fetch the annotations
  // of the sheets on screen and no others. It is four numbers in a row already
  // being read; without it a 56-sheet series costs 56 round trips to draw four.
  return data
    .filter((row) => !superseded.has(row.id))
    .map((row) => ({
      id: row.id,
      source: row.annotation_url ?? row.allmaps_id ?? '',
      bbox: looksValidBbox(row.bbox) ? (row.bbox as [number, number, number, number]) : undefined,
      outline: sheetOutline(row.extra_metadata, row.bbox),
    }))
    .filter((s) => s.source !== '');
}

/**
 * `extra_metadata.outline`, written by `scripts/georef_write.mjs`. Used only while it still agrees
 * with `bbox`: a sheet re-placed by another writer keeps a stale outline, and falls back to its box.
 */
function sheetOutline(meta: unknown, bbox: unknown): [number, number][] | undefined {
  const ring = (meta as { outline?: unknown } | null)?.outline;
  if (!Array.isArray(ring) || ring.length < 3 || !looksValidBbox(bbox)) return undefined;
  if (!ring.every((p) => Array.isArray(p) && p.length === 2 && p.every(Number.isFinite)))
    return undefined;
  const points = ring as [number, number][];
  const lng = points.map((p) => p[0]);
  const lat = points.map((p) => p[1]);
  const extent = [Math.min(...lng), Math.min(...lat), Math.max(...lng), Math.max(...lat)];
  return extent.every((v, i) => Math.abs(v - (bbox as number[])[i]) < 0.002) ? points : undefined;
}

/**
 * Every sheet series the archive holds, from the `map_series` view (mig 082).
 *
 * The view is the definition: a collection whose sheets carry a sheet number,
 * has more than one distinct one georeferenced, and that this reader is allowed
 * to see. `sheets` counts cells rather than rows (mig 084), so a survey holding
 * two printings of one sheet is one sheet, and `surveySheets` is the survey's
 * own denominator from `series_sheets`. That last clause is why there is no `draft` flag anywhere in the UI — a
 * wholly-unpublished series simply has no row for an anonymous reader, so the
 * list is already the list of series worth offering.
 */
const seriesInFlight = new WeakMap<SupabaseClient<Database>, Promise<MapSeries[]>>();

/** Panels that mount in the same tick (the desktop rail and the phone pane) share one read. */
export function fetchMapSeries(supabase: SupabaseClient<Database>): Promise<MapSeries[]> {
  const running = seriesInFlight.get(supabase);
  if (running) return running;
  const read = readMapSeries(supabase).finally(() => seriesInFlight.delete(supabase));
  seriesInFlight.set(supabase, read);
  return read;
}

async function readMapSeries(supabase: SupabaseClient<Database>): Promise<MapSeries[]> {
  const { data, error } = await supabase
    .from('map_series')
    .select(
      'key, collection, name, sheets, published_sheets, survey_sheets, first_year, last_year, bounds'
    )
    .order('first_year', { ascending: true });

  if (error || !data) {
    console.error('fetchMapSeries:', error);
    return [];
  }

  return data.flatMap((row) => {
    // `bounds` is built by the view as four aggregates, so a null can only mean
    // a sheet slipped through with a malformed bbox. Without four numbers the
    // row cannot answer "zoom to this layer", which is the one thing the stack
    // needs from it.
    const b = row.bounds;
    if (!Array.isArray(b) || b.length !== 4 || b.some((n) => typeof n !== 'number')) return [];
    return [
      {
        key: row.key as string,
        collection: row.collection as string,
        name: (row.name as string) ?? (row.collection as string),
        sheets: Number(row.sheets ?? 0),
        publishedSheets: Number(row.published_sheets ?? 0),
        // Null where the survey's index was never imported (mig 083), which is
        // not the same as zero — a caller showing a denominator has to fall
        // back to `sheets` rather than print "9 of 0".
        surveySheets: row.survey_sheets == null ? undefined : Number(row.survey_sheets),
        firstYear: row.first_year ?? undefined,
        lastYear: row.last_year ?? undefined,
        bounds: b as [number, number, number, number],
      },
    ];
  });
}
