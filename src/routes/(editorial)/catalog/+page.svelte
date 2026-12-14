<script lang="ts">
  import { t, locale, splitHighlight } from '$lib/core/i18n';
  import { onMount } from 'svelte';
  import { getSupabaseContext } from '$lib/data/supabase/context';
  import { fetchUserRole } from '$lib/data/supabase/role';
  import PageHero from '$lib/ui/PageHero.svelte';
  import Tabs from '$lib/ui/Tabs.svelte';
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
  /* Bound out of the list, for the count in the title line. */
  let mapCount = 0;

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
    const maps = i.count
      ? `${formatCount(i.count, lang)} ${vi ? 'bản đồ' : i.count === 1 ? 'map' : 'maps'}`
      : null;
    return [maps, sources, series].filter(Boolean).join(' · ') || '0';
  }

  const formatCount = (n: number, lang: string) =>
    n.toLocaleString(lang === 'vi' ? 'vi-VN' : 'en-US');

  /* The Browse collections panel: one group at a time, behind a tab strip. Every group stays in
     the HTML (the hidden ones carry `hidden`), because the area, region and series links are what
     a crawler follows to the coverage pages. A long group shows its first rows and a "Show all". */
  const LOOK_FIRST = 8;
  let collectionTab = 'series';
  let expanded: Record<string, boolean> = {};
  $: collectionTabs = [
    series.length && { key: 'series', label: $t('Series') },
    data.areas.length && { key: 'area', label: $t('Area') },
    data.regions.length && { key: 'region', label: $t('Region') },
    data.institutions.length && { key: 'institution', label: $t('Held by') },
  ].filter((x): x is { key: string; label: string } => !!x);
  $: shown = collectionTabs.some((x) => x.key === collectionTab)
    ? collectionTab
    : collectionTabs[0]?.key;
  const expand = (key: string) => (expanded = { ...expanded, [key]: true });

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
    <!-- The hero is one line on every screen: the title, this, and the link above. -->
    {#if mapCount}<span class="hero-count"
        >{$t('{N} maps', { N: formatCount(mapCount, $locale) })}</span
      >{/if}
  </PageHero>

  <main class="content">
    {#if atRest && (series.length || data.areas.length || data.regions.length || data.institutions.length)}
      <details class="collection-browser">
        <summary>{$locale === 'vi' ? 'Khám phá bộ sưu tập' : 'Browse collections'}</summary>
        <div class="collection-content">
          <Tabs
            tabs={collectionTabs}
            active={shown}
            label={$locale === 'vi' ? 'Bộ sưu tập' : 'Collections'}
            on:change={(e) => (collectionTab = e.detail.key)}
          />

          {#if series.length}
            <section class="series-band" role="tabpanel" hidden={shown !== 'series'}>
              <SeriesList
                {series}
                capped={!expanded.series && series.length > LOOK_FIRST}
                on:open={(e) => (openedSeries = e.detail)}
              />
              {#if !expanded.series && series.length > LOOK_FIRST}
                <button type="button" class="btn is-sm coll-more" on:click={() => expand('series')}
                  >{$t('Show all {N}', { N: series.length })}</button
                >
              {/if}
            </section>
          {/if}

          {#if data.areas.length}
            <section class="coverage-band" role="tabpanel" hidden={shown !== 'area'}>
              <div class="coll-chips">
                {#each data.areas as area (area.slug)}
                  <a
                    class="chip coll-chip"
                    href={`${$locale === 'vi' ? '/vi' : ''}/catalog/area/${area.slug}`}
                    ><span class="coll-name">{area[$locale].label}</span><span class="coll-count"
                      >{$t('{N} maps', { N: formatCount(area.count, $locale) })}</span
                    ></a
                  >
                {/each}
              </div>
            </section>
          {/if}

          {#if data.regions.length}
            <section class="coverage-band" role="tabpanel" hidden={shown !== 'region'}>
              <div class="coll-chips">
                {#each data.regions as region (region.key)}
                  <a
                    class="chip coll-chip"
                    href={`${$locale === 'vi' ? '/vi' : ''}/catalog?region=${region.key}`}
                    ><span class="coll-name">{region[$locale]}</span><span class="coll-count"
                      >{$t('{N} maps', { N: formatCount(region.count, $locale) })}</span
                    ></a
                  >
                {/each}
              </div>
            </section>
          {/if}

          {#if data.institutions.length}
            <section class="coverage-band" role="tabpanel" hidden={shown !== 'institution'}>
              <ul
                class="coll-rows"
                class:is-capped={!expanded.institution && data.institutions.length > LOOK_FIRST}
              >
                {#each data.institutions as institution (institution.slug)}
                  <li>
                    <a class="coll-row" href={`/catalog/institutions/${institution.slug}`}
                      ><span class="coll-name">{institution.label}</span><span class="coll-count"
                        >{institutionCount(institution, $locale)}</span
                      ></a
                    >
                  </li>
                {/each}
              </ul>
              {#if !expanded.institution && data.institutions.length > LOOK_FIRST}
                <button
                  type="button"
                  class="btn is-sm coll-more"
                  on:click={() => expand('institution')}
                  >{$t('Show all {N}', { N: data.institutions.length })}</button
                >
              {/if}
              <a class="coll-all" href="/catalog/institutions">{$t('All institutions')}</a>
            </section>
          {/if}
        </div>
      </details>
    {/if}

    {#key `${data.initialArea}|${data.initialRegion}`}
      <CatalogUnifiedSearch
        bind:this={searchRef}
        findModule
        bind:atRest
        bind:mapCount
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
    gap: var(--space-3);
    padding-top: var(--space-3);
  }
  .collection-content [role='tabpanel'] {
    display: flex;
    flex-direction: column;
    gap: var(--space-3);
  }
  .collection-content [role='tabpanel'][hidden] {
    display: none;
  }
  /* Tabs' page face is built for a title row; four labels have to fit a phone. */
  .collection-content :global(.tab-row.is-page) {
    gap: 0.4rem;
  }
  .collection-content :global(.tab-row.is-page .chip) {
    --btn-text: var(--text-sm);
    --btn-pad: 0.5rem 0.9rem;
    min-height: 2.75rem;
  }
  .coll-chips {
    display: flex;
    flex-wrap: wrap;
    gap: 0.4rem;
  }
  .coll-all {
    align-self: flex-start;
    display: inline-flex;
    align-items: center;
    min-height: 2.75rem;
    text-decoration: underline;
  }
  .coll-more {
    align-self: flex-start;
    min-height: 2.75rem;
  }
  @media (min-width: 901px) {
    .collection-content [role='tabpanel'] {
      max-width: 44rem;
    }
  }

  .hero-count {
    display: inline-flex;
    color: var(--sb-text-meta);
    font-size: var(--text-sm);
  }

  /* Phones. The title block is one line (title, count, the submit link); the find row under the nav
     is `CatalogUnifiedSearch`'s, so the first result is on the first screen. */
  @media (max-width: 900px) {
    .content {
      gap: 0.6rem;
      padding: 0 0.75rem 1rem;
    }
  }
</style>
