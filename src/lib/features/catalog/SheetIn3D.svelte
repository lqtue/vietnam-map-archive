<!--
  "See it in 3D" on the two sheets the Saigon 3D view is built from. The view is
  a plain page in `static/projects/nguyen-hue-canal/`, so nothing of it loads here.
-->
<script lang="ts">
  import { t } from '$lib/core/i18n';

  export let slug: string | null | undefined;

  const YEAR_BY_SLUG: Record<string, number> = {
    '1882-plan-cadastral-de-saigon': 1882,
    '1898-saigon-plan': 1898,
  };

  $: year = slug ? YEAR_BY_SLUG[slug] : undefined;
</script>

{#if year}
  <a class="btn" href="/projects/nguyen-hue-canal/#explore-{year}">{$t('See it in 3D')}</a>
{/if}
