<!--
  SheetInfoPanel.svelte — the Info tab body shared by /explore's right rail
  and Studio: name, TopSheetActions, metadata rows, description, editions.
  The holding library is a "Held by" row of the list, a link. Extracted from
  ExploreRightSidebar (Sept 2026) so a second right-side tab strip does not
  re-derive `infoRows`.
-->
<script lang="ts">
  import { t, locale } from '$lib/core/i18n';
  import { createEventDispatcher } from 'svelte';
  import type { MapListItem } from '$lib/data/maps/types';
  import TopSheetActions from './TopSheetActions.svelte';
  import SheetEditions from './SheetEditions.svelte';
  import { yearLine } from './catalogFilters';
  import { mapTypeShortLabel } from '$lib/core/mapTaxonomy';
  import { mapRef } from '$lib/core/utils/mapSlug';
  import { localizePositionNote } from '$lib/core/utils/positionNote';

  const dispatch = createEventDispatcher<{ toggleVectors: { mapId: string } }>();

  export let mapId: string | null = null;
  export let map: MapListItem | null = null;
  export let vectorsOn = false;
  export let showVectorAction = true;
  /** The phone pane: reading only. The actions (Traced, Studio, Sheet page) and the holding-library link
   *  have their own homes there (Layers pane, Sheet page tile), so it is the name, the facts, the text. */
  export let phone = false;
  /** The Traced / Studio / Share strip under the name. /explore drops it (owner, 13 Dec) and
   *  puts a "Sheet page" row in the list instead: Studio and the rest start from there. */
  export let actions = true;

  $: published = map?.status === 'public' || map?.status === 'featured';

  /** The holder, as the "Held by" link's text; empty when the sheet has no source page. */
  $: heldBy = !phone && map?.source_url ? map.holding_institution || $t('Holding library') : '';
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
            // With no collection of its own the row would name the holder, which "Held by" does.
            ['Collection', map.collection ?? (heldBy ? '' : (map.holding_institution ?? ''))],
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
  {#if !phone && actions}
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
    {#if heldBy}
      <dt>{$t('Held by')}</dt>
      <dd><a href={map.source_url} target="_blank" rel="noopener">{heldBy} ↗</a></dd>
    {/if}
    {#if !phone && !actions && mapId}
      <dt>{$t('Page')}</dt>
      <dd>
        <a href="/catalog/{mapRef({ id: mapId, slug: map.slug ?? null })}">{$t('Sheet page')}</a>
      </dd>
    {/if}
  </dl>
  {#if map.dc_description}
    <p class="if-desc" class:is-phone={phone}>
      {localizePositionNote(map.dc_description, $locale)}
    </p>
  {/if}
  <SheetEditions {mapId} />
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
    font-weight: var(--font-extrabold);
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
    /* A blank line in a description sets a note apart (a position warning, a caveat). */
    white-space: pre-line;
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
  .if-dl a {
    color: var(--sb-accent);
    text-decoration: underline;
  }
</style>
