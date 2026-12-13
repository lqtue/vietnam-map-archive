<!--
  ExploreRightSidebar.svelte — desktop right rail for /explore.

  Mirrors ExploreSidebar's frame, and not by copy: `.sb-rail` + `is-right`,
  `.sb-rail-tabs` and `.sb-rail-body` live in `components/sidebar.css`. Crown, a
  .sb-pill tab strip, one card that swaps its body. Left rail is the archive;
  this one is the sheet on top of the stack.

    ┌ This sheet ─────────────────── ⇥ ┐
    │ ( Info ) ( Legend ) ( Control )  │  one tab strip
    │ …metadata, legend rows, controls…│
    └──────────────────────────────────┘

  Everything here is about the sheet on top. The place search is not, so it
  sits at the top of the left rail (ExploreSidebar), and "Your location" is the
  round button under Share on the map. The Control tab carries neither
  (`showSearch={false}`), except that it lists "GPS on" while tracking is on,
  as the way to stop it.

  Info drops the Traced / Studio / Share strip (owner, 13 Dec; `actions={false}`
  on SheetInfoPanel): Share is the map button, and the list holds a "Sheet page"
  row. Control is flat: Display and Base rows of pills, no third level of tabs.

  `embedded` is the phone's drawer. There the quick-actions sheet is the way in
  and its back row the only header, so this rail drops its own: no title bar or
  collapse button, no crown (search and My location: the Find a place pane and
  the round locate button carry them), no tab strip. One pane at a time:
  `tab` picks Info, Legend, Control (`controlPart` narrows it to the Basemap or
  the View mode) or `place`, which is the place search alone.
-->
<script lang="ts">
  import { t } from '$lib/core/i18n';
  import { createEventDispatcher } from 'svelte';
  import type { SeriesRef } from '$lib/map/stores/layersStore';
  import type { ViewMode } from '$lib/map/types';
  import type { MapListItem } from '$lib/data/maps/types';
  import LayerControlsPanel from '$lib/features/shared/LayerControlsPanel.svelte';
  import SidebarCard from '$lib/features/shared/SidebarCard.svelte';
  import SheetInfoPanel from '$lib/features/shared/SheetInfoPanel.svelte';
  import SheetLegendPanel from '$lib/features/shared/SheetLegendPanel.svelte';
  import PlaceSearchBar from '$lib/features/shared/PlaceSearchBar.svelte';
  import Tabs from '$lib/ui/Tabs.svelte';

  const dispatch = createEventDispatcher<{
    toggleCollapse: void;
    nextSeriesPage: void;
    previousSeriesPage: void;
    retrySeriesPage: void;
    addSheet: { mapId: string };
    changeViewMode: { mode: ViewMode };
    pickLocation: {
      lat: number;
      lng: number;
      label: string;
      zoom?: number;
      bbox?: [number, number, number, number];
    };
    toggleGps: void;
    toggleLegendPoints: void;
    clearFocus: void;
    clearPlace: void;
    toggleVectors: { mapId: string };
    inspectMap: { mapId: string; tab: 'info' | 'legend' };
  }>();

  export let viewMode: ViewMode = 'overlay';
  export let gpsActive = false;
  /** Top overlay's map id — what Legend and Info describe. */
  export let mapId: string | null = null;
  /** Same map, resolved against the loaded list, for the Info tab. */
  export let map: MapListItem | null = null;
  /** The sheet's legend and its partners' (two halves of one plan), each with whether it is drawn. */
  export let legendSheets: { id: string; name: string; onMap: boolean }[] = [];
  export let showLegendPoints = false;
  /** Whether the top sheet's traced fabric is drawn — owned by the page. */
  export let vectorsOn = false;
  /** A searched place is marked on the map: the search field offers to clear it. */
  export let placeMarked = false;

  type Tab = 'info' | 'legend' | 'control' | 'place';
  const TABS: { key: Tab; label: string }[] = [
    { key: 'info', label: 'Info' },
    { key: 'legend', label: 'Legend' },
    { key: 'control', label: 'Control' },
  ];
  export let tab: Tab = 'info';
  /** Phone only: which control the Control pane shows. */
  export let controlPart: 'all' | 'base' | 'display' = 'all';
  // `place` is a phone pane; a window widened past 900px falls back to Info.
  $: view = tab === 'place' && !embedded ? 'info' : tab;
  $: phonePlace = embedded && view === 'place';
  export let series: SeriesRef | null = null;
  export let seriesMaps: MapListItem[] = [];
  export let seriesLoading = false;
  export let seriesTotal: number | null = null;
  export let seriesPage = 1;
  export let seriesHasNext = false;
  export let seriesError = '';
  export let embedded = false;

  /**
   * The row the reader last flew to — the list's half of the map's pulse.
   * Bound by the page so Escape can clear both at once.
   */
  export let selectedN: number | null = null;
  /** A pair's halves number their entries from 1 each, so each keeps its own open row;
   *  one shared number would open both editors, and either's reload would close the other. */
  let pairSelected: Record<string, number | null> = {};
  $: if (legendSheets.length > 1)
    selectedN = Object.values(pairSelected).find((n) => n != null) ?? null;
  // The page clears `selectedN` on Escape; a function call keeps this out of the cycle above.
  const dropPairSelection = (n: number | null) => {
    if (n === null) pairSelected = {};
  };
  $: dropPairSelection(selectedN);
</script>

<aside class="sb-rail is-right" data-tour="controls" class:embedded>
  {#if !embedded}
    <div class="sb-bar">
      <span class="sb-bar-title">{series ? 'This series' : $t('This sheet')}</span>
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
          <path d="M9 3h10a2 2 0 012 2v14a2 2 0 01-2 2H9" /><path d="M5 8l4 4-4 4" />
        </svg>
      </button>
    </div>
  {/if}

  {#if phonePlace}
    <div class="sb-rail-filters">
      <PlaceSearchBar
        marked={placeMarked}
        on:pickLocation={(e) => dispatch('pickLocation', e.detail)}
        on:clearPlace={() => dispatch('clearPlace')}
      />
    </div>
  {:else}
    {#if series}
      <div class="series-summary">
        <strong>{series.name}</strong>
        <p>
          {seriesLoading
            ? 'Loading sheets…'
            : `${seriesTotal ?? seriesMaps.length} displayable sheets`}
        </p>
        <label
          >Inspect a sheet
          <select
            disabled={seriesLoading}
            value={mapId ?? ''}
            on:change={(event) =>
              dispatch('inspectMap', {
                mapId: event.currentTarget.value,
                tab: tab === 'legend' ? 'legend' : 'info',
              })}
          >
            <option value="" disabled>Choose a sheet…</option>
            {#each seriesMaps as sheet (sheet.id)}<option value={sheet.id}>{sheet.name}</option
              >{/each}
          </select>
        </label>
        {#if seriesError}<p role="status">
            {seriesError}
            <button type="button" class="sb-btn is-sm" on:click={() => dispatch('retrySeriesPage')}
              >Retry</button
            >
          </p>{/if}
        {#if seriesPage > 1 || seriesHasNext}
          <nav aria-label="Series inspection pages">
            <button
              type="button"
              class="sb-btn is-sm"
              disabled={seriesLoading || seriesPage <= 1}
              on:click={() => dispatch('previousSeriesPage')}>Previous</button
            >
            <span>Page {seriesPage}</span>
            <button
              type="button"
              class="sb-btn is-sm"
              disabled={seriesLoading || !seriesHasNext}
              on:click={() => dispatch('nextSeriesPage')}>Next</button
            >
          </nav>
        {/if}
        <p>Info and legends belong to individual sheets.</p>
      </div>
    {/if}
    {#if !embedded}
      <div class="sb-rail-tabs">
        <Tabs
          tone="rail"
          label="Sheet panes"
          tabs={TABS}
          active={view}
          on:change={(e) => (tab = e.detail.key as Tab)}
        />
      </div>
    {/if}

    <div class="sb-rail-body">
      <SidebarCard grow={1} flush={true} padded={view !== 'control'}>
        {#if view === 'info'}
          <SheetInfoPanel
            {mapId}
            {map}
            {vectorsOn}
            phone={embedded}
            actions={false}
            on:toggleVectors={(e) => dispatch('toggleVectors', e.detail)}
          />
        {:else if view === 'legend'}
          {#if legendSheets.length < 2}
            <SheetLegendPanel
              {mapId}
              {showLegendPoints}
              bind:selectedN
              on:toggleLegendPoints={() => dispatch('toggleLegendPoints')}
              on:pickLocation={(e) => dispatch('pickLocation', e.detail)}
              on:clearFocus={() => dispatch('clearFocus')}
            />
          {:else}
            {#each legendSheets as sheet (sheet.id)}
              <details class="pair-sheet" open>
                <summary>{sheet.name}</summary>
                {#if !sheet.onMap}
                  <button
                    type="button"
                    class="sb-btn is-sm is-block"
                    on:click={() => dispatch('addSheet', { mapId: sheet.id })}
                    >Show this sheet on the map</button
                  >
                {/if}
                <SheetLegendPanel
                  mapId={sheet.id}
                  {showLegendPoints}
                  bind:selectedN={pairSelected[sheet.id]}
                  on:toggleLegendPoints={() => dispatch('toggleLegendPoints')}
                  on:pickLocation={(e) => dispatch('pickLocation', e.detail)}
                  on:clearFocus={() => dispatch('clearFocus')}
                />
              </details>
            {/each}
          {/if}
        {:else}
          <!-- No place search here (the left rail has it). GPS only while it is on, to stop it
             (desktop); the phone's Control pane never lists it.
             `legendPointsAvailable={false}`: the Legend tab carries that
             toggle, beside the list it switches on. -->
          <LayerControlsPanel
            {viewMode}
            {gpsActive}
            showSearch={false}
            showGps={!embedded && gpsActive}
            legendPointsAvailable={false}
            showDisplay={!embedded || controlPart !== 'base'}
            showBase={!embedded || controlPart !== 'display'}
            on:changeViewMode={(e) => dispatch('changeViewMode', e.detail)}
            on:pickLocation={(e) => dispatch('pickLocation', e.detail)}
            on:toggleGps={() => dispatch('toggleGps')}
          />
        {/if}
      </SidebarCard>
    </div>
  {/if}
</aside>

<style>
  .pair-sheet summary {
    margin: 0.6rem 0 0.3rem;
    font-size: 0.8rem;
    font-weight: 700;
    cursor: pointer;
  }
  .series-summary {
    padding: 0.75rem;
    border-bottom: var(--sb-border);
  }
  .series-summary p {
    margin: 0.4rem 0;
    font-size: 0.75rem;
    color: var(--sb-text-meta);
  }
  .series-summary label {
    display: grid;
    gap: 0.3rem;
  }
  .series-summary select {
    width: 100%;
    min-width: 0;
    background: var(--sb-bg);
    color: var(--sb-text);
    border: var(--sb-border);
  }
  /* The phone drawer is the card, not a rail: no ink edge down its left side. */
  .embedded {
    width: 100%;
    height: auto;
    border-left: 0;
  }
  /* The field draws its own × beside the native one; one is enough. :global because the
     input lives in PlaceSearchBar and this is the only caller that wants it off. */
  .embedded :global(.sb-search-input::-webkit-search-cancel-button) {
    display: none;
  }
</style>
