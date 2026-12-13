<!--
  ExploreSidebar.svelte — desktop left rail for /explore.

  One filter bar over two tabs (Sept 2026 — it was two stacked cards with a
  draggable splitter and persisted weights):

    ┌ Explore ──────────────────── ⇤ ┐
    │ ⌕ Search maps or places…  ▽ 2    │  one ArchiveFilters (phone's row), shared
    │ ⌖ Find "hue" as a place          │  only while typing; one Nominatim call on click
    │ ▁▂▅▇▅▂▁  1859 – 1976   Clear     │  two-handle timeline
    │ ( All )  ( On the map 3 )        │  .sb-pill strip, as the right rail
    │ …the archive, or the layer stack… │
    └──────────────────────────────────┘

  One field for maps and places (owner, 13 Dec: two search boxes read as the
  same thing). Typing narrows the archive at no cost; the row under it asks the
  place search (Nominatim) only when clicked, and a pick moves the map and
  clears the field. The filter row is the phone's (`phone` on ArchiveFilters):
  a funnel button with a count, and the two-handle timeline.

  The rail owns the search engine so both tabs answer to the same query: the
  All tab hands it to `ArchiveBrowser`, and the On the map tab narrows the layer
  stack to the sheets the query still matches (`filterIds`). With no query and
  no facet chosen, it shows the whole stack.

  Controls moved to the right rail (ExploreRightSidebar) in Sept 2026 — this
  rail is the archive, that one is the sheet on top of the stack. The frame
  both wear (`.sb-rail`, `.sb-rail-filters`, `.sb-rail-tabs`, `.sb-rail-body`)
  and the bar at the crown (`.sb-search`) live in `components/sidebar.css`: the
  two were identical scoped copies until they drifted into two heights.
-->
<script lang="ts">
  import { t } from '$lib/core/i18n';
  import { createEventDispatcher, onMount, onDestroy } from 'svelte';
  import { page } from '$app/stores';
  import { writable } from 'svelte/store';
  import { debounce } from '$lib/core/utils/debounce';
  import type { ViewMode } from '$lib/map/types';
  import type { MapListItem } from '$lib/data/maps/types';
  import type { SeriesRef } from '$lib/map/stores/layersStore';
  import { layersStore } from '$lib/map/stores/layersStore';
  import ArchiveFilters from '$lib/features/shared/ArchiveFilters.svelte';
  import LocationSearch from '$lib/ui/LocationSearch.svelte';
  import { decadeBins } from '$lib/features/shared/catalogFilters';
  import Tabs from '$lib/ui/Tabs.svelte';
  import LayerStackPanel from '$lib/features/shared/LayerStackPanel.svelte';
  import SidebarCard from '$lib/features/shared/SidebarCard.svelte';
  import ExploreBrowsePanel from './ExploreBrowsePanel.svelte';
  import type { LabelHit, CatalogSearchController } from '$lib/features/shared/catalogSearch';
  import { createExplorePickedFilter } from '$lib/features/shared/exploreSearch';
  import type { ResolvedMap } from './spatialLookup';

  const dispatch = createEventDispatcher<{
    toggleCollapse: void;
    pickMap: any;
    pickLabel: LabelHit;
    removeOverlay: { mapId: string };
    zoomToOverlay: { mapId: string; bounds?: [number, number, number, number] };
    inspectMap: { mapId: string; tab: 'info' | 'legend' };
    inspectSeries: { ref: SeriesRef; tab: 'info' | 'legend' };
    nextCoverage: void;
    retryCoverage: void;
    openSaved: void;
    retrySaved: void;
    retryPlace: void;
    toggleVectors: { mapId: string };
    pickLocation: {
      lat: number;
      lng: number;
      label: string;
      zoom?: number;
      bbox?: [number, number, number, number];
    };
  }>();

  export let viewMode: ViewMode = 'overlay';
  export let search: CatalogSearchController;
  export let mapList: MapListItem[] = [];
  /** Map ids whose traced fabric is drawn; owned by the page. */
  export let matches: ResolvedMap[] = [];
  export let coverageTotal = 0;
  export let coverageHasNext = false;
  export let coverageLoading = false;
  export let coverageError = false;
  export let coveragePage = 1;
  /** Sheets of the place on screen, oldest first — the Browse pane's first list. */
  export let placeMaps: MapListItem[] = [];
  export let role: 'user' | 'mod' | 'admin' = 'user';
  /** The stack row in charge, and the sheets wholly off screen: the Layers tab marks and dims them. */
  export let topId: string | null = null;
  export let tracedIds: string[] = [];
  export let offView: string[] = [];
  /** Browse: the place lookup is out; the "Find maps here" pill asks for the list (`placeAsk`). */
  export let placeLoading = false;
  export let placeFailed = false;
  export let placeAsk = false;
  /** Browse: the "Saved maps" entry, for signed-in readers. */
  export let signedIn = false;
  export let savedMaps: MapListItem[] = [];
  export let savedStatus: 'idle' | 'loading' | 'ready' | 'failed' = 'idle';
  /** True while the product tour is pending or open. It sets `tab` itself, per
   *  step, so the auto-switch below must stand aside for it. */
  export let tourActive = false;

  type Tab = 'all' | 'picked';
  const TABS: { key: Tab; label: string }[] = [
    { key: 'all', label: 'All' },
    { key: 'picked', label: 'On the map' },
  ];
  // Labels are translated at render, not at definition: the array is a const
  // and the locale can change under it.
  $: localisedTabs = TABS.map((row) => ({ ...row, label: $t(row.label) }));
  /** Which tab is showing. Bound by the page so the product tour can point at
   *  the pane its step describes. */
  export let tab: Tab = 'all';

  /** Picked carries the size of the stack; a count reads better on the tab than
   *  in the pane, because it is the reason to go there. */
  $: tabsWithCount = localisedTabs.map((row) =>
    row.key === 'picked' && stackedMapIds.length
      ? { ...row, label: `${row.label} ${stackedMapIds.length}` }
      : row
  );

  /**
   * Arriving with sheets already on the map — a share link's `?map=`, or the
   * stack `layersStore` restored from localStorage — should land on them, not
   * on the archive. The stack does not exist yet when this mounts (the page
   * resolves `?map=` asynchronously), so this waits for the first non-empty
   * reading rather than checking once in `onMount`.
   *
   * Three things must not trigger it:
   *
   *   - the reader adding a sheet themselves. The rows are tap-to-add /
   *     tap-again-to-remove, so switching away would pull the list out from
   *     under the second tap;
   *   - the tour, which drives `tab` from the page through its own steps and
   *     owns it outright while running. That is what `tourActive` is for: the
   *     two assignments raced and made `tests/smoke.spec.ts:125` flap, passing
   *     or failing on whichever landed last;
   *   - anything at all after the first switch;
   *   - a `?series=` link. The browse panel is what applies it, so it has to
   *     mount, and a reader who already has a stack would otherwise land on
   *     Picked and never run it.
   */
  let tabSettled = $page.url.searchParams.has('series');
  function chooseTab(next: Tab) {
    tabSettled = true;
    tab = next;
  }
  function pickMap(detail: unknown) {
    tabSettled = true;
    dispatch('pickMap', detail);
  }

  // Only maps that can be laid on the world — the viewer can overlay nothing
  // else. `requireGeoref` therefore lives here rather than on the browser.
  const { query, selected } = search;
  $: typed = $query.trim();
  /** The rail's "Maps of this place" section is open: the timeline draws that place's years. */
  let placeOpen = false;
  $: placeBins = decadeBins(placeMaps);
  let placeAsked = '';
  function pickPlace(
    e: CustomEvent<{
      lat: number;
      lng: number;
      label: string;
      bbox?: [number, number, number, number];
    }>
  ) {
    placeAsked = '';
    query.set('');
    dispatch('pickLocation', e.detail);
  }
  const seriesCounts = search.seriesCounts ?? writable<Record<string, number>>({});
  const picked = createExplorePickedFilter();
  const { ids: pickedFilterIds } = picked;
  const schedulePicked = debounce((signature: string) => {
    const [query, filters, ids] = JSON.parse(signature);
    void picked.update(query, filters, ids);
  }, 150);
  onMount(() => search.start());
  onDestroy(() => {
    picked.destroy();
    schedulePicked.cancel();
  });

  $: filterActive =
    !!$query.trim() ||
    ($selected.area?.length ?? 0) > 0 ||
    ($selected.type?.length ?? 0) > 0 ||
    Object.values($selected).some((values) => values.some(Boolean));

  $: stackedMapIds = $layersStore.overlays.map((o) => o.ref.mapId);
  $: pickedMapIds = $layersStore.overlays
    .filter((o) => o.ref.kind === 'historical')
    .map((o) => o.ref.mapId);
  // "On the map": the timeline draws the stacked sheets' years (owner, 13 Dec), as
  // "Maps of this place" draws that place's. Years come from the rows already held.
  $: stackBins = decadeBins(
    pickedMapIds
      .map((id) => mapList.find((m) => m.id === id) ?? placeMaps.find((m) => m.id === id))
      .filter((m): m is MapListItem => !!m)
  );
  $: pickedSignature = JSON.stringify([$query, $selected, [...pickedMapIds].sort()]);
  $: schedulePicked(pickedSignature);

  // Deliberately does not read `tab`, so assigning it cannot re-trigger this.
  $: if (!tabSettled && !tourActive && stackedMapIds.length) {
    tabSettled = true;
    tab = 'picked';
  }
</script>

<aside class="sb-rail">
  <div class="sb-bar">
    <span class="sb-bar-title">Explore</span>
    <button
      type="button"
      class="sb-btn is-icon is-ghost"
      on:click={() => dispatch('toggleCollapse')}
      aria-label="Collapse panel"
      title="Hide panel"
    >
      <svg
        width="14"
        height="14"
        viewBox="0 0 24 24"
        fill="none"
        stroke="currentColor"
        stroke-width="2"
        stroke-linecap="round"
      >
        <path d="M15 3H5a2 2 0 00-2 2v14a2 2 0 002 2h10" /><path d="M19 8l-4 4 4 4" />
      </svg>
    </button>
  </div>

  <div class="sb-rail-filters">
    <!-- One field for maps and places (owner, 13 Dec: two search boxes confused).
         Typing filters the archive, free; a place is looked up (Nominatim) only
         when the reader asks, by the row under the field. -->
    <ArchiveFilters
      {search}
      phone
      placeholder={$t('Search maps or places…')}
      bins={tab === 'picked' ? stackBins : placeOpen && placeMaps.length ? placeBins : null}
    />
    {#if typed}
      {#if placeAsked === typed}
        <LocationSearch query={placeAsked} on:pickLocation={pickPlace} />
      {:else}
        <button type="button" class="place-ask" on:click={() => (placeAsked = typed)}>
          <svg
            viewBox="0 0 24 24"
            width="15"
            height="15"
            fill="none"
            stroke="currentColor"
            stroke-width="2"
            stroke-linecap="round"
            stroke-linejoin="round"
            aria-hidden="true"
            ><path d="M12 21s-7-6.1-7-11a7 7 0 0 1 14 0c0 4.9-7 11-7 11z" /><circle
              cx="12"
              cy="10"
              r="2.5"
            /></svg
          >
          <span>{$t('Find “{Q}” as a place', { Q: typed })}</span>
        </button>
      {/if}
    {/if}
  </div>

  <div class="sb-rail-tabs">
    <Tabs
      tone="rail"
      label="Archive panes"
      tabs={tabsWithCount}
      active={tab}
      on:change={(e) => chooseTab(e.detail.key as Tab)}
    />
  </div>

  <div class="sb-rail-body" data-tour={tab === 'all' ? 'browse' : 'layers'}>
    <SidebarCard grow={1} flush={true}>
      {#if tab === 'all'}
        <ExploreBrowsePanel
          {matches}
          {role}
          {search}
          {coverageTotal}
          {coverageHasNext}
          {coverageLoading}
          {coverageError}
          {coveragePage}
          {placeMaps}
          bind:placeOpen
          {placeLoading}
          {placeFailed}
          {placeAsk}
          {signedIn}
          {savedMaps}
          {savedStatus}
          on:openSaved
          on:retrySaved
          on:retryPlace
          on:nextCoverage
          on:retryCoverage
          on:pick={(e) => pickMap(e.detail)}
          on:pickLabel={(e) => dispatch('pickLabel', e.detail)}
          on:remove={(e) => dispatch('removeOverlay', e.detail)}
        />
      {:else}
        <LayerStackPanel
          explore
          {tracedIds}
          on:toggleVectors
          inspectionInRail={true}
          {topId}
          {offView}
          {viewMode}
          {mapList}
          filterIds={$pickedFilterIds}
          searchQuery={filterActive ? $query : ''}
          searchFilters={filterActive ? $selected : null}
          matchingSeriesCounts={filterActive ? $seriesCounts : null}
          on:zoomToOverlay={(e) => dispatch('zoomToOverlay', e.detail)}
          on:inspectMap
          on:inspectSeries
        />
      {/if}
    </SidebarCard>
  </div>
</aside>

<style>
  .place-ask {
    display: flex;
    align-items: center;
    gap: 0.4rem;
    width: 100%;
    min-height: 36px;
    padding: 0 0.6rem;
    background: transparent;
    color: var(--sb-text);
    border: var(--border-thin);
    border-radius: var(--radius-sm, 8px);
    font: inherit;
    font-size: 0.85rem;
    text-align: left;
    cursor: pointer;
  }
  .place-ask:hover {
    background: var(--sb-row-hover);
  }
  .place-ask span {
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }
</style>
