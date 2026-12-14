<!--
  QuickIcon.svelte — the small line icons of the phone quick-actions sheet and
  the phone filter button. Nothing else in the chrome uses one (design-system.md,
  "There is no icon set": this is the one exception, asked for by the owner).

  One name → one path on a 24 × 24 grid, drawn in `currentColor` at 1.75
  stroke. No icon library: the set is the paths below.
-->
<script context="module" lang="ts">
  const PATHS = {
    pin: 'M12 21s-6.5-5.6-6.5-11a6.5 6.5 0 0113 0c0 5.4-6.5 11-6.5 11zM14.4 10a2.4 2.4 0 10-4.8 0 2.4 2.4 0 004.8 0z',
    grid: 'M4 4h6v6H4zM14 4h6v6h-6zM4 14h6v6H4zM14 14h6v6h-6z',
    search: 'M17 11a6 6 0 10-12 0 6 6 0 0012 0zM20 20l-4.2-4.2',
    series: 'M4 5h4v14H4zM10 5h4v14h-4zM16.5 5.5l3.6 13.5',
    info: 'M21 12a9 9 0 10-18 0 9 9 0 0018 0zM12 11v5M12 7.6v.01',
    legend: 'M9 6h11M9 12h11M9 18h11M4.5 6h.01M4.5 12h.01M4.5 18h.01',
    layers: 'M12 3l9 5-9 5-9-5zM3 13l9 5 9-5',
    page: 'M7 3h7l5 5v11a2 2 0 01-2 2H7a2 2 0 01-2-2V5a2 2 0 012-2zM14 3v5h5M9 13h6M9 17h6',
    basemap:
      'M21 12a9 9 0 10-18 0 9 9 0 0018 0zM3 12h18M12 3c3 3.2 3 14.8 0 18M12 3c-3 3.2-3 14.8 0 18',
    compare: 'M4 5h16v14H4zM12 5v14',
    compass: 'M21 12a9 9 0 10-18 0 9 9 0 0018 0zM15.5 8.5l-2 5-5 2 2-5z',
    fit: 'M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5',
    locate:
      'M19 12a7 7 0 10-14 0 7 7 0 0014 0zM14.2 12a2.2 2.2 0 10-4.4 0 2.2 2.2 0 004.4 0zM12 2v3M12 19v3M2 12h3M19 12h3',
    // The common share glyph: a box open at the top, an arrow rising out of it.
    share:
      'M12 15V3M8 7l4-4 4 4M7 10H6a2 2 0 00-2 2v7a2 2 0 002 2h12a2 2 0 002-2v-7a2 2 0 00-2-2h-1',
    // The outline of the heart the Save buttons use.
    heart:
      'M12 20.5s-7.5-4.6-7.5-10.4a4.1 4.1 0 017.5-2.3 4.1 4.1 0 017.5 2.3c0 5.8-7.5 10.4-7.5 10.4z',
    // A box with its corners marked: the "cite a box" tile.
    crop: 'M8 3v13a2 2 0 002 2h11M3 8h13a2 2 0 012 2v11',
    filter: 'M4 5h16l-6 7.2V19l-4 2v-8.8z',
    'chevron-up': 'M6 15l6-6 6 6',
    'chevron-down': 'M6 9l6 6 6-6',
    'chevron-left': 'M15 6l-6 6 6 6',
  } as const;
  export type QuickIconName = keyof typeof PATHS;
</script>

<script lang="ts">
  export let name: QuickIconName;
  /** Side in px; the tiles use 20. */
  export let size = 20;
</script>

<svg
  width={size}
  height={size}
  viewBox="0 0 24 24"
  fill="none"
  stroke="currentColor"
  stroke-width="1.75"
  stroke-linecap="round"
  stroke-linejoin="round"
  aria-hidden="true"
  focusable="false"
>
  <path d={PATHS[name]} />
</svg>

<style>
  svg {
    display: block;
    flex: none;
  }
</style>
