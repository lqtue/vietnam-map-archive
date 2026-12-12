<!--
  ExploreLocateButton.svelte — the phone's locate-me button: a round, icon-only
  crosshair at the bottom right of the map, above the quick-actions bar.

  It replaces the "Use my location" pill that sat bottom left. The page decides
  what a tap does (explain and ask the first time, re-centre once a fix
  exists); the same call backs the "Your location" tile in the quick-actions
  sheet. Phone only: the caller mounts it when `isMobile`.
-->
<script lang="ts">
  import { t } from '$lib/core/i18n';
  import { createEventDispatcher } from 'svelte';
  import QuickIcon from '$lib/ui/QuickIcon.svelte';

  const dispatch = createEventDispatcher<{ locate: void }>();

  /** GPS is on: the crosshair fills so it reads as "following". */
  export let active = false;
</script>

<button
  type="button"
  class="locate-btn"
  class:is-on={active}
  aria-label={$t('Your location')}
  title={$t('Your location')}
  on:click={() => dispatch('locate')}
>
  <QuickIcon name="locate" size={22} />
</button>

<style>
  /* Fixed, because the tab row it clears is fixed too. `--tab-h` is the bar's
     height (MobileDrawerStack); `--measurement-bar-h` is the consent bar's,
     when it is showing. It stays under the drawer stack (z 60) so an open
     drawer or the quick-actions sheet covers it, and above the map's own
     controls so the attribution line never swallows it. */
  .locate-btn {
    position: fixed;
    right: 0.75rem;
    bottom: calc(
      clamp(40px, 7vh, 52px) + env(safe-area-inset-bottom) + var(--measurement-bar-h, 0px) + 2.25rem
    );
    z-index: 45;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 44px;
    height: 44px;
    padding: 0;
    background: var(--sb-card-bg);
    color: var(--sb-text);
    border: var(--border-thin);
    border-radius: 50%;
    box-shadow: var(--shadow-solid-xs);
    cursor: pointer;
    -webkit-tap-highlight-color: transparent;
  }
  .locate-btn.is-on {
    background: var(--sb-accent-warm);
    color: var(--color-white);
  }
  .locate-btn:active {
    transform: translate(1px, 1px);
    box-shadow: none;
  }
</style>
