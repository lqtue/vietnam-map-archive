<!--
  SheetInfoPanel.svelte — the Info tab body shared by /explore's right rail
  and Studio: name, TopSheetActions, metadata rows, description, editions,
  holding-library link. Extracted from ExploreRightSidebar (Sept 2026) so a
  second right-side tab strip does not re-derive `infoRows`.
-->
<script lang="ts">
  import { t, locale } from '$lib/core/i18n';
  import { createEventDispatcher } from 'svelte';
  import type { MapListItem } from '$lib/data/maps/types';
  import TopSheetActions from './TopSheetActions.svelte';
  import SheetEditions from './SheetEditions.svelte';
  import { yearLine } from './catalogFilters';
  import { mapTypeShortLabel } from '$lib/core/mapTaxonomy';

  const dispatch = createEventDispatcher<{ toggleVectors: { mapId: string } }>();

  export let mapId: string | null = null;
  export let map: MapListItem | null = null;
  export let vectorsOn = false;
  export let showVectorAction = true;
  /** The phone pane: reading only. The actions (Traced, Studio, Sheet page) and the holding-library link
   *  have their own homes there (Layers pane, Sheet page tile), so it is the name, the facts, the text. */
  export let phone = false;

  $: published = map?.status === 'public' || map?.status === 'featured';

  $: infoRows = map
    ? ((phone
        ? [
            ['Year', yearLine(map.year, map.year_label, $t('print'))],
            ['Type', mapTypeShortLabel(map.map_type, $locale)],
            ['Place', map.location ?? ''],
            ['Creator', map.creator ?? ''],
            ['Collection', map.collection ?? map.holding_institution ?? ''],
          ]
        : [
            ['Year', yearLine(map.year, map.year_label, $t('print'))],
            ['Creator', map.creator ?? ''],
            ['Collection', map.collection ?? map.holding_institution ?? ''],
            ['Type', mapTypeShortLabel(map.map_type, $locale)],
            ['Place', map.location ?? ''],
          ]
      ).filter(([, v]) => !!v) as [string, string][])
    : [];
</script>

{#if !map}
  <p class="sb-empty">{$t('Add a map layer to see its details.')}</p>
{:else}
  <h3 class="if-name" class:is-phone={phone}>{map.name}</h3>
  {#if !phone}
    <TopSheetActions
      {mapId}
      slug={map?.slug ?? null}
      {published}
      {vectorsOn}
      {showVectorAction}
      on:toggleVectors={(e) => dispatch('toggleVectors', e.detail)}
    />
  {/if}
  <dl class="if-dl" class:is-phone={phone}>
    {#each infoRows as [label, value] (label)}
      <dt>{label}</dt>
      <dd>{value}</dd>
    {/each}
  </dl>
  {#if map.dc_description}
    <p class="if-desc" class:is-phone={phone}>{map.dc_description}</p>
  {/if}
  <SheetEditions {mapId} />
  {#if map.source_url && !phone}
    <div class="if-links">
      <!-- No catalogue-page link here: that is TopSheetActions' Share. -->
      <a class="sb-btn is-sm" href={map.source_url} target="_blank" rel="noopener">
        {$t('Holding library')}
      </a>
    </div>
  {/if}
{/if}

<style>
  .if-name {
    margin: 0 0 0.5rem;
    font-family: var(--sb-font-display);
    font-size: 0.92rem;
    line-height: 1.25;
    color: var(--sb-text);
  }
  .if-dl {
    display: grid;
    grid-template-columns: auto 1fr;
    gap: 0.15rem 0.5rem;
    margin: 0;
    font-size: 0.78rem;
  }
  .if-dl dt {
    font-family: var(--sb-font-display);
    font-size: 0.62rem;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: var(--sb-text-meta);
    align-self: baseline;
  }
  .if-dl dd {
    margin: 0;
    min-width: 0;
    color: var(--sb-text);
  }
  .if-desc {
    margin: 0.6rem 0 0;
    font-size: 0.76rem;
    line-height: 1.45;
    color: var(--sb-text-meta);
  }
  /* Phone: a title, a two-column fact list on one rhythm, then the text. */
  .if-name.is-phone {
    margin: 0 0 0.6rem;
    font-size: 1rem;
  }
  .if-dl.is-phone {
    grid-template-columns: 5.5rem minmax(0, 1fr);
    gap: 0.35rem 0.75rem;
    font-size: 0.85rem;
  }
  .if-dl.is-phone dt {
    font-size: 0.68rem;
    padding-top: 0.15em;
  }
  .if-dl.is-phone dd {
    overflow-wrap: anywhere;
  }
  .if-desc.is-phone {
    margin-top: 0.85rem;
    padding-top: 0.75rem;
    border-top: var(--sb-border-soft);
    font-size: 0.82rem;
  }
  .if-links {
    display: flex;
    flex-wrap: wrap;
    gap: 0.35rem;
    margin-top: 0.7rem;
  }
</style>
