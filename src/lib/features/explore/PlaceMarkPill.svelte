<!--
  PlaceMarkPill.svelte — a small pill over the map while a searched place is
  marked: its name and a × that takes the pin away. The pin can be removed from
  the search pane, by tapping it, or here; this is the one that is always in
  sight, with the pane shut.

  Phone: bottom left, above the quick-actions bar (the opacity slider takes the
  right). Desktop: bottom centre of the map. It stays under the phone's panes.
-->
<script lang="ts">
  import { t } from '$lib/core/i18n';
  import { createEventDispatcher } from 'svelte';

  const dispatch = createEventDispatcher<{ clear: void }>();

  /** The place's short name; blank falls back to a plain word. */
  export let label = '';
</script>

<div class="pill" role="status">
  <span class="pin" aria-hidden="true"></span>
  <span class="name">{label || $t('Place on the map')}</span>
  <button
    type="button"
    class="x"
    aria-label={$t('Clear place')}
    title={$t('Clear place')}
    on:click={() => dispatch('clear')}>×</button
  >
</div>

<style>
  .pill {
    position: absolute;
    left: 50%;
    bottom: 2.25rem;
    transform: translateX(-50%);
    z-index: 45;
    display: flex;
    align-items: center;
    gap: 0.4rem;
    max-width: min(22rem, 80%);
    box-sizing: border-box;
    height: 44px;
    padding: 0 0.25rem 0 0.7rem;
    background: var(--sb-card-bg);
    color: var(--sb-text);
    border: var(--border-thin);
    border-radius: 22px;
    box-shadow: var(--shadow-solid-xs);
    font-size: var(--text-sm);
    font-weight: var(--font-semibold);
  }
  .pin {
    flex: none;
    width: 12px;
    height: 12px;
    background: var(--color-primary);
    border: 2px solid var(--color-text);
    border-radius: 50% 50% 50% 0;
    transform: rotate(-45deg);
  }
  .name {
    min-width: 0;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }
  .x {
    flex: none;
    width: 36px;
    height: 36px;
    padding: 0;
    background: transparent;
    color: inherit;
    border: none;
    border-radius: 50%;
    font-size: 1.4rem;
    line-height: 1;
    cursor: pointer;
  }
  .x:hover {
    background: var(--sb-row-hover);
  }
  .x:focus-visible {
    outline: 2px solid var(--sb-accent);
  }

  /* Phone: fixed, left of the opacity slider and above the bar it clears. */
  @media (max-width: 899px) {
    .pill {
      position: fixed;
      left: 0.75rem;
      bottom: calc(
        clamp(40px, 7vh, 52px) + env(safe-area-inset-bottom) + var(--measurement-bar-h, 0px) +
          2.25rem
      );
      transform: none;
      max-width: calc(100% - 11rem - 2rem);
    }
  }
</style>
