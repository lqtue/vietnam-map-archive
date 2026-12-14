<script lang="ts">
  import { t } from '$lib/core/i18n';
  import { createEventDispatcher } from 'svelte';
  import { layerDrag } from '$lib/map/shell/layerDrag';
  import { randomId } from '$lib/core/utils/id';
  export let name = 'layer';
  export let removable = false;
  /** The row can still move that way: the top row has no "up", the bottom none "down". */
  export let canUp = true;
  export let canDown = true;
  /** Desktop /explore only: the sheet's traced footprints (null = no entry) and its Studio
   *  address. They left the Info tab on 13 Dec (owner); the menu keeps them one click away. */
  export let traced: boolean | null = null;
  export let studioHref: string | null = null;
  /** Explore only: offer "Copy link to this box" for this sheet. */
  export let cite = false;
  export let drag: {
    id: string;
    onDrag: (id: string | null) => void;
    onMove: (id: string, targetId: string) => void;
  } | null = null;
  const dispatch = createEventDispatcher<{
    zoom: void;
    info: void;
    legend: void;
    remove: void;
    traced: void;
    cite: void;
    reorder: { direction: -1 | 1 };
  }>();
  function reorder(direction: -1 | 1) {
    menu.hidePopover();
    dispatch('reorder', { direction });
  }
  function keyboard(event: KeyboardEvent) {
    if (!drag || (event.key !== 'ArrowUp' && event.key !== 'ArrowDown')) return;
    event.preventDefault();
    dispatch('reorder', { direction: event.key === 'ArrowUp' ? -1 : 1 });
  }
  const menuId = randomId('layer-menu');
  let menu: HTMLElement;

  function positionPopover(node: HTMLElement) {
    menu = node;
    const trigger = node.previousElementSibling as HTMLButtonElement;
    let frame = 0;
    function position() {
      if (!node.matches(':popover-open')) return;
      const rect = trigger.getBoundingClientRect();
      const gap = parseFloat(getComputedStyle(node).fontSize) / 2;
      const viewport = window.visualViewport;
      const left = viewport?.offsetLeft ?? 0;
      const top = viewport?.offsetTop ?? 0;
      const width = viewport?.width ?? window.innerWidth;
      const height = viewport?.height ?? window.innerHeight;
      node.style.setProperty('--menu-max-width', `${Math.max(0, width - gap * 2)}px`);
      node.style.setProperty('--menu-max-height', `${Math.max(0, height - gap * 2)}px`);
      const menuRect = node.getBoundingClientRect();
      const below = top + height - rect.bottom - gap * 2;
      const above = rect.top - top - gap * 2;
      const opensAbove = menuRect.height > below && above > below;
      const available = Math.max(0, opensAbove ? above : below);
      node.style.setProperty('--menu-max-height', `${available}px`);
      const menuHeight = Math.min(menuRect.height, available);
      const x = Math.max(
        left + gap,
        Math.min(rect.right - menuRect.width, left + width - menuRect.width - gap)
      );
      const y = opensAbove ? rect.top - gap - menuHeight : rect.bottom + gap;
      node.style.setProperty('--menu-left', `${x}px`);
      node.style.setProperty('--menu-top', `${Math.max(top + gap, y)}px`);
      node.style.visibility = 'visible';
    }
    function beforeToggle(event: Event) {
      cancelAnimationFrame(frame);
      if ((event as ToggleEvent).newState === 'open') {
        node.style.visibility = 'hidden';
        frame = requestAnimationFrame(position);
      }
    }
    function toggle() {
      position();
    }
    function scroll(event: Event) {
      if (!node.contains(event.target as Node) && node.matches(':popover-open')) node.hidePopover();
    }
    node.addEventListener('beforetoggle', beforeToggle);
    node.addEventListener('toggle', toggle);
    document.addEventListener('scroll', scroll, true);
    window.addEventListener('resize', position);
    window.visualViewport?.addEventListener('resize', position);
    window.visualViewport?.addEventListener('scroll', position);
    return {
      destroy() {
        cancelAnimationFrame(frame);
        node.removeEventListener('beforetoggle', beforeToggle);
        node.removeEventListener('toggle', toggle);
        document.removeEventListener('scroll', scroll, true);
        window.removeEventListener('resize', position);
        window.visualViewport?.removeEventListener('resize', position);
        window.visualViewport?.removeEventListener('scroll', position);
      },
    };
  }
  function choose(action: 'zoom' | 'info' | 'legend' | 'remove' | 'traced' | 'cite') {
    menu.hidePopover();
    dispatch(action);
  }
</script>

<div class="layer-menu">
  <button
    type="button"
    class="sb-btn is-icon"
    use:layerDrag={drag}
    on:keydown={keyboard}
    class:can-drag={!!drag}
    popovertarget={menuId}
    aria-label="Actions for {name}"
    title="Layer actions">⋯</button
  >
  <div id={menuId} popover="auto" class="layer-options" use:positionPopover>
    <!-- Plain rows in groups (owner, 13 Dec: the dashed boxes and the hint read as clutter):
         look · this sheet's extras · order · remove. -->
    <button type="button" class="lm-item" on:click={() => choose('zoom')}>
      <svg viewBox="0 0 24 24" aria-hidden="true"
        ><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5" /></svg
      >
      {$t('Zoom to map')}
    </button>
    <button type="button" class="lm-item" on:click={() => choose('info')}>
      <svg viewBox="0 0 24 24" aria-hidden="true"
        ><circle cx="12" cy="12" r="9" /><path d="M12 11v6M12 7.5v.5" /></svg
      >
      {$t('Info')}
    </button>
    <button type="button" class="lm-item" on:click={() => choose('legend')}>
      <svg viewBox="0 0 24 24" aria-hidden="true"
        ><path d="M4 6h2M10 6h10M4 12h2M10 12h10M4 18h2M10 18h10" /></svg
      >
      {$t('Legend')}
    </button>
    {#if cite}
      <button type="button" class="lm-item" on:click={() => choose('cite')}>
        <svg viewBox="0 0 24 24" aria-hidden="true"
          ><path
            d="M4 8V6a2 2 0 012-2h2M16 4h2a2 2 0 012 2v2M20 16v2a2 2 0 01-2 2h-2M8 20H6a2 2 0 01-2-2v-2M9 12h6"
          /></svg
        >
        {$t('Copy link to this box')}
      </button>
    {/if}
    {#if traced !== null || studioHref}
      <hr class="lm-rule" />
      {#if traced !== null}
        <button
          type="button"
          class="lm-item"
          role="menuitemcheckbox"
          aria-checked={traced}
          on:click={() => choose('traced')}
        >
          <svg viewBox="0 0 24 24" aria-hidden="true"
            ><path d="M12 3l8 4.5v9L12 21l-8-4.5v-9z" /></svg
          >
          {$t('Traced footprints')}
          <span class="lm-check" aria-hidden="true">{traced ? '✓' : ''}</span>
        </button>
      {/if}
      {#if studioHref}
        <a class="lm-item" href={studioHref}>
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 20l4-1 11-11-3-3L5 16z" /></svg>
          {$t('Open in Studio')}
        </a>
      {/if}
    {/if}
    {#if drag}
      <hr class="lm-rule" />
      <div class="lm-pair" role="group" aria-label={$t('Order')}>
        <button type="button" class="lm-item" disabled={!canUp} on:click={() => reorder(-1)}>
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 19V5M6 11l6-6 6 6" /></svg>
          {$t('Move up')}
        </button>
        <button type="button" class="lm-item" disabled={!canDown} on:click={() => reorder(1)}>
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 5v14M6 13l6 6 6-6" /></svg>
          {$t('Move down')}
        </button>
      </div>
    {/if}
    {#if removable}
      <hr class="lm-rule" />
      <button type="button" class="lm-item is-remove" on:click={() => choose('remove')}>
        <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" /></svg>
        {$t('Remove from map')}
      </button>
    {/if}
  </div>
</div>

<style>
  .can-drag {
    touch-action: none;
  }
  .layer-menu {
    flex-shrink: 0;
  }
  .layer-options {
    position: fixed;
    inset: auto;
    left: var(--menu-left, 0);
    top: var(--menu-top, 0);
    margin: 0;
    width: max-content;
    min-width: 13rem;
    max-width: var(--menu-max-width, none);
    max-height: var(--menu-max-height, none);
    box-sizing: border-box;
    overflow: auto;
    flex-direction: column;
    padding: 0.3rem;
    background: var(--sb-card-bg);
    color: var(--sb-text);
    border: var(--border-hair);
    border-radius: var(--radius-sm);
    box-shadow: var(--shadow-sm);
  }
  .layer-options:popover-open {
    display: flex;
  }
  .lm-item {
    display: flex;
    align-items: center;
    gap: 0.6rem;
    width: 100%;
    min-height: 2.25rem;
    padding: 0 0.6rem;
    box-sizing: border-box;
    background: transparent;
    color: inherit;
    border: none;
    border-radius: var(--radius-sm);
    font: inherit;
    font-size: 0.875rem;
    text-align: left;
    text-decoration: none;
    white-space: nowrap;
    cursor: pointer;
  }
  .lm-item:hover:not(:disabled),
  .lm-item:focus-visible {
    background: var(--sb-row-hover);
    outline: none;
  }
  .lm-item:disabled {
    opacity: 0.4;
    cursor: default;
  }
  .lm-item svg {
    width: 16px;
    height: 16px;
    flex-shrink: 0;
    fill: none;
    stroke: currentColor;
    stroke-width: 2;
    stroke-linecap: round;
    stroke-linejoin: round;
  }
  .lm-check {
    margin-left: auto;
    font-weight: var(--font-bold);
  }
  .lm-pair {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 0.2rem;
  }
  .lm-item.is-remove {
    color: var(--color-primary);
  }
  .lm-rule {
    width: 100%;
    margin: 0.25rem 0;
    border: none;
    border-top: var(--border-thin);
    opacity: 0.35;
  }
  /* A finger, not a mouse. */
  @media (max-width: 900px) {
    .lm-item {
      min-height: 2.75rem;
      font-size: 0.95rem;
    }
  }
</style>
