<script lang="ts">
  import { t } from '$lib/core/i18n';
  import PageHero from '$lib/ui/PageHero.svelte';
  import ResearchCard from '$lib/features/research/ResearchCard.svelte';
  import { posts } from '../blog/posts';
  import { topics, cards, projects } from './cards';

  const postTitle = new Map(posts.map((p) => [p.slug, p.title]));
  const projectTitle = new Map(projects.map((p) => [p.key, p.title]));

  /** Cards in each topic, in the order `cards.ts` lists them. */
  const byTopic = new Map(topics.map((tp) => [tp.key, cards.filter((c) => c.topic === tp.key)]));
</script>

<svelte:head>
  <title>Research — Vietnam Map Archive</title>
  <meta
    name="description"
    content="The research built on the Vietnam Map Archive: finding and checking sources, placing and reading maps, linking places across sources, and dating a city from its maps. Each result names the files it comes from."
  />
</svelte:head>

<div class="page research-page">
  <PageHero
    eyebrow={$t('Research')}
    title={$t('The research built on the archive')}
    sub={$t('Four lines of work, each result with the files it comes from. Stopped studies stay.')}
  />

  <main class="editorial-main">
    <nav class="topic-index" aria-label={$t('Topics')}>
      <ol>
        {#each topics as tp (tp.key)}
          <li><a href="#{tp.key}">{tp.title}</a></li>
        {/each}
      </ol>
    </nav>

    {#each topics as tp, i (tp.key)}
      <section class="topic" id={tp.key}>
        <header class="topic-head">
          <span class="topic-num">{i + 1}</span>
          <div>
            <h2 class="topic-title">{tp.title}</h2>
            <p class="topic-line">{tp.line}</p>
            <details class="topic-more">
              <summary>{$t('About this topic')}</summary>
              <p class="topic-about">{tp.about}</p>
            </details>
          </div>
        </header>
        <div class="topic-cards">
          {#each byTopic.get(tp.key) ?? [] as c (c.key)}
            <ResearchCard
              title={c.title}
              headline={c.headline}
              question={c.question}
              status={c.status}
              result={c.result}
              studies={c.studies}
              project={c.project ? (projectTitle.get(c.project) ?? '') : ''}
              posts={c.posts.map((slug) => ({ slug, title: postTitle.get(slug) ?? slug }))}
            />
          {/each}
        </div>
      </section>
    {/each}

    <section class="projects" id="projects">
      <h2 class="topic-title">{$t('Projects')}</h2>
      <p class="topic-about">
        {$t('Work that runs for years and feeds cards in more than one topic.')}
      </p>
      <div class="topic-cards">
        {#each projects as p (p.key)}
          <article class="section-card is-sm">
            <h3 class="project-title">
              {#if p.href}<a href={p.href}>{p.title}</a>{:else}{p.title}{/if}
            </h3>
            <p>{p.aim}</p>
          </article>
        {/each}
      </div>
    </section>
  </main>
</div>

<style>
  .topic-index ol {
    margin: 0;
    padding-left: 1.25rem;
    display: grid;
    gap: 0.35rem;
    font-weight: var(--font-semibold);
  }

  .topic {
    display: flex;
    flex-direction: column;
    gap: 1.5rem;
    scroll-margin-top: 5rem;
  }

  .topic-head {
    display: grid;
    grid-template-columns: 3rem minmax(0, 62ch);
    gap: 1rem;
    border-top: 1px solid var(--color-border);
    padding-top: 1.5rem;
  }

  .topic-num {
    font-size: var(--text-3xl);
    font-weight: var(--font-bold);
    line-height: 1;
    font-variant-numeric: tabular-nums;
  }

  .topic-title {
    margin: 0;
    font-size: var(--text-2xl);
    line-height: 1.2;
  }

  .topic-line {
    margin: 0.4rem 0 0;
    font-weight: var(--font-semibold);
  }

  .topic-about {
    margin: 0.6rem 0 0;
    line-height: 1.6;
    color: var(--color-gray-500);
  }

  .topic-more summary {
    margin-top: 0.5rem;
    cursor: pointer;
    font-size: var(--text-sm);
    font-weight: var(--font-semibold);
  }

  .topic-cards {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(min(100%, 320px), 1fr));
    gap: 1.25rem;
  }

  .project-title {
    margin: 0 0 0.5rem;
  }

  @media (max-width: 600px) {
    .topic-head {
      grid-template-columns: minmax(0, 1fr);
    }
  }
</style>
