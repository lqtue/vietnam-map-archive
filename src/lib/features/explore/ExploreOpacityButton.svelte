<!--
  ExploreOpacityButton.svelte — the phone's opacity control for the sheet on top:
  one icon button at the bottom right of the map, above the quick-actions bar. Each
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

<!-- Icon only (owner, 13 Dec: no number). The front sheet is drawn at the
     current opacity over the one behind it, and four bars fill like a signal
     meter, one per preset. The number stays in the accessible name. -->
<button
  type="button"
  class="opacity-btn"
  aria-label="{$t('Sheet opacity')} {pct}%"
  title="{$t('Sheet opacity')} {pct}%"
  on:click={() => layersStore.setOpacity(layerId, nextPreset(opacity))}
>
  <svg class="sheets" viewBox="0 0 28 28" width="28" height="28" aria-hidden="true">
    <rect class="behind" x="2" y="2" width="17" height="17" rx="2" />
    <rect class="front" x="9" y="9" width="17" height="17" rx="2" style:fill-opacity={opacity} />
  </svg>
  <span class="meter" aria-hidden="true">
    {#each PRESETS.slice().reverse() as step (step)}
      <span class="bar" class:on={opacity >= step - 0.01} style:--h="{step * 100}%"></span>
    {/each}
  </span>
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
    padding: 0 0.85rem 0 0.7rem;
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
  .sheets {
    flex: none;
    overflow: visible;
  }
  /* Today's map, behind: an outline. */
  .behind {
    fill: var(--sb-card-bg);
    stroke: currentColor;
    stroke-width: 1.5;
    stroke-dasharray: 3 2;
  }
  /* The old sheet, in front, filled at the current opacity. */
  .front {
    fill: var(--sb-accent);
    stroke: currentColor;
    stroke-width: 1.5;
  }
  .meter {
    display: flex;
    align-items: flex-end;
    gap: 3px;
    height: 20px;
  }
  .bar {
    width: 5px;
    height: var(--h);
    border: 1.5px solid currentColor;
    border-radius: 1px;
    box-sizing: border-box;
  }
  .bar.on {
    background: currentColor;
  }
</style>
