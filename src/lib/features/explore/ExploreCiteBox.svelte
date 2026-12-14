<!--
  ExploreCiteBox.svelte — "Copy link to this box".

  The reader asks (right-click menu, a layer's ⋯ menu, the phone's quick tile), drags a rectangle
  on the map, and gets a link to exactly that part of the sheet's scan, so a claim about it can be
  cited and anyone can open the link and check. Three steps, all here:

    1. select — a transparent layer takes the drag (the map itself would pan); Esc cancels.
    2. measure — the rectangle's outline goes through the sheet's own georeference, read back from
       the layer that draws it (`loadedSheetFrames`), to a box in the scan's pixels.
    3. show — a preview of that crop, the link, "Open this place in Explore", and the box as text.

  Headless until asked: nothing renders, and nothing is fetched, before the first request.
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
  import { citationText, exploreBoxUrl } from './citeBox';
  import { INK } from '$lib/core/ink';
  import { displayName } from '$lib/core/utils/displayName';
  import type { MapListItem } from '$lib/data/maps/types';
  import { locale, t } from '$lib/core/i18n';

  /** The catalogue rows, for the sheet's name, year and slug. */
  export let mapList: MapListItem[] = [];
  /** The sheet on top: the one a request without a named sheet means. */
  export let topMapId: string | null = null;
  export let isMobile = false;

  const dispatch = createEventDispatcher<{ share: { url: string; title: string } }>();
  const { map } = getShellContext();

  type Phase = 'idle' | 'selecting' | 'result' | 'error';
  let phase: Phase = 'idle';
  let message = '';
  let note = '';
  let sheetId = '';
  let sheetName = '';
  let sheetYear: number | null = null;
  let frames: SheetFrame[] = [];
  let result: {
    link: string;
    preview: string;
    text: string;
    citation: string;
    explore: string;
    box: PixelBox;
    /** The dragged rectangle on the ground, `west,south,east,north` in degrees. */
    ground: string;
  } | null = null;
  let copied: Record<string, 'done' | 'failed'> = {};
  let copiedTimer: ReturnType<typeof setTimeout> | undefined;

  // The rubber band, in pixels of the selection layer.
  let layerEl: HTMLElement | null = null;
  let drag: { x0: number; y0: number; x1: number; y1: number } | null = null;
  const MIN_DRAG = 8;

  // The dragged rectangle stays on the map while the panel is open.
  let outline: VectorLayer<VectorSource> | null = null;
  let outlineMap: OlMap | null = null;

  $: canShare =
    isMobile && typeof navigator !== 'undefined' && typeof navigator.share === 'function';

  function clearOutline() {
    if (outline && outlineMap) outlineMap.removeLayer(outline);
    outline = null;
    outlineMap = null;
  }

  function close() {
    phase = 'idle';
    drag = null;
    result = null;
    frames = [];
    copied = {};
    clearOutline();
  }

  function fail(text: string) {
    drag = null;
    result = null;
    clearOutline();
    message = text;
    phase = 'error';
  }

  /** Check the sheet can be cited at all, then take the drag. */
  function start(mapId: string | null) {
    const olMap = $map;
    const id = mapId ?? topMapId;
    close();
    const overlay = $layersStore.overlays.find(
      (o) => o.ref.kind === 'historical' && o.ref.mapId === id
    );
    const ref = overlay?.ref.kind === 'historical' ? overlay.ref : null;
    const row = mapList.find((m) => m.id === id);
    sheetId = id ?? '';
    sheetName = row ? displayName(row) : (ref?.name ?? '');
    sheetYear = row?.year ?? null;
    if (!olMap || !ref) return fail($t('Put a sheet on the map first, then drag a box on it.'));
    if (!ref.allmapsId)
      return fail($t('This sheet is not placed on the map, so a box on it cannot be found.'));
    frames = loadedSheetFrames(olMap, ref.allmapsId);
    if (!frames.length) return fail($t('The sheet is still loading. Try again in a moment.'));
    if (!frames.some((f) => parseVmaImage(f.resource.id)))
      return fail($t('Crop links are only available for scans held by Vietnam Map Archive.'));
    phase = 'selecting';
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
    result = {
      link,
      preview,
      text: boxText(image, box),
      citation: citationText(
        {
          name: row?.name ?? sheetName,
          year: row?.year ?? sheetYear,
          yearLabel: row?.year_label,
          creator: row?.creator,
          holder: row?.holding_institution,
          slug: row?.slug,
          sheetId,
        },
        box,
        link,
        location.origin,
        new Date(),
        {
          detail: $t('detail'),
          heldBy: $t('Original held by'),
          via: 'Vietnam Map Archive',
          accessed: $t('Accessed'),
        },
        $locale
      ),
      explore: exploreBoxUrl(location.href, refs, { lng, lat }, Math.min(zoom, 22)),
      box,
      ground: [...toLonLat([extent[0], extent[1]]), ...toLonLat([extent[2], extent[3]])]
        .map((v) => v.toFixed(7))
        .join(','),
    };
    note = cut ? $t('The box ran past the edge of the scan and was cut there.') : '';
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
    copied = {};
    phase = 'result';
  }

  async function copy(key: string, value: string) {
    try {
      await navigator.clipboard.writeText(value);
      copied = { ...copied, [key]: 'done' };
    } catch {
      copied = { ...copied, [key]: 'failed' };
    }
    clearTimeout(copiedTimer);
    copiedTimer = setTimeout(() => (copied = {}), 2500);
  }

  function share() {
    if (!result) return;
    const title = `${sheetYear ? `${sheetYear} ` : ''}${sheetName} · Vietnam Map Archive`.trim();
    dispatch('share', { url: result.link, title });
  }

  function key(event: KeyboardEvent) {
    if (event.key === 'Escape' && phase !== 'idle') close();
  }

  onMount(() => {
    citeBoxAvailable.set(true);
  });
  onDestroy(() => {
    citeBoxAvailable.set(false);
    clearTimeout(copiedTimer);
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

{#if phase === 'selecting'}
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
{:else if phase === 'error'}
  <section class="cite-panel section-card is-sm" aria-label={$t('Cite this box')} data-cite-panel>
    <div class="head">
      <strong>{$t('Cite this box')}</strong>
      <button class="btn is-sm is-icon is-ghost" on:click={close} aria-label={$t('Close')}>×</button
      >
    </div>
    <p class="note" role="alert">{message}</p>
  </section>
{:else if phase === 'result' && result}
  <section
    class="cite-panel section-card is-sm"
    aria-label={$t('Cite this box')}
    data-cite-panel
    data-cite-ground={result.ground}
  >
    <div class="head">
      <strong>{$t('Cite this box')}</strong>
      <button class="btn is-sm is-icon is-ghost" on:click={close} aria-label={$t('Close')}>×</button
      >
    </div>
    <p class="sheet" title={sheetName}>{sheetYear ? `${sheetYear} · ` : ''}{sheetName}</p>
    <img
      class="preview"
      src={result.preview}
      alt={$t('The boxed part of the scan')}
      data-cite-preview
    />
    {#if note}<p class="note">{note}</p>{/if}
    <div class="row">
      <label class="label" for="cite-citation">{$t('Cite as')}</label>
      <div class="field">
        {#if isMobile}
          <input
            id="cite-citation"
            class="value"
            readonly
            value={result.citation}
            data-cite-citation
            on:focus={(e) => e.currentTarget.select()}
          />
        {:else}
          <textarea
            id="cite-citation"
            class="value citation"
            readonly
            rows="4"
            value={result.citation}
            data-cite-citation
            on:focus={(e) => e.currentTarget.select()}></textarea>
        {/if}
        <button class="btn is-sm" on:click={() => result && copy('citation', result.citation)}>
          {copied.citation === 'done'
            ? $t('Copied')
            : copied.citation === 'failed'
              ? $t('Could not copy')
              : $t('Copy')}
        </button>
      </div>
    </div>
    <div class="row">
      <label class="label" for="cite-link">{$t('Link to this box')}</label>
      <div class="field">
        <input
          id="cite-link"
          class="value"
          readonly
          value={result.link}
          data-cite-link
          on:focus={(e) => e.currentTarget.select()}
        />
        <button class="btn is-sm" on:click={() => result && copy('link', result.link)}>
          {copied.link === 'done'
            ? $t('Link copied')
            : copied.link === 'failed'
              ? $t('Could not copy')
              : $t('Copy')}
        </button>
      </div>
    </div>
    <div class="row">
      <label class="label" for="cite-text">{$t('The box as text')}</label>
      <div class="field">
        <input
          id="cite-text"
          class="value mono"
          readonly
          value={result.text}
          data-cite-text
          on:focus={(e) => e.currentTarget.select()}
        />
        <button class="btn is-sm" on:click={() => result && copy('text', result.text)}>
          {copied.text === 'done'
            ? $t('Copied')
            : copied.text === 'failed'
              ? $t('Could not copy')
              : $t('Copy')}
        </button>
      </div>
    </div>
    <a class="explore-link" href={result.explore} data-cite-explore
      >{$t('Open this place in Explore')}</a
    >
    {#if canShare}
      <button class="btn is-sm" on:click={share}>{$t('Share')}</button>
    {/if}
  </section>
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
    border-radius: var(--radius-sm);
    font-size: var(--text-sm);
    font-weight: var(--font-semibold);
  }
  /* The phone's name bar sits at the top, so the hint goes to the foot, above the quick-actions bar. */
  :global(.explore-mode.mobile) .hint {
    top: auto;
    bottom: calc(72px + 0.75rem);
  }
  .cite-panel {
    position: absolute;
    z-index: 45;
    left: 0.75rem;
    bottom: 4.5rem;
    width: min(21rem, calc(100% - 1.5rem));
    max-height: calc(100% - 6rem);
    overflow: auto;
    display: flex;
    flex-direction: column;
    gap: 0.5rem;
    padding: 0.75rem;
    background: var(--sb-card-bg);
    color: var(--sb-text);
    border: var(--border-hair);
    box-shadow: none;
  }
  /* Phones: a small card in the middle of the screen, one line per item, each with Copy. */
  :global(.explore-mode.mobile) .cite-panel {
    top: 50%;
    left: 50%;
    bottom: auto;
    transform: translate(-50%, -50%);
    width: min(20rem, calc(100% - 2rem));
    gap: 0.35rem;
  }
  :global(.explore-mode.mobile) .cite-panel .sheet {
    display: none;
  }
  /* Labels stay for screen readers; the line itself shows what it is. */
  :global(.explore-mode.mobile) .cite-panel .label {
    position: absolute;
    width: 1px;
    height: 1px;
    overflow: hidden;
    clip-path: inset(50%);
    white-space: nowrap;
  }
  :global(.explore-mode.mobile) .cite-panel .preview {
    max-height: 4.5rem;
  }
  .head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.4rem;
  }
  p {
    margin: 0;
  }
  .sheet {
    font-size: var(--text-sm);
    font-weight: var(--font-bold);
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }
  .note {
    font-size: var(--text-sm);
  }
  .preview {
    display: block;
    width: auto;
    height: auto;
    max-width: 100%;
    max-height: 9rem;
    margin: 0 auto;
    border: var(--border-hair);
  }
  .row {
    display: flex;
    flex-direction: column;
    gap: 0.2rem;
  }
  .label {
    font-size: var(--text-xs);
    color: var(--color-gray-500);
  }
  .field {
    display: flex;
    gap: 0.4rem;
    align-items: center;
  }
  .value {
    flex: 1;
    min-width: 0;
    box-sizing: border-box;
    padding: 0.3rem 0.45rem;
    border: var(--border-hair);
    border-radius: var(--radius-sm);
    background: var(--sb-card-bg);
    color: inherit;
    font-size: var(--text-sm);
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }
  .citation {
    white-space: pre-wrap;
    overflow-wrap: anywhere;
    resize: none;
    font-family: inherit;
    line-height: 1.35;
  }
  .field:has(.citation) {
    align-items: flex-start;
  }
  .explore-link {
    font-size: var(--text-sm);
    text-decoration: underline;
  }
  .mono {
    font-variant-numeric: tabular-nums;
  }
</style>
