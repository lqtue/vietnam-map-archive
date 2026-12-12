<!--
  MeasurementConsent.svelte — the analytics question, as one thin bar.

  Pinned to the bottom edge, one short line and two buttons, so it takes about
  a sixteenth of a phone screen and not a third. Once the reader has answered it
  leaves the screen altogether; "Analytics choices" in the footer and in the nav
  menus asks it back (`core/utils/measurementChoices`). Nothing floats over the
  page any more.

  Where a page has the bottom tab row (Explore, the scan tools below 900px) the
  bar sits on top of it, not over it.
-->
<script lang="ts">
  import { createEventDispatcher, onDestroy, onMount } from 'svelte';
  import { getMeasurementConsentChoice } from '$lib/data/measurement';
  import { measurementOffered, measurementReopen } from '$lib/core/utils/measurementChoices';

  export let enabled = false;
  export let locale: 'en' | 'vi' = 'en';

  const dispatch = createEventDispatcher<{ choice: { consented: boolean } }>();
  let choice: 'unknown' | 'granted' | 'denied' = 'unknown';
  let reopened = false;

  onMount(() => {
    choice = getMeasurementConsentChoice();
  });

  $: measurementOffered.set(enabled);
  onDestroy(() => measurementOffered.set(false));

  // A link elsewhere on the page asked for the question again.
  $: if ($measurementReopen) {
    reopened = true;
    measurementReopen.set(false);
  }

  $: visible = enabled && (choice === 'unknown' || reopened);

  // Other fixed chrome (the /explore locate button) has to clear this bar, and
  // its height changes with the line count. Publish it as a custom property.
  let barHeight = 0;
  $: if (typeof document !== 'undefined') {
    document.documentElement.style.setProperty(
      '--measurement-bar-h',
      visible ? `${barHeight}px` : '0px'
    );
  }
  onDestroy(() => {
    if (typeof document !== 'undefined')
      document.documentElement.style.removeProperty('--measurement-bar-h');
  });

  function decide(consented: boolean) {
    choice = consented ? 'granted' : 'denied';
    reopened = false;
    dispatch('choice', { consented });
  }

  function onKeydown(event: KeyboardEvent) {
    if (event.key === 'Escape' && reopened) reopened = false;
  }
</script>

<svelte:window on:keydown={onKeydown} />

{#if visible}
  <section
    id="measurement-choices"
    class="measurement-bar"
    bind:offsetHeight={barHeight}
    lang={locale}
    aria-label={locale === 'vi' ? 'Tuỳ chọn phân tích' : 'Analytics choices'}
  >
    <p>
      {locale === 'vi'
        ? 'Cho phép Google Analytics đo cách mọi người dùng bản đồ? Bạn có thể đổi lại bất cứ lúc nào.'
        : 'Allow Google Analytics to count how maps are used? You can change this at any time.'}
    </p>
    <div class="measurement-actions">
      <button class="btn is-sm is-primary" type="button" on:click={() => decide(true)}>
        {locale === 'vi' ? 'Cho phép' : 'Allow'}
      </button>
      <button class="btn is-sm is-ghost" type="button" on:click={() => decide(false)}>
        {locale === 'vi' ? 'Không' : 'Decline'}
      </button>
      {#if reopened}
        <button class="btn is-sm is-ghost" type="button" on:click={() => (reopened = false)}>
          {locale === 'vi' ? 'Đóng' : 'Close'}
        </button>
      {/if}
    </div>
  </section>
{/if}

<style>
  .measurement-bar {
    position: fixed;
    z-index: 40;
    left: 0;
    right: 0;
    bottom: 0;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 0.4rem 1rem;
    padding: 0.5rem max(0.75rem, env(safe-area-inset-right))
      calc(0.5rem + env(safe-area-inset-bottom)) max(0.75rem, env(safe-area-inset-left));
    border-top: var(--border-thin);
    background: var(--color-bg);
    color: var(--color-text);
    font-size: 0.75rem;
    line-height: 1.35;
  }

  p {
    margin: 0;
    min-width: 0;
  }

  .measurement-actions {
    display: flex;
    flex-shrink: 0;
    gap: 0.35rem;
  }

  /* The tab row (Browse · Layers · Controls) is 7vh between 40 and 52px, with
     the safe-area strip under it, and it is `position: absolute` in the map
     workspace, so the bar cannot know about it except by looking for it. */
  :global(body:has(.drawer-tabs)) .measurement-bar {
    bottom: calc(clamp(40px, 7vh, 52px) + env(safe-area-inset-bottom));
    padding-bottom: 0.5rem;
  }
</style>
