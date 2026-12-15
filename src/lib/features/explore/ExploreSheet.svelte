<!--
  ExploreSheet.svelte — empty-state CTA card.

  Rendered only when the user is in location mode, GPS resolved, the
  catalogue is loaded, and no archival map covers the user's point. In
  every other state the Browse + Layers panels carry the meaning, so the
  sheet just adds noise — its only job here is to give the user a useful
  way out: suggest a map, or jump back to Saigon (which has dense coverage).
-->
<script lang="ts">
  import { t } from '$lib/core/i18n';
  import { createEventDispatcher } from 'svelte';

  export let userLocation: [number, number] | null = null;

  const dispatch = createEventDispatcher<{ jumpToSaigon: void }>();

  $: scoutHref = userLocation
    ? `/contribute/scout?near=${userLocation[1].toFixed(5)},${userLocation[0].toFixed(5)}`
    : '/contribute/scout';
</script>

<div class="card">
  <strong class="title">{$t('No archival map of this exact spot — yet.')}</strong>
  <p class="hint">
    {$t(
      "VMA's archive doesn't yet hold a map covering your point. Browse the full archive for maps elsewhere, or suggest a source we should add."
    )}
  </p>
  <div class="actions">
    <a class="sb-btn is-primary" href={scoutHref}>{$t('Suggest a map here')}</a>
    <button type="button" class="sb-btn" on:click={() => dispatch('jumpToSaigon')}>
      Jump to Saigon
    </button>
  </div>
</div>

<style>
  .card {
    position: absolute;
    top: 0.75rem;
    left: 50%;
    transform: translateX(-50%);
    width: min(440px, calc(100vw - 1.5rem));
    background: var(--sb-card-bg);
    color: var(--sb-text);
    border: var(--border-hair);
    border-radius: var(--sb-radius);
    padding: 0.65rem 0.85rem 0.8rem;
    z-index: 90;
  }
  @media (min-width: 900px) {
    .card {
      left: auto;
      right: 1rem;
      top: 1rem;
      transform: none;
    }
  }

  .title {
    display: block;
    margin-bottom: 0.35rem;
    font-family: var(--sb-font-display);
    font-size: var(--text-base);
    font-weight: var(--font-extrabold);
    line-height: 1.25;
  }
  .hint {
    margin: 0 0 0.55rem;
    font-size: 0.86rem;
    line-height: 1.4;
    color: var(--sb-text-meta);
  }

  .actions {
    display: flex;
    gap: 0.5rem;
    flex-wrap: wrap;
  }
  /* Layout only — the two ways out share the card's width. */
  .actions .sb-btn {
    flex: 1;
  }
</style>
