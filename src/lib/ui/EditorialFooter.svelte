<script lang="ts">
  import { t } from '$lib/core/i18n';
  import { measurementOffered, reopenMeasurementChoices } from '$lib/core/utils/measurementChoices';
</script>

<!--
  EditorialFooter.svelte — Single source of truth footer for all editorial pages.
  Uses .editorial-footer styles from editorial.css (loaded via global.css).
-->
<footer class="editorial-footer">
  <div class="footer-inner">
    <div class="footer-links">
      <a href="/">{$t('Home')}</a>
      <a href="/catalog">{$t('Catalogue')}</a>
      <a href="/catalog/institutions">{$t('Institutions')}</a>
      <a href="/explore">{$t('Open the map')}</a>
      <a href="/projects/nguyen-hue-canal/">{$t('Saigon in 3D')}</a>
      <a href="/contribute">{$t('Contribute')}</a>
      <a href="/research">{$t('Research')}</a>
      <a href="/about">{$t('About')}</a>
      <a href="/blog">{$t('Blog')}</a>
      <a href="/changelog">{$t('Version history')}</a>
      <a href="/directory">{$t('All pages')}</a>
      <a href="https://github.com/lqtue/vietnam-map-archive" target="_blank" rel="noopener"
        >GitHub</a
      >
      {#if $measurementOffered}
        <button type="button" class="footer-link-button" on:click={reopenMeasurementChoices}
          >{$t('Analytics choices')}</button
        >
      {/if}
    </div>
    <p>
      {$t('Built openly with')}
      <a href="https://allmaps.org" target="_blank" rel="noopener">Allmaps</a>,
      <a href="https://openlayers.org" target="_blank" rel="noopener">OpenLayers</a>, &amp;
      <a href="https://svelte.dev" target="_blank" rel="noopener">SvelteKit</a>.
    </p>
    <p><a href="mailto:vietnamma.project@gmail.com">vietnamma.project@gmail.com</a></p>
  </div>
</footer>

<style>
  /* A button that looks like its neighbours in the link row. */
  .footer-link-button {
    padding: 0;
    border: 0;
    background: none;
    color: inherit;
    font: inherit;
    font-weight: var(--font-bold);
    font-family: var(--font-family-display);
    cursor: pointer;
  }
</style>
