<script lang="ts">
  import { t } from '$lib/core/i18n';
  import { createEventDispatcher, onDestroy } from 'svelte';
  import { get } from 'svelte/store';
  import { getShellContext } from '$lib/map/shell/context';
  import { flip } from 'svelte/animate';
  import { createLayerFocus } from '$lib/map/shell/layerFocus';
  import { citeBoxAvailable, requestCiteBox } from '$lib/map/stores/citeBoxStore';
  import LayerInspector from './LayerInspector.svelte';
  import LayerActionsMenu from './LayerActionsMenu.svelte';
  import SeriesLayerFolder from './SeriesLayerFolder.svelte';
  import type { SeriesRef, OverlayRef } from '$lib/map/stores/layersStore';
  import { layersStore } from '$lib/map/stores/layersStore';
  import type { ViewMode } from '$lib/map/types';
  import type { MapListItem } from '$lib/data/maps/types';
  import type { Selected } from './catalogFilters';
  import { displayName } from '$lib/core/utils/displayName';
  import { mapRef } from '$lib/core/utils/mapSlug';

  export let inspectionInRail = false;
  /** The phone's Layers pane: no how-to line (the rows say it) and its empty state names the tiles, not tabs. */
  export let phone = false;
  /** Explore (desktop too): short names, the row in charge marked, off-screen rows dimmed,
   *  tap a lower row's name to put it on top. The opacity slider stays: a mouse can drag it. */
  export let explore = false;
  /** Desktop /explore: sheets whose traced footprints are on. Null hides the menu entries. */
  export let tracedIds: string[] | null = null;
  /** The stack row in charge of the year bar and the droplet, marked in the list. */
  export let topId: string | null = null;
  /** Map ids wholly off screen; their rows dim and one link clears them. */
  export let offView: string[] = [];
  let draggedId: string | null = null;
  let announcement = '';
  let droppedId: string | null = null;
  let dropTimer: ReturnType<typeof setTimeout>;
  let inspection: {
    mapId: string | null;
    series: SeriesRef | null;
    tab: 'info' | 'legend';
  } | null = null;
  export let viewMode: ViewMode = 'overlay';
  /** Catalog list used to enrich rows with year. */
  export let mapList: MapListItem[] = [];
  /** When set, only layers for these map ids are listed — /explore's left rail
   *  passes the sheets its shared search bar still matches. Null (the default)
   *  is the whole stack. Same name and meaning as `ArchiveBrowser.filterIds`. */
  export let filterIds: string[] | null = null;
  export let searchQuery = '';
  export let searchFilters: Selected | null = null;
  export let matchingSeriesCounts: Record<string, number> | null = null;

  const { map: shellMap } = getShellContext();
  const layerFocus = createLayerFocus(
    () => get(shellMap),
    () => mapList
  );
  onDestroy(() => {
    layerFocus.destroy();
    clearTimeout(dropTimer);
  });

  // A raster archive has no catalogue row to look its extent up in, so it
  // carries its own bounds and hands them over with the request.
  const dispatch = createEventDispatcher<{
    zoomToOverlay: { mapId: string; bounds?: [number, number, number, number] };
    inspectMap: { mapId: string; tab: 'info' | 'legend' };
    inspectSeries: { ref: SeriesRef; tab: 'info' | 'legend' };
    toggleVectors: { mapId: string };
  }>();

  $: state = $layersStore;
  $: isSideBySide = viewMode === 'dual';

  // Stack indices are retained for the two pane badges.
  $: shown = filterIds ? new Set(filterIds) : null;
  function matchesFilter(
    ref: OverlayRef,
    matchingIds: Set<string> | null,
    maps: MapListItem[],
    matchingSeriesCounts: Record<string, number> | null
  ) {
    if (ref.kind === 'series' && matchingSeriesCounts !== null)
      return ref.parts.some((part) => (matchingSeriesCounts?.[part.seriesKey ?? ref.key] ?? 0) > 0);
    if (!matchingIds || matchingIds.has(ref.mapId)) return true;
    if (ref.kind !== 'series') return false;
    return maps.some(
      (map) =>
        matchingIds.has(map.id) &&
        ref.parts.some((part) =>
          map.series_key
            ? map.series_key === (part.seriesKey ?? ref.key)
            : map.collection === part.collection
        )
    );
  }
  // Split holds exactly two sheets: the list shows those two, left or upper first.
  $: rows = state.overlays
    .map((o, i) => ({ o, i }))
    .filter(
      ({ o, i }) =>
        (!isSideBySide || i < 2) && matchesFilter(o.ref, shown, mapList, matchingSeriesCounts)
    );
  $: sideLabels = phone ? [$t('Upper'), $t('Lower')] : [$t('Left'), $t('Right')];

  $: yearByMapId = (() => {
    const m = new Map<string, number | string>();
    for (const item of mapList) if (item?.id && item.year != null) m.set(item.id, item.year);
    return m;
  })();

  // Phone rows carry the short name, as the year bar does.
  $: lean = phone || explore;
  function studioHrefOf(mapId: string) {
    const item = mapList.find((m) => m.id === mapId);
    return `/explore?mode=studio&map=${mapRef({ id: mapId, slug: item?.slug ?? null })}`;
  }
  $: nameByMapId = new Map(mapList.filter((m) => m?.id).map((m) => [m.id, displayName(m)]));
  $: offSet = new Set(offView);
  $: offLayers = lean ? state.overlays.filter((o) => offSet.has(o.ref.mapId)) : [];
  /** Tapping a row puts that sheet in charge (top, shown); off screen, it also goes there. */
  function bringToTop(id: string, mapId: string, i: number) {
    if (i > 0) layersStore.reorderOverlay(i, 0);
    layersStore.setVisible(id, true);
    if (offSet.has(mapId)) layerFocus.focus({ mapId });
  }
  function seriesCount(ref: SeriesRef) {
    return matchingSeriesCounts === null
      ? null
      : [...new Set(ref.parts.map((part) => part.seriesKey ?? ref.key))].reduce(
          (sum, key) => sum + (matchingSeriesCounts?.[key] ?? 0),
          0
        );
  }

  function moveLayer(id: string, targetId: string) {
    const from = state.overlays.findIndex((layer) => layer.id === id);
    const to = state.overlays.findIndex((layer) => layer.id === targetId);
    if (from < 0 || to < 0 || from === to) return;
    const name = state.overlays[from].ref.name ?? 'Layer';
    layersStore.reorderOverlay(from, to);
    droppedId = id;
    clearTimeout(dropTimer);
    dropTimer = setTimeout(() => {
      droppedId = null;
    }, 1000);
    announcement = `${name} moved to position ${to + 1} of ${state.overlays.length}.`;
  }
  /** Split: the two sheets change sides. The address follows the stack (ExplorePage writes it). */
  function swapSides() {
    if (state.overlays.length < 2) return;
    layersStore.reorderOverlay(1, 0);
  }
  function reorderOneStep(id: string, direction: -1 | 1) {
    const index = state.overlays.findIndex((layer) => layer.id === id);
    const target = state.overlays[index + direction];
    if (target) moveLayer(id, target.id);
  }

  function inspect(ref: OverlayRef, tab: 'info' | 'legend') {
    if (!inspectionInRail) {
      inspection = {
        mapId: ref.kind === 'historical' ? ref.mapId : null,
        series: ref.kind === 'series' ? ref : null,
        tab,
      };
      return;
    }
    if (ref.kind === 'series') dispatch('inspectSeries', { ref, tab });
    else dispatch('inspectMap', { mapId: ref.mapId, tab });
  }
</script>

<div class="lsp">
  <span class="lsp-announcement" aria-live="polite" aria-atomic="true">{announcement}</span>
  <!-- Explore, like the phone, has no how-to line: reordering is in the ⋯ menu and dragging still works. -->
  {#if state.overlays.length > 0 && !phone && !explore}
    <div class="lsp-sub">
      {$t('Hold and drag the three dots to reorder · tap for layer actions')}
    </div>
  {/if}

  {#if isSideBySide && state.overlays.length >= 2}
    <button
      type="button"
      class="btn is-sm is-ghost lsp-swap"
      aria-label={$t('Swap sides')}
      title={$t('Swap sides')}
      on:click={swapSides}><span aria-hidden="true">⇄</span> {$t('Swap')}</button
    >
  {/if}

  {#if state.overlays.length === 0 && phone}
    <div class="sb-empty">{$t('Nothing stacked yet. Pick a map under Find maps.')}</div>
  {:else if state.overlays.length === 0 && explore}
    <div class="sb-empty">{$t('Nothing stacked yet. Pick a map under All.')}</div>
  {:else if state.overlays.length === 0}
    <div class="sb-empty">
      Nothing stacked yet. Open <strong>Browse</strong> and tap <strong>+</strong> on a map to add it.
    </div>
  {:else if rows.length === 0}
    <div class="sb-empty">{$t('No stacked map matches those filters.')}</div>
  {:else}
    <ul class="lsp-list">
      {#each rows as { o, i } (o.id)}
        <li
          class="lsp-row"
          class:is-hidden={!o.visible}
          class:is-dragging={draggedId === o.id}
          class:is-dropped={droppedId === o.id}
          class:is-top={lean && o.id === topId}
          class:is-off={lean && offSet.has(o.ref.mapId)}
          animate:flip={{ duration: droppedId === o.id ? 0 : 160 }}
          data-layer-id={o.id}
        >
          <div class="lsp-body">
            <div class="lsp-top" data-layer-heading>
              {#if isSideBySide && (i === 0 || i === 1)}
                <span
                  class="badge-chip is-sm lsp-pane"
                  class:chip-blue={i === 0}
                  class:chip-orange={i === 1}>{sideLabels[i]}</span
                >
              {/if}
              {#if yearByMapId.get(o.ref.mapId) != null}
                <span class="lsp-year">{yearByMapId.get(o.ref.mapId)}</span>
              {/if}
              {#if lean && o.ref.kind === 'historical' && o.id !== topId && !isSideBySide}
                <button
                  type="button"
                  class="lsp-name is-raise"
                  on:click={() => bringToTop(o.id, o.ref.mapId, i)}
                  title={$t('Put on top')}
                  >{nameByMapId.get(o.ref.mapId) ?? o.ref.name ?? o.ref.mapId.slice(0, 8)}</button
                >
              {:else}
                <button
                  type="button"
                  class="lsp-name"
                  on:click={() =>
                    layerFocus.focus({
                      mapId: o.ref.mapId,
                      bounds: o.ref.kind === 'historical' ? undefined : o.ref.bounds,
                    })}
                  title="Zoom to {o.ref.name ?? 'this layer'}"
                  >{(lean && nameByMapId.get(o.ref.mapId)) ||
                    o.ref.name ||
                    o.ref.mapId.slice(0, 8)}</button
                >
              {/if}

              <button
                type="button"
                class="sb-btn is-icon lsp-eye"
                class:is-on={o.visible}
                on:click={() => layersStore.setVisible(o.id, !o.visible)}
                aria-label={o.visible ? 'Hide layer' : 'Show layer'}
                aria-pressed={o.visible}
                title={o.visible ? 'Hide this layer' : 'Show this layer'}
              >
                <!-- A real eye, not a glyph: ◉/◌ said nothing, and a tooltip
                     is no help on a touch screen. -->
                <svg
                  viewBox="0 0 24 24"
                  width="15"
                  height="15"
                  fill="none"
                  stroke="currentColor"
                  stroke-width="2"
                  stroke-linecap="round"
                  aria-hidden="true"
                >
                  <path
                    d="M1.5 12S5.2 5.5 12 5.5 22.5 12 22.5 12 18.8 18.5 12 18.5 1.5 12 1.5 12z"
                  />
                  <circle cx="12" cy="12" r="3" />
                  {#if !o.visible}
                    <path d="M3 21 21 3" />
                  {/if}
                </svg>
              </button>

              <LayerActionsMenu
                name={o.ref.name ?? 'layer'}
                drag={isSideBySide
                  ? null
                  : { id: o.id, onDrag: (id) => (draggedId = id), onMove: moveLayer }}
                on:reorder={(event) => reorderOneStep(o.id, event.detail.direction)}
                removable
                canUp={!isSideBySide && i > 0}
                canDown={!isSideBySide && i < state.overlays.length - 1}
                traced={tracedIds && o.ref.kind === 'historical'
                  ? tracedIds.includes(o.ref.mapId)
                  : null}
                studioHref={tracedIds && o.ref.kind === 'historical'
                  ? studioHrefOf(o.ref.mapId)
                  : null}
                on:traced={() =>
                  o.ref.kind === 'historical' && dispatch('toggleVectors', { mapId: o.ref.mapId })}
                on:zoom={() =>
                  layerFocus.focus({
                    mapId: o.ref.mapId,
                    bounds: o.ref.kind === 'series' ? o.ref.bounds : undefined,
                  })}
                on:info={() => inspect(o.ref, 'info')}
                on:legend={() => inspect(o.ref, 'legend')}
                cite={$citeBoxAvailable && o.ref.kind === 'historical'}
                on:cite={() => requestCiteBox(o.ref.mapId)}
                on:remove={() => layersStore.removeOverlay(o.id)}
              />
            </div>

            {#if !phone && !isSideBySide}<div class="lsp-bottom">
                <input
                  class="lsp-range"
                  type="range"
                  min="0"
                  max="1"
                  step="0.05"
                  value={o.opacity}
                  aria-label={$t('Opacity')}
                  on:input={(e) => layersStore.setOpacity(o.id, Number(e.currentTarget.value))}
                />
                <span class="lsp-pct">{Math.round(o.opacity * 100)}%</span>
              </div>{/if}
            {#if o.ref.kind === 'series'}
              {#key JSON.stringify([o.ref, searchQuery, searchFilters, filterIds])}
                <SeriesLayerFolder
                  ref={o.ref}
                  {mapList}
                  {filterIds}
                  {searchQuery}
                  {searchFilters}
                  matchingCount={seriesCount(o.ref)}
                  on:zoomToOverlay={(event) => void layerFocus.focus(event.detail)}
                  on:inspectMap={(event) =>
                    inspect(
                      { kind: 'historical', mapId: event.detail.mapId, allmapsId: '' },
                      event.detail.tab
                    )}
                />
              {/key}
            {/if}
          </div>
        </li>
      {/each}
    </ul>
    {#if offLayers.length}
      <button
        type="button"
        class="lsp-clear-off"
        on:click={() => offLayers.forEach((o) => layersStore.removeOverlay(o.id))}
        >{$t('Remove maps not in view')}</button
      >
    {/if}
  {/if}
  {#if inspection}
    <button type="button" class="sb-btn is-sm" on:click={() => (inspection = null)}
      >Close details</button
    >
    {#key `${inspection.mapId ?? inspection.series?.mapId}:${inspection.tab}`}
      <LayerInspector
        mapId={inspection.mapId}
        series={inspection.series}
        tab={inspection.tab}
        {mapList}
      />
    {/key}
  {/if}
</div>

<style>
  .lsp-announcement {
    position: absolute;
    width: 1px;
    height: 1px;
    overflow: hidden;
    clip-path: inset(50%);
    white-space: nowrap;
  }
  .lsp-row.is-dragging {
    visibility: hidden;
  }
  .lsp-row.is-dropped {
    outline: 2px solid var(--sb-accent);
  }

  .lsp {
    display: flex;
    flex-direction: column;
    padding: 0.5rem 0.6rem 0.6rem;
    font-family: var(--sb-font-base);
  }
  .lsp-sub {
    font-size: 0.66rem;
    font-weight: var(--font-medium);
    color: var(--sb-text-muted);
    margin: 0 0 0.4rem;
  }
  .lsp-swap {
    align-self: flex-end;
    margin: 0.25rem 0.75rem 0 auto;
    display: block;
  }

  .lsp-list {
    list-style: none;
    margin: 0;
    padding: 0;
    display: flex;
    flex-direction: column;
    gap: 0.5rem;
  }

  .lsp-row {
    display: flex;
    align-items: stretch;
    gap: 0.5rem;
    padding: 0.5rem;
    background: var(--sb-bg);
    border: var(--border-hair);
    border-radius: var(--radius-sm);
  }
  /* A hidden layer keeps its name, slider and % — the row is still the
     control, so it dims rather than disappearing. */
  .lsp-row.is-hidden .lsp-body {
    opacity: 0.45;
  }
  /* The row in charge gets a bar on its left edge, nothing more. */
  .lsp-row.is-top {
    border-left: 4px solid var(--sb-accent);
  }
  /* A sheet wholly off screen dims; tapping its name brings it back. */
  .lsp-row.is-off .lsp-body {
    opacity: 0.5;
  }
  .lsp-name.is-raise {
    cursor: pointer;
  }
  .lsp-clear-off {
    align-self: flex-start;
    margin-top: 0.6rem;
    padding: 0.4rem 0;
    background: none;
    border: none;
    color: var(--sb-accent);
    font: inherit;
    font-size: var(--text-sm);
    text-decoration: underline;
    cursor: pointer;
  }

  .lsp-body {
    flex: 1;
    min-width: 0;
    display: flex;
    flex-direction: column;
    gap: 0.3rem;
  }
  .lsp-top {
    display: flex;
    align-items: center;
    gap: 0.4rem;
    min-width: 0;
  }
  /* The zoom target is the name itself, so it is a button that looks like
     text — the row is no longer a click surface. */
  .lsp-name {
    flex: 1;
    min-width: 0;
    text-align: left;
    padding: 0;
    border: none;
    background: none;
    font: inherit;
    font-size: 0.88rem;
    font-weight: var(--font-bold);
    color: var(--sb-text);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    cursor: zoom-in;
  }
  .lsp-name:hover {
    color: var(--sb-accent);
  }
  .lsp-year {
    flex-shrink: 0;
    font-variant-numeric: tabular-nums;
    font-size: 0.82rem;
    font-weight: var(--font-extrabold);
    color: var(--sb-accent);
  }
  /* Layout only — the pane tag holds its width against a long sheet name. */
  .lsp-pane {
    flex-shrink: 0;
  }

  .lsp-bottom {
    display: flex;
    align-items: center;
    gap: 0.5rem;
  }
  .lsp-range {
    flex: 1;
    min-width: 0;
    margin: 0;
    accent-color: var(--sb-accent);
  }
  .lsp-pct {
    flex-shrink: 0;
    font-variant-numeric: tabular-nums;
    font-size: 0.72rem;
    font-weight: var(--font-extrabold);
    color: var(--sb-text-meta);
    min-width: 4ch;
    text-align: right;
  }

  .lsp-eye {
    flex-shrink: 0;
    width: 28px;
    height: 28px;
  }
</style>
