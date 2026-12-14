<!--
  FilterBar.svelte — the search box, the "Filters" disclosure and the reset
  link, as one component. `ArchiveFilters` (the map list) and the legend list
  both wear it, so the two rails of a /scan tool read as one design; before,
  the legend had a bare `<input type="search">` and a row of selects of its own.

  It owns no state. The query is two-way; the dropdowns are the default slot
  and are the caller's own `<select>`s (styled here with `:global`, because a
  slotted element is the caller's, not this component's).
-->
<script lang="ts">
  import { createEventDispatcher } from 'svelte';
  import { t } from '$lib/core/i18n';

  export let query = '';
  export let placeholder = '';
  export let searchLabel = '';
  /** How many filters inside the disclosure are set — the number on the summary. */
  export let active = 0;
  /** Draw the search box. A caller with a field of its own (the /catalog sidebar picker) turns it off. */
  export let showSearch = true;
  /** A read is in flight: a small spinner and a live-region word sit in the field, before its ×. */
  export let busy = false;
  /** Show the reset link. */
  export let resettable = false;
  /** No "Filters" disclosure: the default slot and `more` sit in the open. The caller folds its own controls. */
  export let flat = false;
  /** Phone: the field and the caller's `before` control share one row (the field takes the free width); everything else wraps under it. */
  export let phone = false;

  const dispatch = createEventDispatcher<{ reset: void }>();
</script>

<div class="filters" class:is-phone={phone}>
  {#if showSearch}
    <label class="sb-search">
      <svg
        viewBox="0 0 24 24"
        width="16"
        height="16"
        fill="none"
        stroke="currentColor"
        stroke-width="2.5"
        stroke-linecap="round"
        aria-hidden="true"
      >
        <circle cx="11" cy="11" r="7" />
        <line x1="21" y1="21" x2="16.65" y2="16.65" />
      </svg>
      <input
        class="sb-search-input"
        type="search"
        {placeholder}
        aria-label={searchLabel || placeholder}
        bind:value={query}
      />
      {#if busy}
        <span class="field-status" role="status" aria-live="polite">
          <span class="spinner" aria-hidden="true"></span>
          <span class="sr-only">{$t('Searching…')}</span>
        </span>
      {/if}
      {#if query}
        <button
          type="button"
          class="sb-search-clear"
          on:click={() => (query = '')}
          aria-label={$t('Clear')}>×</button
        >
      {/if}
    </label>
  {/if}
  <!-- Controls that stay visible when the disclosure is folded (a caller's primary facet). -->
  <slot name="before" />
  {#if flat}
    <slot />
    <slot name="more" />
  {:else}
    <details class="sb-more">
      <summary
        >{$t('Filters')}{#if active}
          · {active}{/if}</summary
      >
      <div class="dropdowns"><slot /></div>
      <!-- Anything that is not a select, under them: the year bars. -->
      <slot name="more" />
    </details>
  {/if}
</div>

{#if resettable}
  <div class="reset-row">
    <button type="button" class="reset" on:click={() => dispatch('reset')}
      >{$t('Reset filters')}</button
    >
  </div>
{/if}

<style>
  /* No `gap`: `.sb-more` brings its own vertical margin, and doubling the two
     is what separates the search box from the disclosure under it. */
  .filters {
    display: flex;
    flex-direction: column;
  }
  .filters.is-phone {
    flex-direction: row;
    flex-wrap: wrap;
    align-items: center;
    gap: 0.5rem;
  }
  .filters.is-phone .sb-search {
    flex: 1 1 0;
    min-width: 0;
    min-height: 44px;
    box-sizing: border-box;
  }
  /* 16px keeps iOS from zooming on focus; the field draws its own ×. */
  .filters.is-phone .sb-search-input {
    font-size: 1rem;
  }
  .filters.is-phone .sb-search-input::-webkit-search-cancel-button {
    display: none;
  }
  /* The field's own busy mark. */
  .field-status {
    display: inline-flex;
    align-items: center;
  }
  .field-status .spinner {
    --spinner-size: 14px;
    --spinner-thickness: 2px;
  }
  .dropdowns {
    display: flex;
    gap: 0.4rem;
    flex-wrap: wrap;
    padding-top: 0.3rem;
  }
  /* `max-width` because the same controls sit on a 1280px page as well as in a
     300px rail: without it each one grew to 400px of chrome around two words.
     The 110px basis is still what makes them wrap in the rail. */
  .dropdowns :global(select) {
    flex: 1 1 110px;
    max-width: 240px;
    padding: 0.35rem 0.45rem;
    font-family: inherit;
    font-size: 0.82rem;
    background: var(--sb-card-bg);
    border: var(--border-thin);
    border-radius: var(--sb-radius-sm);
    box-shadow: 1px 1px 0 var(--shadow-ink);
    cursor: pointer;
  }

  /* Its own row, so the link sits under the bar it resets whether or not the
     list beside it has a count to show. */
  .reset-row {
    display: flex;
    justify-content: flex-end;
  }
  .reset {
    background: transparent;
    border: none;
    padding: 0;
    font: inherit;
    font-size: 0.76rem;
    font-weight: var(--font-bold);
    color: var(--sb-accent);
    text-decoration: underline;
    cursor: pointer;
  }
</style>
