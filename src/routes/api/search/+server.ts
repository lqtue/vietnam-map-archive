import { canonicalMapType } from '$lib/core/mapTaxonomy';
import { SHEET_NUMBER, toTsQuery } from '$lib/core/search/query';
import { rankMaps } from '$lib/core/search/rank';
import { judgeLabels } from '$lib/core/search/labelMatch';
// Unified search across `maps` and (admin-only) `scout_candidates`.
// Powers the upgraded /catalog search bar + facet rail.
//
// GET /api/search?q=<text>&institution=<csv>&type=<csv>&period=<csv>&georef=<bool>&source=<csv>&include=maps,scout,labels,places&limit=60&offset=0
//
// `include=places` searches the gazetteer (mig 067's `place_names` view), so a
// place name resolves to its own /place/<slug> page. Added Sept 2026 with the
// command palette: the gazetteer is server-rendered for search engines, and
// until then the only link to it in the whole app sat on /map/<id>.
//
// `include=labels` searches *inside* the maps: OCR'd labels via the
// `search_labels` RPC (mig 065, trigram word-similarity), each warped to lng/lat
// through the map's georeference so the client can jump straight to the spot.
//
// Facets are computed against the search-applied set (q + admin gate) but
// BEFORE the facet filters themselves are applied — so each chip shows how
// many results you'd get if you toggled it on.

import { json } from '@sveltejs/kit';
import type { RequestHandler } from './$types';
import { getRole } from '$lib/server/auth';
import { adminClient } from '$lib/server/supabaseAdmin';
import { dbError } from '$lib/server/http';
import { tally } from '$lib/server/facets';
import { readAll, readAllParallel } from '$lib/data/supabase/paged';
import { MAP_BASE_COLUMNS } from '$lib/data/maps/columns';
import { getTransformer } from '$lib/server/transformer';
import { placeKey, placeCoreKey } from '$lib/core/utils/placeKey';
import { matchesCoverageArea, coverageAreas } from '$lib/core/catalogAreas';
import { matchesGeographicRegion, geographicRegions } from '$lib/core/catalogRegions';

/**
 * Distinct maps whose annotation we will fetch to warp label hits that have no
 * stored position yet. Small on purpose: since migration 066 the position is a
 * column, so this is a fallback for rows written before the warp reached them,
 * and an anonymous endpoint must not fan out to twenty upstream fetches per
 * keystroke-group. Hits beyond the cap still list, without coordinates.
 */
const MAX_UNWARPED_MAPS = 4;
const LABEL_LIMIT = 60;
const PLACE_LIMIT = 20;
/**
 * The same two for `fields=slim`. The command palette renders five of each, so
 * the wide limits only bought a longer sort inside the RPC and a longer `id in
 * (…)` for the map names — per keystroke-group.
 */
const SLIM_LABEL_LIMIT = 12;
const SLIM_PLACE_LIMIT = 8;

/** One gazetteer entry — `/api/search?include=places`. */
export interface PlaceHit {
  /** The gazetteer key; the URL slug is this with spaces turned into hyphens. */
  key: string;
  name: string;
  /** How many times the archive's maps name it. */
  mentions: number;
  first_year: number | null;
  last_year: number | null;
  lng: number | null;
  lat: number | null;
}

export interface LabelHit {
  id: string;
  map_id: string;
  map_name: string | null;
  year: number | null;
  text: string;
  category: string;
  /** Source-image pixel bbox [x, y, w, h]. */
  bbox: [number, number, number, number];
  /** Null when the map has no usable annotation. */
  lng: number | null;
  lat: number | null;
  /** Further sheets carrying this same name, collapsed into this row. */
  other_sheets: number;
  /** A close spelling, not the words asked for (`$lib/core/search/labelMatch`). */
  near: boolean;
}

/**
 * Everything a catalog card and the facet rail read. Not `extra_metadata` — about a fifth of the
 * response and read by nothing that takes a search result: the admin editor loads the whole row
 * itself (`fetchMapRow`, catalog/+page.svelte).
 * The description, rights and physical description are not here either: the drawer fetches them when
 * it opens (`fetchMapLongFields`), which is 170 kB off the list. They are not in the search index.
 * `year_label`/`georef_done`/`dc_publisher` stay this
 * response's own field names (`mapsOut` below) — only the column read from
 * renamed (mig 095).
 */
const FULL_MAP_COLUMNS = `${MAP_BASE_COLUMNS},year_label:date_label,georef_done:is_georeferenced,creator,sheet_number,sheet_half,original_title,dc_publisher:publisher,shelfmark,language`;

/**
 * `fields=slim`: a title and a year, plus the five columns the facet filters
 * read so the same filter code runs either way. `extra_metadata` and the long
 * source fields are most of a map row and no slim caller renders one of them.
 */
const SLIM_MAP_COLUMNS =
  'id,slug,name,year,year_label:date_label,status,map_type,source_type,holding_institution,allmaps_id,series_key,region,regions,regions_2025';

// No pagination UI on the catalog/sidebar yet, so the page slice must be able
// to hold the whole archive. Raw queries keep their own 2000-row safety ceiling.
const MAX_LIMIT = 5000;
const DEFAULT_LIMIT = 60;

const PERIODS: { key: string; label: string; from: number; to: number }[] = [
  { key: 'pre_colonial', label: 'Pre-colonial (≤1858)', from: 0, to: 1858 },
  { key: 'early_colonial', label: 'Early colonial (1859–1887)', from: 1859, to: 1887 },
  { key: 'indochina', label: 'French Indochina (1888–1939)', from: 1888, to: 1939 },
  { key: 'war_years', label: 'War years (1940–1954)', from: 1940, to: 1954 },
  { key: 'republic', label: 'Republic era (1955–1975)', from: 1955, to: 1975 },
  { key: 'reunification', label: 'Reunification+ (1976–)', from: 1976, to: 9999 },
];

function csvParam(v: string | null): string[] {
  return v
    ? v
        .split(',')
        .map((s) => s.trim())
        .filter(Boolean)
    : [];
}

/**
 * The scout queue's own index (`scout_candidates.search_vector`, mig 046) keeps its accents, so it
 * takes the query as typed, lowercased, every word a prefix — not the folded map rule.
 */
function accentedPrefixQuery(q: string): string | null {
  const tokens = q
    .toLowerCase()
    .split(/[^\p{L}\p{N}]+/u)
    .filter(Boolean)
    .map((t) => (/^\d{3}0s$/.test(t) ? t.slice(0, 3) : t));
  return tokens.length ? tokens.map((t) => `${t}:*`).join(' & ') : null;
}

function periodOf(year: number | null | undefined): string | null {
  if (year == null) return null;
  for (const p of PERIODS) if (year >= p.from && year <= p.to) return p.key;
  return null;
}

/**
 * Public answers are the same for everyone, so they are kept at the edge for five minutes
 * (docs/plans/catalog-plan.md decision 1). Pages Functions run *before* Cloudflare's CDN, so a
 * `Cache-Control` header alone caches nothing here: the Cache API is what does it. Staff see drafts and
 * must see their own edits at once, so they bypass it, and `X-VMA-Cache` says which path answered.
 */
const PUBLIC_TTL = 300;

/** The two Cloudflare bindings used here; the adapter's ambient types are not loaded in this project. */
interface EdgePlatform {
  caches?: { default: Cache };
  ctx?: { waitUntil(p: Promise<unknown>): void };
}

export const GET: RequestHandler = async (event) => {
  const role = await getRole(event.locals);
  const staff = role === 'admin' || role === 'mod';
  const edge = event.platform as EdgePlatform | undefined;
  const cache = staff ? undefined : edge?.caches?.default;
  if (!cache) return answer(event, role);

  const key = new Request(event.url.toString());
  const hit = await cache.match(key);
  if (hit) {
    const res = new Response(hit.body, hit);
    res.headers.set('X-VMA-Cache', 'HIT');
    return res;
  }
  const res = await answer(event, role);
  if (res.ok) {
    res.headers.set('Cache-Control', `public, s-maxage=${PUBLIC_TTL}`);
    edge?.ctx?.waitUntil(cache.put(key, res.clone()));
  }
  res.headers.set('X-VMA-Cache', 'MISS');
  return res;
};

async function answer(
  { url }: Parameters<RequestHandler>[0],
  role: Awaited<ReturnType<typeof getRole>>
): Promise<Response> {
  const supabase = adminClient();

  const q = (url.searchParams.get('q') || '').trim();
  const institution = csvParam(url.searchParams.get('institution'));
  const type = csvParam(url.searchParams.get('type')).map((value) => canonicalMapType(value) ?? '');
  const area = csvParam(url.searchParams.get('area')); // pre-July-2025 province names
  const region = csvParam(url.searchParams.get('region')); // geographic region keys
  const period = csvParam(url.searchParams.get('period'));
  const source = csvParam(url.searchParams.get('source')); // source_type (ia, bnf, …)
  const scoutSource = csvParam(url.searchParams.get('scoutSource')); // scout.source (humazur, gallica, …)
  const category = csvParam(url.searchParams.get('category')); // scout category
  const georef = url.searchParams.get('georef'); // 'yes' | 'no' | null
  const includeReq = csvParam(url.searchParams.get('include'));
  // parseInt('abc') is NaN, and a NaN limit slices to an empty page with a 200 —
  // a bad param should fall back to the default, not look like an empty archive.
  const intParam = (name: string, fallback: number) => {
    const n = parseInt(url.searchParams.get(name) ?? '');
    return Number.isFinite(n) && n >= 0 ? n : fallback;
  };
  const limit = Math.min(intParam('limit', DEFAULT_LIMIT), MAX_LIMIT);
  const offset = intParam('offset', 0);
  // `fields=slim` is the command palette: it shows a title and a year for six
  // rows and has no facet rail to feed, so Postgres can apply the limit instead
  // of us fetching up to 2000 rows per keystroke-group to tally facets nobody
  // reads. It also cuts the column list down to what such a caller renders.
  const slim = url.searchParams.get('fields') === 'slim';

  const includeScout = (role === 'admin' || role === 'mod') && includeReq.includes('scout');
  const includeMaps = !includeReq.length || includeReq.includes('maps');
  const includeLabels = !!q && includeReq.includes('labels');
  const includePlaces = !!q && includeReq.includes('places');

  // ---------- MAPS ----------
  // We fetch a broad set (search applied; facet filters NOT applied) so we can tally facets,
  // then apply facet filters in JS for the page slice. Catalog ceiling is ~10k rows so this
  // stays cheap; if maps ever grows past that we'd push facets server-side.
  const loadMaps = async (): Promise<Record<string, unknown>[]> => {
    if (!includeMaps) return [];
    // The select string is read *literally* by PostgREST's types, so a ternary
    // inside `select()` resolves to a ParserError. Pick the string first.
    const columns: string = slim ? SLIM_MAP_COLUMNS : FULL_MAP_COLUMNS;
    // Folded, with other spellings of the same place (`$lib/core/search/query`), against the
    // accent-free index Explore searches (mig 126). `search_vector` keeps its accents, so "Lang
    // Son" missed every sheet spelled "Lạng Sơn" there and the reverse.
    const tsq = toTsQuery(q);
    // A builder is mutable — `.range()` rewrites its own URL — so two pages in flight need two
    // builders, not one shared. A shared one answered with whichever range was set last.
    const build = () => {
      let qMaps = supabase.from('maps').select(columns).neq('status', 'archived');
      if (role !== 'admin' && role !== 'mod') {
        // Public users only see public/featured.
        qMaps = qMaps.in('status', ['public', 'featured']);
      }
      // A sheet number ("5929-3") is not in `search_vector`, so it matches the sheet_number the series
      // rows carry. The dash form only: a bare four digits is also a year. Digits only, so no filter syntax.
      if (SHEET_NUMBER.test(q)) qMaps = qMaps.eq('sheet_number', q);
      else if (tsq) qMaps = qMaps.filter('explore_search_vector', 'fts(simple)', tsq);
      return qMaps;
    };
    // Slim callers get no facets, so there is nothing to tally the broad set
    // for — Postgres can do the cutting. Everyone else fetches broadly and
    // filters in JS, because a facet count needs the unfiltered set.
    // `.limit(2000)` was silently cut to PostgREST's 1,000 with no order, so once the archive passed
    // 1,000 rows every facet and filter ran over an arbitrary subset (L7014 showed 172 of 510).
    const { data, error: err } =
      // With a query the matches are ranked here (`rankMaps`), so all of them are read first.
      slim && !q && !area.length && !region.length
        ? await build().limit(Math.min(limit + offset, MAX_LIMIT))
        : await readAllParallel((from, to) => build().order('id').range(from, to));
    if (err) dbError(err, 'Map search failed');
    return (data as unknown as Record<string, unknown>[]) || [];
  };

  // ---------- SCOUT ----------
  const loadScout = async (): Promise<Record<string, unknown>[]> => {
    if (!includeScout) return [];
    let qScout = supabase
      .from('scout_candidates')
      .select(
        // `status` stays this endpoint's own field name; the column read moved
        // to `review_status` (mig 095).
        'id,title,creator,publisher,date,year,holding_institution,collection,source,external_id,source_url,manifest_url,thumbnail,score,category,status:review_status,rights,language'
      )
      .neq('review_status', 'ingested'); // ingested rows already show up under maps
    const tsq = accentedPrefixQuery(q);
    if (tsq) qScout = qScout.textSearch('search_vector', tsq, { config: 'simple' });
    const { data, error: err } = await readAll((from, to) => qScout.order('id').range(from, to));
    if (err) dbError(err, 'Scout search failed');
    return (data as Record<string, unknown>[]) || [];
  };

  // ---------- PLACES ----------
  // Match on `name_key` only, with the query folded through the *same* rule that
  // built it (`place_key`, migration 067 — unaccent, lowercase, punctuation to
  // single spaces). Two reasons this is not an `.or()` across the display name:
  //
  //   1. A raw `q` inside `.or()` is a parse hazard. PostgREST splits that
  //      string on commas, so "rue catinat, saigon" became three malformed
  //      conditions and 500'd the whole search — maps and labels with it.
  //   2. Folding is what makes places agree with labels. `search_labels`
  //      unaccents its query; matching the display name did not, so
  //      "Khanh-Hoi" found the label on the sheet but not its place page.
  //
  // `placeKey` strips every character PostgREST treats as syntax, so the
  // pattern needs no further escaping.
  const placeNeedle = includePlaces ? placeKey(q) : '';
  const loadPlaces = async (): Promise<PlaceHit[]> => {
    const places: PlaceHit[] = [];
    if (placeNeedle.length < 2) return places;
    const { data, error: err } = await supabase
      .from('place_names')
      .select('name_key,name,mentions,first_year,last_year,lng,lat')
      .ilike('name_key', `%${placeNeedle}%`)
      .order('mentions', { ascending: false })
      .limit(slim ? SLIM_PLACE_LIMIT : PLACE_LIMIT);
    if (err) dbError(err, 'Place search failed');
    for (const r of data ?? []) {
      if (!r.name_key || !r.name) continue;
      places.push({
        key: r.name_key,
        name: r.name,
        mentions: r.mentions ?? 0,
        first_year: r.first_year,
        last_year: r.last_year,
        lng: r.lng,
        lat: r.lat,
      });
    }
    return places;
  };

  // ---------- LABELS ----------
  // Fuzzy match on the OCR text, one row per (map, label). Draft maps are gated
  // in the RPC for public callers; staff also see drafts. Archived maps remain
  // available through management, rather than ordinary search results.
  const loadLabels = async (): Promise<LabelHit[]> => {
    const labels: LabelHit[] = [];
    if (!includeLabels) return labels;
    // Three times what is shown: `judgeLabels` drops near spellings and lone fragments, and the
    // rows left should still fill the list.
    const wanted = slim ? SLIM_LABEL_LIMIT : LABEL_LIMIT;
    const { data: raw, error: err } = await supabase.rpc('search_labels', {
      p_q: q,
      p_public_only: role !== 'admin' && role !== 'mod',
      p_limit: Math.min(wanted * 3, 200),
    });
    if (err) dbError(err, 'Label search failed');
    // A row a person approved comes before an unchecked one of the same kind.
    const approved = new Set<string>();
    if (raw?.length) {
      const { data: reviewed } = await supabase
        .from('ocr_labels')
        .select('id')
        .in(
          'id',
          raw.map((h) => h.id)
        )
        .eq('review_status', 'validated');
      for (const r of reviewed ?? []) approved.add(r.id);
    }
    const judged = judgeLabels(
      raw ?? [],
      q,
      (h) => h.label,
      (h) => approved.has(h.id)
    ).slice(0, wanted);
    const near = new Set(judged.filter((j) => !j.exact).map((j) => j.hit.id));
    const hits = judged.map((j) => j.hit);

    const mapIds = [...new Set((hits ?? []).map((h) => h.map_id))];
    if (mapIds.length) {
      const { data: labelMaps } = await supabase
        .from('maps')
        .select('id, name, year, allmaps_id, annotation_url')
        .in('id', mapIds)
        .neq('status', 'archived');
      const byId = new Map((labelMaps ?? []).map((m) => [m.id, m]));

      // The RPC returns the stored position where one exists. Only the maps
      // that returned none need their annotation fetched, and only a few of
      // those — the rest list without coordinates rather than costing a
      // request each.
      // Not for a slim caller: that is the command palette, firing per
      // keystroke-group, and it renders a hit with no coordinates perfectly
      // well (the row opens the sheet instead of the spot). Paying four
      // upstream annotation fetches inside a keystroke to place seven rows is
      // the single most expensive thing this endpoint can do.
      const unwarped = slim
        ? []
        : [...new Set((hits ?? []).filter((h) => h.lng === null).map((h) => h.map_id))].slice(
            0,
            MAX_UNWARPED_MAPS
          );
      const transformers = new Map(
        await Promise.all(
          unwarped.map(async (id) => {
            const m = byId.get(id);
            return [id, m ? await getTransformer(m.allmaps_id, m.annotation_url) : null] as const;
          })
        )
      );

      for (const h of hits ?? []) {
        const m = byId.get(h.map_id);
        if (!m) continue;
        let lng = h.lng;
        let lat = h.lat;
        if (lng === null) {
          const t = transformers.get(h.map_id);
          if (t) {
            try {
              [lng, lat] = t.transformer.transformToGeo([h.x + h.w / 2, h.y + h.h / 2]);
            } catch {
              /* a GCP set that cannot warp this point: leave null, the hit still lists */
            }
          }
        }
        labels.push({
          id: h.id,
          map_id: h.map_id,
          map_name: m.name,
          year: m.year,
          text: h.label,
          category: h.category,
          bbox: [h.x, h.y, h.w, h.h],
          lng,
          lat,
          other_sheets: 0,
          near: near.has(h.id),
        });
      }
    }
    // One row per place, not one per sheet. `search_labels` already collapses a
    // name repeated within one sheet; across sheets "Khánh Hội" on four maps was
    // four near-identical rows under "On the map", directly beneath the
    // gazetteer row that already says how many mentions there are. The first
    // survives — the RPC orders by similarity, so it is the best match — and
    // carries the count of the rest, which is what the row prints.
    const byPlace = new Map<string, LabelHit>();
    for (const l of labels) {
      const first = byPlace.get(placeCoreKey(l.text));
      if (first) first.other_sheets += 1;
      else byPlace.set(placeCoreKey(l.text), l);
    }
    return [...byPlace.values()];
  };

  // The four blocks above share nothing but the client, and each is a round
  // trip to Sydney. Run sequentially they simply added up — measured at ~0.95s
  // for the palette's maps+places+labels against ~0.45s for the slowest alone.
  const [mapsRows, scoutRows, places, labels] = await Promise.all([
    loadMaps(),
    loadScout(),
    loadPlaces(),
    loadLabels(),
  ]);

  // Area constrains map results; OCR labels, places and scout have their own scope.
  const areaRows = mapsRows.filter(
    (row) => matchesCoverageArea(row, area) && matchesGeographicRegion(row, region)
  );
  const areaCounts: Record<string, number> = {};

  // ---------- FACETS (pre-filter) ----------
  // Each facet group tallies against everything-except-the-current-dimension so that
  // toggling a chip shows realistic post-toggle counts.
  const passInstitution = (r: Record<string, unknown>) =>
    !institution.length || institution.includes(String(r.holding_institution ?? ''));
  const passType = (r: Record<string, unknown>) =>
    !type.length || type.includes(String(r.map_type ?? ''));
  const passPeriod = (r: Record<string, unknown>) => {
    if (!period.length) return true;
    const p = periodOf(r.year as number | null);
    return p ? period.includes(p) : false;
  };
  const passSource = (r: Record<string, unknown>) =>
    !source.length || source.includes(String(r.source_type ?? ''));
  const passGeoref = (r: Record<string, unknown>) =>
    !georef || (georef === 'yes' ? !!r.allmaps_id : !r.allmaps_id);

  // For maps, build the "all but X" subsets.
  const mapsForInstitutionFacet = areaRows.filter(
    (r) => passType(r) && passPeriod(r) && passSource(r) && passGeoref(r)
  );
  const mapsForTypeFacet = areaRows.filter(
    (r) => passInstitution(r) && passPeriod(r) && passSource(r) && passGeoref(r)
  );
  const mapsForPeriodFacet = areaRows.filter(
    (r) => passInstitution(r) && passType(r) && passSource(r) && passGeoref(r)
  );
  const mapsForSourceFacet = areaRows.filter(
    (r) => passInstitution(r) && passType(r) && passPeriod(r) && passGeoref(r)
  );
  const mapsForGeorefFacet = areaRows.filter(
    (r) => passInstitution(r) && passType(r) && passPeriod(r) && passSource(r)
  );

  // Period counts need bucketing.
  const periodCounts: Record<string, number> = {};
  for (const r of mapsForPeriodFacet) {
    const p = periodOf(r.year as number | null);
    if (p) periodCounts[p] = (periodCounts[p] ?? 0) + 1;
  }

  const georefCounts = {
    yes: mapsForGeorefFacet.filter((r) => !!r.allmaps_id).length,
    no: mapsForGeorefFacet.filter((r) => !r.allmaps_id).length,
  };

  // Scout facets (when scout included): scoutSource + category.
  const passScoutSource = (r: Record<string, unknown>) =>
    !scoutSource.length || scoutSource.includes(String(r.source ?? ''));
  const passCategory = (r: Record<string, unknown>) =>
    !category.length || category.includes(String(r.category ?? ''));
  const passScoutInstitution = (r: Record<string, unknown>) =>
    !institution.length || institution.includes(String(r.holding_institution ?? ''));
  const passScoutPeriod = (r: Record<string, unknown>) => {
    if (!period.length) return true;
    const p = periodOf(r.year as number | null);
    return p ? period.includes(p) : false;
  };

  const scoutForSourceFacet = scoutRows.filter(
    (r) => passCategory(r) && passScoutInstitution(r) && passScoutPeriod(r)
  );
  const scoutForCategoryFacet = scoutRows.filter(
    (r) => passScoutSource(r) && passScoutInstitution(r) && passScoutPeriod(r)
  );

  for (const row of mapsRows.filter(
    (r) => passInstitution(r) && passType(r) && passPeriod(r) && passSource(r) && passGeoref(r)
  )) {
    if (matchesGeographicRegion(row, region))
      for (const name of new Set(coverageAreas(row)))
        areaCounts[name] = (areaCounts[name] ?? 0) + 1;
  }

  const regionCounts: Record<string, number> = {};
  for (const row of mapsRows.filter(
    (r) =>
      matchesCoverageArea(r, area) &&
      passInstitution(r) &&
      passType(r) &&
      passPeriod(r) &&
      passSource(r) &&
      passGeoref(r)
  )) {
    for (const key of geographicRegions(row)) regionCounts[key] = (regionCounts[key] ?? 0) + 1;
  }

  const facets = {
    area: areaCounts,
    region: regionCounts,
    institution: tally(mapsForInstitutionFacet, 'holding_institution'),
    map_type: tally(mapsForTypeFacet, 'map_type'),
    source_type: tally(mapsForSourceFacet, 'source_type'),
    period: periodCounts,
    georef: georefCounts,
    scout_source: includeScout ? tally(scoutForSourceFacet, 'source') : {},
    scout_category: includeScout ? tally(scoutForCategoryFacet, 'category') : {},
  };

  // ---------- APPLY FILTERS + PAGINATE ----------
  const filteredMaps = areaRows.filter(
    (r) => passInstitution(r) && passType(r) && passPeriod(r) && passSource(r) && passGeoref(r)
  );
  const filteredScout = scoutRows.filter(
    (r) => passScoutSource(r) && passCategory(r) && passScoutInstitution(r) && passScoutPeriod(r)
  );

  // With a query, best match first (`$lib/core/search/rank`): PostgREST returns full-text
  // matches in the order it reads them (by id here), not by relevance. Without one, by year then name.
  if (q) {
    const ranked = rankMaps(filteredMaps as { name?: unknown }[], q);
    filteredMaps.splice(0, filteredMaps.length, ...(ranked as typeof filteredMaps));
  } else {
    filteredMaps.sort((a, b) => {
      const ay = (a.year as number) ?? 9999,
        by = (b.year as number) ?? 9999;
      return ay !== by ? ay - by : String(a.name ?? '').localeCompare(String(b.name ?? ''));
    });
    filteredScout.sort((a, b) => ((b.score as number) ?? 0) - ((a.score as number) ?? 0));
  }

  // Shape rows for the client. Use the MapListItem shape so the result card can render both.
  const mapsOut = filteredMaps.slice(offset, offset + limit).map((r) => ({
    id: r.id,
    slug: r.slug,
    name: r.name,
    short_name: r.short_name,
    location: r.location,
    region: r.region,
    regions: r.regions,
    regions_2025: r.regions_2025,
    map_type: r.map_type,
    map_subjects: r.map_subjects,
    depicted_state: r.depicted_state,
    classification_status: r.classification_status,
    thumbnail: r.thumbnail,
    isFeatured: r.status === 'featured',
    year: r.year,
    year_label: r.year_label,
    collection: r.collection,
    series_key: r.series_key,
    source_type: r.source_type,
    status: r.status,
    bbox: r.bbox,
    iiif_image: r.iiif_image,
    allmaps_id: r.allmaps_id,
    annotation_url: r.annotation_url,
    georef_done: r.georef_done,
    creator: r.creator,
    holding_institution: r.holding_institution,
    sheet_number: r.sheet_number,
    sheet_half: r.sheet_half,
    original_title: r.original_title,
    dc_publisher: r.dc_publisher,
    shelfmark: r.shelfmark,
    language: r.language,
    source_url: r.source_url,
    _table: 'maps' as const,
  }));

  const scoutOut = filteredScout.slice(0, limit).map((r) => ({
    id: `scout:${r.id}`,
    name: r.title,
    year: r.year,
    year_label: r.date,
    collection: r.collection,
    thumbnail: r.thumbnail,
    creator: r.creator,
    holding_institution: r.holding_institution,
    _table: 'scout' as const,
    _score: r.score,
    _scout: {
      id: r.id,
      source: r.source,
      category: r.category,
      score: r.score,
      status: r.status,
      source_url: r.source_url,
      manifest_url: r.manifest_url,
      publisher: r.publisher,
      year: r.year,
      date: r.date,
    },
  }));

  return json({
    maps: mapsOut,
    scout: scoutOut,
    labels,
    places,
    total: {
      maps: filteredMaps.length,
      scout: filteredScout.length,
      labels: labels.length,
      places: places.length,
    },
    limit,
    offset,
    facets,
    periods: PERIODS,
    role,
  });
}
