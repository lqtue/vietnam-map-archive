/**
 * Every number the public pages quote about the archive, counted in one place.
 *
 * The front page, /about and /contribute each kept their own figures: the front
 * page typed them in with a "September 2026" stamp, /about counted them, and
 * /contribute typed them in with no stamp at all. By November they disagreed on
 * the sheet count (583 and 1,334), on approved shapes (none and 46), on place
 * names read (958 and 15,206) and on the year range (1984 and 2006). A reader
 * checking the project against itself found three answers. One function, one
 * cache key, and a page that wants a number takes it from here.
 *
 * Head counts, not selects of the rows: PostgREST caps an unbounded select at
 * 1000 and says nothing, so a truncated count would look right and be low. The
 * one select is `maps`, whose rows also give the year range and the city split.
 */

import { adminClient } from '$lib/server/supabaseAdmin';
import { readAll } from '$lib/data/supabase/paged';
import { cached } from '$lib/server/edgeCache';

/** The US Army 1:50,000 of Vietnam: the survey the front page names. */
export const L7014_SERIES_KEY = 'series-l7014-vietnam-1-50-000';

export type SiteStats = Awaited<ReturnType<typeof loadSiteStats>>;

/** False for a result the data layer degraded to zeros after a failed query. */
export const siteStatsComplete = (s: SiteStats) =>
  s.published > 0 &&
  s.labels > 0 &&
  s.placeNames > 0 &&
  s.shapesTraced > 0 &&
  s.surveys > 0 &&
  s.surveySheets > 0 &&
  s.surveySheetsHeld > 0 &&
  s.l7014Total > 0;

/**
 * The shared stats, cached at the edge for every page that asks.
 * `setHeaders` is the calling load's own and may be passed once per load.
 */
export function getSiteStats(
  platform: unknown,
  setHeaders?: (headers: Record<string, string>) => void
): Promise<SiteStats> {
  return cached(platform, 'site-stats-v2', loadSiteStats, {
    setHeaders,
    // A failed query reads as zero; refuse it rather than serve it for the TTL.
    ok: siteStatsComplete,
  });
}

async function loadSiteStats() {
  const db = adminClient();
  const head = { count: 'exact' as const, head: true };

  const [
    published,
    drafts,
    labels,
    labelsChecked,
    shapesTraced,
    shapesApproved,
    placeNames,
    surveySheets,
    surveySheetsHeld,
    surveys,
    l7014Total,
    l7014Held,
    scoutPending,
  ] = await Promise.all([
    readAll((from, to) =>
      db
        .from('maps')
        .select('year, location')
        .in('status', ['public', 'featured'])
        .order('id')
        .range(from, to)
    ),
    db.from('maps').select('id', head).eq('status', 'draft'),
    db.from('ocr_labels').select('id', head),
    db.from('ocr_labels').select('id', head).eq('review_status', 'validated'),
    // Traced by a person. The other ~1,300 rows are `source = 'import'` (plots brought in from
    // another dataset), which nobody traced; counting them as "traced by hand" overstated the work.
    db.from('footprints').select('id', head).eq('source', 'volunteer'),
    // Same filter as above: an approved import is not a hand-traced outline a person approved.
    db
      .from('footprints')
      .select('id', head)
      .eq('source', 'volunteer')
      .eq('review_status', 'approved'),
    // Distinct places: readings of one name across sheets, grouped by the gazetteer view (mig 067).
    db.from('place_names').select('name_key', head),
    // One row per sheet a survey contains, held or not. `held_by` is `'map'` for a catalogue
    // record, and null means the archive has not got it. Most of these have no `maps` row,
    // so this count and `published` overlap and must never be added.
    db.from('series_cells').select('series_key', head),
    db.from('series_cells').select('series_key', head).not('held_by', 'is', null),
    // `survey_sheets` is non-null for exactly the surveys whose own index has been imported.
    db.from('map_series').select('key', head).not('survey_sheets', 'is', null),
    db.from('series_cells').select('series_key', head).eq('series_key', L7014_SERIES_KEY),
    db
      .from('series_cells')
      .select('series_key', head)
      .eq('series_key', L7014_SERIES_KEY)
      .not('held_by', 'is', null),
    // Candidate maps the scouts found that nobody has approved, rejected or ingested yet.
    db.from('scout_candidates').select('id', head).eq('review_status', 'pending'),
  ]);

  const rows = published.data ?? [];
  const years = rows.map((r) => r.year).filter((y): y is number => typeof y === 'number');
  const cities = new Map<string, number>();
  for (const r of rows) {
    if (r.location) cities.set(r.location, (cities.get(r.location) ?? 0) + 1);
  }

  return {
    published: rows.length,
    drafts: drafts.count ?? 0,
    /** Rows of `ocr_labels`: every reading, not distinct names. */
    labels: labels.count ?? 0,
    labelsChecked: labelsChecked.count ?? 0,
    shapesTraced: shapesTraced.count ?? 0,
    shapesApproved: shapesApproved.count ?? 0,
    placeNames: placeNames.count ?? 0,
    yearFrom: years.length ? Math.min(...years) : null,
    yearTo: years.length ? Math.max(...years) : null,
    // Biggest first — "Saigon 22, Huế 10, Hanoi 7".
    cities: [...cities.entries()].sort((a, b) => b[1] - a[1]),
    surveys: surveys.count ?? 0,
    surveySheets: surveySheets.count ?? 0,
    surveySheetsHeld: surveySheetsHeld.count ?? 0,
    l7014Total: l7014Total.count ?? 0,
    l7014Held: l7014Held.count ?? 0,
    scoutPending: scoutPending.count ?? 0,
  };
}
