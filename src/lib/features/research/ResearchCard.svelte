<!--
  ResearchCard.svelte — one line of work on /research.

  Closed: status, title and a one-line headline. Open: the question, the full
  result with its numbers, and the studies it rests on with where each one's
  files are. A study kept outside the public repository
  says so instead of hiding: the card still names it. The data and its rules
  are in `src/routes/(editorial)/research/cards.ts`.
-->
<script lang="ts">
  import { t } from '$lib/core/i18n';

  export let title: string;
  export let headline: string;
  export let question: string;
  export let status: 'done' | 'partial' | 'waiting' | 'stopped';
  export let result: string;
  export let studies: { key: string; label: string; where: string; source: string }[];
  export let posts: { slug: string; title: string }[] = [];
  export let project = '';

  /** Literal keys, so the i18n test can see each one is used. */
  $: statusLabel = {
    done: $t('Done'),
    partial: $t('In progress'),
    waiting: $t('Waiting'),
    stopped: $t('Stopped'),
  }[status];

  const REPO = 'https://github.com/lqtue/vietnam-map-archive';

  /** Where a study's files can be read, or null when they are kept private. */
  function href(s: { where: string; source: string }): string | null {
    if (s.where === 'repo') return `${REPO}/tree/main/${s.source}`;
    if (s.where === 'branch') return `${REPO}/tree/${s.source}`;
    if (s.where === 'commit') return `${REPO}/commit/${s.source}`;
    return null;
  }
</script>

<article class="section-card is-sm research-card">
  <header class="rc-head">
    <span class="rc-status" class:is-stopped={status === 'stopped'}>{statusLabel}</span>
    {#if project}<span class="rc-project">{project}</span>{/if}
  </header>
  <h3 class="rc-title">{title}</h3>
  <p class="rc-headline">{headline}</p>

  <!-- Closed, a card is three lines; the question, the full result and the
       files open on demand. -->
  <details class="rc-more">
    <summary>{$t('More')}</summary>
    <p class="rc-question">{question}</p>
    <p class="rc-result">{result}</p>
    <h4 class="rc-sub">{$t('Studies')}</h4>
    <ul>
      {#each studies as s (s.key)}
        {@const link = href(s)}
        <li>
          {#if link}
            <a href={link} rel="external">{s.label}</a>
          {:else}
            {s.label} <span class="rc-private">{$t('files kept private')}</span>
          {/if}
        </li>
      {/each}
    </ul>
    {#if posts.length}
      <h4 class="rc-sub">{$t('Blog')}</h4>
      <ul>
        {#each posts as p (p.slug)}
          <li><a href="/blog/{p.slug}">{p.title}</a></li>
        {/each}
      </ul>
    {/if}
  </details>
</article>

<style>
  .research-card {
    display: flex;
    flex-direction: column;
    gap: 0.75rem;
  }

  .rc-head {
    display: flex;
    flex-wrap: wrap;
    gap: 0.75rem;
    font-size: var(--text-xs);
    text-transform: uppercase;
    letter-spacing: 0.06em;
  }

  .rc-status {
    font-weight: var(--font-bold);
  }

  .rc-status.is-stopped {
    color: var(--color-primary);
  }

  .rc-project {
    color: var(--color-gray-500);
  }

  .rc-title {
    margin: 0;
    font-size: var(--text-xl);
    line-height: 1.25;
  }

  .rc-question {
    margin: 0;
    color: var(--color-gray-500);
  }

  .rc-result {
    margin: 0;
    line-height: 1.55;
    font-variant-numeric: tabular-nums;
  }

  .rc-headline {
    margin: 0;
    line-height: 1.45;
    font-variant-numeric: tabular-nums;
  }

  .rc-more > * + * {
    margin-top: 0.6rem;
  }

  .rc-sub {
    margin: 0.9rem 0 0;
    font-size: var(--text-xs);
    text-transform: uppercase;
    letter-spacing: 0.06em;
  }

  .rc-more summary {
    cursor: pointer;
    font-size: var(--text-sm);
    font-weight: var(--font-semibold);
  }

  .rc-more ul {
    margin: 0.5rem 0 0;
    padding-left: 1.1rem;
    font-size: var(--text-sm);
    line-height: 1.6;
  }

  .rc-private {
    color: var(--color-gray-500);
  }
</style>
