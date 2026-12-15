<!--
  LinkCopiedPill.svelte — "Link copied" for about two seconds after the Share tile
  puts the address on the clipboard. A small pill in the style of PlaceMapsHint,
  just above the phone's quick-actions bar. The caller decides when it shows.
-->
<script lang="ts">
  export let label: string;
</script>

<div class="row">
  <div class="pill" role="status">{label}</div>
</div>

<style>
  .row {
    position: absolute;
    bottom: calc(72px + 0.75rem);
    left: 1rem;
    right: 1rem;
    z-index: 25;
    display: flex;
    justify-content: center;
    pointer-events: none;
  }
  .pill {
    display: flex;
    align-items: center;
    height: 36px;
    padding: 0 1rem;
    background: var(--sb-card-bg);
    color: var(--sb-text);
    border: var(--border-hair);
    border-radius: var(--radius);
    font-size: var(--text-sm);
    font-weight: var(--font-semibold);
  }
</style>
