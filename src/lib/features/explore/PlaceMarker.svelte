<!--
  PlaceMarker.svelte — the pin left on the map where a searched place is, until
  the reader takes it away.

  Headless like GpsDot and FocusPulse, plus one small callout: tapping the pin
  opens a tag with the place's name and a Remove button, so the pin can be
  cleared from the map itself (the search field's ×, the "Clear place" chip and
  the pill under the map do the same job elsewhere). FocusPulse draws the ring
  on the drop; this is what stays.

  Drawn to be seen on any sheet and either basemap: a red pin (the primary ink)
  with a thick paper halo and a dark outline, 32 px wide. Canvas styles cannot
  read a CSS custom property, so the colours are the INK palette that mirrors tokens.css.
-->
<script lang="ts">
  import { onMount, onDestroy, createEventDispatcher } from 'svelte';
  import Feature from 'ol/Feature';
  import Point from 'ol/geom/Point';
  import VectorSource from 'ol/source/Vector';
  import VectorLayer from 'ol/layer/Vector';
  import Style from 'ol/style/Style';
  import Icon from 'ol/style/Icon';
  import Overlay from 'ol/Overlay';
  import { fromLonLat } from 'ol/proj';
  import type Map from 'ol/Map';

  import { t } from '$lib/core/i18n';
  import { getShellContext } from '$lib/map/shell/context';
  import { INK } from '$lib/core/ink';

  const dispatch = createEventDispatcher<{ remove: void }>();

  /** The place marked, or null for none. `label` is its short name, when it has one. */
  export let point: { lng: number; lat: number; label?: string } | null = null;

  const { map: mapWritable } = getShellContext();

  // The tip of the pin is the point. Halo first (a thick paper stroke), then the
  // body with a dark outline, then a paper dot, so the pin reads on red 1882 ink,
  // on blue water and on a dark basemap alike.
  const PIN = 'M16 41C16 41 4 26.5 4 16a12 12 0 0124 0c0 10.5-12 25-12 25z';
  const SVG =
    `<svg xmlns="http://www.w3.org/2000/svg" width="32" height="44" viewBox="0 0 32 44">` +
    `<path d="${PIN}" fill="${INK.paper}" stroke="${INK.paper}" stroke-width="7" stroke-linejoin="round"/>` +
    `<path d="${PIN}" fill="${INK.red}" stroke="${INK.ink}" stroke-width="2.5" stroke-linejoin="round"/>` +
    `<circle cx="16" cy="16" r="4.6" fill="${INK.paper}" stroke="${INK.ink}" stroke-width="1.5"/>` +
    `</svg>`;
  const STYLE = new Style({
    image: new Icon({
      src: `data:image/svg+xml;charset=utf-8,${encodeURIComponent(SVG)}`,
      anchor: [0.5, 1],
    }),
    zIndex: 1,
  });

  let olMap: Map | null = null;
  let source: VectorSource | null = null;
  let layer: VectorLayer<VectorSource> | null = null;
  let overlay: Overlay | null = null;
  let tagEl: HTMLDivElement;
  let tagOpen = false;

  function onClick(e: { pixel: number[] }) {
    if (!olMap || !layer) return;
    const hit = olMap.forEachFeatureAtPixel(e.pixel, (f) => f, {
      hitTolerance: 8,
      layerFilter: (l) => l === layer,
    });
    // A tap on the pin opens the tag; a tap anywhere else puts it away.
    tagOpen = !!hit && !tagOpen;
  }

  onMount(() =>
    mapWritable.subscribe((m) => {
      if (!m || olMap) return;
      olMap = m;
      source = new VectorSource();
      layer = new VectorLayer({ source, style: STYLE, zIndex: 58 });
      m.addLayer(layer);
      overlay = new Overlay({
        element: tagEl,
        offset: [0, -50],
        positioning: 'bottom-center',
        stopEvent: true,
      });
      m.addOverlay(overlay);
      m.on('singleclick', onClick);
      draw(point);
    })
  );

  onDestroy(() => {
    if (!olMap) return;
    olMap.un('singleclick', onClick);
    if (layer) olMap.removeLayer(layer);
    if (overlay) olMap.removeOverlay(overlay);
  });

  function draw(p: typeof point) {
    if (!source || !overlay) return;
    source.clear();
    if (p) {
      const at = fromLonLat([p.lng, p.lat]);
      source.addFeature(new Feature(new Point(at)));
      overlay.setPosition(at);
    } else {
      overlay.setPosition(undefined);
      tagOpen = false;
    }
  }
  $: draw(point);
</script>

<div class="tag" class:is-open={tagOpen} bind:this={tagEl}>
  <span class="name">{point?.label || $t('Place on the map')}</span>
  <button
    type="button"
    class="remove"
    on:click={() => {
      tagOpen = false;
      dispatch('remove');
    }}>{$t('Remove')}</button
  >
</div>

<style>
  .tag {
    display: none;
    align-items: center;
    gap: 0.5rem;
    max-width: 14rem;
    padding: 0.25rem 0.25rem 0.25rem 0.6rem;
    background: var(--sb-card-bg);
    color: var(--sb-text);
    border: var(--border-thin);
    border-radius: var(--sb-radius-sm);
    box-shadow: var(--shadow-solid-xs);
    font-size: var(--text-sm);
    font-weight: var(--font-semibold);
  }
  .tag.is-open {
    display: flex;
  }
  .name {
    min-width: 0;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }
  .remove {
    flex: none;
    min-height: 36px;
    padding: 0 0.6rem;
    background: var(--color-primary);
    color: var(--color-on-accent);
    border: var(--border-thin);
    border-radius: var(--sb-radius-sm);
    font: inherit;
    font-weight: var(--font-bold);
    cursor: pointer;
  }
  .remove:focus-visible {
    outline: 2px solid var(--sb-accent);
    outline-offset: 2px;
  }
</style>
