<!--
  CatalogListTools.svelte — how the list is shown: scout toggle (staff), Group by, List or Grid.

  Drawn twice by `CatalogUnifiedSearch`: in the toolbar above the list on a wide screen, and
  inside the filter menu on a phone. CSS shows one of the two, so the state lives in the parent.
-->
<script lang="ts">
  import { t } from '$lib/core/i18n';
  import Tabs from '$lib/ui/Tabs.svelte';
  import type { GroupKey } from '$lib/features/catalog/catalogTableModel';

  export let groupBy: GroupKey = 'none';
  export let view = 'list';
  export let includeScout = false;
  /** Staff see the scout-queue toggle. */
  export let staff = false;

  $: VIEWS = [
    { key: 'list', label: $t('List') },
    { key: 'grid', label: $t('Grid') },
  ];
</script>

<div class="tools">
  {#if staff}
    <label class="scout-toggle">
      <input type="checkbox" bind:checked={includeScout} />{$t('Include scout queue')}</label
    >
  {/if}
  <select bind:value={groupBy} aria-label={$t('Group by')}>
    <option value="none">{$t('Group by')}: {$t('None')}</option>
    <option value="year">{$t('Group by')}: {$t('Year')}</option>
    <option value="region">{$t('Group by')}: {$t('Area')}</option>
    <option value="collection">{$t('Group by')}: {$t('Series')}</option>
    <option value="holding_institution">{$t('Group by')}: {$t('Institution')}</option>
  </select>
  <Tabs
    tone="rail"
    tabs={VIEWS}
    active={view}
    label={$t('Catalog view')}
    on:change={(e) => (view = e.detail.key)}
  />
</div>

<style>
  .tools {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 0.75rem;
  }
  .scout-toggle {
    display: inline-flex;
    align-items: center;
    gap: 0.35rem;
    cursor: pointer;
  }
</style>
