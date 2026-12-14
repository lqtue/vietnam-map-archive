<!--
  SeriesList.svelte — the series tab of Browse collections on /catalog: every series as
  a row, "Name" then "N maps" (rows are `.coll-row` in layouts/catalog.css, shared with the
  institution rows). The
  fraction against the series' own index is the link's title; the coverage bar
  and dates are the single-series page's job.

  A series with an imported index is an `<a>` with its real `href`, and that is
  the point: this band is the entry a crawler follows to the coverage pages, and
  cmd-click and middle-click keep working for a reader who wants the page rather
  than the summary. Only an unmodified left click is taken, to open the drawer.
  A series with no index has no coverage page — it 404s on purpose —
  so its row is a button that opens the drawer alone.
-->
<script lang="ts">
  import { t, locale } from '$lib/core/i18n';
  import { createEventDispatcher } from 'svelte';
  import type { SeriesIndexEntry } from '$lib/data/maps/seriesIndex';
  import { hasDenominator } from '$lib/data/maps/seriesSheets';

  export let series: SeriesIndexEntry[] = [];
  /** Only the first rows show; the page's "Show all" turns it off. */
  export let capped = false;

  const dispatch = createEventDispatcher<{ open: SeriesIndexEntry }>();

  function onRowClick(e: MouseEvent, s: SeriesIndexEntry) {
    // A new tab, a new window, a saved link — all of those want the page.
    if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    e.preventDefault();
    dispatch('open', s);
  }

  const count = (n: number) =>
    $t('{N} maps', { N: n.toLocaleString($locale === 'vi' ? 'vi-VN' : 'en-US') });

  const pct = (held: number, total: number) => (total ? Math.round((held / total) * 100) : 0);

  /** The one fraction that matters. Without an index there is no total to divide by. */
  const fraction = (s: SeriesIndexEntry) =>
    s.index.total === 0
      ? $t('{held} sheets held', { held: s.sheets })
      : hasDenominator(s.index)
        ? $t('{held} of {total} sheets — {pct}%', {
            held: s.index.held,
            total: s.index.total,
            pct: pct(s.index.held, s.index.total),
          })
        : $t('{held} sheets held', { held: s.index.held });
</script>

<ul class="coll-rows" class:is-capped={capped}>
  {#each series as s (s.key)}
    <li>
      {#if s.index.total > 0}
        <a
          class="coll-row drow"
          href="/catalog/series/{encodeURIComponent(s.key)}"
          title={fraction(s)}
          on:click={(e) => onRowClick(e, s)}
        >
          <span class="coll-name">{s.name}</span><span class="coll-count">{count(s.sheets)}</span
          ></a
        >
      {:else}
        <button
          type="button"
          class="coll-row drow"
          title={fraction(s)}
          on:click={() => dispatch('open', s)}
        >
          <span class="coll-name">{s.name}</span><span class="coll-count">{count(s.sheets)}</span>
        </button>
      {/if}
    </li>
  {/each}
</ul>
