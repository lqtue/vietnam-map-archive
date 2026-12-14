<!--
  ArchiveMapRows.svelte — the archive list, everywhere it is not the full
  /catalog page: both /explore browse modes (GPS coverage and the full archive
  browser), the /scan left rail, and /catalog's own compact sidebar.

  It is **the catalog table with its columns reduced** — the same `DataTable`,
  the same header, the same row rules, dropping the columns a 380px rail
  cannot carry (Area, Series, Status, Type) and making the
  thumbnail the pick control. The sheet number and the survey ride in a line
  under the title: the picture of the sheet *is* the button that puts it on the map. Until Sept 2026 it was a hand-built `<ul>`
  of bordered buttons, and `CatalogTableCompact` was a *second* hand-built
  `<ul>` beside it: same data, same sidebar job, and no two details alike —
  year 1rem extrabold against 0.82rem bold, title semibold-muted against
  regular-ink, the pick control a 32px circle against a `.btn.is-xs`.

  Two row actions, because the two callers mean different things by a tap:

    toggle  (default)  the row is a layer — tapping adds the sheet to the map,
                       tapping an "on" row removes it. /explore and /scan.
    open               the row is a record — tapping opens it, and the layer
                       toggle is the separate button in the pick column.

  `activeIds` switches `toggle` from the /explore layer stack to a caller's own
  selection, which makes it a radio: a /scan tool has one open sheet, so
  tapping it again is a no-op rather than a remove nothing can undo.
-->
<script lang="ts">
  import { createEventDispatcher } from 'svelte';
  import { layersStore, toggleOverlayFor } from '$lib/map/stores/layersStore';
  import DataTable, { type TableColumn } from '$lib/ui/DataTable.svelte';
  import { atWidth, stepDown } from '$lib/core/iiif/thumbUrl';
  import { applySort, type SortState } from '$lib/core/utils/tableSort';
  import { displayName } from '$lib/core/utils/displayName';
  import { sheetLabel, seriesShort } from '$lib/features/shared/catalogFilters';
  import { mapHref } from '$lib/core/utils/mapSlug';

  export let rows: any[] = [];
  /** Ids to draw as "on". Null (the default) means the /explore layer stack,
   *  and restores tap-again-to-remove. */
  export let activeIds: string[] | null = null;
  /** id → short text drawn where the type chip goes. The catalog rows carry no
   *  pass progress, so /scan supplies "OCR'd" / "12 pending" from its own list. */
  export let badges: Record<string, string> = {};
  /** What a tap on the row body means — see the header. */
  export let rowAction: 'toggle' | 'open' = 'toggle';
  /** `open` mode only: the row drawn as the current one. */
  export let activeId: string | null = null;
  /** `open` mode only: draw the overlay toggle. Off where there is no map to
   *  add a sheet to — /catalog's own sidebar on a page without one. */
  export let showLayerActions = true;
  /** A paginated query owns ordering across pages; column sorting would reorder only one page. */
  export let serverOrdered = false;
  /** The phone's panes: the table's sort header goes (year order is the default) and the rows breathe. */
  export let phone = false;
  /** `open` mode only: rows are links to the sheet page. The scan is drawn as a plain picture (no
   *  layer button) and the title is a real anchor, so a crawler, a middle-click and ⌘-click reach the
   *  page; a plain tap is the row's own `open`. Scout candidates have no page and stay plain. */
  export let rowLinks = false;

  const dispatch = createEventDispatcher<{
    pick: { map: any };
    remove: { mapId: string };
    open: any;
  }>();

  $: stackedIds = new Set(activeIds ?? $layersStore.overlays.map((o) => o.ref.mapId));

  // Year first, which is how the archive is read. The header is the catalog's,
  // so the reader can re-order a long list without leaving the rail.
  let sort: SortState<string> = { key: 'year', asc: true };
  $: sorted = serverOrdered
    ? rows
    : applySort(rows, sort, (m: any, key) =>
        key === 'year' ? (m.year ?? null) : key === 'type' ? (m.map_type ?? null) : (m.name ?? null)
      );

  /** The line under a title: the sheet number (46 names repeat) and the survey it belongs to; a
   *  plan, which has neither, gets its province. */
  const subOf = (m: any) =>
    m._sub ??
    [sheetLabel(m), m.series_key ? seriesShort(m.collection) : m.region]
      .filter(Boolean)
      .join(' · ');

  $: hasLast = Object.keys(badges).length > 0;
  /** A row that carries `_href` (a series: its coverage page) gets a link at its right edge. */
  $: hasLink = rows.some((m) => m._href);
  $: columns = [
    { key: 'pick', label: '', klass: 'col-pick', srLabel: 'Sheet', sortable: false },
    { key: 'year', label: 'Year', klass: 'col-year num', sortable: !serverOrdered },
    { key: 'name', label: 'Title', klass: 'col-name', sortable: !serverOrdered },
    ...(hasLast ? [{ key: 'type', label: '', klass: 'col-type' }] : []),
    ...(hasLink
      ? [{ key: 'go', label: '', klass: 'col-go', srLabel: 'Open', sortable: false }]
      : []),
  ] satisfies TableColumn[];

  /** A plain click is the row's; a modified one is the browser's (new tab), and must not also open the row. */
  function onTitleClick(e: MouseEvent) {
    if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) e.stopPropagation();
    else e.preventDefault();
  }

  function onRowClick(map: any) {
    if (rowAction === 'open') return dispatch('open', map);
    if (activeIds) {
      if (!stackedIds.has(map.id)) dispatch('pick', { map });
      return;
    }
    if (stackedIds.has(map.id)) dispatch('remove', { mapId: map.id });
    else dispatch('pick', { map });
  }
</script>

<div class="amr" class:is-phone={phone}>
  <DataTable {columns} klass="is-dense" bind:sort>
    {#each sorted as m (m.id)}
      {@const on = stackedIds.has(m.id)}
      {@const scout = m._table === 'scout'}
      <tr
        class:is-on={on}
        class:is-active={rowAction === 'open' && m.id === activeId}
        class:is-scout={scout}
        on:click={() => onRowClick(m)}
      >
        <td class="col-pick">
          {#if rowAction === 'toggle' || (showLayerActions && !scout && m.georef_done)}
            <!-- The real control: the `<tr>` click is a pointer convenience, so
                 the keyboard and a screen reader get this instead. The picture
                 of the sheet *is* the button — a plus sign says a row can be
                 added, the scan says which sheet is being added. -->
            <button
              type="button"
              class="pick"
              class:on
              on:click|stopPropagation={() =>
                rowAction === 'toggle' ? onRowClick(m) : toggleOverlayFor(m)}
              aria-pressed={on}
              aria-label={on ? `Remove ${m.name}` : `Add ${m.name} to the map`}
            >
              {#if m.thumbnail}
                <img
                  src={atWidth(m.thumbnail, 200)}
                  alt=""
                  loading="lazy"
                  on:error={(e) => stepDown(e, m.thumbnail)}
                />
              {:else}
                <span class="no-thumb" aria-hidden="true">+</span>
              {/if}
              <!-- Over the sheet rather than beside it: the tint alone reads as
                   a hover on a list you are dragging a finger down. -->
              {#if on}<span class="on-mark" aria-hidden="true">✓</span>{/if}
            </button>
          {:else if rowLinks && rowAction === 'open'}
            <span class="pick is-static" aria-hidden="true">
              {#if m.thumbnail}
                <img
                  src={atWidth(m.thumbnail, 200)}
                  alt=""
                  loading="lazy"
                  on:error={(e) => stepDown(e, m.thumbnail)}
                />
              {/if}
            </span>
          {/if}
        </td>
        <td class="col-year num">{m.year ?? '—'}</td>
        <td class="col-name">
          {#if rowLinks && !scout}
            <a class="title is-link" href={mapHref(m)} on:click={onTitleClick}
              >{(phone ? displayName(m) : m.name) || '—'}</a
            >
          {:else}
            <span class="title">{(phone ? displayName(m) : m.name) || '—'}</span>
          {/if}
          {#if subOf(m)}<span class="sub">{subOf(m)}</span>{/if}
        </td>
        {#if hasLast}
          <td class="col-type">
            {#if badges[m.id]}
              <span class="badge-chip is-sm chip-green">{badges[m.id]}</span>
            {/if}
          </td>
        {/if}
        {#if hasLink}
          <td class="col-go">
            {#if m._href}
              <!-- Beside the row's tap, never inside it: the row puts the sheet or survey on the map. -->
              <a
                class="go"
                href={m._href}
                title={m._hrefTitle}
                aria-label={m._hrefTitle}
                on:click|stopPropagation><span aria-hidden="true">›</span></a
              >
            {/if}
          </td>
        {/if}
      </tr>
    {/each}
  </DataTable>
</div>

<style>
  /* `:global` because the cells' geometry has to reach the `<th>`s, which are
     `SortHeader`'s and `DataTable`'s. `.amr` keeps it inside this list. */
  .amr :global(.col-pick) {
    width: 1%;
    padding-left: 0.35rem;
    padding-right: 0;
  }
  .amr :global(.col-year) {
    width: 1%;
    white-space: nowrap;
  }
  /* `width: 1%` + `nowrap` is shrink-to-fit in a table: the three narrow
     columns take what they need and the title keeps the rest, which in a 300px
     rail is the difference between two words and a readable line. */
  .amr :global(.col-type) {
    width: 1%;
    white-space: nowrap;
    text-align: right;
  }

  .amr :global(.col-go) {
    width: 1%;
    padding-right: 0.35rem;
  }
  .go {
    display: grid;
    place-items: center;
    width: 1.75rem;
    height: 2rem;
    color: var(--sb-text-muted);
    text-decoration: none;
    font-size: 1.1rem;
  }

  /* Phone: no table header (the list is already oldest first), and a row tall enough to tap. */
  .is-phone :global(thead) {
    display: none;
  }
  .is-phone :global(td) {
    padding-top: 0.35rem;
    padding-bottom: 0.35rem;
  }
  .is-phone :global(.col-pick) {
    padding-left: 0;
  }

  tr {
    cursor: pointer;
  }
  .is-on td {
    background: var(--sb-success-bg);
  }
  .is-scout td {
    background: var(--sb-scout-bg);
  }
  .is-active td {
    background: var(--sb-accent-yellow);
  }

  /* The scan itself, at the size the /catalog table draws it. 4:3 because a
     sheet is landscape more often than not and a ragged column of heights is
     harder to scan than a cropped one. */
  .pick {
    position: relative;
    display: block;
    width: 48px;
    height: 36px;
    padding: 0;
    border: 1.5px solid var(--color-border);
    border-radius: var(--sb-radius-sm);
    background: var(--sb-thumb-bg);
    cursor: pointer;
    overflow: hidden;
  }
  /* A row that is a link: the scan is a picture, not a control. */
  .pick.is-static {
    cursor: inherit;
  }
  .title.is-link {
    color: inherit;
    text-decoration: none;
  }
  .pick img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
  }
  .no-thumb {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 100%;
    height: 100%;
    color: var(--sb-text-meta);
    font-size: 0.95rem;
    line-height: 1;
  }
  .pick.on {
    border-color: var(--sb-success-dark);
  }
  .on-mark {
    position: absolute;
    inset: 0;
    display: flex;
    align-items: center;
    justify-content: center;
    background: color-mix(in srgb, var(--sb-success) 72%, transparent);
    color: var(--color-white);
    font-size: 0.95rem;
    font-weight: var(--font-bold);
    line-height: 1;
  }

  .col-year {
    font-weight: var(--font-bold);
    color: var(--sb-accent);
  }
  /* `width: 100%` with `max-width: 0` is the table idiom for "take what the other
     columns leave and wrap inside it": without it a long title sets the table
     wider than its scroll box and the line is cut at the edge mid-word. */
  .amr :global(.col-name) {
    width: 100%;
    max-width: 0;
    min-width: 0;
  }
  .title {
    display: -webkit-box;
    -webkit-line-clamp: 2;
    line-clamp: 2;
    -webkit-box-orient: vertical;
    overflow: hidden;
    line-height: 1.3;
  }
  .sub {
    display: block;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
    font-size: 0.68rem;
    color: var(--sb-text-muted);
  }
</style>
