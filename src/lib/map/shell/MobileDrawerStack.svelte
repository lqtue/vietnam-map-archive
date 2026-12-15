<!--
  MobileDrawerStack.svelte — the < 900px bottom sheet for ToolLayout.

  A horizontal 3-tab bar (Layers · Controls · Browse) over one shared body that
  slides up. Only one drawer is open at a time; the backdrop dismisses. The
  legacy single-drawer ("Tools") fallback is used only when a caller supplies
  `mobile-sidebar` and none of the three named panes.

  Rendered inside ToolLayout's `.workspace`, which is the positioning context
  for the absolutely-positioned backdrop and stack.

  Opt-in `quickActions` (only /explore passes it): the three tabs are replaced
  by one full-width bar, "Tap to see quick actions". It opens a sheet of icon
  tiles in at most four groups; a tile opens one of the same drawers (the
  caller's `run` sets `openDrawer`); while a drawer is open the bar reads "Tap to
  go back to quick actions" and returns to the sheet. Without the prop nothing here changes.

  Slots: layers · controls · browse · share · legacy. `share` has no tab: only a quick tile opens it.
-->
<script lang="ts">
  import { t } from '$lib/core/i18n';
  import { legendPicking } from '$lib/map/stores/legendPicking';
  import QuickIcon from '$lib/ui/QuickIcon.svelte';
  import type { QuickGroup, QuickTile } from './quickActions';
  type DrawerKey = 'layers' | 'controls' | 'browse';

  /** Which drawer is open. Bindable so a parent (e.g. the /explore tour) can switch tabs. */
  export let openDrawer: 'none' | DrawerKey | 'share' | 'legacy' = 'none';
  /** Tab order. Routes that want a different default (e.g. /explore = browse first) pass their own. */
  export let tabOrder: DrawerKey[] = ['layers', 'controls', 'browse'];

  export let hasLayers = false;
  export let hasControls = false;
  export let hasBrowse = false;
  /** Legacy single-drawer fallback; only honoured when none of the three above are present. */
  export let hasLegacy = false;

  /** When set, a single "quick actions" bar replaces the tab row (phone /explore). */
  export let quickActions: QuickGroup[] | null = null;
  let quickOpen = false;
  // Any drawer opening (a tile, the tour, a badge tap) takes the sheet's place.
  $: if (openDrawer !== 'none') quickOpen = false;
  $: quickShown = !!quickActions && quickOpen;

  function toggleQuick() {
    openDrawer = 'none';
    quickOpen = !quickOpen;
  }
  function backToQuick() {
    openDrawer = 'none';
    quickOpen = true;
  }
  function dismiss() {
    openDrawer = 'none';
    quickOpen = false;
  }
  function runTile(tile: QuickTile) {
    if (tile.disabled) return;
    quickOpen = false;
    tile.run();
  }
  function onKeydown(e: KeyboardEvent) {
    if (e.key === 'Escape' && quickOpen) quickOpen = false;
  }

  $: showLegacy = hasLegacy && !hasLayers && !hasControls && !hasBrowse;

  // Bottom-sheet snap: the body defaults to a 60vh max-height; when the user
  // scrolls inside it past the top, expand to ~90vh so a long list is
  // browseable without forcing them to remember it's behind the fold.
  let drawerExpanded = false;
  function onDrawerScroll(e: Event) {
    const t = e.target as HTMLElement | null;
    if (!t) return;
    drawerExpanded = t.scrollTop > 4;
  }
  $: if (openDrawer === 'none') drawerExpanded = false;

  // Reactive on purpose: the template calls `orderOf(...)`, and a plain function
  // declaration would not be a dependency, so the drawer buttons would keep the
  // first `tabOrder` they were rendered with.
  // eslint-disable-next-line svelte/no-reactive-functions
  $: orderOf = (key: DrawerKey) => {
    const i = tabOrder.indexOf(key);
    return i === -1 ? 99 : i;
  };

  function toggle(key: 'none' | DrawerKey | 'legacy') {
    openDrawer = openDrawer === key ? 'none' : key;
  }
</script>

<svelte:window on:keydown={onKeydown} />

{#if (openDrawer !== 'none' || quickShown) && !$legendPicking}
  <div class="drawer-backdrop" on:click={dismiss} role="presentation"></div>
{/if}

<div
  class="drawer-stack"
  class:open={openDrawer !== 'none'}
  class:is-expanded={drawerExpanded}
  class:is-picking={!!$legendPicking}
  class:is-quick={!!quickActions}
>
  {#if $legendPicking}
    <div class="picking-hint" role="status">
      <span>Tap the map to place the legend point.</span><button
        type="button"
        class="sb-btn is-sm"
        on:click={() => $legendPicking?.cancel()}>Cancel selection</button
      >
    </div>
  {/if}
  {#if quickShown && quickActions}
    <div class="quick-sheet" role="dialog" aria-label={$t('Quick actions')}>
      {#each quickActions as group (group.id)}
        <section class="quick-group" aria-labelledby="qa-{group.id}">
          <h3 class="quick-title" id="qa-{group.id}">{group.title}</h3>
          <div class="quick-grid">
            {#each group.tiles as tile (tile.id)}
              <button
                type="button"
                class="quick-tile"
                class:on={tile.pressed}
                class:is-off={tile.disabled}
                aria-disabled={tile.disabled ? 'true' : undefined}
                aria-pressed={tile.pressed === undefined ? undefined : tile.pressed}
                on:click={() => runTile(tile)}
              >
                <QuickIcon name={tile.icon} size={20} />
                <span class="quick-label">{tile.label}</span>
              </button>
            {/each}
          </div>
        </section>
      {/each}
    </div>
  {/if}
  <!-- Shared body: shows the active drawer's content. Hidden when closed. -->
  <div class="drawer-body" aria-hidden={openDrawer === 'none'} on:scroll|capture={onDrawerScroll}>
    {#if hasLayers}
      <div
        class="drawer-pane"
        class:active={openDrawer === 'layers'}
        style="order: {orderOf('layers')}"
      >
        <slot name="layers" />
      </div>
    {/if}
    {#if hasControls}
      <div
        class="drawer-pane"
        class:active={openDrawer === 'controls'}
        style="order: {orderOf('controls')}"
      >
        <slot name="controls" />
      </div>
    {/if}
    {#if hasBrowse}
      <div
        class="drawer-pane"
        class:active={openDrawer === 'browse'}
        style="order: {orderOf('browse')}"
      >
        <slot name="browse" />
      </div>
    {/if}
    {#if quickActions}
      <div class="drawer-pane" class:active={openDrawer === 'share'}>
        <slot name="share" />
      </div>
    {/if}
    {#if showLegacy}
      <div class="drawer-pane" class:active={openDrawer === 'legacy'}>
        <slot name="legacy" />
      </div>
    {/if}
  </div>

  {#if quickActions}
    <!-- One bar instead of the tab row; keeps `.drawer-tabs` and its height, which the consent bar lifts above. -->
    <div class="drawer-tabs">
      <!-- With a pane open, the bar is the way back to the tiles (owner, 13 Dec:
           no back row at the top of the pane). -->
      {#if openDrawer !== 'none'}
        <button type="button" class="quick-bar" on:click={backToQuick}>
          <QuickIcon name="chevron-left" size={18} />
          <span>{$t('Tap to go back to quick actions')}</span>
        </button>
      {:else}
        <button type="button" class="quick-bar" aria-expanded={quickShown} on:click={toggleQuick}>
          <span
            >{quickShown ? $t('Tap to hide quick actions') : $t('Tap to see quick actions')}</span
          >
          <QuickIcon name={quickShown ? 'chevron-down' : 'chevron-up'} size={18} />
        </button>
      {/if}
    </div>
  {:else}
    <!-- Tab row: horizontal, equal-width. -->
    <div class="drawer-tabs" role="tablist">
      {#if hasLayers}
        <button
          type="button"
          class="drawer-tab"
          class:on={openDrawer === 'layers'}
          on:click={() => toggle('layers')}
          aria-pressed={openDrawer === 'layers'}
          style="order: {orderOf('layers')}"><span>Layers</span></button
        >
      {/if}
      {#if hasControls}
        <button
          type="button"
          class="drawer-tab"
          class:on={openDrawer === 'controls'}
          on:click={() => toggle('controls')}
          aria-pressed={openDrawer === 'controls'}
          style="order: {orderOf('controls')}"><span>Controls</span></button
        >
      {/if}
      {#if hasBrowse}
        <button
          type="button"
          class="drawer-tab"
          class:on={openDrawer === 'browse'}
          on:click={() => toggle('browse')}
          aria-pressed={openDrawer === 'browse'}
          style="order: {orderOf('browse')}"><span>Browse</span></button
        >
      {/if}
      {#if showLegacy}
        <button
          type="button"
          class="drawer-tab"
          class:on={openDrawer === 'legacy'}
          on:click={() => toggle('legacy')}
          aria-pressed={openDrawer === 'legacy'}><span>Tools</span></button
        >
      {/if}
    </div>
  {/if}
</div>

<style>
  .drawer-backdrop {
    position: absolute;
    inset: 0;
    background: var(--sb-scrim);
    z-index: 55;
    animation: db-fade 0.15s ease-out;
  }
  @keyframes db-fade {
    from {
      opacity: 0;
    }
    to {
      opacity: 1;
    }
  }

  .drawer-stack {
    /* A thumb's height (owner, 13 Dec: 'a bit thicker so easier to click'). */
    --tab-h: clamp(44px, 6vh, 48px);
    position: absolute;
    left: 0;
    right: 0;
    bottom: 0;
    z-index: 60;
    display: flex;
    flex-direction: column;
    pointer-events: auto;
    padding-bottom: env(safe-area-inset-bottom);
    background: transparent;
  }

  /* Shared body: collapses to 0 when no drawer open, defaults to 60vh
     when open. Expands to 90vh once the user scrolls inside it past the
     top — so the bottom sheet acts like a snap drawer without needing a
     drag handle. Closing or switching the drawer resets to default. */
  .drawer-body {
    max-height: 0;
    overflow: hidden;
    background: var(--color-bg);
    transition:
      max-height 0.25s ease,
      border-top-width 0.25s ease;
    border-top: 0 solid var(--color-border);
    display: flex;
    flex-direction: column;
  }
  .drawer-stack.open .drawer-body {
    max-height: 60vh;
    border-top-width: 1px;
  }
  .drawer-stack.open.is-expanded .drawer-body {
    max-height: 90vh;
  }
  /* The quick-actions panes keep part of the map in view: no snap to 90vh when
     scrolled (it hid nearly all of it), a cap of about 70vh, and the back row,
     which sits above the scrolling pane, stays at the top. */
  .drawer-stack.is-quick.open .drawer-body,
  .drawer-stack.is-quick.open.is-expanded .drawer-body {
    max-height: 70dvh;
    box-sizing: border-box;
    padding-bottom: var(--measurement-bar-h, 0px);
  }
  .drawer-stack.open.is-picking .drawer-body {
    max-height: 24vh;
  }
  .picking-hint {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.5rem;
    padding: 0.5rem;
    background: var(--sb-bg);
    color: var(--sb-text);
    border-top: var(--sb-border);
    font-size: 0.75rem;
  }
  .drawer-pane {
    display: none;
    flex: 1 1 auto;
    min-height: 0;
    overflow-y: auto;
  }
  .drawer-pane.active {
    display: flex;
    flex-direction: column;
  }
  /* Force scroll inside any wrapper that uses overflow:hidden (e.g. .mobile-pane). */
  .drawer-pane > :global(*) {
    overflow-y: auto;
    min-height: 0;
    -webkit-overflow-scrolling: touch;
  }

  /* Horizontal tab row. Equal-width, side-by-side. */
  .drawer-tabs {
    display: flex;
    flex-direction: row;
    height: var(--tab-h);
    background: var(--color-white);
    border-top: var(--border-hair);
  }
  .drawer-tab {
    flex: 1 1 0;
    min-width: 0;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 0.35rem;
    padding: 0 var(--space-2);
    background: var(--color-white);
    border: none;
    border-left: var(--border-hair);
    font: inherit;
    font-family: var(--font-family-base);
    font-weight: var(--font-bold);
    font-size: 0.82rem;
    color: var(--color-text);
    cursor: pointer;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
  .drawer-tab:first-child {
    border-left: none;
  }
  .drawer-tab:active {
    background: var(--sb-bg);
  }
  .drawer-tab.on {
    background: var(--color-text);
    color: var(--color-white);
  }

  /* The quick-actions bar: the whole tab row as one button. */
  .quick-bar {
    flex: 1 1 auto;
    min-width: 0;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 0.5rem;
    padding: 0 var(--space-3);
    /* The page's own paper and ink, with the header's rule above it (owner, 13 Dec:
       the black bar was the one dark thing on a light page). */
    background: var(--color-white);
    color: var(--color-text);
    border: none;
    font: inherit;
    font-family: var(--font-family-base);
    font-weight: var(--font-bold);
    font-size: 0.9rem;
    cursor: pointer;
  }

  /* The sheet of tiles, sitting on the bar like the drawer body does. */
  .quick-sheet {
    max-height: 72vh;
    overflow-y: auto;
    -webkit-overflow-scrolling: touch;
    background: var(--color-bg);
    border-top: var(--border-hair);
    /* The consent bar sits over the foot until it is answered: leave it room, so the last row can be reached. */
    padding: var(--space-2) var(--space-3) calc(var(--space-3) + var(--measurement-bar-h, 0px));
  }
  .quick-title {
    margin: var(--space-2) 0 var(--space-1);
    font-family: var(--font-family-base);
    font-size: var(--text-xs);
    font-weight: var(--font-bold);
    letter-spacing: 0.04em;
    text-transform: uppercase;
    color: var(--color-gray-500);
  }
  .quick-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: var(--space-2);
  }
  .quick-tile {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 0.3rem;
    min-height: 3.5rem;
    padding: 0.4rem 0.25rem;
    background: var(--color-white);
    color: var(--color-text);
    border: var(--border-hair);
    border-radius: var(--radius);
    font: inherit;
    font-family: var(--font-family-base);
    cursor: pointer;
    -webkit-tap-highlight-color: transparent;
  }
  .quick-tile:active {
    background: var(--sb-bg);
  }
  .quick-tile.on {
    background: var(--color-text);
    color: var(--color-white);
  }
  .quick-tile.is-off {
    opacity: 0.4;
    cursor: default;
  }
  .quick-label {
    max-width: 100%;
    font-size: 0.8125rem;
    font-weight: var(--font-bold);
    line-height: 1.15;
    text-align: center;
    overflow-wrap: anywhere;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    line-clamp: 2;
    -webkit-box-orient: vertical;
    overflow: hidden;
  }
</style>
