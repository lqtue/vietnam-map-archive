<script lang="ts">
  import { t } from '$lib/core/i18n';
  import type { PageData } from './$types';
  import { CATEGORY_LABELS, posts } from '../posts';
  import '$styles/pages/blog-post.css';

  export let data: PageData;
  $: post = data.post;

  function formatDate(dateStr: string): string {
    return new Date(dateStr).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'long',
      day: 'numeric',
    });
  }

  /** The post's own headings, for the rail, and its body with an id on each. */
  type Heading = { id: string; html: string };
  function withHeadings(html: string): { html: string; headings: Heading[] } {
    const headings: Heading[] = [];
    const out = html.replace(/<h2>([\s\S]*?)<\/h2>/g, (_, inner: string) => {
      const id = `s${headings.length + 1}`;
      headings.push({ id, html: inner.replace(/<[^>]+>/g, '') });
      return `<h2 id="${id}">${inner}</h2>`;
    });
    return { html: out, headings };
  }
  $: body = withHeadings(post.content);

  // Other posts for the foot of the page (excluding current)
  $: otherPosts = posts
    .filter((p) => p.slug !== post.slug)
    .sort((a, b) => new Date(b.date).getTime() - new Date(a.date).getTime())
    .slice(0, 3);
</script>

<svelte:head>
  <title>{post.title} — Vietnam Map Archive</title>
  <meta name="description" content={post.excerpt} />
</svelte:head>

<div class="page blog-post-page">
  <main class="editorial-main spread">
    <header class="spread-head">
      <h1 class="page-title">{post.title}</h1>
      <p class="page-sub">{post.excerpt}</p>
      <p class="article-meta">
        <time datetime={post.date}>{formatDate(post.date)}</time>
        <span>{CATEGORY_LABELS[post.category]}</span>
      </p>
    </header>

    <div class="spread-rail">
      <a href="/blog" class="rail-back">{$t('All posts')}</a>
      {#if body.headings.length > 1}
        <nav aria-label={$t('On this page')}>
          <ul class="rail-list">
            {#each body.headings as h (h.id)}
              <!-- A heading from posts.ts, tags stripped; entities stay. -->
              <!-- eslint-disable-next-line svelte/no-at-html-tags -->
              <li><a href="#{h.id}">{@html h.html}</a></li>
            {/each}
          </ul>
        </nav>
      {/if}
    </div>

    <div class="spread-body">
      <article>
        {#if post.note}
          <aside class="article-note">
            <h2 class="note-label">{$t('Since this was written')}</h2>
            <!-- Same trust boundary as post.content below: a committed module. -->
            <!-- eslint-disable-next-line svelte/no-at-html-tags -->
            <p>{@html post.note}</p>
          </aside>
        {/if}

        <div class="article-body">
          <!-- post.content comes from src/routes/(editorial)/blog/posts.ts, a
            committed module. No user input reaches this, so there is nothing to
            sanitise; if posts ever come from the database, this must change. -->
          <!-- eslint-disable-next-line svelte/no-at-html-tags -->
          {@html body.html}
        </div>
      </article>

      <footer class="article-footer">
        <h2>{$t('More posts')}</h2>
        <ul class="more-posts">
          {#each otherPosts as p (p.slug)}
            <li>
              <a href="/blog/{p.slug}">{p.title}</a>
              <time datetime={p.date}>{formatDate(p.date)}</time>
            </li>
          {/each}
        </ul>
      </footer>
    </div>
  </main>
</div>
