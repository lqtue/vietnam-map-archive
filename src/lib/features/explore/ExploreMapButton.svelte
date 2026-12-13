<!--
  ExploreMapButton.svelte — a desktop round icon button in the column under
  OpenLayers' north button at the top right of the map: Share (row 0), then
  Your location (row 1). Same round style as the phone's ExploreOpacityButton.
  It only reports the click; the page owns what happens (`shareView()`: the
  link on the clipboard and the "Link copied" pill; `locateMe()`).
  The phone has both as tiles in its quick-actions sheet instead.
-->
<script lang="ts">
  import QuickIcon from '$lib/ui/QuickIcon.svelte';

  export let label: string;
  export let icon: 'share' | 'locate' = 'share';
  /** Which button in the column: 0 sits under the north button, 1 under that. */
  export let row = 0;
  /** Stack from the foot of the map (desktop, owner 13 Dec), above the attribution. */
  export let bottom = false;
  /** A toggle that is on (location tracking). */
  export let pressed: boolean | undefined = undefined;
</script>

<button
  type="button"
  class="map-btn"
  class:is-on={pressed}
  class:bottom
  style:--row={row}
  aria-label={label}
  aria-pressed={pressed}
  title={label}
  on:click
>
  <QuickIcon name={icon} size={20} />
</button>

<style>
  /* Under OpenLayers' north button (top .5em, right .5em, about 1.4em tall);
     36px of button and .5rem between each. */
  .map-btn {
    position: absolute;
    top: calc(3rem + var(--row, 0) * (36px + 0.5rem));
    right: 0.5rem;
    z-index: 15;
    display: flex;
    align-items: center;
    justify-content: center;
    box-sizing: border-box;
    width: 36px;
    height: 36px;
    padding: 0;
    background: var(--sb-card-bg);
    color: var(--sb-text);
    border: var(--border-hair);
    border-radius: 50%;
    cursor: pointer;
  }
  .map-btn.bottom {
    top: auto;
    bottom: calc(2.25rem + var(--row, 0) * (36px + 0.5rem));
  }
  .map-btn:hover {
    background: var(--sb-row-hover);
  }
  .map-btn.is-on {
    background: var(--sb-accent-yellow);
  }
  .map-btn:focus-visible {
    outline: 2px solid var(--sb-accent);
    outline-offset: 2px;
  }
</style>
