<!--
  SharePane.svelte — Share and Cite, one screen.

  Share this view, then a citation of the sheet: the whole map, or a box on it, in the style the
  reader picks (kept for next time). On a phone it is one of the quick menu's panes, so the bar at
  the foot is the way back and it carries no close button. On desktop it is a card on the map.

  "A box on it" only asks: `ExploreCiteBox` takes the drag, and the box comes back as `box`.
-->
<script lang="ts">
  import { createEventDispatcher, onDestroy } from 'svelte';
  import { locale, t } from '$lib/core/i18n';
  import { displayName } from '$lib/core/utils/displayName';
  import { readText, writeText } from '$lib/core/utils/persistence/storage';
  import type { MapListItem } from '$lib/data/maps/types';
  import { sheetPage, type CitedBox, type CiteSource } from './citeBox';
  import {
    CITE_STYLES,
    cite,
    isCiteStyle,
    partsHtml,
    partsText,
    type CiteStyle,
  } from './citeStyles';

  /** The sheet to cite; null leaves only "Share this view". */
  export let map: MapListItem | null = null;
  /** The boxed part, once one is drawn; null cites the whole map. */
  export let box: CitedBox | null = null;
  /** Why the last drag gave no box. */
  export let error = '';
  /** A sheet that can take a box is on the map. */
  export let canBox = false;
  export let isMobile = false;

  const dispatch = createEventDispatcher<{
    view: void;
    whole: void;
    box: void;
    link: { url: string; title: string };
    close: void;
  }>();

  const STYLE_KEY = 'vma-cite-style';
  const saved = readText(STYLE_KEY);
  let style: CiteStyle = isCiteStyle(saved) ? saved : 'plain';
  $: writeText(STYLE_KEY, style);

  $: src = map
    ? ({
        name: map.name,
        year: map.year,
        yearLabel: map.year_label,
        creator: map.creator,
        holder: map.holding_institution,
        slug: map.slug,
        sheetId: map.id,
      } satisfies CiteSource)
    : null;
  $: parts = src
    ? cite(style, {
        src,
        box: box && { box: box.box, link: box.link },
        origin: location.origin,
        accessed: new Date(),
        words: {
          detail: $t('detail'),
          heldBy: $t('Original held by'),
          via: 'Vietnam Map Archive',
          accessed: $t('Accessed'),
        },
        locale: $locale,
      })
    : [];
  $: link = box ? box.link : src ? sheetPage(src, location.origin) : '';
  $: canShare =
    isMobile && typeof navigator !== 'undefined' && typeof navigator.share === 'function';

  let copied: Record<string, 'done' | 'failed'> = {};
  let timer: ReturnType<typeof setTimeout> | undefined;
  onDestroy(() => clearTimeout(timer));
  function say(key: string, how: 'done' | 'failed') {
    copied = { ...copied, [key]: how };
    clearTimeout(timer);
    timer = setTimeout(() => (copied = {}), 2500);
  }
  async function copy(key: string, value: string) {
    try {
      await navigator.clipboard.writeText(value);
      say(key, 'done');
    } catch {
      say(key, 'failed');
    }
  }
  /** Plain and rich together, so the title stays italic in Word and is clean text elsewhere. */
  async function copyCitation() {
    if (!parts.some((p) => p.italic) || typeof ClipboardItem === 'undefined')
      return copy('citation', partsText(parts));
    try {
      await navigator.clipboard.write([
        new ClipboardItem({
          'text/plain': new Blob([partsText(parts)], { type: 'text/plain' }),
          'text/html': new Blob([partsHtml(parts)], { type: 'text/html' }),
        }),
      ]);
      say('citation', 'done');
    } catch {
      await copy('citation', partsText(parts));
    }
  }
  function shareLink() {
    if (!map) return;
    const title = `${map.year ? `${map.year} ` : ''}${displayName(map)} · Vietnam Map Archive`;
    dispatch('link', { url: link, title });
  }
</script>

<section
  class="share-pane"
  class:is-card={!isMobile}
  aria-label={$t('Share')}
  data-share-pane
  data-cite-ground={box?.ground}
>
  {#if !isMobile}
    <div class="head">
      <strong>{$t('Share')}</strong>
      <button
        type="button"
        class="btn is-sm is-icon is-ghost"
        on:click={() => dispatch('close')}
        aria-label={$t('Close')}>×</button
      >
    </div>
  {/if}
  <button type="button" class="btn is-block" on:click={() => dispatch('view')}>
    {$t('Share this view')}
  </button>

  {#if map}
    <div class="cite">
      <strong class="title">{$t('Cite')}</strong>
      <p class="sheet" title={map.name}>{map.year ? `${map.year} · ` : ''}{displayName(map)}</p>
      <div class="what" role="group" aria-label={$t('Cite')}>
        <button
          type="button"
          class="chip"
          class:is-on={!box && !error}
          aria-pressed={!box && !error}
          on:click={() => dispatch('whole')}>{$t('The whole map')}</button
        >
        {#if canBox}
          <button
            type="button"
            class="chip"
            class:is-on={!!box}
            aria-pressed={!!box}
            on:click={() => dispatch('box')}
            >{box ? $t('Draw another box') : $t('A box on it')}</button
          >
        {/if}
      </div>
      {#if error}
        <p class="note" role="alert">{error}</p>
      {:else}
        {#if box}
          <img
            class="preview"
            src={box.preview}
            alt={$t('The boxed part of the scan')}
            data-cite-preview
          />
          {#if box.cut}
            <p class="note">{$t('The box ran past the edge of the scan and was cut there.')}</p>
          {/if}
        {/if}

        <div class="field">
          <label class="sr-only" for="cite-style">{$t('Citation style')}</label>
          <select id="cite-style" class="value" bind:value={style} data-cite-style>
            {#each CITE_STYLES as s (s.id)}
              <option value={s.id}>{s.id === 'plain' ? $t('Plain text') : s.label}</option>
            {/each}
          </select>
          <button type="button" class="btn is-sm" on:click={copyCitation}>
            {copied.citation === 'done'
              ? $t('Copied')
              : copied.citation === 'failed'
                ? $t('Could not copy')
                : $t('Copy')}
          </button>
        </div>
        <p
          class="value citation"
          class:is-code={style === 'bibtex' || style === 'ris'}
          data-cite-citation
        >
          {#each parts as part, i (i)}{#if part.italic}<i>{part.text}</i
              >{:else}{part.text}{/if}{/each}
        </p>

        <label class="label" for="cite-link"
          >{box ? $t('Link to this box') : $t('Link to this map')}</label
        >
        <div class="field">
          <input
            id="cite-link"
            class="value"
            readonly
            value={link}
            data-cite-link
            on:focus={(e) => e.currentTarget.select()}
          />
          {#if canShare}
            <button type="button" class="btn is-sm" on:click={shareLink}>{$t('Share')}</button>
          {/if}
          <button type="button" class="btn is-sm" on:click={() => copy('link', link)}>
            {copied.link === 'done'
              ? $t('Link copied')
              : copied.link === 'failed'
                ? $t('Could not copy')
                : $t('Copy')}
          </button>
        </div>
        {#if box}
          <label class="label" for="cite-text">{$t('The box as text')}</label>
          <div class="field">
            <input
              id="cite-text"
              class="value"
              readonly
              value={box.text}
              data-cite-text
              on:focus={(e) => e.currentTarget.select()}
            />
            <button type="button" class="btn is-sm" on:click={() => box && copy('text', box.text)}>
              {copied.text === 'done'
                ? $t('Copied')
                : copied.text === 'failed'
                  ? $t('Could not copy')
                  : $t('Copy')}
            </button>
          </div>
          <a class="explore-link" href={box.explore} data-cite-explore
            >{$t('Open this place in Explore')}</a
          >
        {/if}
      {/if}
    </div>
  {/if}
</section>

<style>
  .share-pane,
  .cite {
    display: flex;
    flex-direction: column;
    gap: 0.5rem;
  }
  .share-pane {
    padding: var(--space-2);
    color: var(--sb-text);
  }
  .share-pane.is-card {
    position: absolute;
    z-index: 45;
    left: 0.75rem;
    bottom: 5.5rem;
    box-sizing: border-box;
    width: min(22rem, calc(100% - 1.5rem));
    max-height: calc(100% - 7rem);
    overflow: auto;
    padding: 0.75rem;
    background: var(--sb-card-bg);
    border: var(--border-hair);
    border-radius: var(--radius);
  }
  .head {
    display: flex;
    align-items: center;
    justify-content: space-between;
  }
  .cite {
    padding-top: 0.75rem;
    border-top: var(--border-hair);
  }
  p {
    margin: 0;
  }
  .sheet {
    font-size: var(--text-sm);
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }
  .what {
    display: grid;
    grid-auto-flow: column;
    grid-auto-columns: 1fr;
    gap: 0.4rem;
  }
  .note {
    font-size: var(--text-sm);
  }
  .preview {
    display: block;
    max-width: 100%;
    max-height: 8rem;
    margin: 0 auto;
    border: var(--border-hair);
  }
  .label {
    margin-bottom: -0.3rem;
    font-size: var(--text-xs);
    color: var(--color-gray-500);
  }
  .sr-only {
    position: absolute;
    width: 1px;
    height: 1px;
    overflow: hidden;
    clip-path: inset(50%);
    white-space: nowrap;
  }
  .field {
    display: flex;
    gap: 0.4rem;
    align-items: stretch;
  }
  .value {
    flex: 1;
    min-width: 0;
    box-sizing: border-box;
    padding: 0.4rem 0.5rem;
    border: var(--border-hair);
    border-radius: var(--radius);
    background: var(--sb-card-bg);
    color: inherit;
    font: inherit;
    font-size: var(--text-sm);
    text-overflow: ellipsis;
  }
  .citation {
    flex: none;
    line-height: 1.4;
    overflow-wrap: anywhere;
    user-select: all;
  }
  .citation.is-code {
    white-space: pre-wrap;
    font-size: var(--text-xs);
  }
  .explore-link {
    font-size: var(--text-sm);
    text-decoration: underline;
  }
</style>
