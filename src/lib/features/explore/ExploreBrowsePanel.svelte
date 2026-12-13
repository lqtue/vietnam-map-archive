<!--
  ExploreBrowsePanel.svelte — map list for /explore.

  One list, no modes: the survey rows, then the maps that cover the user's spot
  (when there are any), then the whole archive through ArchiveBrowser (shared
  catalog engine + facets). There used to be a "Browse the full archive →"
  toggle between the last two; a query forced it open and the way back did
  nothing, so it went. Every row is the same ArchiveMapRows — tap to add, tap
  again to remove.
-->
<script lang="ts">
  import { t } from '$lib/core/i18n';
  import type { ResolvedMap } from './spatialLookup';
  import type { CatalogSearchController } from '$lib/features/shared/catalogSearch';
  import ArchiveMapRows from '$lib/features/shared/ArchiveMapRows.svelte';
  import ArchiveBrowser from '$lib/features/shared/ArchiveBrowser.svelte';
  import ArchiveFilters from '$lib/features/shared/ArchiveFilters.svelte';
  import type { BrowseTarget } from './exploreQuickActions';
  import { onMount, onDestroy, tick, createEventDispatcher } from 'svelte';
  import { createExploreSearch } from '$lib/features/shared/exploreSearch';
  import LoadError from '$lib/ui/LoadError.svelte';
  import { get, writable } from 'svelte/store';
  import { layersStore } from '$lib/map/stores/layersStore';
  import { fetchMapSeries } from '$lib/data/maps/service';
  import type { MapListItem, MapSeries } from '$lib/data/maps/types';
  import { buildSeriesRows } from './seriesRows';
  import { passYear } from '$lib/features/shared/catalogFilters';
  import type { SeriesRow } from './seriesRows';
  import { getSupabaseContext } from '$lib/data/supabase/context';
  import { replaceState } from '$app/navigation';
  import QuickIcon from '$lib/ui/QuickIcon.svelte';

  const { supabase } = getSupabaseContext();
  const dispatch = createEventDispatcher<{
    nextCoverage: void;
    retryCoverage: void;
    retrySaved: void;
    retryPlace: void;
    openSaved: void;
  }>();

  export let matches: ResolvedMap[] = [];
  export let coverageTotal = 0;
  export let coverageHasNext = false;
  export let coverageLoading = false;
  export let coverageError = false;
  export let coveragePage = 1;
  /**
   * The sheets of the place the reader is looking at — the open sheet's, or the
   * map's centre — oldest first (`placeMaps.ts`). They sit above the survey
   * rows because "this city in another year" is what most readers come for;
   * the surveys are the way into the rest of the archive.
   */
  export let placeMaps: MapListItem[] = [];
  /** The place lookup is still out: say so, not "no maps". */
  export let placeLoading = false;
  /** The place lookup failed: say so with Retry, never "no maps". */
  export let placeFailed = false;
  /** Phone "Saved maps" pane: the reader's favorites as rows, and whether that read is out, done or failed. */
  export let savedMaps: MapListItem[] = [];
  export let savedStatus: 'idle' | 'loading' | 'ready' | 'failed' = 'idle';
  // Admins/mods may browse draft maps in the viewer; everyone else is
  // capped to public/featured (mirrors /catalog's role gating).
  export let role: 'user' | 'mod' | 'admin' = 'user';
  /** Desktop rail: the "Saved maps" entry at the top, for signed-in readers. */
  export let signedIn = false;
  /** Desktop rail: the "Find maps here" pill asks for this spot's list. A one-update pulse. */
  export let placeAsk = false;
  // The desktop rail owns one filter bar above its two tabs and hands the
  // engine down; the mobile drawer has no such bar, so null leaves the browser
  // to create and render its own.
  export let search: CatalogSearchController | null = null;
  export let showFilters = search === null;
  export let compact = search !== null;
  /**
   * Phone only (`compact` false): which Find maps tile opened this pane. Each one
   * shows only its own list: the sheets of this place, the whole archive with its
   * filter, the search field and what it finds, or the series. Null is the whole
   * archive, for a drawer opened without a tile (the tour). The desktop rail never
   * sets it.
   */
  export let phoneView: BrowseTarget | null = null;
  $: view = phoneView ?? 'all';

  // Desktop rail. The pill's list opens at the top and stays, even for one map
  // or none, so "Find maps here" always lands on an answer.
  let root: HTMLDivElement;
  let placeShown = false;
  /** Bound by the rail: while open, the timeline draws this place's years. */
  export let placeOpen = false;
  let savedShown = false;
  $: if (placeAsk) showPlace();
  async function showPlace() {
    placeShown = true;
    placeOpen = true;
    savedShown = false;
    await tick();
    root?.closest<HTMLElement>('.sb-card-body')?.scrollTo({ top: 0 });
  }
  function showSaved() {
    savedShown = true;
    dispatch('openSaved');
  }
  const engine = search ?? createExploreSearch();
  onMount(() => engine.start());
  onDestroy(() => {
    if (!search) engine.destroy?.();
  });

  // Oldest → newest, matching /catalog's default sort. Undated maps sink
  // to the bottom; ties break by name so the order is stable.
  function byYear(
    a: { year?: number | null; name?: string },
    b: { year?: number | null; name?: string }
  ): number {
    const ay = a.year ?? Infinity;
    const by = b.year ?? Infinity;
    if (ay !== by) return ay - by;
    return (a.name ?? '').localeCompare(b.name ?? '');
  }

  // Default view: maps covering the user's GPS spot. `matches` comes from the
  // RLS-readable map list (which leaks drafts), so role-gate it here too.
  $: canSeeDrafts = role === 'admin' || role === 'mod';
  $: visibleMatches = [...matches]
    .filter((m) => canSeeDrafts || m.status === 'public' || m.status === 'featured')
    .sort(byYear);

  // Sheet series — a whole survey as one layer. They sit above the sheet rows
  // rather than among them because they are not catalogue entries: no record
  // page, no year to sort by, no single scan behind them. Same gesture though
  // — tap to put it on the map, tap again to take it off.
  //
  // The rows themselves are built in `seriesRows.ts`: which surveys exist comes
  // from the `map_series` view (mig 082), so adding one is a matter of
  // ingesting sheets rather than editing this file, and only the raster
  // archives are hardcoded there, because they are the surveys that are not
  // `maps` rows.
  let dbSeries: MapSeries[] = [];
  // Nothing is offered until the view has answered. The raster archive is a
  // constant and could render at once, but it is HALF of L7014 — a tap in that
  // window would put the mosaic on the map without the city sheets that fill
  // its Saigon-shaped hole, which looks like a broken layer rather than a race.
  let loaded = false;
  onMount(async () => {
    // The view carries the visibility gate, so an unpublished series simply is
    // not in the answer for a reader who may not see it. There is no `draft`
    // flag here on purpose — that was one more fact about the data kept in the
    // code, and it went stale the moment a sheet was published.
    dbSeries = await fetchMapSeries(supabase);
    loaded = true;
    // `visibleSeries` is a reactive statement, so it is still the empty
    // pre-`loaded` array on this line — the fold and the deeplink both have to
    // wait for the recompute it just triggered.
    await tick();
    applySeriesParam();
  });

  /**
   * `?series=<key>` puts a whole survey on the map from a link — the series
   * counterpart of `?map=<id>`, and the only way to hand someone a survey,
   * since the layer stack lives in localStorage and not in the URL.
   *
   * It carries no camera of its own, and does not fit the survey's bounds
   * either: `mapStore` is created per page rather than globally, so this panel
   * cannot reach the camera without a prop or a context it has no other use
   * for. A link that wants a view appends the `#@lat,lng,zoomz` hash urlStore
   * already reads — which is what the blog links do, and what ExplorePage's
   * `hasDeeplink` now protects by not asking a reader arriving on one how they
   * would like to start. Without a hash the survey lands on the reader's last
   * camera, which for a country-sized layer means seeing one corner of it.
   * ponytail: wire the bounds fit through if a bare `?series=` is ever shared.
   *
   * The key is either half of a folded row — the database series
   * (`series-l7014-vietnam-1-50-000`, which is also its coverage page's
   * address) or the raster archive (`l7014`) — because a reader copying a key
   * out of one of those URLs should not have to know which half they took.
   *
   * `solo=1` is used by the series catalogue's map button. It replaces any
   * previously selected historical layers so the link shows only that survey.
   * Consumed once: the params are dropped from the URL after they are applied,
   * or a reload would put back the survey the reader had just taken off.
   */
  function applySeriesParam() {
    const url = new URL(window.location.href);
    const key = url.searchParams.get('series');
    if (!key) return;
    const solo = url.searchParams.get('solo') === '1';
    url.searchParams.delete('series');
    url.searchParams.delete('solo');
    replaceState(url, {});
    const row = visibleSeries.find((r) => r.key === key || r.seriesKey === key);
    if (!row) return;
    if (solo) {
      layersStore.clearOverlays();
      if (get(layersStore).base.kind === 'historical') {
        layersStore.setBase({ kind: 'basemap', key: 'g-streets' });
      }
    }
    // Already on the stack is not a failure — the reader has it, and
    // `addOverlay` would refuse the duplicate anyway.
    layersStore.addOverlay(row.ref);
  }

  /** Tap to put the survey on the map, tap again to take it off. */
  function toggleRow(row: SeriesRow) {
    if (seriesOn.has(row.ref.mapId)) layersStore.removeOverlayByMapId(row.ref.mapId);
    else layersStore.addOverlay(row.ref);
  }

  // While a query is typed the list answers the query, so the spot's maps step
  // aside — they would sit above results they may not match.
  const query = engine.query;
  $: typing = !!$query.trim();

  // The series list answers the same query and facets as the rows below it: a
  // series with no matching sheet steps aside and the rest show "N of M". Only
  // with the rail's shared engine — the mobile drawer's browser owns its own,
  // out of reach here, so there the list keeps its full counts.
  const results = engine.results;
  const selected = engine.selected;
  // The year range narrows this place's list too (owner, 13 Dec: one timeline for both).
  $: placeRows = compact ? placeMaps.filter((m) => passYear(m, $selected)) : placeMaps;
  const { total: engineTotal, results: engineResults } = engine;
  $: allCount = engine.pagination ? $engineTotal.maps : $engineResults.length;
  const mapsReady = engine.mapsReady;
  const seriesCounts = engine.seriesCounts ?? writable<Record<string, number>>({});
  // The phone's Series pane lists every survey: a word typed in Search maps would
  // thin it out with nothing on the pane to say why.
  $: filtering =
    $mapsReady &&
    !(!compact && view === 'series') &&
    (typing || Object.values($selected).some((v) => v?.some(Boolean)));
  $: matchCount = filtering
    ? engine.seriesCounts
      ? new Map(Object.entries($seriesCounts))
      : countBySeries($results)
    : new Map<string, number>();

  function countBySeries(rows: Record<string, any>[]) {
    const out = new Map<string, number>();
    for (const r of rows) if (r.series_key) out.set(r.series_key, (out.get(r.series_key) ?? 0) + 1);
    return out;
  }

  // The rail is 300px: one line per series there, the dates and drafts on hover.

  $: allSeries = loaded ? buildSeriesRows(dbSeries, canSeeDrafts) : [];
  $: visibleSeries = filtering ? allSeries.filter((r) => matchCount.has(r.key)) : allSeries;
  $: seriesOn = new Set(
    $layersStore.overlays.filter((o) => o.ref.kind === 'series').map((o) => o.ref.mapId)
  );

  // The phone draws a survey as one more row of the map list (picture, year,
  // title, a muted line), so the two never look like two designs. `ArchiveMapRows`
  // reads "on" from the layer stack, which holds `series:<key>` ids for these.
  $: seriesAsRows = visibleSeries.map((s) => ({
    id: s.ref.mapId,
    year: s.firstYear ?? null,
    name: s.name,
    thumbnail: null,
    _sub: [s.label, s.note].filter(Boolean).join(' · '),
    _href: s.seriesKey ? `/catalog/series/${encodeURIComponent(s.seriesKey)}` : undefined,
    _hrefTitle: `${$t('All sheets in this survey')}: ${s.name}`,
  }));
  function onSeriesRow(e: CustomEvent<{ map?: { id: string }; mapId?: string }>) {
    const id = e.detail.map?.id ?? e.detail.mapId;
    const row = visibleSeries.find((r) => r.ref.mapId === id);
    if (row) toggleRow(row);
  }
</script>

<div class="ebp" class:is-phone={!compact} bind:this={root}>
  {#if !compact}
    <!-- One tile, one pane: only what the tile named. -->
    {#if view === 'place'}
      {#if placeMaps.length}
        <strong class="title"
          >{placeMaps.length === 1
            ? $t('1 map of this place')
            : $t('{N} maps of this place', { N: placeMaps.length })}</strong
        >
        <ArchiveMapRows phone rows={placeMaps} on:pick on:remove />
      {:else if placeLoading}
        <p class="empty-state">{$t('Loading…')}</p>
      {:else if placeFailed}
        <LoadError
          message={$t('Could not load the maps of this place.')}
          on:retry={() => dispatch('retryPlace')}
        />
      {:else}
        <p class="empty-state">{$t('No maps for this place yet. Open a sheet or move the map.')}</p>
      {/if}
    {:else if view === 'saved'}
      {#if savedStatus === 'failed'}
        <LoadError
          message={$t('Could not load your saved maps.')}
          on:retry={() => dispatch('retrySaved')}
        />
      {:else if savedStatus !== 'ready'}
        <p class="empty-state">{$t('Loading…')}</p>
      {:else if savedMaps.length}
        <strong class="title">{$t('Saved maps')}</strong>
        <ArchiveMapRows phone rows={savedMaps} on:pick on:remove />
      {:else}
        <p class="empty-state">
          {$t('No saved maps yet. Tap the heart on a map to save it.')}
        </p>
      {/if}
    {:else if view === 'series'}
      {#if visibleSeries.length}
        <strong class="title">{$t('{N} series', { N: visibleSeries.length })}</strong>
        <ArchiveMapRows
          phone
          serverOrdered
          rows={seriesAsRows}
          on:pick={onSeriesRow}
          on:remove={onSeriesRow}
        />
      {:else}
        <p class="empty-state">{$t('Loading maps…')}</p>
      {/if}
    {:else if view === 'search'}
      <ArchiveFilters search={engine} searchOnly phone />
      {#if typing}
        <ArchiveBrowser
          sortRows={byYear}
          search={engine}
          showFilters={false}
          showLabels={false}
          phone
          on:pick
          on:remove
        />
      {:else}
        <p class="empty-state">{$t('Type a title, place or year to search the archive.')}</p>
      {/if}
    {:else}
      <ArchiveFilters search={engine} phone />
      <ArchiveBrowser
        sortRows={byYear}
        search={engine}
        showFilters={false}
        showLabels={false}
        phone
        on:pick
        on:remove
      />
    {/if}
  {:else if savedShown}
    <button type="button" class="btn is-sm back" on:click={() => (savedShown = false)}
      >‹ {$t('Browse all')}</button
    >
    {#if savedStatus === 'failed'}
      <LoadError
        message={$t('Could not load your saved maps.')}
        on:retry={() => dispatch('retrySaved')}
      />
    {:else if savedStatus !== 'ready'}
      <p class="empty-state">{$t('Loading…')}</p>
    {:else if savedMaps.length}
      <strong class="title">{$t('Saved maps')}</strong>
      <ArchiveMapRows rows={savedMaps} on:pick on:remove />
    {:else}
      <p class="empty-state">{$t('No saved maps yet. Tap the heart on a map to save it.')}</p>
    {/if}
  {:else}
    {#if signedIn}
      <button type="button" class="btn is-sm saved-entry" on:click={showSaved}>
        <QuickIcon name="heart" size={16} />
        {$t('Saved maps')}
      </button>
    {/if}
    {#if placeShown || (placeMaps.length > 1 && !typing)}
      <!-- Shut in the 300px rail, where the survey list is the main content, until
         the "Find maps here" pill asks for it. -->
      <details class="place" bind:open={placeOpen}>
        <summary>
          <strong class="title">{$t('Maps of this place')}</strong>
          {#if placeMaps.length}<span class="place-count"
              >{placeRows.length === placeMaps.length
                ? placeMaps.length
                : $t('{N} of {M}', { N: placeRows.length, M: placeMaps.length })}</span
            >{/if}
        </summary>
        {#if placeRows.length}
          <ArchiveMapRows rows={placeRows} on:pick on:remove />
        {:else if placeMaps.length}
          <p class="empty-state">{$t('None in these years.')}</p>
        {:else if placeLoading}
          <p class="empty-state">{$t('Loading…')}</p>
        {:else if placeFailed}
          <LoadError
            message={$t('Could not load the maps of this place.')}
            on:retry={() => dispatch('retryPlace')}
          />
        {:else}
          <p class="empty-state">
            {$t('No maps for this place yet. Open a sheet or move the map.')}
          </p>
        {/if}
      </details>
    {/if}

    <!-- Desktop rail: the surveys fold into one row (owner, 13 Dec: they took the panel).
         Open while one is on the map or a search narrows them. -->
    <details
      class="series-fold place"
      class:compact
      open={!compact || filtering || seriesOn.size > 0}
      hidden={!visibleSeries.length}
    >
      <summary>
        <strong class="title">{$t('Series')}</strong>
        <span class="place-count">{visibleSeries.length}</span>
      </summary>
      <ul class="series">
        {#each visibleSeries as s (s.key)}
          {@const on = seriesOn.has(s.ref.mapId)}
          <li>
            <button
              type="button"
              class="series-row"
              class:is-on={on}
              class:compact
              aria-pressed={on}
              title={compact ? `${s.name} — ${s.label}${s.note ? ` · ${s.note}` : ''}` : undefined}
              on:click={() => toggleRow(s)}
            >
              <span class="series-mark" aria-hidden="true">{on ? '✓' : '+'}</span>
              <span class="series-text">
                <span class="series-name">{s.name}</span>
                <span class="series-note"
                  >{compact ? s.note || s.label : `${s.label}${s.note ? ` · ${s.note}` : ''}`}</span
                >
              </span>
              {#if compact}
                <span class="series-count"
                  >{filtering
                    ? $t('{N} of {M}', { N: matchCount.get(s.key) ?? 0, M: s.sheetCount })
                    : s.sheetCount}</span
                >
              {/if}
            </button>
            <!-- Beside the toggle, never inside it: the row is a button that puts
             the survey on the map, and a nested anchor would be invalid markup
             and would swallow that tap. This goes to the survey's coverage
             page, which is where its unheld sheets are — the ones the map
             cannot show, because we do not have them. -->
            {#if s.seriesKey}
              <a
                class="series-info"
                href="/catalog/series/{encodeURIComponent(s.seriesKey)}"
                title={$t('All sheets in this survey')}
                aria-label="{$t('All sheets in this survey')}: {s.name}"
              >
                <span aria-hidden="true">›</span>
              </a>
            {/if}
          </li>
        {/each}
      </ul>
    </details>

    {#if visibleMatches.length && !typing}
      <div class="head">
        <strong class="title">
          {coverageTotal === 1
            ? $t('1 map covers this spot')
            : $t('{N} maps cover this spot', { N: coverageTotal || visibleMatches.length })}
        </strong>
      </div>
      <ArchiveMapRows rows={visibleMatches} on:pick on:remove />
      {#if coveragePage > 1}
        <button
          type="button"
          class="btn is-sm"
          disabled={coverageLoading}
          on:click={() => dispatch('retryCoverage')}>{$t('First page')}</button
        >
      {/if}
      {#if coverageHasNext}<button
          type="button"
          class="btn is-sm"
          disabled={coverageLoading}
          on:click={() => dispatch('nextCoverage')}>{$t('Next')}</button
        >{/if}
    {/if}

    {#if coverageError}<LoadError
        message={$t('Could not load maps covering this spot.')}
        on:retry={() => dispatch('retryCoverage')}
      />{/if}

    <details class="all-fold place" class:compact open>
      <summary>
        <strong class="title">{$t('All maps')}</strong>
        <span class="place-count">{allCount}</span>
      </summary>
      <ArchiveBrowser
        sortRows={byYear}
        search={engine}
        {showFilters}
        showLabels={false}
        on:pick
        on:remove
      />
    </details>
  {/if}
</div>

<style>
  /* Phones list the surveys and the archive in their own panes: no fold there, the heading hides. */
  .series-fold:not(.compact) > summary,
  .all-fold:not(.compact) > summary {
    display: none;
  }
  .series {
    list-style: none;
    margin: 0;
    padding: 0;
    display: flex;
    flex-direction: column;
    gap: 0.3rem;
  }
  .series li {
    display: flex;
    align-items: stretch;
    gap: 0.25rem;
  }
  .series-row {
    /* The toggle takes the row; the link is a fixed tab beside it. */
    flex: 1 1 auto;
    min-width: 0;
    display: flex;
    align-items: center;
    gap: 0.5rem;
    padding: 0.4rem 0.5rem;
    background: var(--sb-card-bg);
    border: 1px solid var(--sb-border);
    border-radius: var(--sb-radius);
    cursor: pointer;
    text-align: left;
    font-family: inherit;
    color: var(--sb-text);
  }
  .series-row:hover {
    background: var(--sb-row-hover);
  }
  .series-row.is-on {
    border-color: var(--sb-accent);
  }
  .series-mark {
    flex: none;
    width: 1.4rem;
    height: 1.4rem;
    display: grid;
    place-items: center;
    border-radius: 50%;
    border: 1px solid var(--sb-border);
    font-size: 0.8rem;
    line-height: 1;
  }
  .series-row.is-on .series-mark {
    background: var(--sb-accent);
    border-color: var(--sb-accent);
    color: var(--color-on-accent);
  }
  .series-text {
    display: flex;
    flex-direction: column;
    min-width: 0;
  }
  .series-name {
    font-size: 0.82rem;
    font-weight: 600;
  }
  .series-note {
    font-size: 0.7rem;
    color: var(--sb-text-muted);
  }
  .series-text {
    flex: 1 1 auto;
  }
  .compact .series-name {
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }
  .series-count {
    flex: none;
    font-size: 0.75rem;
    color: var(--sb-text-muted);
    font-variant-numeric: tabular-nums;
  }
  /* The second line costs a row's height, so it opens only for the row being read. */
  .compact .series-note {
    display: none;
  }
  .compact:hover .series-note,
  .compact:focus-visible .series-note,
  .compact.is-on .series-note {
    display: block;
  }
  .series-info {
    flex: none;
    width: 1.75rem;
    display: grid;
    place-items: center;
    background: var(--sb-card-bg);
    border: 1px solid var(--sb-border);
    border-radius: var(--sb-radius);
    color: var(--sb-text-muted);
    text-decoration: none;
    font-size: 0.9rem;
    line-height: 1;
  }
  .series-info:hover {
    background: var(--sb-row-hover);
    color: var(--sb-text);
  }

  .ebp {
    display: flex;
    flex-direction: column;
    gap: 0.55rem;
    padding: 0.6rem 0.7rem 0.8rem;
    font-family: var(--sb-font-base);
  }
  .place summary {
    display: flex;
    align-items: baseline;
    gap: 0.5rem;
    cursor: pointer;
    padding: 0.2rem 0 0.4rem;
  }
  /* A bare heading does not say it opens; the chevron turns with it. */
  .place summary::after {
    content: '▸';
    margin-left: auto;
    color: var(--sb-text-muted);
  }
  .place[open] summary::after {
    content: '▾';
  }
  .place-count {
    font-size: 0.75rem;
    color: var(--sb-text-muted);
    font-variant-numeric: tabular-nums;
  }
  .saved-entry {
    align-self: flex-start;
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
  }
  .back {
    align-self: flex-start;
  }
  .head {
    display: flex;
    flex-direction: column;
    gap: 0.15rem;
  }
  .title {
    font-family: var(--sb-font-display);
    font-size: var(--text-base);
    font-weight: var(--font-extrabold);
  }
  /* Phone: every section of the pane opens with the same small caption, as the
     quick-actions sheet's groups do, not one big heading and two bare lists. */
  .is-phone .title {
    font-size: var(--text-xs);
    letter-spacing: 0.04em;
    text-transform: uppercase;
    color: var(--color-gray-500);
  }
  /* Phone panes: room between the field, the "+ Filter" chip and the timeline. */
  .is-phone :global(.filters) {
    gap: 0.5rem;
  }
  .is-phone .empty-state {
    margin: 0.2rem 0;
  }
</style>
