<!--
  ExploreCiteBox.svelte — the box on a sheet, drawn.

  The reader asks (the Share pane, right-click menu, a layer's ⋯ menu) and drags a rectangle on the
  map. Two steps, both here:

    1. select — a transparent layer takes the drag (the map itself would pan); Esc cancels.
    2. measure — the rectangle's outline goes through the sheet's own georeference, read back from
       the layer that draws it (`loadedSheetFrames`), to a box in the scan's pixels.

  The box leaves as `result` (or the reason there is none as `error`) and `SharePane` shows it;
  the outline stays on the map while `keepOutline` holds. Headless until asked.
-->
<script lang="ts">
  import { createEventDispatcher, onDestroy, onMount } from 'svelte';
  import Feature from 'ol/Feature';
  import Polygon from 'ol/geom/Polygon';
  import VectorSource from 'ol/source/Vector';
  import VectorLayer from 'ol/layer/Vector';
  import Style from 'ol/style/Style';
  import Stroke from 'ol/style/Stroke';
  import { toLonLat } from 'ol/proj';
  import { createEmpty, extend } from 'ol/extent';
  import type OlMap from 'ol/Map';
  import { getShellContext } from '$lib/map/shell/context';
  import { layersStore } from '$lib/map/stores/layersStore';
  import { citeBoxAvailable, citeBoxRequest } from '$lib/map/stores/citeBoxStore';
  import { loadedSheetFrames, type SheetFrame } from '$lib/map/shell/warpedOverlay';
  import { pixelBoxOfExtent, type Pair } from '$lib/core/geo/sheetPixels';
  import {
    boxText,
    cropLink,
    cropPreviewLink,
    parseVmaImage,
    type PixelBox,
  } from '$lib/core/iiif/cropLink';
  import { exploreBoxUrl, type CitedBox } from './citeBox';
  import { INK } from '$lib/core/ink';
  import type { MapListItem } from '$lib/data/maps/types';
  import { t } from '$lib/core/i18n';

  /** The catalogue rows, for the sheet's slug. */
  export let mapList: MapListItem[] = [];
  /** The sheet on top: the one a request without a named sheet means. */
  export let topMapId: string | null = null;
  export let isMobile = false;
  /** The box is still on show: its outline stays on the map. */
  export let keepOutline = false;

  const dispatch = createEventDispatcher<{
    /** A drag begins: whatever shows the last box should step aside. */
    start: void;
    result: CitedBox;
    error: { sheetId: string; message: string };
  }>();
  const { map } = getShellContext();

  let selecting = false;
  let sheetId = '';
  let frames: SheetFrame[] = [];

  // The rubber band, in pixels of the selection layer.
  let layerEl: HTMLElement | null = null;
  let drag: { x0: number; y0: number; x1: number; y1: number } | null = null;
  const MIN_DRAG = 8;

  // The dragged rectangle stays on the map while the panel is open.
  let outline: VectorLayer<VectorSource> | null = null;
  let outlineMap: OlMap | null = null;

  function clearOutline() {
    if (outline && outlineMap) outlineMap.removeLayer(outline);
    outline = null;
    outlineMap = null;
  }

  $: if (!keepOutline) clearOutline();

  function close() {
    selecting = false;
    drag = null;
    frames = [];
  }

  function fail(message: string) {
    close();
    clearOutline();
    dispatch('error', { sheetId, message });
  }

  /** Check the sheet can be cited at all, then take the drag. */
  function start(mapId: string | null) {
    const olMap = $map;
    const id = mapId ?? topMapId;
    close();
    clearOutline();
    dispatch('start');
    const overlay = $layersStore.overlays.find(
      (o) => o.ref.kind === 'historical' && o.ref.mapId === id
    );
    const ref = overlay?.ref.kind === 'historical' ? overlay.ref : null;
    sheetId = id ?? '';
    if (!olMap || !ref) return fail($t('Put a sheet on the map first, then drag a box on it.'));
    if (!ref.allmapsId)
      return fail($t('This sheet is not placed on the map, so a box on it cannot be found.'));
    frames = loadedSheetFrames(olMap, ref.allmapsId);
    if (!frames.length) return fail($t('The sheet is still loading. Try again in a moment.'));
    if (!frames.some((f) => parseVmaImage(f.resource.id)))
      return fail($t('Crop links are only available for scans held by Vietnam Map Archive.'));
    selecting = true;
  }

  $: if ($citeBoxRequest) {
    const request = $citeBoxRequest;
    citeBoxRequest.set(null);
    start(request.mapId);
  }

  function point(event: PointerEvent): { x: number; y: number } {
    const rect = layerEl?.getBoundingClientRect();
    return { x: event.clientX - (rect?.left ?? 0), y: event.clientY - (rect?.top ?? 0) };
  }
  function down(event: PointerEvent) {
    if (event.button > 0) return;
    (event.currentTarget as HTMLElement).setPointerCapture(event.pointerId);
    const p = point(event);
    drag = { x0: p.x, y0: p.y, x1: p.x, y1: p.y };
  }
  function move(event: PointerEvent) {
    if (!drag) return;
    const p = point(event);
    drag = { ...drag, x1: p.x, y1: p.y };
  }
  function up(event: PointerEvent) {
    if (!drag) return;
    const p = point(event);
    const done = { ...drag, x1: p.x, y1: p.y };
    drag = null;
    if (Math.abs(done.x1 - done.x0) < MIN_DRAG || Math.abs(done.y1 - done.y0) < MIN_DRAG) return;
    measure(done);
  }

  /** Screen pixels of the selection layer → the map's pixel space (the viewport may sit elsewhere on the page). */
  function toViewportPixel(p: Pair): Pair {
    const rect = layerEl?.getBoundingClientRect();
    const view = $map?.getViewport().getBoundingClientRect();
    return [
      p[0] + (rect?.left ?? 0) - (view?.left ?? 0),
      p[1] + (rect?.top ?? 0) - (view?.top ?? 0),
    ];
  }

  function measure(rect: { x0: number; y0: number; x1: number; y1: number }) {
    const olMap = $map;
    if (!olMap) return;
    const screen: [number, number, number, number] = [
      Math.min(rect.x0, rect.x1),
      Math.min(rect.y0, rect.y1),
      Math.max(rect.x0, rect.x1),
      Math.max(rect.y0, rect.y1),
    ];
    const lonLatAt = (p: Pair): Pair => {
      const coordinate = olMap.getCoordinateFromPixel(toViewportPixel(p));
      return toLonLat(coordinate) as Pair;
    };
    let failure: 'off-sheet' | 'too-small' = 'off-sheet';
    for (const frame of frames) {
      const image = parseVmaImage(frame.resource.id);
      if (!image) continue;
      const found = pixelBoxOfExtent(
        screen,
        (p) => frame.toPixel(lonLatAt(p)),
        frame.resource.width,
        frame.resource.height
      );
      if (!found.ok) {
        if (found.reason === 'too-small') failure = 'too-small';
        continue;
      }
      show(olMap, image, found.box, found.cut, screen);
      return;
    }
    fail(
      failure === 'too-small'
        ? $t('That box is too small to cite. Drag a larger one.')
        : $t('That box is outside the sheet. Drag it over the scan.')
    );
  }

  function show(
    olMap: OlMap,
    image: NonNullable<ReturnType<typeof parseVmaImage>>,
    box: PixelBox,
    cut: boolean,
    screen: [number, number, number, number]
  ) {
    const corners = [
      [screen[0], screen[1]],
      [screen[2], screen[1]],
      [screen[2], screen[3]],
      [screen[0], screen[3]],
    ] as Pair[];
    const ring = corners.map((p) => olMap.getCoordinateFromPixel(toViewportPixel(p)));
    const extent = createEmpty();
    for (const c of ring) extend(extent, [c[0], c[1], c[0], c[1]]);
    const centreCoordinate = [(extent[0] + extent[2]) / 2, (extent[1] + extent[3]) / 2];
    const [lng, lat] = toLonLat(centreCoordinate);
    const view = olMap.getView();
    const size = olMap.getSize() ?? [800, 600];
    const zoom =
      view.getZoomForResolution(view.getResolutionForExtent(extent, size) * 1.4) ??
      view.getZoom() ??
      15;
    const row = mapList.find((m) => m.id === sheetId);
    const refs = [row?.slug, sheetId].filter((r): r is string => !!r);
    const link = cropLink(image.base, box);
    const preview = cropPreviewLink(image.base, box);
    if (!link || !preview)
      return fail($t('Crop links are only available for scans held by Vietnam Map Archive.'));
    const ground = [...toLonLat([extent[0], extent[1]]), ...toLonLat([extent[2], extent[3]])]
      .map((v) => v.toFixed(7))
      .join(',');
    clearOutline();
    outline = new VectorLayer({
      source: new VectorSource({ features: [new Feature(new Polygon([[...ring, ring[0]]]))] }),
      style: [
        new Style({ stroke: new Stroke({ color: INK.paper, width: 5 }) }),
        new Style({ stroke: new Stroke({ color: INK.blue, width: 2.5 }) }),
      ],
      zIndex: 60,
    });
    outlineMap = olMap;
    olMap.addLayer(outline);
    close();
    dispatch('result', {
      sheetId,
      box,
      link,
      preview,
      text: boxText(image, box),
      explore: exploreBoxUrl(location.href, refs, { lng, lat }, Math.min(zoom, 22)),
      ground,
      cut,
    });
  }

  function key(event: KeyboardEvent) {
    if (event.key === 'Escape' && selecting) close();
  }

  onMount(() => {
    citeBoxAvailable.set(true);
  });
  onDestroy(() => {
    citeBoxAvailable.set(false);
    clearOutline();
  });

  $: band = drag && {
    left: Math.min(drag.x0, drag.x1),
    top: Math.min(drag.y0, drag.y1),
    width: Math.abs(drag.x1 - drag.x0),
    height: Math.abs(drag.y1 - drag.y0),
  };
</script>

<svelte:window on:keydown={key} />

{#if selecting}
  <!-- svelte-ignore a11y-no-static-element-interactions -->
  <div
    class="select-layer"
    bind:this={layerEl}
    data-cite-select
    on:pointerdown={down}
    on:pointermove={move}
    on:pointerup={up}
    on:pointercancel={() => (drag = null)}
  >
    {#if band}
      <div
        class="band"
        style:left="{band.left}px"
        style:top="{band.top}px"
        style:width="{band.width}px"
        style:height="{band.height}px"
      ></div>
    {/if}
  </div>
  <div class="hint" role="status">
    <span
      >{isMobile
        ? $t('Drag a box on the sheet.')
        : $t('Drag a box on the sheet. Esc cancels.')}</span
    >
    <button class="btn is-sm" on:click={close}>{$t('Cancel')}</button>
  </div>
{/if}

<style>
  .select-layer {
    position: absolute;
    inset: 0;
    z-index: 40;
    cursor: crosshair;
    touch-action: none;
    background: transparent;
  }
  .band {
    position: absolute;
    box-sizing: border-box;
    border: 2px solid var(--color-blue);
    background: color-mix(in srgb, var(--color-blue) 12%, transparent);
    pointer-events: none;
  }
  .hint {
    position: absolute;
    z-index: 41;
    top: 0.75rem;
    left: 50%;
    transform: translateX(-50%);
    display: flex;
    align-items: center;
    gap: 0.6rem;
    max-width: calc(100% - 1.5rem);
    padding: 0.35rem 0.5rem 0.35rem 0.8rem;
    background: var(--sb-card-bg);
    color: var(--sb-text);
    border: var(--border-hair);
    border-radius: var(--radius);
    font-size: var(--text-sm);
    font-weight: var(--font-semibold);
  }
  /* The phone's name bar sits at the top, so the hint goes to the foot, above the quick-actions bar. */
  :global(.explore-mode.mobile) .hint {
    top: auto;
    bottom: calc(72px + 0.75rem);
  }
</style>
