<script lang="ts">
  import { createEventDispatcher, onMount, tick } from 'svelte';
  import { toLonLat } from 'ol/proj';
  import { getShellContext } from '$lib/map/shell/context';
  import { layersStore } from '$lib/map/stores/layersStore';
  import { requestCiteBox } from '$lib/map/stores/citeBoxStore';
  import { getSupabaseContext } from '$lib/data/supabase/context';
  import { fetchSeriesSheets, fetchMapsByIds } from '$lib/data/maps/service';
  import type { MapListItem } from '$lib/data/maps/types';
  import { bboxContainsPoint } from './spatialLookup';
  import { displayName } from '$lib/core/utils/displayName';
  import { t } from '$lib/core/i18n';

  export let mapList: MapListItem[] = [];
  const { map } = getShellContext();
  const { supabase } = getSupabaseContext();
  const dispatch = createEventDispatcher<{
    inspectMap: { mapId: string; tab: 'info' | 'legend' };
    findHere: { lng: number; lat: number };
  }>();
  let position: { x: number; y: number; lng: number; lat: number } | null = null;
  let candidates: MapListItem[] = [];
  let loading = false;
  let failure = false;
  let request = 0;
  let copied: 'idle' | 'done' | 'failed' = 'idle';
  /** A sheet sits in the stack, so there is a scan to box. */
  $: hasTopSheet = $layersStore.overlays.some((o) => o.ref.kind === 'historical');
  let menu: HTMLElement;
  let previousFocus: HTMLElement | null = null;
  function close() {
    const wasOpen = !!position;
    request += 1;
    position = null;
    if (wasOpen) previousFocus?.focus();
  }
  function inspect(mapId: string, tab: 'info' | 'legend') {
    dispatch('inspectMap', { mapId, tab });
    close();
  }
  // Same "lat, lng" order the search box reads back, so a copied spot can be pasted straight in.
  async function copyCoordinates() {
    if (!position) return;
    try {
      await navigator.clipboard.writeText(`${position.lat.toFixed(6)}, ${position.lng.toFixed(6)}`);
      copied = 'done';
    } catch {
      copied = 'failed';
    }
  }
  /** Hands the spot to the page, which lists its maps the way the top pill does. */
  function findHere() {
    if (!position) return;
    dispatch('findHere', { lng: position.lng, lat: position.lat });
    close();
  }
  /** Hands the top sheet to the box picker, which takes the drag from here. */
  function citeBox() {
    requestCiteBox();
    close();
  }
  async function open(event: MouseEvent) {
    const olMap = $map;
    if (!olMap) return;
    event.preventDefault();
    const coordinate = olMap.getCoordinateFromPixel(olMap.getEventPixel(event));
    if (!coordinate) return;
    const [lng, lat] = toLonLat(coordinate);
    const current = ++request;
    previousFocus = document.activeElement instanceof HTMLElement ? document.activeElement : null;
    copied = 'idle';
    position = { x: event.clientX, y: event.clientY, lng, lat };
    candidates = [];
    loading = true;
    failure = false;
    await tick();
    if (current !== request) return;
    menu?.focus();
    try {
      const stack = $layersStore.overlays.filter((layer) => layer.visible && layer.opacity > 0);
      const ids = new Set<string>();
      for (const layer of stack) {
        if (layer.ref.kind === 'historical') ids.add(layer.ref.mapId);
        else {
          for (const part of layer.ref.parts) {
            const sheets = await fetchSeriesSheets(
              supabase,
              part.seriesKey ?? layer.ref.key,
              part.seriesKey ? undefined : part.collection
            );
            for (const sheet of sheets) {
              if (sheet.bbox && bboxContainsPoint(sheet.bbox, lng, lat)) ids.add(sheet.id);
            }
          }
        }
      }
      const base = $layersStore.base;
      if (base.kind === 'historical') ids.add(base.mapId);
      let maps = mapList.filter((item) => ids.has(item.id));
      const missing = [...ids].filter((id) => !maps.some((item) => item.id === id));
      for (let from = 0; from < missing.length; from += 100) {
        maps = [...maps, ...(await fetchMapsByIds(supabase, missing.slice(from, from + 100)))];
      }
      if (current !== request) return;
      candidates = [...ids]
        .map((id) => maps.find((item) => item.id === id))
        .filter((item): item is MapListItem => !!item)
        .filter((item) => {
          const bounds = item.bounds ?? item.bbox;
          return bounds && bboxContainsPoint(bounds, lng, lat);
        });
    } catch {
      if (current === request) failure = true;
    } finally {
      if (current === request) loading = false;
    }
  }
  onMount(() => {
    let viewport: HTMLElement | null = null;
    const unsubscribe = map.subscribe((olMap) => {
      viewport?.removeEventListener('contextmenu', open);
      viewport = olMap?.getViewport() ?? null;
      viewport?.addEventListener('contextmenu', open);
    });
    return () => {
      close();
      unsubscribe();
      viewport?.removeEventListener('contextmenu', open);
    };
  });
</script>

<svelte:window
  on:keydown={(event) => {
    if (event.key === 'Escape') close();
  }}
/>
{#if position}
  <button class="menu-dismiss" aria-label={$t('Close')} on:click={close}></button>
  <section
    class="map-menu section-card is-sm"
    aria-label={$t('This spot')}
    bind:this={menu}
    style:left="max(.5rem, min({position.x}px, calc(100vw - 21rem)))"
    style:top="max(.5rem, min({position.y}px, calc(100dvh - 22rem)))"
    tabindex="-1"
  >
    <div class="menu-heading">
      <strong>{$t('This spot')}</strong>
      <button class="btn is-sm is-icon is-ghost" on:click={close} aria-label={$t('Close')}>×</button
      >
    </div>
    <p class="coords">{position.lat.toFixed(5)}, {position.lng.toFixed(5)}</p>
    {#if loading}<p class="note" role="status">{$t('Looking up sheets…')}</p>
    {:else if failure}<p class="note" role="alert">{$t('Could not load sheets. Try again.')}</p>
    {:else if !candidates.length}<p class="note">{$t('No open sheet here.')}</p>
    {/if}
    {#each candidates as candidate (candidate.id)}
      <div class="candidate">
        <span class="name" title={candidate.name}>{displayName(candidate)}</span>
        <button class="btn is-sm" on:click={() => inspect(candidate.id, 'info')}
          >{$t('Info')}</button
        >
        <button class="btn is-sm" on:click={() => inspect(candidate.id, 'legend')}
          >{$t('Legend')}</button
        >
      </div>
    {/each}
    <div class="actions">
      <button class="btn is-sm" on:click={findHere}>{$t('Find maps here')}</button>
      <button class="btn is-sm" on:click={copyCoordinates}>
        {copied === 'done'
          ? $t('Copied')
          : copied === 'failed'
            ? $t('Could not copy')
            : $t('Copy lat, lon')}
      </button>
    </div>
    {#if hasTopSheet}
      <div class="actions">
        <button class="btn is-sm" on:click={citeBox}>{$t('Copy link to this box')}</button>
      </div>
    {/if}
  </section>
{/if}

<style>
  .menu-dismiss {
    position: fixed;
    inset: 0;
    z-index: 110;
    border: 0;
    background: transparent;
  }
  .map-menu {
    position: fixed;
    z-index: 111;
    width: min(20rem, calc(100vw - 1rem));
    max-height: min(21rem, calc(100dvh - 1rem));
    overflow: auto;
    display: flex;
    flex-direction: column;
    gap: 0.4rem;
    padding: 0.75rem;
    background: var(--color-white);
  }
  .menu-heading,
  .actions,
  .candidate {
    display: flex;
    gap: 0.4rem;
    align-items: center;
  }
  .menu-heading {
    justify-content: space-between;
  }
  p {
    margin: 0;
  }
  .coords {
    font-size: var(--text-sm);
    font-variant-numeric: tabular-nums;
    color: var(--color-gray-500);
  }
  .note {
    font-size: var(--text-sm);
  }
  .candidate {
    padding-top: 0.4rem;
    border-top: 1px solid var(--color-border);
  }
  .name {
    flex: 1;
    min-width: 0;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
    font-weight: var(--font-bold);
  }
  .actions {
    padding-top: 0.4rem;
    border-top: 1px solid var(--color-border);
  }
</style>
