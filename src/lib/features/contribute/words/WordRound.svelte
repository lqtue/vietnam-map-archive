<!--
  WordRound.svelte — three crops of a map, one at a time: type the word, press Enter.

  The round is sent once, at the end, with one bot check. Nothing here knows which crops have a
  known answer, and the reader is never told right or wrong (`$lib/server/wordRound.ts`).

  ponytail: a round lives in memory, so closing the tab loses at most two words.
-->
<script lang="ts">
  import { onMount, tick } from 'svelte';
  import { locale, t } from '$lib/core/i18n';
  import { turnstile } from './turnstile';

  type Item = { item_id: string; bound: string; payload: { img: string } };
  type Answer = {
    item_id: string;
    bound: string;
    text: string | null;
    shown_at: number;
    decided_at: number;
    hidden_ms: number;
  };
  type Stage = 'loading' | 'unloaded' | 'reading' | 'sending' | 'thanks' | 'empty';

  const VISITOR_KEY = 'vma-reader';
  const API = '/api/contribute/words';

  let stage: Stage = 'loading';
  let failed = false;
  let siteKey = '';
  let items: Item[] = [];
  let answers: Answer[] = [];
  let at = 0;
  let round = '';
  let visitor = '';
  let typed = '';
  let shownAt = 0;
  let hiddenMs = 0;
  let hiddenSince = 0;
  let wordsRead = 0;
  let attempt = 0;
  let input: HTMLInputElement;

  $: item = items[at];

  /** A random id for this browser, so nobody is counted twice on one word. Not tied to a person. */
  function visitorId(): string {
    try {
      const kept = localStorage.getItem(VISITOR_KEY);
      if (kept) return kept;
      const made = crypto.randomUUID();
      localStorage.setItem(VISITOR_KEY, made);
      return made;
    } catch {
      return visitor || crypto.randomUUID();
    }
  }

  async function begin() {
    stage = 'loading';
    visitor = visitorId();
    try {
      const res = await fetch(`${API}?visitor=${visitor}`);
      if (!res.ok) throw new Error(String(res.status));
      ({ siteKey, items } = await res.json());
    } catch {
      stage = 'unloaded';
      return;
    }
    answers = [];
    round = crypto.randomUUID();
    if (items.length) await show(0);
    else stage = 'empty';
  }

  async function show(index: number) {
    at = index;
    typed = answers[index]?.text ?? '';
    shownAt = 0;
    hiddenMs = 0;
    stage = 'reading';
    await tick();
    input?.focus({ preventScroll: true });
  }

  function answer(text: string | null) {
    const now = Date.now();
    const { item_id, bound } = item;
    const given = { item_id, bound, text, shown_at: shownAt, decided_at: now, hidden_ms: hiddenMs };
    answers = [...answers.slice(0, at), given, ...answers.slice(at + 1)];
    if (at + 1 < items.length) show(at + 1);
    else {
      failed = false;
      attempt += 1;
      stage = 'sending';
    }
  }

  function submitTyped() {
    // A letter or a digit: the server refuses a reading with neither.
    if (/[\p{L}\p{N}]/u.test(typed) && shownAt) answer(typed.trim());
    else input?.focus();
  }

  async function send(token: string) {
    try {
      const res = await fetch(API, {
        method: 'POST',
        headers: { 'content-type': 'application/json' },
        body: JSON.stringify({ visitor, round, token, answers }),
      });
      if (!res.ok) throw new Error(String(res.status));
      wordsRead += answers.filter((a) => a.text !== null).length;
      stage = 'thanks';
    } catch {
      failed = true;
    }
  }

  /** A token works once, so a retry draws the check again (`{#key attempt}`). */
  function retrySend() {
    failed = false;
    attempt += 1;
  }

  function trackHidden() {
    if (document.hidden) hiddenSince = Date.now();
    else if (hiddenSince) {
      hiddenMs += Date.now() - hiddenSince;
      hiddenSince = 0;
    }
  }
  onMount(begin);
</script>

<svelte:document on:visibilitychange={trackHidden} />

<section class="word-round" aria-live="polite">
  {#if stage === 'loading'}
    <p class="note">{$t('Loading…')}</p>
  {:else if stage === 'unloaded'}
    <p class="error" role="alert">{$t('The words could not be loaded. Please try again.')}</p>
    <button class="btn is-primary" on:click={begin}>{$t('Try again')}</button>
  {:else if stage === 'reading'}
    <p class="note">{at + 1} / {items.length}</p>
    {#key item.item_id}
      <img src={item.payload.img} alt="" on:load={() => (shownAt = Date.now())} />
    {/key}
    <form on:submit|preventDefault={submitTyped}>
      <label for="word">{$t('What is printed here?')}</label>
      <input
        id="word"
        bind:this={input}
        bind:value={typed}
        maxlength="200"
        autocomplete="off"
        autocapitalize="off"
        spellcheck="false"
        enterkeyhint="next"
      />
      <div class="actions">
        <button class="btn is-primary">{$t('Next')}</button>
        <button type="button" class="btn" disabled={!shownAt} on:click={() => answer(null)}>
          {$t('Can’t read it')}
        </button>
        {#if at > 0}
          <button type="button" class="btn is-ghost" on:click={() => show(at - 1)}>
            {$t('Back')}
          </button>
        {/if}
      </div>
    </form>
    <p class="note">
      {$t(
        'Type the large words in the middle, as printed. Leave out accents if you cannot type them, and please do not look anything up.'
      )}
    </p>
    <p class="note">
      {$t(
        'No account, no name: this browser keeps a random number so that you do not get the same word twice. What you type is released as open data (CC0) once checked.'
      )}
    </p>
  {:else if stage === 'sending'}
    {#if failed}
      <p class="error" role="alert">{$t('Your words were not saved yet.')}</p>
      <button class="btn is-primary" on:click={retrySend}>{$t('Try again')}</button>
    {:else}
      <p class="lead">{$t('Saving your words…')}</p>
      {#key attempt}
        <div
          use:turnstile={{
            siteKey,
            language: $locale,
            onToken: send,
            onFail: () => (failed = true),
          }}
        ></div>
      {/key}
    {/if}
  {:else if stage === 'thanks'}
    <p class="lead">{$t('Thank you. You have read {N} words today.', { N: wordsRead })}</p>
    <p>
      {$t('When someone else reads the same word the same way, it goes to the archive to check.')}
    </p>
    <div class="actions">
      <button class="btn is-primary is-lg" on:click={begin}>{$t('Read three more')}</button>
      <a class="btn" href="/explore">{$t('See the maps')}</a>
    </div>
  {:else}
    <p class="lead">{$t('There are no words left for you to read just now. Thank you.')}</p>
    <a class="btn" href="/explore">{$t('See the maps')}</a>
  {/if}
</section>

<style>
  .word-round {
    max-width: 40rem;
  }
  .lead {
    font-size: var(--text-lg);
  }
  .note {
    font-size: var(--text-sm);
    color: var(--color-gray-500);
    margin-top: 1rem;
  }
  .error {
    color: var(--color-primary);
  }
  img {
    display: block;
    max-width: 100%;
    max-height: 40vh;
    margin-block: 0.75rem 1rem;
    border: var(--border-hair);
  }
  label {
    display: block;
    margin-bottom: 0.4rem;
    font-weight: 700;
  }
  input {
    width: 100%;
    box-sizing: border-box;
    padding: 0.7rem;
    font: inherit;
    font-size: var(--text-lg);
    color: var(--color-text);
    background: var(--color-white);
    border: var(--border-hair);
  }
  .actions {
    display: flex;
    flex-wrap: wrap;
    gap: 0.5rem;
    margin-top: 0.75rem;
  }
</style>
