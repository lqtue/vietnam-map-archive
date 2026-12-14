<script lang="ts">
  import { t, locale, splitHighlight } from '$lib/core/i18n';
  import { onMount } from 'svelte';
  import { getSupabaseContext } from '$lib/data/supabase/context';
  import { fetchUserRole } from '$lib/data/supabase/role';
  import PageHero from '$lib/ui/PageHero.svelte';
  import CatalogUnifiedSearch from '$lib/features/catalog/CatalogUnifiedSearch.svelte';
  import MapEditModal from '$lib/features/admin/MapEditModal.svelte';
  import SeriesList from '$lib/features/catalog/SeriesList.svelte';
  import SeriesDetailDrawer from '$lib/features/catalog/SeriesDetailDrawer.svelte';
  import { fetchMapRow } from '$lib/data/maps/service';
  import type { MapRow } from '$lib/data/admin/adminApi';
  import type { SeriesIndexEntry } from '$lib/data/maps/seriesIndex';
  import type { PageData } from './$types';
  import '$styles/layouts/catalog.css';

  export let data: PageData;

  $: heroTitle = splitHighlight($t('The **Archive.**'));

  /* The surveys, server-loaded. Two things read them, and they are not the
     same thing: the band below is a way *out* of this page, into the coverage
     pages that list every sheet a survey contains including the ones we do not
     hold; the filter narrows the sheets *on* this page to one survey. A reader
     who wants "what is missing from L7014" needs the first and would never
     find it from the second. */
  $: series = data.series;
  // Stable series identity filters membership; collection remains display text.
  $: seriesChoices = series.map((s) => ({ value: s.key, label: s.name }));

  /** True until the reader narrows the list — see `CatalogUnifiedSearch`. */
  let atRest = true;
  /* Bound out of the list, for the three things on this page that are about it: the
     count in the title line, the spinner in the search field, and the Filters button
     a phone folds the controls behind. */
  let mapCount = 0;
  let searchBusy = false;
  let filterCount = 0;
  let filtersOpen = false;

  /* The open survey, or null. A row is still a link to the coverage page —
     the drawer is what an unmodified click gets, the same bargain a map row
     strikes with its own drawer. */
  let openedSeries: SeriesIndexEntry | null = null;
  function filterToSeries(s: SeriesIndexEntry) {
    openedSeries = null;
    searchRef?.filterSeries(s.key);
  }

  const { supabase, session } = getSupabaseContext();

  let role: 'user' | 'mod' | 'admin' = 'user';
  let searchQuery: string = '';

  // Admin edit. The drawer item is the search-result shape (subset of columns);
  // load the full row first so saving can't clobber fields it didn't carry.
  let searchRef: CatalogUnifiedSearch;
  let editingMap: MapRow | null = null;
  let editError = '';
  async function openEditor(item: { id: string }) {
    editError = '';
    const row = await fetchMapRow(supabase, item.id);
    if (!row) {
      editError = 'Could not load this map for editing.';
      return;
    }
    editingMap = row as MapRow;
  }
  function afterEdit() {
    editingMap = null;
    searchRef?.refresh();
  }

  /* Published maps first; an institution with none still says what it holds — catalogue
     sources, or failing those the series it is known for. */
  function institutionCount(
    i: { count: number; sources: number; series: number },
    lang: string
  ): string {
    const vi = lang === 'vi';
    const sources = i.sources
      ? `${i.sources} ${vi ? 'nguồn' : i.sources === 1 ? 'source' : 'sources'}`
      : null;
    const series =
      !i.count && !i.sources && i.series ? `${i.series} ${vi ? 'bộ bản đồ' : 'series'}` : null;
    return [i.count || null, sources, series].filter(Boolean).join(' · ') || '0';
  }

  const formatCount = (n: number, lang: string) =>
    n.toLocaleString(lang === 'vi' ? 'vi-VN' : 'en-US');

  const CONTRIBUTE_EMAIL = 'vietnammaproject@gmail.com';
  const contributeHref = `mailto:${CONTRIBUTE_EMAIL}?subject=${encodeURIComponent('VMA — map submission')}&body=${encodeURIComponent("Hi VMA,\n\nI'd like to submit a map to the archive.\n\n• Title:\n• Year / period:\n• Location (city / region):\n• Source (URL, institution, or attachment):\n• Anything else we should know:\n\nThanks!")}`;

  onMount(async () => {
    role = (await fetchUserRole(supabase, session?.user?.id)) ?? 'user';
  });
</script>

<svelte:head>
  <title>Catalog — Vietnam Map Archive</title>
  <meta
    name="description"
    content="Every historical map in the archive — georeferenced, searchable, and linked back to the library or collection that holds the scan."
  />
</svelte:head>

<div class="page catalog-page">
  <PageHero
    eyebrow="Collection"
    sub="Every historical map in the archive — georeferenced, searchable, and linked back to the library or collection that holds the scan."
  >
    <svelte:fragment slot="title"
      >{heroTitle[0]}{#if heroTitle[1]}<br /><span class="text-highlight">{heroTitle[1]}</span
        >{/if}{heroTitle[2]}</svelte:fragment
    >
    <div slot="actions">
      <a class="btn is-lg is-primary" href={contributeHref}>{$t('Submit a map')}</a>
    </div>
    <!-- A phone's hero is one line: the title, this, and the link above. -->
    {#if mapCount}<span class="hero-count"
        >{$t('{N} maps', { N: formatCount(mapCount, $locale) })}</span
      >{/if}
  </PageHero>

  <main class="content">
    <!-- One row, and on a phone the one that stays: the field and the Filters button
         that opens everything else (facets, timeline, grouping, list or grid). -->
    <div class="search-row">
      <label class="sb-search is-page">
        <svg
          viewBox="0 0 24 24"
          width="20"
          height="20"
          fill="none"
          stroke="currentColor"
          stroke-width="2.5"
          stroke-linecap="round"
          stroke-linejoin="round"
          aria-hidden="true"
        >
          <circle cx="11" cy="11" r="7" />
          <line x1="21" y1="21" x2="16.65" y2="16.65" />
        </svg>
        <input
          class="sb-search-input"
          type="search"
          aria-label={$t('Search the catalogue')}
          placeholder={$t('Search by title, creator, year…')}
          bind:value={searchQuery}
        />
        <span class="field-status" role="status" aria-live="polite">
          {#if searchBusy}
            <span class="spinner" aria-hidden="true"></span>
            <span class="sr-only">{$t('Searching…')}</span>
          {/if}
        </span>
        {#if searchQuery}
          <button
            type="button"
            class="sb-search-clear"
            on:click={() => (searchQuery = '')}
            aria-label={$t('Clear')}>×</button
          >
        {/if}
      </label>
      <button
        type="button"
        class="btn filters-btn"
        class:is-on={filtersOpen || filterCount > 0}
        aria-expanded={filtersOpen}
        aria-controls="cus-controls"
        on:click={() => (filtersOpen = !filtersOpen)}
      >
        {$t('Filters')}{#if filterCount}<span class="filters-n"> · {filterCount}</span>{/if}
      </button>
    </div>

    {#if atRest && (series.length || data.areas.length || data.regions.length || data.institutions.length)}
      <details class="collection-browser">
        <summary>{$locale === 'vi' ? 'Khám phá bộ sưu tập' : 'Browse collections'}</summary>
        <div class="collection-content">
          {#if series.length}
            <section class="series-band" aria-labelledby="series-band-title">
              <h2 id="series-band-title" class="band-title">{$t('Browse by series')}</h2>
              <SeriesList {series} on:open={(e) => (openedSeries = e.detail)} />
            </section>
          {/if}

          {#if data.areas.length}
            <section class="coverage-band" aria-labelledby="area-band-title">
              <h2 id="area-band-title" class="band-title">Browse by area</h2>
              <div class="area-links">
                {#each data.areas as area (area.slug)}
                  <a href={`${$locale === 'vi' ? '/vi' : ''}/catalog/area/${area.slug}`}
                    >{area[$locale].label} ({area.count})</a
                  >
                {/each}
              </div>
            </section>
          {/if}

          {#if data.regions.length}
            <section class="coverage-band" aria-labelledby="region-band-title">
              <h2 id="region-band-title" class="band-title">
                {$locale === 'vi' ? 'Khám phá theo vùng địa lý' : 'Browse by geographic region'}
              </h2>
              <div class="area-links">
                {#each data.regions as region (region.key)}
                  <a href={`${$locale === 'vi' ? '/vi' : ''}/catalog?region=${region.key}`}
                    >{region[$locale]} ({region.count})</a
                  >
                {/each}
              </div>
            </section>
          {/if}

          {#if data.institutions.length}
            <section class="coverage-band" aria-labelledby="institution-band-title">
              <h2 id="institution-band-title" class="band-title">
                {$locale === 'vi' ? 'Khám phá theo cơ quan lưu trữ' : 'Browse by institution'}
              </h2>
              <div class="area-links">
                {#each data.institutions as institution (institution.slug)}
                  <a href={`/catalog/institutions/${institution.slug}`}
                    >{institution.label} ({institutionCount(institution, $locale)})</a
                  >
                {/each}
                <a href="/catalog/institutions">{$t('All institutions')}</a>
              </div>
            </section>
          {/if}
        </div>
      </details>
    {/if}

    {#key `${data.initialArea}|${data.initialRegion}`}
      <CatalogUnifiedSearch
        bind:this={searchRef}
        bind:searchQuery
        bind:atRest
        bind:mapCount
        bind:busy={searchBusy}
        bind:filterCount
        {filtersOpen}
        {seriesChoices}
        {role}
        initialArea={data.initialArea}
        initialRegion={data.initialRegion}
        on:edit={(e) => openEditor(e.detail)}
      />
    {/key}
    <SeriesDetailDrawer
      series={openedSeries}
      on:close={() => (openedSeries = null)}
      on:filter={(e) => filterToSeries(e.detail)}
    />

    {#if editError}<div class="edit-error" role="alert">{editError}</div>{/if}
    {#if editingMap}
      <MapEditModal
        map={editingMap}
        on:saved={afterEdit}
        on:deleted={afterEdit}
        on:close={() => (editingMap = null)}
      />
    {/if}
  </main>
</div>

<style>
  /* The search field itself is `.sb-search.is-page` (components/sidebar.css) —
     the same bar both /explore rails wear, one size up. It was 40 lines of a
     fourth design here. */
  .content {
    display: flex;
    flex-direction: column;
    gap: 1rem;
    padding: 1.25rem;
    max-width: 1400px;
    margin: 0 auto;
  }

  /* No card around it: the rows are cards already, and a card of cards is the
     nesting `.section-card` exists to stop. The rule under it is what separates
     the band from the search results, at the width the page already uses. */
  .collection-browser {
    border-bottom: var(--border-thin);
    padding-bottom: var(--space-3);
  }
  .collection-browser summary {
    cursor: pointer;
    font-weight: var(--font-bold);
  }
  .collection-content {
    display: grid;
    gap: var(--space-4);
    padding-top: var(--space-4);
  }
  .series-band,
  .coverage-band {
    display: flex;
    flex-direction: column;
    gap: 0.5rem;
    padding-bottom: 1rem;
    border-bottom: var(--border-thin);
  }
  .band-title {
    margin: 0;
    font-family: var(--font-family-display);
    font-weight: var(--font-extrabold);
    font-size: 1.1rem;
  }
  .area-links {
    display: flex;
    flex-wrap: wrap;
    gap: var(--space-4);
  }

  /* The field's own busy mark: a small spinner where the query is in flight. */
  .field-status {
    display: inline-flex;
    align-items: center;
  }
  .field-status .spinner {
    --spinner-size: 14px;
    --spinner-thickness: 2px;
  }
  .hero-count,
  .filters-btn {
    display: none;
  }

  /* Phones. The title block is one line (title, count, the submit link) and the
     search field stays under the nav while the list scrolls, so the first result is
     on the first screen. Everything that narrows the list folds behind Filters. */
  @media (max-width: 900px) {
    .content {
      gap: 0.6rem;
      padding: 0 0.75rem 1rem;
    }
    .search-row {
      position: sticky;
      top: var(--nav-height);
      z-index: 20;
      display: flex;
      align-items: stretch;
      gap: 0.5rem;
      margin: 0 -0.75rem;
      padding: 0.5rem 0.75rem;
      background: var(--color-bg);
      border-bottom: var(--border-hair);
    }
    .search-row .sb-search {
      flex: 1 1 0;
      min-width: 0;
      min-height: 44px;
      box-sizing: border-box;
      padding-block: 0.3rem;
      gap: 0.5rem;
      box-shadow: none;
    }
    /* 16px keeps iOS from zooming the page on focus. */
    .search-row .sb-search-input {
      font-size: 1rem;
    }
    .search-row .sb-search-input::-webkit-search-cancel-button {
      display: none;
    }
    .hero-count,
    .filters-btn {
      display: inline-flex;
    }
    .filters-btn {
      align-items: center;
      min-height: 44px;
      padding-inline: 0.8rem;
    }
    .hero-count {
      color: var(--sb-text-meta);
      font-size: var(--text-sm);
    }
  }
</style>
