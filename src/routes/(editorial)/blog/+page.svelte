<script lang="ts">
  import { t } from '$lib/core/i18n';
  import { posts, CATEGORY_LABELS, CATEGORY_COLORS } from './posts';
  import { topics } from '../research/cards';
  import PageHero from '$lib/ui/PageHero.svelte';
  import '$styles/pages/blog.css';

  function formatDate(dateStr: string): string {
    return new Date(dateStr).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'long',
      day: 'numeric',
    });
  }

  const sortedPosts = [...posts].sort(
    (a, b) => new Date(b.date).getTime() - new Date(a.date).getTime()
  );

  /** The chosen topic chip; empty shows every post. */
  let topic = '';
  const chips = [
    ...topics
      .filter((tp) => posts.some((p) => p.topic === tp.key))
      .map((tp) => ({ key: tp.key, label: tp.title })),
    { key: 'press', label: $t('Press') },
  ];

  $: shown = topic ? sortedPosts.filter((p) => p.topic === topic) : sortedPosts;
  $: latestPost = shown[0];
  $: olderPosts = shown.slice(1);
</script>

<svelte:head>
  <title>Blog — Vietnam Map Archive</title>
  <meta
    name="description"
    content="Research notes and updates from the Vietnam Map Archive, written when there is something to report. Posts carry a dated note where a claim has since turned out wrong."
  />
</svelte:head>

<div class="page blog-page">
  <PageHero
    eyebrow="Field notes"
    title={$t('Updates from the archive')}
    sub="Research notes and updates, written when there is something worth reporting rather than on a schedule — so the gaps are real. No newsletter; everything lives here."
  />

  <main class="main">
    <div class="topic-chips" role="group" aria-label={$t('Research')}>
      <button type="button" aria-pressed={topic === ''} on:click={() => (topic = '')}>
        {$t('All')}
      </button>
      {#each chips as c (c.key)}
        <button type="button" aria-pressed={topic === c.key} on:click={() => (topic = c.key)}>
          {c.label}
        </button>
      {/each}
    </div>

    <!-- FEATURED / LATEST POST -->
    {#if latestPost}
      <a href="/blog/{latestPost.slug}" class="featured-post">
        <div class="featured-meta">
          <span class="cat-chip" style="background: {CATEGORY_COLORS[latestPost.category]}">
            {CATEGORY_LABELS[latestPost.category]}
          </span>
          <span class="post-date">{formatDate(latestPost.date)}</span>
          <span class="latest-tag">{$t('Latest')}</span>
        </div>
        <h2 class="featured-title">{latestPost.title}</h2>
        <p class="featured-excerpt">{latestPost.excerpt}</p>
      </a>
    {/if}

    <!-- OLDER POSTS -->
    {#if olderPosts.length > 0}
      <div class="posts-section">
        <h2 class="section-title">{$t('Earlier posts')}</h2>
        <div class="posts-grid">
          {#each olderPosts as post (post.slug)}
            <a href="/blog/{post.slug}" class="section-card is-sm is-link post-card">
              <div class="post-meta">
                <span class="cat-chip" style="background: {CATEGORY_COLORS[post.category]}">
                  {CATEGORY_LABELS[post.category]}
                </span>
                <span class="post-date">{formatDate(post.date)}</span>
              </div>
              <h3 class="post-title">{post.title}</h3>
              <p class="post-excerpt">{post.excerpt}</p>
            </a>
          {/each}
        </div>
      </div>
    {/if}

    <!-- SUBSCRIBE NUDGE -->
    <div class="section-card is-sm subscribe-card">
      <div class="subscribe-text">
        <h3>{$t('No newsletter')}</h3>
        <p>
          Everything's here. Bookmark this page, or check
          <a href="/about">{$t('About')}</a> for live project progress. If you'd rather be pinged
          when something big lands, email
          <a href="mailto:vietnamma.project@gmail.com">vietnamma.project@gmail.com</a>
          and we'll add you to a short, infrequent announcement list.
        </p>
      </div>
    </div>
  </main>
</div>

<style>
  .topic-chips {
    display: flex;
    flex-wrap: wrap;
    gap: 0.5rem;
    margin-bottom: 1.5rem;
  }

  .topic-chips button {
    font: inherit;
    font-size: var(--text-sm);
    padding: 0.35rem 0.8rem;
    border: 1px solid var(--color-border);
    border-radius: var(--radius-pill);
    background: transparent;
    color: inherit;
    cursor: pointer;
  }

  .topic-chips button[aria-pressed='true'] {
    border-color: var(--color-primary);
    font-weight: var(--font-semibold);
  }
</style>
