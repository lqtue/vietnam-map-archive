<!--
  ReleaseBanner.svelte — one line saying the site changed, shown until dismissed.

  Domain-free (layering rule): the layout passes the version, the headline and
  the date. It shows only in the browser, after mount, because the front page is
  prerendered and a banner decided on the server would flash for readers who
  already closed it. A dismissal is remembered per version, so the next release
  brings it back; a release older than `maxAgeDays` is not announced at all.
-->
<script lang="ts">
  import { t } from '$lib/core/i18n';
  import { onMount } from 'svelte';

  export let version: string;
  export let headline: string;
  /** ISO date of the release. */
  export let date: string;
  export let href = '/changelog';
  export let maxAgeDays = 30;

  const KEY = 'vma-release-banner-seen';
  let show = false;

  onMount(() => {
    const age = (Date.now() - new Date(date).getTime()) / 86_400_000;
    let seen: string | null = null;
    try {
      seen = localStorage.getItem(KEY);
    } catch {
      /* private mode: show it, it just will not stay closed */
    }
    show = age <= maxAgeDays && seen !== version;
  });

  function dismiss() {
    show = false;
    try {
      localStorage.setItem(KEY, version);
    } catch {
      /* ignore */
    }
  }
</script>

{#if show}
  <div class="release-banner" role="status">
    <span class="release-text"><strong>VMA v{version}</strong> · {headline}</span>
    <a {href} class="release-link" on:click={dismiss}>{$t('See what changed')}</a>
    <button type="button" class="release-close" aria-label={$t('Dismiss')} on:click={dismiss}
      >×</button
    >
  </div>
{/if}

<style>
  .release-banner {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 0.75rem;
    padding: 0.4rem 1rem;
    font-size: 0.85rem;
    color: var(--color-text);
    background: color-mix(in srgb, var(--color-text) 7%, var(--color-bg));
    border-bottom: var(--border-hair);
  }
  .release-text {
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }
  .release-link {
    white-space: nowrap;
    text-decoration: underline;
  }
  .release-close {
    background: none;
    border: 0;
    font-size: 1.2rem;
    line-height: 1;
    cursor: pointer;
    color: inherit;
  }
</style>
