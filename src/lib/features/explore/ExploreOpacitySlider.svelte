<!--
  ExploreOpacitySlider.svelte — the phone's opacity control for the sheet on top:
  a short slider in a small pill at the bottom right of the map, above the
  quick-actions bar, so a reader can fade the old map over the modern one
  without opening the Layers pane.

  It writes through `layersStore.setOpacity`, the same call the Layers pane's
  slider makes, so the two always agree. The caller mounts it only on a phone,
  only when a sheet is on the map, and not while a pane is open.
-->
<script lang="ts">
  import { t } from '$lib/core/i18n';
  import { layersStore } from '$lib/map/stores/layersStore';

  /** The stack row (`OverlayLayer.id`) this slider drives: the top sheet. */
  export let layerId: string;
  export let opacity = 1;
</script>

<div class="opacity-pill">
  <input
    class="range"
    type="range"
    min="0"
    max="1"
    step="0.05"
    value={opacity}
    aria-label={$t('Sheet opacity')}
    on:input={(e) => layersStore.setOpacity(layerId, Number(e.currentTarget.value))}
  />
  <span class="pct" aria-hidden="true">{Math.round(opacity * 100)}%</span>
</div>

<style>
  /* Fixed, because the tab row it clears is fixed too. `--tab-h` is the bar's
     height (MobileDrawerStack); `--measurement-bar-h` is the consent bar's,
     when it is showing. It stays under the drawer stack (z 60) so an open
     drawer or the quick-actions sheet covers it, and above the map's own
     controls so the attribution line never swallows it. */
  .opacity-pill {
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
    width: 11rem;
    height: 44px;
    padding: 0 0.75rem;
    background: var(--sb-card-bg);
    color: var(--sb-text);
    border: var(--border-thin);
    border-radius: 22px;
    box-shadow: var(--shadow-solid-xs);
  }
  .range {
    flex: 1 1 auto;
    min-width: 0;
    /* The full pill height is the touch target; the track draws in its middle. */
    height: 44px;
    margin: 0;
    accent-color: var(--sb-accent);
    touch-action: pan-x;
    cursor: pointer;
  }
  .range:focus-visible {
    outline: 2px solid var(--sb-accent);
    outline-offset: 2px;
    border-radius: var(--radius-sm);
  }
  .pct {
    flex: none;
    min-width: 3ch;
    text-align: right;
    font-variant-numeric: tabular-nums;
    font-size: var(--text-xs);
    font-weight: var(--font-extrabold);
  }
</style>
