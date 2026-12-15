<!--
  SheetBadge.svelte — what is on the map, and the way to the same place in
  another year.

  With a sheet open the map fills the screen and nothing said which sheet it
  was or when it was drawn. This pill names the top sheet (year first, which is
  how the archive is read); tapping the name opens its details, and the arrows
  step to the previous / next dated sheet of the same place — the sheets the
  parent got from `placeMaps.ts`. The arrows are absent until that list is
  known, and disabled at either end, so a reader sees both that there is more
  and where it stops.

  It sits at the top centre, between the zoom buttons (left) and the
  compass / locate button (right); `inset` leaves those two their room.
-->
<script lang="ts">
  import { t } from '$lib/core/i18n';
  import { createEventDispatcher } from 'svelte';
  import type { MapListItem } from '$lib/data/maps/types';
  import { displayName } from '$lib/core/utils/displayName';

  const dispatch = createEventDispatcher<{
    details: void;
    series: void;
    step: { direction: -1 | 1 };
  }>();
  /** A series on top of the stack: the pill names it instead (no year steps). */
  export let seriesName: string | null = null;

  /** The sheet on top of the stack. */
  export let map: MapListItem | null = null;
  /** Dated sheets either side of it in this place; null at an end or while unknown. */
  export let previous: MapListItem | null = null;
  export let next: MapListItem | null = null;
  /** True once the place's sheets are known, so a missing neighbour means "end", not "not yet".
   *  Before that both arrows show and the first tap asks (no lookup on arrival, owner 13 Dec). */
  export let known = false;
  /** Desktop: the bar sits at the foot of the map, above the scale line (owner, 13 Dec). */
  export let bottom = false;
  /** Desktop split: the left bar stays in the left half, so it does not run under the right one. */
  export let half: 'left' | 'right' | null = null;

  /* A sheet known or suspected to be far out of place says so in its description (15 Dec 2026). The pill
     marks it, so a reader on the map need not open the details to find out. */
  $: warned = !!map?.dc_description?.includes('Position warning:');
  $: detailsLabel = map
    ? `${warned ? `${$t('Position warning')}. ` : ''}${$t('Details of this sheet')}: ${map.name}`
    : '';

  /** The full name, for labels a screen reader or a hover reads; the short one is only the pill. */
  const label = (m: MapListItem | null) => (m ? [m.year, m.name].filter(Boolean).join(' ') : '');
</script>

{#if seriesName}
  <div
    class="badge-row"
    class:bottom
    class:half-left={half === 'left'}
    class:half-right={half === 'right'}
  >
    <div class="badge" role="group" aria-label={$t('Series on the map')}>
      <button
        type="button"
        class="name"
        title={`${$t('Details of this series')}: ${seriesName}`}
        aria-label={`${$t('Details of this series')}: ${seriesName}`}
        on:click={() => dispatch('series')}
      >
        <span class="year">{$t('Series')}</span>
        <span class="title">{seriesName.replace(/^Series\s+/i, '')}</span>
      </button>
    </div>
  </div>
{:else if map}
  <div
    class="badge-row"
    class:bottom
    class:half-left={half === 'left'}
    class:half-right={half === 'right'}
  >
    <div class="badge" role="group" aria-label={$t('Sheet on the map')}>
      {#if !known || previous || next}
        <button
          type="button"
          class="step"
          disabled={known && !previous}
          aria-label={previous ? `${$t('Previous year')}: ${label(previous)}` : $t('Previous year')}
          title={previous
            ? `${$t('Previous year')}: ${label(previous)}`
            : $t('No earlier map of this place')}
          on:click={() => dispatch('step', { direction: -1 })}>‹</button
        >
      {/if}
      <button
        type="button"
        class="name"
        title={detailsLabel}
        aria-label={detailsLabel}
        on:click={() => dispatch('details')}
      >
        {#if warned}<span class="warn" aria-hidden="true">⚠</span>{/if}
        {#if map.year != null}<span class="year">{map.year}</span>{/if}
        <span class="title">{displayName(map)}</span>
      </button>
      {#if !known || previous || next}
        <button
          type="button"
          class="step"
          disabled={known && !next}
          aria-label={next ? `${$t('Next year')}: ${label(next)}` : $t('Next year')}
          title={next ? `${$t('Next year')}: ${label(next)}` : $t('No later map of this place')}
          on:click={() => dispatch('step', { direction: 1 })}>›</button
        >
      {/if}
    </div>
  </div>
{/if}

<style>
  /* Full-width track, so the pill centres between the corner controls. */
  .badge-row {
    position: absolute;
    top: 0.75rem;
    left: 4rem;
    right: 4rem;
    z-index: 15;
    display: flex;
    justify-content: center;
    pointer-events: none;
  }
  /* Phones have no corner buttons at the top: the bar takes the width, so a name fits one line. */
  @media (max-width: 900px) {
    .badge-row {
      left: 0.75rem;
      right: 0.75rem;
    }
  }
  .badge-row.bottom {
    top: auto;
    bottom: 2.25rem;
  }
  /* Split on a desktop: the left bar is centred in the left half (its right edge stops at the middle). */
  .badge-row.half-left {
    left: 0.75rem;
    right: calc(50% + 0.75rem);
  }
  /* The right bar lives in the right pane: it spans that pane, clear of the share and locate
     buttons on its right edge, so a name is not cut to a few letters. */
  .badge-row.half-right {
    left: 0.75rem;
    right: 3.75rem;
  }
  .badge {
    pointer-events: auto;
    display: flex;
    align-items: stretch;
    max-width: 100%;
    background: var(--sb-card-bg);
    color: var(--sb-text);
    border: var(--border-hair);
    border-radius: var(--radius);
    overflow: hidden;
  }
  .badge button {
    font-family: inherit;
    color: inherit;
    background: none;
    border: none;
    cursor: pointer;
  }
  .badge button:hover:not(:disabled) {
    background: var(--sb-row-hover);
  }
  .step {
    flex: none;
    width: 2.25rem;
    min-height: 2.25rem;
    font-size: 1.25rem;
    line-height: 1;
  }
  .step:disabled {
    color: var(--sb-text-muted);
    opacity: 0.4;
    cursor: default;
  }
  .step:first-child {
    border-right: var(--border-hair);
  }
  .step:last-child {
    border-left: var(--border-hair);
  }
  .name {
    min-width: 0;
    display: flex;
    align-items: center;
    gap: 0.4rem;
    padding: 0.4rem 0.7rem;
    text-align: left;
  }
  .year {
    flex: none;
    font-weight: var(--font-extrabold);
    color: var(--sb-accent);
    font-variant-numeric: tabular-nums;
  }
  .warn {
    flex: none;
    font-size: var(--text-sm);
    line-height: 1;
  }
  .title {
    min-width: 0;
    /* Two lines: a plan's name is most of what says which plan it is. */
    display: -webkit-box;
    -webkit-box-orient: vertical;
    -webkit-line-clamp: 2;
    line-clamp: 2;
    overflow: hidden;
    font-size: var(--text-sm);
    line-height: 1.2;
    font-weight: var(--font-bold);
  }
</style>
