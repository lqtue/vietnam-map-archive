<!--
  ExploreOpacityButton.svelte — the phone's opacity control for the sheet on top:
  one button at the bottom right of the map, above the quick-actions bar. Each
  tap steps to the next preset, 100 → 75 → 50 → 25 → 100 (owner, 13 Dec: a
  slider is hard to drag on a phone). A value set elsewhere steps to the next
  preset below it.

  It writes through `layersStore.setOpacity`, the same call the Layers pane's
  slider makes, so the two always agree. The caller mounts it only on a phone,
  only when a sheet is on the map, and not while a pane is open.
-->
<script lang="ts">
  import { t } from '$lib/core/i18n';
  import { layersStore } from '$lib/map/stores/layersStore';

  /** The stack row (`OverlayLayer.id`) this button drives: the top sheet. */
  export let layerId: string;
  export let opacity = 1;

  const PRESETS = [1, 0.75, 0.5, 0.25];

  $: pct = Math.round(opacity * 100);

  /** The next preset below the current value, wrapping from 25 % to 100 %. */
  function nextPreset(current: number): number {
    return PRESETS.find((p) => p < current - 0.01) ?? PRESETS[0];
  }
</script>

<button
  type="button"
  class="opacity-btn"
  aria-label="{$t('Sheet opacity')} {pct}%"
  on:click={() => layersStore.setOpacity(layerId, nextPreset(opacity))}
>
  <span class="swatch" style:--fill="{pct}%" aria-hidden="true"></span>
  <span class="pct" aria-hidden="true">{pct}%</span>
</button>

<style>
  /* Fixed, because the tab row it clears is fixed too. `--tab-h` is the bar's
     height (MobileDrawerStack); `--measurement-bar-h` is the consent bar's,
     when it is showing. It stays under the drawer stack (z 60) so an open
     drawer or the quick-actions sheet covers it, and above the map's own
     controls so the attribution line never swallows it. */
  .opacity-btn {
    position: fixed;
    right: 0.75rem;
    bottom: calc(
      clamp(40px, 7vh, 52px) + env(safe-area-inset-bottom) + var(--measurement-bar-h, 0px) + 2.25rem
    );
    z-index: 45;
    display: flex;
    align-items: center;
    gap: 0.5rem;
    box-sizing: border-box;
    height: 48px;
    padding: 0 0.9rem 0 0.7rem;
    background: var(--sb-card-bg);
    color: var(--sb-text);
    border: var(--border-thin);
    border-radius: 24px;
    box-shadow: var(--shadow-solid-xs);
    cursor: pointer;
    touch-action: manipulation;
  }
  .opacity-btn:active {
    transform: translateY(1px);
    box-shadow: none;
  }
  .opacity-btn:focus-visible {
    outline: 2px solid var(--sb-accent);
    outline-offset: 2px;
  }
  /* A small square filled from the bottom to the current opacity. */
  .swatch {
    width: 1.25rem;
    height: 1.25rem;
    border: var(--border-thin);
    border-radius: var(--radius-sm);
    background: linear-gradient(to top, var(--sb-accent) var(--fill), transparent var(--fill));
  }
  .pct {
    min-width: 4ch;
    text-align: right;
    font-variant-numeric: tabular-nums;
    font-size: var(--text-sm);
    font-weight: var(--font-extrabold);
  }
</style>
