<script lang="ts">
  import { t } from '$lib/core/i18n';
  import PageHero from '$lib/ui/PageHero.svelte';
  import WordRound from '$lib/features/contribute/words/WordRound.svelte';
</script>

<svelte:head>
  <title>{$t('Read a map')} — Vietnam Map Archive</title>
  <meta
    name="description"
    content={$t(
      'Type the words you see in three small pictures of an old map. No account needed, and it works on a phone.'
    )}
  />
</svelte:head>

<div class="page">
  <PageHero compact title={$t('Read a map')} />
  <main class="editorial-main">
    <WordRound />
  </main>
</div>
