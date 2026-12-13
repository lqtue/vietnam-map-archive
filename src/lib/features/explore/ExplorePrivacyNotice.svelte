<!--
  ExplorePrivacyNotice.svelte — the location explainer, with two paths:

    • Use my location → triggers the browser GPS prompt and centres on
      the user.
    • Not now        → stays on the map.

  It opens only when asked for: the page's locate button (desktop: the round
  button under Share; phone: the "Your location" quick-action tile) calls
  `ask()`. That is the first use of location, so the privacy text shows then.

  A reader who has never chosen is not asked anything on arrival, on a phone
  or a desktop (owner, 13 Dec): the first view is the map, with the default
  view taken and one plan on it (the page's `openFeaturedSheet`). A stored
  choice (`vma-explore-welcome-ack-v2`) is still honoured: 'location' turns
  tracking on, 'all' takes the default view.
-->
<script lang="ts">
  import { t } from '$lib/core/i18n';
  import { createEventDispatcher, onMount } from 'svelte';
  import { browser } from '$app/environment';
  import { readText, writeText } from '$lib/core/utils/persistence/storage';
  import { WELCOME_KEY } from './exploreFeatured';

  const STORAGE_KEY = WELCOME_KEY;
  type Choice = 'location' | 'all';
  const dispatch = createEventDispatcher<{ allow: { asked: boolean }; skip: { quiet: boolean } }>();

  /** On arrival, act on the stored choice, or take the default view. Off for a shared link. */
  export let auto = true;

  let visible = false;
  let dontShowAgain = true;

  onMount(() => {
    if (!browser || !auto) return;
    const prev = readText(STORAGE_KEY) as Choice | null;
    if (prev === 'location') {
      dispatch('allow', { asked: false });
      return;
    }
    if (prev === 'all') {
      dispatch('skip', { quiet: false });
      return;
    }
    dispatch('skip', { quiet: true });
  });

  /** Open the explainer on request (the locate button or tile). */
  export function ask() {
    visible = true;
  }

  function chooseLocation() {
    if (browser && dontShowAgain) writeText(STORAGE_KEY, 'location');
    visible = false;
    dispatch('allow', { asked: true });
  }
  /** "Not now" is not a standing choice: it stays on the map. */
  function close() {
    visible = false;
  }
</script>

{#if visible}
  <div class="backdrop" role="presentation" on:click={close}></div>
  <div class="modal" role="dialog" aria-modal="true" aria-labelledby="welcome-title">
    <h2 id="welcome-title">{$t('Use my location')}</h2>
    <p class="lede">{$t('Centre the map on where you are and list the maps that cover it.')}</p>

    <div class="choices">
      <button type="button" class="choice primary" on:click={chooseLocation}>
        <span class="choice-body">
          <strong>{$t('Use my location')}</strong>
        </span>
      </button>

      <button type="button" class="choice" on:click={close}>
        <span class="choice-body">
          <strong>{$t('Not now')}</strong>
        </span>
      </button>
    </div>

    <details class="privacy" open>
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
