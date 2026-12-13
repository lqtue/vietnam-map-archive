<!--
  ExploreShareButton.svelte — the desktop's Share: a round icon button at the
  top right of the map, under the north button, in the same round style as the
  phone's ExploreOpacityButton. It only reports the click; the page owns
  `shareView()` (the link on the clipboard, then the "Link copied" pill).
  The phone has the Share tile in its quick-actions sheet instead.
-->
<script lang="ts">
  import QuickIcon from '$lib/ui/QuickIcon.svelte';

  export let label: string;
</script>

<button type="button" class="share-btn" aria-label={label} title={label} on:click>
  <QuickIcon name="share" size={20} />
</button>

<style>
  /* Under OpenLayers' north button (top .5em, right .5em, about 1.4em tall). */
  .share-btn {
    position: absolute;
    top: 3rem;
    right: 0.5rem;
    z-index: 15;
    display: flex;
    align-items: center;
    justify-content: center;
    box-sizing: border-box;
    width: 36px;
    height: 36px;
    padding: 0;
    background: var(--sb-card-bg);
    color: var(--sb-text);
    border: var(--border-thin);
    border-radius: 50%;
    cursor: pointer;
  }
  .share-btn:hover {
    background: var(--sb-row-hover);
  }
  .share-btn:focus-visible {
    outline: 2px solid var(--sb-accent);
    outline-offset: 2px;
  }
</style>
