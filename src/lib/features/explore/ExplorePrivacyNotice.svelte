<!--
  ExplorePrivacyNotice.svelte — welcome chooser shown on first arrival to
  /explore. Offers two paths:

    • Use my location → triggers the browser GPS prompt and centres on
      the user.
    • Show all maps  → skips GPS, frames the default view (Saigon
      centre) and opens Browse so the user can pick any map across the
      archive (VMA covers Saigon AND other regions).

  Includes the privacy explainer for the location path. Ack persists in
  localStorage under `vma-explore-welcome-ack-v2` so returning users skip
  straight to their previously chosen mode.

  On a phone the first view is the map, not this sheet: a reader who came for
  one city plan should not have to answer a question about GPS first. The
  default view is taken (as "Show all maps"), and "Use my location" is a small
  button over the map that opens the same explainer when asked for.
-->
<script lang="ts">
  import { t } from '$lib/core/i18n';
  import { createEventDispatcher, onMount } from 'svelte';
  import { browser } from '$app/environment';
  import { readText, writeText } from '$lib/core/utils/persistence/storage';

  const STORAGE_KEY = 'vma-explore-welcome-ack-v2';
  type Choice = 'location' | 'all';
  const dispatch = createEventDispatcher<{ allow: void; skip: { quiet: boolean } }>();

  let visible = false;
  let dontShowAgain = true;
  /** A phone start: no sheet over the first view; the question waits behind a button. */
  let quiet = false;
  /** The sheet was opened from that button, not shown on arrival. */
  let asking = false;

  onMount(() => {
    if (!browser) return;
    const prev = readText(STORAGE_KEY) as Choice | null;
    if (prev === 'location') {
      dispatch('allow');
      return;
    }
    if (prev === 'all') {
      dispatch('skip', { quiet: false });
      return;
    }
    // Same breakpoint as ToolLayout's drawer stack.
    if (window.matchMedia('(max-width: 900px)').matches) {
      quiet = true;
      dispatch('skip', { quiet: true });
      return;
    }
    visible = true;
  });

  function ask() {
    asking = true;
    visible = true;
  }

  function persist(choice: Choice) {
    if (!browser || !dontShowAgain) return;
    writeText(STORAGE_KEY, choice);
  }

  function chooseLocation() {
    persist('location');
    visible = false;
    quiet = false;
    dispatch('allow');
  }
  function chooseAll() {
    visible = false;
    // "Not now" from the button is not a standing choice: it stays on the map.
    if (asking) return;
    persist('all');
    dispatch('skip', { quiet: false });
  }
</script>

{#if quiet && !visible}
  <button type="button" class="locate" on:click={ask}>
    <svg
      width="14"
      height="14"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      stroke-width="2"
      aria-hidden="true"
    >
      <circle cx="12" cy="12" r="3" /><path d="M12 2v4M12 18v4M2 12h4M18 12h4" />
    </svg>
    {$t('Use my location')}
  </button>
{/if}

{#if visible}
  <div class="backdrop" role="presentation" on:click={asking ? chooseAll : undefined}></div>
  <div class="modal" role="dialog" aria-modal="true" aria-labelledby="welcome-title">
    <h2 id="welcome-title">{asking ? $t('Use my location') : $t('Explore the archive')}</h2>
    <p class="lede">
      {asking
        ? $t('Centre the map on where you are and list the maps that cover it.')
        : $t(
            "Browse VMA's historical maps of Vietnam — Saigon, Hanoi, Huế, Cambodia and beyond. Pick how you want to start."
          )}
    </p>

    <div class="choices">
      <button type="button" class="choice primary" on:click={chooseLocation}>
        <span class="choice-body">
          <strong>{$t('Use my location')}</strong>
          {#if !asking}
            <span>{$t("Centre on where I'm standing and surface the maps that cover it.")}</span>
          {/if}
        </span>
      </button>

      <button type="button" class="choice" on:click={chooseAll}>
        <span class="choice-body">
          {#if asking}
            <strong>{$t('Not now')}</strong>
          {:else}
            <strong>{$t('Show all maps')}</strong>
            <span>{$t('Skip GPS — browse the whole archive and pick anywhere on Earth.')}</span>
          {/if}
        </span>
      </button>
    </div>

    <details class="privacy" open={asking}>
      <summary>{$t('What happens when I share my location?')}</summary>
      <ul>
        <li><strong>What:</strong> approximate device location, only while this tab is open.</li>
        <li><strong>Where:</strong> stays on your device — never sent to a server.</li>
        <li>
          <strong>Stop anytime:</strong> switch off <strong>GPS on</strong> in the Controls panel, or
          revoke the permission in your browser.
        </li>
      </ul>
    </details>

    <label class="ack-row">
      <input type="checkbox" bind:checked={dontShowAgain} />
      <span>{$t('Remember my choice on this device')}</span>
    </label>
  </div>
{/if}

<style>
  .backdrop {
    position: fixed;
    inset: 0;
    background: rgba(20, 20, 20, 0.45);
    z-index: 200;
  }
  /* A small button over the map, under the drawer tabs' z-index so an open
     drawer covers it. `4.25rem` clears the closed tab row. */
  .locate {
    position: fixed;
    left: 0.75rem;
    bottom: calc(4.25rem + env(safe-area-inset-bottom, 0px));
    z-index: 30;
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    padding: 0.45rem 0.8rem;
    background: var(--sb-card-bg);
    color: var(--sb-text);
    border: var(--border-thin);
    border-radius: var(--radius-md);
    box-shadow: var(--shadow-solid-xs);
    font-family: inherit;
    font-size: var(--text-sm);
    font-weight: var(--font-bold);
    cursor: pointer;
  }
  .modal {
    position: fixed;
    left: 50%;
    bottom: 0;
    transform: translateX(-50%);
    width: min(460px, 100vw);
    background: var(--sb-card-bg);
    color: var(--sb-text);
    border: var(--border-thin);
    border-bottom: none;
    border-top-left-radius: var(--radius-md);
    border-top-right-radius: var(--radius-md);
    box-shadow: 0 -6px 0 var(--color-border);
    padding: 1.05rem 1.1rem 1.25rem;
    z-index: 201;
    max-height: 90vh;
    overflow-y: auto;
  }
  @media (min-width: 600px) {
    .modal {
      bottom: 50%;
      transform: translate(-50%, 50%);
      border: var(--border-thin);
      border-radius: var(--radius-md);
      box-shadow: var(--shadow-solid-sm);
    }
  }

  h2 {
    margin: 0 0 0.4rem;
    font-family: var(--sb-font-display);
    font-size: var(--text-xl);
    font-weight: var(--font-extrabold);
  }
  .lede {
    margin: 0 0 0.85rem;
    font-size: 0.92rem;
    color: var(--sb-text-meta);
    line-height: 1.4;
  }

  .choices {
    display: flex;
    flex-direction: column;
    gap: 0.55rem;
    margin-bottom: 0.85rem;
  }
  .choice {
    display: flex;
    align-items: center;
    gap: 0.7rem;
    width: 100%;
    text-align: left;
    padding: 0.8rem 0.85rem;
    background: var(--sb-card-bg);
    border: var(--border-thin);
    border-radius: var(--radius-sm);
    box-shadow: var(--shadow-solid-sm);
    font-family: inherit;
    cursor: pointer;
    color: var(--sb-text);
  }
  .choice.primary {
    background: var(--sb-accent-warm);
    color: var(--color-white);
  }
  .choice:active {
    transform: translate(2px, 2px);
    box-shadow: var(--shadow-solid-xs);
  }
  .choice-body {
    display: flex;
    flex-direction: column;
    gap: 0.15rem;
    min-width: 0;
  }
  .choice-body strong {
    font-size: 0.98rem;
    font-weight: var(--font-extrabold);
  }
  .choice-body span {
    font-size: 0.82rem;
    opacity: 0.85;
    line-height: 1.35;
  }

  .privacy {
    margin-bottom: 0.75rem;
    font-size: var(--text-sm);
  }
  .privacy summary {
    cursor: pointer;
    font-weight: var(--font-bold);
    color: var(--sb-accent);
    padding: 0.3rem 0;
  }
  .privacy ul {
    list-style: none;
    padding: 0.4rem 0 0;
    margin: 0;
    display: flex;
    flex-direction: column;
    gap: 0.4rem;
    line-height: 1.4;
  }
  .privacy li {
    padding-left: 0.7rem;
    border-left: 2.5px solid var(--sb-accent-warm);
  }

  .ack-row {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    font-size: 0.84rem;
    cursor: pointer;
    user-select: none;
  }
  .ack-row input {
    width: 16px;
    height: 16px;
    accent-color: var(--sb-accent-warm);
  }
</style>
