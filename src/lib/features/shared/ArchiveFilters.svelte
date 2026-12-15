<!--
  ArchiveFilters.svelte — the search box, the facet dropdowns and the
  reset link that steer a catalog list.

  Extracted from `ArchiveBrowser` (Sept 2026) so one bar can steer more than
  one list: /explore's left rail renders it once above its two tabs and hands
  the same controller to the archive browser and to the layer stack. The
  browser still renders it itself by default, so its other callers — the /scan
  map picker among them — are untouched.

  The bar owns no state: everything it reads and writes lives on the
  `CatalogSearchController` the caller passes in.

  Only what is set shows: the kind pills, one native `<details>` "+ Filter" menu
  holding the selects for facets not yet chosen, a chip per chosen facet, and
  the year timeline in the open. They stay separate controls — area AND type
  AND series AND year still combine.
-->
<script lang="ts">
  import { mapTypeLabel } from '$lib/core/mapTaxonomy';
  import { t, locale } from '$lib/core/i18n';
  import { CATALOG_REGIONS, areaLabel, isAbroad } from '$lib/core/catalogRegions';
  import Tabs from '$lib/ui/Tabs.svelte';
  import type { CatalogSearchController } from '$lib/features/shared/catalogSearch';
  import FilterBar from './FilterBar.svelte';
  import YearTimeline from './YearTimeline.svelte';
  import QuickIcon from '$lib/ui/QuickIcon.svelte';

  /** The search engine this bar drives. Created by the caller, because the
   *  point of the component is that several lists can share one. */
  export let search: CatalogSearchController;
  /** Draw the search box. Only the /catalog sidebar picker turns it off: it has a field of its own. */
  export let showSearch = true;
  /** A read is in flight: the field shows a spinner (/catalog passes the list's loading flag). */
  export let busy = false;
  /** Decade counts to draw instead of the corpus's: /explore passes the place's own while
   *  "Maps of this place" is open (owner, 13 Dec). The range still sets the shared year filter. */
  export let bins: { decade: number; count: number }[] | null = null;
  /** The field's prompt; blank takes "Search maps…". */
  export let placeholder = '';
  /**
   * The surveys offerable as a filter, `{ value: maps.series_key, label }`.
   *
   * /catalog passes them from `map_series`, which is where a survey is named, and with them gets the
   * Surveys / Plans switch. A caller with no server load (the /explore rail, the /scan picker) passes
   * none, and the bar offers the surveys the engine's own rows carry, labelled by their collection.
   */
  export let seriesChoices: { value: string; label: string }[] = [];

  /** Staff get the Type select; for a reader it is one value in 96% of rows, so it filters nothing. */
  export let staff = false;
  /** Filters the caller adds inside the same disclosure (default slot), counted on its summary. */
  export let extraActive = 0;
  /** False when the default slot is empty for this reader (a slot with only an `{#if}` still counts as given): no "Work" label. */
  export let extraControl = true;
  /** Removable chips for filters the caller owns (the slot's), drawn after the facets' own. */
  export let extraChips: { label: string; clear: () => void }[] = [];
  /**
   * The phone's presentation of the same filters: the field and one 44px filter
   * button share a row (the field takes the free width, the button carries the
   * count), the selects and the From / To years open under it, and the timeline
   * is the touch one with two handles. State and logic are the same.
   */
  export let phone = false;

  const {
    query,
    areaChoices,
    regionChoices,
    typeChoices,
    institutionChoices,
    seriesChoices: corpusSeries,
    yearBins,
    selected,
  } = search;

  /** The caller's own list of surveys when it passed one, else the surveys the corpus holds. */
  $: seriesOpts = seriesChoices.length ? seriesChoices : $corpusSeries;

  /** The caller that offers surveys also offers the Surveys / Plans switch — same reason. */
  $: hasKinds = seriesChoices.length > 0;
  $: kind = $selected.kind?.[0] ?? '';
  $: KINDS = [
    { key: '', label: $t('All') },
    { key: 'surveys', label: $t('Surveys') },
    { key: 'plans', label: $t('Plans') },
  ];
  function setKind(k: string) {
    search.setSingle('kind', k);
  }

  $: [yFrom, yTo] = [$selected.year?.[0] ?? '', $selected.year?.[1] ?? ''];
  function setYears(from: string, to: string) {
    selected.update((s) => ({ ...s, year: from || to ? [from, to] : [] }));
  }

  /** How many facets are set — the number on the summary. */
  $: activeFacets =
    ($selected.kind?.length ? 1 : 0) +
    ($selected.series_key?.length ? 1 : 0) +
    ($selected.area?.length ? 1 : 0) +
    ($selected.region?.length ? 1 : 0) +
    ($selected.type?.length ? 1 : 0) +
    ($selected.institution?.length ? 1 : 0) +
    ($selected.year?.length ? 1 : 0);

  $: hasFilters = !!$query.trim() || activeFacets > 0 || !!kind || !!$selected.series_key?.length;

  /** One removable chip per set facet, prefixed with the facet's name. */
  $: chips = [
    ...($selected.kind?.[0]
      ? [{ key: 'kind', label: KINDS.find((k) => k.key === kind)?.label }]
      : []),
    ...($selected.series_key?.[0]
      ? [
          {
            key: 'series_key',
            facet: 'Series',
            label: seriesOpts.find((s) => s.value === $selected.series_key[0])?.label,
          },
        ]
      : []),
    ...($selected.area?.[0]
      ? [{ key: 'area', facet: 'Place', label: areaLabel($selected.area[0], $locale) }]
      : []),
    ...($selected.region?.[0]
      ? [
          {
            key: 'region',
            facet: 'Region',
            label: CATALOG_REGIONS.find((r) => r.key === $selected.region[0])?.[$locale],
          },
        ]
      : []),
    ...($selected.type?.[0]
      ? [{ key: 'type', facet: 'Type', label: mapTypeLabel($selected.type[0], $locale) }]
      : []),
    ...($selected.institution?.[0]
      ? [{ key: 'institution', facet: 'Held by', label: $selected.institution[0] }]
      : []),
    ...($selected.year?.length
      ? [{ key: 'year', facet: 'Year', label: `${yFrom || '…'}–${yTo || '…'}` }]
      : []),
  ]
    // The phone's timeline states the range and clears it, so a chip would say it twice.
    .filter((c) => !(phone && c.key === 'year'))
    .map((c) => {
      const label = c.label || $selected[c.key][0];
      return {
        label: 'facet' in c ? `${$t(c.facet as string)}: ${label}` : label,
        clear: () => (c.key === 'year' ? setYears('', '') : search.setSingle(c.key, '')),
      };
    });
  $: allChips = [...chips, ...extraChips];

  /** A "what" value is `series:<key>` or `type:<t>`; set that key, clear the other. */
  function setWhat(v: string) {
    const [group, ...rest] = v.split(':');
    const value = rest.join(':');
    search.setSingle('series_key', group === 'series' ? value : '');
    search.setSingle('type', group === 'type' ? value : '');
  }
  /** A "where" value is `region:<key>` or `area:<province>`; same shape. */
  function setWhere(v: string) {
    const [group, ...rest] = v.split(':');
    const value = rest.join(':');
    search.setSingle('region', group === 'region' ? value : '');
    search.setSingle('area', group === 'area' ? value : '');
  }

  /** The timeline's first and last year, for the From / To placeholders. */
  $: shownBins = bins ?? $yearBins;
  $: yearBounds = shownBins.length
    ? [shownBins[0].decade, shownBins[shownBins.length - 1].decade + 9]
    : ['', ''];

  /** The "+ Filter" menu: a native <details>, closed after a pick or a click outside it. */
  let menuOpen = false;
  let menu: HTMLDetailsElement;
  /** Facets with nothing chosen yet are the only ones the menu offers. */
  $: showWhat = !$selected.series_key?.length && !$selected.type?.length;
  $: showWhere = !$selected.region?.length && !$selected.area?.length;
  // Vietnam's regions and provinces first; the neighbouring countries and their provinces apart.
  $: shownRegions = CATALOG_REGIONS.filter((region) => $regionChoices.includes(region.key));
  $: homeRegions = shownRegions.filter((region) => !('country' in region));
  $: countries = shownRegions.filter((region) => 'country' in region);
  $: homeAreas = $areaChoices.filter((a) => !isAbroad(a));
  $: abroadAreas = $areaChoices.filter(isAbroad);
  $: showInstitution = !$selected.institution?.length;
  $: showMenu =
    (showWhat && (seriesOpts.length > 1 || (staff && $typeChoices.length > 0))) ||
    (showWhere && ($areaChoices.length > 0 || $regionChoices.length > 0)) ||
    (showInstitution && $institutionChoices.length > 1) ||
    (!!$$slots.default && extraControl && !extraActive) ||
    phone;

  function resetFilters() {
    query.set('');
    selected.set({});
  }
</script>

<!-- The phone's menu is opened by its own button, outside the menu: a click there is not "outside". -->
<svelte:window
  on:click={(e) => {
    if (!phone && menuOpen && menu && !menu.contains(e.target as Node)) menuOpen = false;
  }}
/>

<FilterBar
  bind:query={$query}
  placeholder={placeholder || $t('Search maps…')}
  {showSearch}
  {busy}
  {phone}
  flat
>
  <svelte:fragment slot="before">
    {#if phone}
      <button
        type="button"
        class="filter-btn"
        class:is-on={menuOpen || activeFacets > 0}
        aria-expanded={menuOpen}
        aria-label={activeFacets ? `${$t('Filters')} · ${activeFacets}` : $t('Filters')}
        on:click={() => (menuOpen = !menuOpen)}
      >
        <QuickIcon name="filter" size={20} />
        {#if activeFacets}<span class="badge" aria-hidden="true">{activeFacets}</span>{/if}
      </button>
    {/if}
  </svelte:fragment>
  <div class="primary" class:is-hidden={phone && !menuOpen} class:is-phone={phone}>
    {#if hasKinds}
      <div class="kinds">
        <Tabs
          tone="rail"
          tabs={KINDS}
          active={kind}
          label={$t('Kind of map')}
          on:change={(e) => setKind(e.detail.key)}
        />
      </div>
    {/if}
    {#if showMenu}
      <details class="add-filter" bind:open={menuOpen} bind:this={menu}>
        <summary class="chip">+ {$t('Filter')}</summary>
        <!-- A pick fires `change` on its select; it bubbles here and folds the menu. -->
        <div class="menu" on:change={() => (menuOpen = false)}>
          {#if showWhat && (seriesOpts.length > 1 || (staff && $typeChoices.length))}
            <!-- Series and type are both "what kind of map": one select, two groups. -->
            <label
              >{$t('Series or type')}
              <select value="" on:change={(e) => setWhat(e.currentTarget.value)}>
                <option value="">{$t('Any series or type')}</option>
                {#if seriesOpts.length > 1}
                  <optgroup label={$t('Series')}>
                    {#each seriesOpts as s (s.value)}
                      <option value={`series:${s.value}`}>{s.label}</option>
                    {/each}
                  </optgroup>
                {/if}
                {#if staff && $typeChoices.length}
                  <optgroup label={$t('Type')}>
                    {#each $typeChoices as t (t)}
                      <option value={`type:${t}`}>{mapTypeLabel(t, $locale)}</option>
                    {/each}
                  </optgroup>
                {/if}
              </select>
            </label>
          {/if}
          {#if showWhere && ($areaChoices.length || $regionChoices.length)}
            <!-- Region and province are both "where": one select, two groups. -->
            <label
              >{$t('Place')}
              <select
                value=""
                on:change={(e) => setWhere(e.currentTarget.value)}
                title={$t(
                  'Modern province, as it stood until mid-2025 — a locator, not the name the map used'
                )}
              >
                <option value="">{$t('Anywhere')}</option>
                {#if homeRegions.length}
                  <optgroup label={$t('Regions')}>
                    {#each homeRegions as region (region.key)}
                      <option value={`region:${region.key}`}>{region[$locale]}</option>
                    {/each}
                  </optgroup>
                {/if}
                {#if countries.length}
                  <optgroup label={$t('Neighbouring countries')}>
                    {#each countries as region (region.key)}
                      <option value={`region:${region.key}`}>{region[$locale]}</option>
                    {/each}
                  </optgroup>
                {/if}
                {#if homeAreas.length}
                  <optgroup
                    label={`${$t('Provinces')} · ${$locale === 'vi' ? 'trước 7/2025' : 'before July 2025'}`}
                  >
                    {#each homeAreas as a (a)}
                      <option value={`area:${a}`}>{a}</option>
                    {/each}
                  </optgroup>
                {/if}
                {#if abroadAreas.length}
                  <optgroup label={$t('Provinces abroad')}>
                    {#each abroadAreas as a (a)}
                      <option value={`area:${a}`}>{areaLabel(a, $locale)}</option>
                    {/each}
                  </optgroup>
                {/if}
              </select>
            </label>
          {/if}
          {#if showInstitution && $institutionChoices.length > 1}
            <label
              >{$t('Held by')}
              <select
                value=""
                on:change={(e) => search.setSingle('institution', e.currentTarget.value)}
              >
                <option value="">{$t('All institutions')}</option>
                {#each $institutionChoices as i (i)}
                  <option value={i}>{i}</option>
                {/each}
              </select>
            </label>
          {/if}
          {#if $$slots.default && extraControl && !extraActive}
            <label>{$t('Work')} <slot /></label>
          {/if}
          {#if phone}
            <!-- The exact-year path behind the button; the timeline above is the quick one. -->
            <div class="years">
              <label
                >{$t('From')}
                <input
                  type="number"
                  inputmode="numeric"
                  placeholder={String(yearBounds[0])}
                  value={yFrom}
                  on:change|stopPropagation={(e) => setYears(e.currentTarget.value, String(yTo))}
                /></label
              >
              <label
                >{$t('To')}
                <input
                  type="number"
                  inputmode="numeric"
                  placeholder={String(yearBounds[1])}
                  value={yTo}
                  on:change|stopPropagation={(e) => setYears(String(yFrom), e.currentTarget.value)}
                /></label
              >
            </div>
          {/if}
          <!-- Phone: what the caller keeps with its list (grouping, list or grid), in the same panel. -->
          {#if phone}<slot name="menu" />{/if}
        </div>
      </details>
    {/if}
  </div>
  <svelte:fragment slot="more">
    {#if shownBins.length}
      <div class="timeline-row">
        <YearTimeline
          {phone}
          bins={shownBins}
          from={yFrom}
          to={yTo}
          on:change={(e) => setYears(...e.detail)}
        />
      </div>
    {/if}
  </svelte:fragment>
</FilterBar>

{#if allChips.length || hasFilters}
  <div class="active-chips">
    {#each allChips as c (c.label)}
      <span class="chip is-on">
        {c.label}
        <button
          type="button"
          class="chip-x"
          aria-label={$t('Remove {X}', { X: c.label })}
          on:click={c.clear}>×</button
        >
      </span>
    {/each}
    {#if hasFilters}
      <button type="button" class="reset" on:click={resetFilters}>{$t('Clear all')}</button>
    {/if}
  </div>
{/if}

<style>
  .add-filter {
    flex-basis: 100%;
  }
  .add-filter summary {
    display: inline-block;
    cursor: pointer;
    list-style: none;
  }
  .add-filter summary::-webkit-details-marker {
    display: none;
  }
  /* In flow, not floating: a 300px rail clips an absolute panel. */
  .menu {
    display: flex;
    flex-wrap: wrap;
    gap: 0.4rem;
    padding-top: 0.35rem;
  }
  .menu label {
    display: flex;
    flex-direction: column;
    gap: 0.15rem;
    flex: 1 1 8rem;
    min-width: 0;
    font-size: 0.72rem;
    font-weight: var(--font-bold);
  }
  .menu :global(select) {
    max-width: 100%;
    padding: 0.3rem 0.45rem;
    font-family: inherit;
    font-size: 0.82rem;
    background: var(--sb-card-bg);
    border: var(--border-hair);
    border-radius: var(--sb-radius-sm);
    cursor: pointer;
  }

  .active-chips {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 0.35rem;
  }
  .reset {
    background: transparent;
    border: none;
    padding: 0;
    font: inherit;
    font-size: 0.76rem;
    font-weight: var(--font-bold);
    color: var(--sb-accent);
    text-decoration: underline;
    cursor: pointer;
  }
  .chip-x {
    all: unset;
    cursor: pointer;
    margin-left: 0.3rem;
    padding: 0 0.2rem;
  }

  /* In the phone's wrapping row the timeline takes a line of its own. */
  .timeline-row {
    flex: 0 0 100%;
    min-width: 0;
  }
  .primary.is-hidden {
    display: none;
  }

  /* Phone: the button, the open panel. The summary is not drawn: the button opens the menu. */
  .filter-btn {
    position: relative;
    flex: none;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    box-sizing: border-box;
    width: 44px;
    height: 44px;
    padding: 0;
    background: var(--sb-card-bg);
    color: var(--sb-text);
    /* Matches the search field beside it: hairline, no shadow. */
    border: var(--border-hair);
    border-radius: var(--sb-radius-sm);
    cursor: pointer;
    -webkit-tap-highlight-color: transparent;
  }
  .filter-btn.is-on {
    background: var(--sb-accent-yellow);
  }
  .filter-btn:focus-visible {
    outline: 2px solid var(--sb-accent);
    outline-offset: 2px;
  }
  .badge {
    position: absolute;
    top: -7px;
    right: -7px;
    min-width: 18px;
    height: 18px;
    box-sizing: border-box;
    padding: 0 4px;
    display: grid;
    place-items: center;
    background: var(--sb-accent);
    color: var(--color-on-accent);
    border-radius: 50%;
    font-size: 0.7rem;
    font-weight: var(--font-extrabold);
    line-height: 1;
  }
  .primary.is-phone {
    padding: 0.6rem;
    background: var(--sb-card-bg);
    border: var(--border-hair);
    border-radius: var(--sb-radius-sm);
  }
  .primary.is-phone .add-filter summary {
    display: none;
  }
  .primary.is-phone .menu {
    flex-direction: column;
    padding-top: 0;
  }
  .primary.is-phone .menu label {
    flex: none;
    font-size: 0.78rem;
  }
  .primary.is-phone .menu :global(select),
  .years input {
    width: 100%;
    min-height: 44px;
    box-sizing: border-box;
    font-size: 1rem;
  }
  .years {
    display: flex;
    gap: 0.5rem;
  }
  .primary.is-phone .menu .years label {
    flex: 1 1 0;
    min-width: 0;
    display: flex;
    flex-direction: column;
    gap: 0.15rem;
    font-size: 0.78rem;
    font-weight: var(--font-bold);
  }
  .years input {
    padding: 0.3rem 0.45rem;
    font-family: inherit;
    background: var(--sb-card-bg);
    border: var(--border-hair);
    border-radius: var(--sb-radius-sm);
  }
  .primary {
    display: flex;
    flex-wrap: wrap;
    flex-basis: 100%;
    align-items: center;
    gap: 0.5rem;
  }
  /* The pill row shrinks inside a flex line and clips its longest label. */
  .kinds :global(.sb-pill) {
    flex: none;
    white-space: nowrap;
  }
</style>
