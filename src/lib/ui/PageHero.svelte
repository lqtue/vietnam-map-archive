<!--
  PageHero.svelte — Standardized editorial hero.

  Props:
    title    — main heading text (required)
    sub      — subtitle / description paragraph (optional)
    badges   — array of { label, color } badge chips to show below sub (optional)
    compact  — a shorter plate for record pages, where the content under it is what
               the reader came for (optional; styles in editorial.css)

  Usage:
    <PageHero title="Vietnam Map Archive" sub="...">
      <svelte:fragment slot="title">
        Vietnam <em>Map</em> Archive
      </svelte:fragment>
    </PageHero>

  If the "title" slot is provided it takes precedence over the title prop.
  Slot "actions" renders below sub/badges (for CTA buttons).
-->
<script lang="ts">
  export let title: string = '';
  export let sub: string = '';
  export let badges: { label: string; color?: string }[] = [];
  export let compact = false;
</script>

<section class="editorial-hero" class:is-compact={compact}>
  <div class="hero-inner">
    <h1 class="hero-title">
      {#if $$slots.title}
        <slot name="title" />
      {:else}
        {title}
      {/if}
    </h1>

    {#if sub}
      <p class="hero-sub">{sub}</p>
    {/if}

    {#if $$slots.sub}
      <div class="hero-sub"><slot name="sub" /></div>
    {/if}

    {#if badges.length > 0}
      <div class="hero-badges">
        {#each badges as badge (badge.label)}
          <span class="badge-chip" style={badge.color ? `background:${badge.color}` : ''}
            >{badge.label}</span
          >
        {/each}
      </div>
    {/if}

    {#if $$slots.actions}
      <div class="hero-actions">
        <slot name="actions" />
      </div>
    {/if}

    <slot />
  </div>
</section>

<style>
  .hero-badges,
  .hero-actions {
    display: flex;
    flex-wrap: wrap;
    gap: 0.5rem;
    margin-top: 1.25rem;
  }
</style>
