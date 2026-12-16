<script lang="ts">
  import { t } from '$lib/core/i18n';
  import PageHero from '$lib/ui/PageHero.svelte';
  import ResearchCard from '$lib/features/research/ResearchCard.svelte';
  import { posts } from '../blog/posts';
  import { topics, cards, projects, applications } from './cards';

  const postTitle = new Map(posts.map((p) => [p.slug, p.title]));
  const projectTitle = new Map(projects.map((p) => [p.key, p.title]));

  /** Cards in each topic, in the order `cards.ts` lists them. */
  const rank = { done: 0, partial: 1, waiting: 2, stopped: 3 };
  const byTopic = new Map(
    topics.map((tp) => [
      tp.key,
      cards.filter((c) => c.topic === tp.key).sort((a, b) => rank[a.status] - rank[b.status]),
    ])
  );
</script>

<svelte:head>
  <title>Research — Vietnam Map Archive</title>
  <meta
    name="description"
    content="The research built on the Vietnam Map Archive: finding and checking sources, placing and reading maps, linking places across sources, and dating a city from its maps. Each result names the files it comes from."
  />
</svelte:head>

<div class="page research-page">
  <main class="editorial-main spread">
    <PageHero
      title={$t('The research built on the archive')}
      sub={$t('Each result names the files it comes from. Studies that stopped are listed too.')}
    />
    <nav class="spread-rail" aria-label={$t('Research')}>
      <ul class="rail-list">
        <li><a href="#applications">{$t('What you can do with it')}</a></li>
        {#each topics as tp (tp.key)}
          <li><a href="#{tp.key}">{tp.title}</a></li>
        {/each}
        <li><a href="#projects">{$t('Projects')}</a></li>
      </ul>
    </nav>
    <div class="spread-body">
      <section class="topic" id="applications">
        <header class="topic-head">
          <h2 class="topic-title">{$t('What you can do with it')}</h2>
          <p class="topic-line">
            {$t('What the research is for. Items still in testing say so.')}
          </p>
        </header>
        <ul class="apps">
          {#each applications as a (a.key)}
            <li class="app">
              <span class="app-state" class:is-live={a.state === 'live'}>
                {a.state === 'live' ? $t('Available now') : $t('In testing')}
              </span>
              <h3 class="app-title">
                {#if a.href}<a href={a.href}>{a.title}</a>{:else}{a.title}{/if}
              </h3>
              <p class="app-line">{a.line}</p>
            </li>
          {/each}
        </ul>
      </section>

      {#each topics as tp (tp.key)}
        <section class="topic" id={tp.key}>
          <header class="topic-head">
            <div>
              <h2 class="topic-title">{tp.title}</h2>
              <p class="topic-line">{tp.line}</p>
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
        <h2>{$t('Projects')}</h2>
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
    </div>
  </main>
</div>

<style>
  .topic {
    display: flex;
    flex-direction: column;
    gap: 1.5rem;
  }

  .topic-head {
    max-width: var(--measure);
  }

  .topic-title {
    margin: 0;
    font-size: var(--text-2xl);
    line-height: 1.2;
  }

  .topic-line {
    margin: 0.4rem 0 0;
    color: var(--color-gray-500);
  }

  .apps {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(min(100%, 270px), 1fr));
    gap: 1.25rem 1.5rem;
    margin: 0;
    padding: 0;
    list-style: none;
  }

  .app {
    padding-top: 0.75rem;
    border-top: var(--border-hair);
  }

  .app-state {
    font-size: var(--text-xs);
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: var(--color-gray-500);
  }

  .app-state.is-live {
    font-weight: var(--font-bold);
    color: var(--color-text);
  }

  .app-title {
    margin: 0.35rem 0 0.4rem;
    font-size: var(--text-lg);
    line-height: 1.25;
  }

  .app-line {
    margin: 0;
    line-height: 1.5;
    color: var(--color-gray-500);
  }

  .topic-cards {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(min(100%, 270px), 1fr));
    gap: 1.25rem;
  }

  .project-title {
    margin: 0 0 0.5rem;
  }
</style>
