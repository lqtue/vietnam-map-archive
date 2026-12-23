<!--
  PlaceMapsHint.svelte — a small pill at the top of the map (phone and desktop): "Find
  maps here ›" (zoomed out: "Zoom in to find maps"; over a series' outlines: "Zoom in to
  see the sheets"), shown when the reader has moved to ground no open sheet
  covers. It asks the archive nothing: the lookup runs only when the words are
  tapped (owner, 13 Dec, to keep server calls down). × hides it for that spot.
  It never opens anything by itself: people pan to look around.

  The caller decides when it shows; this file only draws it.
-->
<script lang="ts">
  import { createEventDispatcher } from 'svelte';
  import { t } from '$lib/core/i18n';

  /** Sit below the year bar when it is showing. */
  export let below = false;
  /** The words: "Find maps here", "Zoom in to find maps", "Zoom in to see the sheets". */
  export let label: string;
  /** A second action beside the first; null draws none. */
  export let extra: string | null = null;

  const dispatch = createEventDispatcher<{ open: void; extra: void; dismiss: void }>();
</script>

<div class="hint-row" class:below>
  <div class="hint" role="status">
    <button type="button" class="open" on:click={() => dispatch('open')}>
      {label}
      <span class="go" aria-hidden="true">›</span>
    </button>
    {#if extra}
      <button type="button" class="open extra" on:click={() => dispatch('extra')}>{extra}</button>
    {/if}
    <button
      type="button"
      class="x"
      aria-label={$t('Hide')}
      title={$t('Hide')}
      on:click={() => dispatch('dismiss')}>×</button
    >
  </div>
</div>

<style>
  .hint-row {
    position: absolute;
    top: 0.75rem;
    left: 4rem;
    right: 4rem;
    z-index: 15;
    display: flex;
    justify-content: center;
    pointer-events: none;
  }
  .hint-row.below {
    top: calc(0.75rem + 44px + 0.5rem);
  }
  .hint {
    pointer-events: auto;
    display: flex;
    align-items: center;
    max-width: 100%;
    height: 36px;
    background: var(--sb-card-bg);
    color: var(--sb-text);
    border: var(--border-hair);
    border-radius: var(--radius);
    font-size: var(--text-sm);
  }
  .open {
    display: flex;
    align-items: center;
    gap: 0.3rem;
    min-width: 0;
    height: 100%;
    padding: 0 0.25rem 0 0.8rem;
    background: transparent;
    color: inherit;
    border: none;
    font: inherit;
    font-weight: var(--font-semibold);
    white-space: nowrap;
    cursor: pointer;
  }
  .extra {
    padding: 0 0.6rem;
    border-left: var(--border-hair);
  }
  .go {
    color: var(--sb-text-muted);
  }
  .x {
    flex: none;
    width: 32px;
    height: 32px;
    padding: 0;
    background: transparent;
    color: var(--sb-text-muted);
    border: none;
    border-radius: 50%;
    font-size: 1.2rem;
    line-height: 1;
    cursor: pointer;
  }
  /* Two actions do not fit side by side on a phone: the second takes a line of its own. */
  @media (max-width: 480px) {
    .hint {
      flex-wrap: wrap;
      height: auto;
    }
    .open {
      flex: 1;
      height: 36px;
    }
    .extra {
      order: 1;
      flex: 1 0 100%;
      justify-content: center;
      border-left: none;
      border-top: var(--border-hair);
    }
  }
  .open:focus-visible,
  .x:focus-visible {
    outline: 2px solid var(--sb-accent);
  }
</style>
