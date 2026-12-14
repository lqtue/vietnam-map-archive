<!--
  NavProgress.svelte — a hairline across the top of the page while a navigation is under way.

  SvelteKit's `navigating` store is set from the click until the next page's data has arrived.
  A quick one never shows the bar: it appears only after DELAY ms, so a cached page does not
  flash. The live region is always in the page and only its words come and go, which is what
  makes a screen reader say them. With reduced motion the bar is a still line, not a sweep.
  Mounted once, in the root layout.
-->
<script lang="ts">
  import { navigating } from '$app/stores';
  import { onDestroy } from 'svelte';
  import { t } from '$lib/core/i18n';

  /** How long a navigation must take before the bar is drawn. */
  const DELAY = 150;

  let shown = false;
  let timer: ReturnType<typeof setTimeout> | null = null;

  function sync(nav: unknown) {
    if (nav) {
      if (!timer && !shown)
        timer = setTimeout(() => {
          shown = true;
          timer = null;
        }, DELAY);
    } else {
      if (timer) clearTimeout(timer);
      timer = null;
      shown = false;
    }
  }
  $: sync($navigating);

  onDestroy(() => timer && clearTimeout(timer));
</script>

<div class="nav-progress" class:is-on={shown} role="status" aria-live="polite">
  {#if shown}<span class="sr-only">{$t('Loading…')}</span>{/if}
  <span class="bar"></span>
</div>

<style>
  .nav-progress {
    position: fixed;
    inset: 0 0 auto 0;
    height: 2px;
    z-index: 1000;
    overflow: hidden;
    pointer-events: none;
    visibility: hidden;
  }
  .nav-progress.is-on {
    visibility: visible;
  }
  .bar {
    display: block;
    width: 100%;
    height: 100%;
    background: var(--sb-accent);
  }
  .is-on .bar {
    width: 40%;
    animation: nav-sweep 1.1s ease-in-out infinite;
  }
  @keyframes nav-sweep {
    from {
      transform: translateX(-100%);
    }
    to {
      transform: translateX(260%);
    }
  }
  @media (prefers-reduced-motion: reduce) {
    .is-on .bar {
      width: 100%;
      animation: none;
    }
  }
</style>
