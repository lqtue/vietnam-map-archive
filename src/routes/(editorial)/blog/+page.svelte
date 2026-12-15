<script lang="ts">
  import { t } from '$lib/core/i18n';
  import { posts, CATEGORY_LABELS } from './posts';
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
</script>

<svelte:head>
  <title>Blog — Vietnam Map Archive</title>
  <meta
    name="description"
    content="Notes on the research built on the Vietnam Map Archive, written when there is something to report. A post carries a dated note where a claim has since turned out wrong."
  />
</svelte:head>

<div class="page blog-page">
  <main class="editorial-main spread">
    <PageHero
      title={$t('Updates from the archive')}
      sub="Notes on the research built on the archive, written when there is something to report. Build notes are in the version history."
    />
    <div class="spread-rail" role="group" aria-label={$t('Research')}>
      <ul class="rail-list">
        {#each [{ key: '', label: $t('All') }, ...chips] as c (c.key)}
          <li>
            <button type="button" aria-pressed={topic === c.key} on:click={() => (topic = c.key)}>
              {c.label}
            </button>
          </li>
        {/each}
      </ul>
    </div>

    <div class="spread-body">
      <ol class="post-list">
        {#each shown as post (post.slug)}
          <li>
            <a href="/blog/{post.slug}" class="post-row">
              <span class="post-meta">
                <time datetime={post.date}>{formatDate(post.date)}</time>
                <span>{CATEGORY_LABELS[post.category]}</span>
              </span>
              <span class="post-text">
                <h2>{post.title}</h2>
                <p>{post.excerpt}</p>
              </span>
            </a>
          </li>
        {/each}
      </ol>

      <p class="post-nudge">
        {$t('No newsletter')}. To hear when something big lands, email
        <a href="mailto:vietnamma.project@gmail.com">vietnamma.project@gmail.com</a>.
      </p>
    </div>
  </main>
</div>
