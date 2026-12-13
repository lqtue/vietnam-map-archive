<!--
  ThemeGlyph.svelte — the sun / moon the theme switch wears: in the bar on a
  wide screen, at the top of the menu on a phone.
-->
<script lang="ts">
  export let theme: string;
</script>

{#if theme === 'light'}
  <!-- sun -->
  <svg
    width="16"
    height="16"
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    stroke-width="2"
    stroke-linecap="round"
    aria-hidden="true"
  >
    <circle cx="12" cy="12" r="4" />
    <path
      d="M12 2v2M12 20v2M2 12h2M20 12h2M5 5l1.5 1.5M17.5 17.5L19 19M19 5l-1.5 1.5M6.5 17.5L5 19"
    />
  </svg>
{:else}
  <!-- moon -->
  <svg
    width="16"
    height="16"
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    stroke-width="2"
    stroke-linecap="round"
    stroke-linejoin="round"
    aria-hidden="true"
  >
    <path d="M20 14.5A8.5 8.5 0 019.5 4a7 7 0 108.5 10.5z" />
  </svg>
{/if}
