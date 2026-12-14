<script lang="ts">
  import { createEventDispatcher } from 'svelte';
  import { t } from '$lib/core/i18n';

  /** Share, on phone and desktop: this view, or a box on the sheet (only when a placed sheet is on the map). */
  export let citeAvailable = false;

  const dispatch = createEventDispatcher<{ share: void; cite: void; close: void }>();

  function pick(kind: 'share' | 'cite') {
    dispatch(kind);
    dispatch('close');
  }

  function onKeydown(e: KeyboardEvent) {
    if (e.key === 'Escape') dispatch('close');
  }
</script>

<svelte:window on:keydown={onKeydown} />

<!-- The scrim takes a tap outside the card as a dismissal. -->
<button
  type="button"
  class="share-scrim"
  aria-label={$t('Close')}
  on:click={() => dispatch('close')}
></button>
<div class="share-choice" role="dialog" aria-label={$t('Share')} data-share-choice>
  <button type="button" class="btn share-option" on:click={() => pick('share')}>
    {$t('Share this view')}
  </button>
  {#if citeAvailable}
    <button type="button" class="btn share-option" on:click={() => pick('cite')}>
      {$t('Cite a box on this sheet')}
    </button>
  {/if}
  <button type="button" class="share-close" on:click={() => dispatch('close')}>
    {$t('Close')}
  </button>
</div>

<style>
  .share-scrim {
    position: absolute;
    inset: 0;
    z-index: 40;
    background: transparent;
    border: 0;
    padding: 0;
    cursor: default;
  }
  .share-choice {
    position: absolute;
    left: 50%;
    top: 50%;
    transform: translate(-50%, -50%);
    z-index: 41;
    display: flex;
    flex-direction: column;
    gap: 0.5rem;
    width: min(18rem, calc(100% - 2rem));
    padding: 0.75rem;
    background: var(--sb-card-bg);
    color: var(--sb-text);
    border: var(--border-hair);
    border-radius: var(--radius-md);
  }
  .share-option {
    width: 100%;
    justify-content: center;
  }
  .share-close {
    align-self: center;
    background: none;
    border: 0;
    padding: 0.25rem 0.5rem;
    color: var(--color-text-muted, inherit);
    font: inherit;
    font-size: var(--text-sm);
    cursor: pointer;
  }
  .share-close:hover {
    text-decoration: underline;
  }
</style>
