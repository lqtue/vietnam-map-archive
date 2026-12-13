/**
 * Share page loader. Server-rendered on purpose: this is the URL people paste
 * into chat apps and social media, so the crawler has to see the title, the
 * description and the image without running any JavaScript.
 *
 * **A draft resolves only for a signed-in reader**, and says so on the page.
 * Anonymous still gets a 404, never a redirect to sign in, which would confirm
 * the id exists. That is the line migration 063 draws on `maps` itself — open
 * contribution means a volunteer legitimately works on unpublished sheets, and
 * anonymous is the boundary that matters — and it is what let `/scan` stop
 * being a public address in Sept 2026: this page is the scan viewer now, so it
 * has to be reachable for every sheet `/scan` could open, draft included.
 *
 * `[id]` takes three shapes, and the route is named for the oldest of them:
 *
 *   * the **slug** (migration 088) — `plan-de-la-ville-de-saigon-1799`, the
 *     canonical address and the only one this page serves;
 *   * a **retired slug**, from `map_slug_aliases` — a name the sheet answered on
 *     before it was demoted or deliberately re-minted;
 *   * the **uuid** — every link the archive published before September 2026.
 *
 * The last two are 301'd to the first. Serving the same record at three
 * addresses is the duplicate-content case the root layout's canonical tag
 * exists to close, and a redirect says which one is the real name; a 404 would
 * just break links that are already in other people's messages.
 *
 * **Speed.** The database is in Sydney and the edge in Singapore, so every read
 * is a round trip worth ~150 ms. The reads here are grouped so that only true
 * dependencies wait on one another (slug and alias together; places, originals
 * and the editor source together once the row is known), and what is the same
 * for every reader — a published sheet, or the redirect an old address gets —
 * is kept at the edge by `cached`. A draft, and anything signed-in-only, never
 * enters the cache: the cached value is a pure function of the address.
 */

import { error, redirect } from '@sveltejs/kit';
import type { PageServerLoad } from './$types';
import { adminClient } from '$lib/server/supabaseAdmin';
import { isUuid } from '$lib/core/utils/mapSlug';
import { localeFromPath } from '$lib/core/i18n';
import { verifiedEditorSourceId } from '$lib/core/iiif/annotationUrl';
import { cached } from '$lib/server/edgeCache';

// Field names here are this page's own vocabulary, carried over from before
// mig 095 (`dc_description`, `year_label`, `dc_publisher`, `georef_done`,
// `map_iiif_sources`) — `+page.svelte` reads them under those names, so only
// the column/table each is aliased from moved. `iiif_manifest` and
// `dc_subject` were dropped outright: a manifest now lives per source
// (`map_images`, aliased back to `map_iiif_sources` below), and nothing
// replaces the subject field.
const MAP_COLUMNS =
  'id, slug, series_key, sheet_number, name, dc_description:description, year, year_label:date_label, creator, dc_publisher:publisher, holding_institution, collection, map_type, map_subjects, depicted_state, classification_status, classification_note, classification_source_url, location, region, regions, regions_2025, thumbnail, iiif_image, allmaps_id, annotation_url, georef_done:is_georeferenced, status, bbox, source_url, shelfmark, rights, original_title, physical_description, duplicate_of_map_id, archive_reason, map_iiif_sources:map_images(iiif_image, iiif_manifest, source_type, content_role)';

type Client = ReturnType<typeof adminClient>;

/** One `maps` row, unfiltered by status: the caller decides who may see it. */
async function fetchMap(supabase: Client, column: 'slug' | 'id', value: string) {
  const { data } = await supabase.from('maps').select(MAP_COLUMNS).eq(column, value).maybeSingle();
  return data;
}

type MapRow = NonNullable<Awaited<ReturnType<typeof fetchMap>>>;

/**
 * Where an archived sheet's addresses go, or null for a 404. Only when staff
 * recorded a reason: to the duplicate it gave way to, if that is a settled
 * public record; otherwise to its survey cell, which lists every record still
 * held for it — how a third party's join of two half-sheets hands its addresses
 * to both halves at once (`scripts/oneoff/archive_25k_composites.mjs`).
 * The path has no locale prefix; the caller adds it.
 */
async function archivedTarget(supabase: Client, map: MapRow): Promise<string | null> {
  if (!map.archive_reason?.trim()) return null;
  if (map.duplicate_of_map_id) {
    const { data: survivor } = await supabase
      .from('maps')
      .select('slug')
      .eq('id', map.duplicate_of_map_id)
      .in('status', ['public', 'featured'])
      .maybeSingle();
    return survivor?.slug ? `/catalog/${survivor.slug}` : null;
  }
  if (map.series_key && map.sheet_number) {
    const cell = `${encodeURIComponent(map.series_key)}/${encodeURIComponent(map.sheet_number)}`;
    return `/catalog/series/${cell}`;
  }
  return null;
}

const isPublished = (m: { status: string | null }) =>
  m.status === 'public' || m.status === 'featured';

/**
 * What an address means, with no knowledge of who is asking. `draft` marks a
 * result that is only for a signed-in reader; such a result is never cached.
 */
type Resolved =
  | { kind: 'notfound' }
  | { kind: 'redirect'; to: string; draft: boolean }
  | {
      kind: 'page';
      map: MapRow;
      places: {
        name_key: string | null;
        name: string | null;
        mentions: number | null;
        category: string | null;
      }[];
      originals: {
        id: string;
        slug: string | null;
        name: string;
        year: number | null;
        sheet_half: string | null;
      }[];
      editorSourceId: string | null;
    };

async function resolveRef(supabase: Client, ref: string): Promise<Resolved> {
  // First hop, all together. The canonical address is one query, no redirect,
  // for every link minted from today on. A uuid is the old address and is asked
  // for in the same breath; anything else that is not a live slug might be a
  // retired one, so the alias table is asked at once too — it is the only thing
  // standing between a demoted name and a dead link.
  const uuid = isUuid(ref);
  const [bySlug, byId, alias] = await Promise.all([
    fetchMap(supabase, 'slug', ref),
    uuid ? fetchMap(supabase, 'id', ref) : null,
    uuid ? null : supabase.from('map_slug_aliases').select('map_id').eq('slug', ref).maybeSingle(),
  ]);

  if (bySlug) {
    if (bySlug.status === 'archived') {
      const to = await archivedTarget(supabase, bySlug);
      return to ? { kind: 'redirect', to, draft: false } : { kind: 'notfound' };
    }
    return pageFor(supabase, bySlug);
  }

  const old = uuid
    ? byId
    : alias?.data?.map_id
      ? await fetchMap(supabase, 'id', alias.data.map_id)
      : null;
  if (!old) return { kind: 'notfound' };

  if (old.status === 'archived') {
    const to = await archivedTarget(supabase, old);
    return to ? { kind: 'redirect', to, draft: false } : { kind: 'notfound' };
  }
  return { kind: 'redirect', to: `/catalog/${old.slug}`, draft: !isPublished(old) };
}

async function pageFor(supabase: Client, map: MapRow): Promise<Resolved> {
  const [places, originals, editorSourceId] = await Promise.all([
    // The places this sheet names, most-attested first. Two jobs: it tells a
    // reader what is on the map before they open it, and it is the only crawl
    // path to the /place pages, which otherwise exist without being linked.
    supabase
      .from('place_names')
      .select('name_key, name, mentions, category')
      .contains('map_ids', [map.id])
      .order('mentions', { ascending: false })
      .limit(40),
    // IGN's own half-sheets, when this row is a third party's join of them.
    // `mirrors_original_for` is written by the mirroring script and points the
    // other way — from each original to the join it was fetched as the original
    // of — so this is the reverse read, and it is empty for all but the 58 cells
    // that have one.
    //
    // The service client bypasses RLS; enforce publication explicitly for an
    // anonymous reader before including original halves in the page payload.
    supabase
      .from('maps')
      .select('id, slug, name, year, sheet_half')
      .eq('extra_metadata->>mirrors_original_for', map.id)
      .in('status', ['public', 'featured'])
      .order('sheet_half'),
    // What the map's own live annotation is actually fit to, so the "Fix
    // georeference" link opens the right scan even when it's an R2-hosted
    // rescan rather than the original — see verifiedEditorSourceId.
    verifiedEditorSourceId(map, map.map_iiif_sources ?? []),
  ]);
  return {
    kind: 'page',
    map,
    places: places.data ?? [],
    originals: originals.data ?? [],
    editorSourceId,
  };
}

/** Supabase's own cookie is `sb-<project>-auth-token`, split into `.0`, `.1`… when long. */
const hasAuthCookie = (cookies: { getAll(): { name: string }[] }) =>
  cookies.getAll().some((c) => c.name.startsWith('sb-') && c.name.includes('-auth-token'));

export const load: PageServerLoad = async ({
  params,
  url,
  locals,
  cookies,
  platform,
  setHeaders,
}) => {
  const ref = decodeURIComponent(params.id);
  const supabase = adminClient();
  const resolve = () => resolveRef(supabase, ref);

  // Only what is true for every reader is cached, under the address as typed:
  // a published sheet, or the redirect an old address gets. `ok` refuses a
  // 404 (which would let anyone fill the cache with made-up addresses), a
  // draft, and a result the data layer degraded to nothing after a failed query.
  // An over-long address is not a slug; it skips the cache rather than make a key.
  const resolved: Resolved =
    ref.length > 200
      ? await resolve()
      : await cached(platform, `sheet-v1/${encodeURIComponent(ref)}`, resolve, {
          ok: (r) => (r.kind === 'page' ? isPublished(r.map) : r.kind === 'redirect' && !r.draft),
          setHeaders,
        });

  // A draft resolves only for a signed-in reader, and asking whether there is
  // one costs an Auth round trip: so a visitor with no Supabase cookie is
  // answered without it.
  const mayOpenDraft = async () =>
    hasAuthCookie(cookies) && !!(await locals.safeGetSession()).session;

  if (resolved.kind === 'notfound') throw error(404, 'No published map at that address');

  // The reader stays in the language they arrived in: `/vi/catalog/<uuid>` is
  // rerouted to this loader with the prefix still on `url.pathname`, so
  // rebuilding the target without it would silently drop them into English.
  if (resolved.kind === 'redirect') {
    // Check visibility before revealing the canonical address of a draft.
    if (resolved.draft && !(await mayOpenDraft())) {
      throw error(404, 'No published map at that address');
    }
    const prefix = localeFromPath(url.pathname) ? '/vi' : '';
    throw redirect(301, `${prefix}${resolved.to}`);
  }

  const published = isPublished(resolved.map);
  if (!published && !(await mayOpenDraft())) {
    throw error(404, 'No published map at that address');
  }

  return {
    map: resolved.map,
    places: resolved.places,
    published,
    originals: resolved.originals,
    editorSourceId: resolved.editorSourceId,
  };
};
