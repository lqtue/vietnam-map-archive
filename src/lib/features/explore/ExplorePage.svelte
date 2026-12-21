<!--
  /explore — VMA's canonical map-viewing surface.

  Reuses the same MapWorkspace chrome as the (now-merged) /view route and
  adds:
    • a one-time welcome chooser (location vs. show-all),
    • coverage lookup at the user's GPS fix,
    • an interactive tour for first-time visitors,
    • ?map=/?story= deeplinks (preserved from legacy /view share links).

  Deeplinks bypass the welcome modal entirely.
-->
<script lang="ts">
  import { onMount, onDestroy, tick, type ComponentType } from 'svelte';
  import { get } from 'svelte/store';
  import { page } from '$app/stores';
  import { goto } from '$app/navigation';
  import { t } from '$lib/core/i18n';
  import type Map from 'ol/Map';
  import { transformExtent } from 'ol/proj';
  import { intersects } from 'ol/extent';

  import { getSupabaseContext } from '$lib/data/supabase/context';
  import { mapRef } from '$lib/core/utils/mapSlug';
  import { displayName } from '$lib/core/utils/displayName';
  import { fetchMapsByIds } from '$lib/data/maps/service';
  import {
    favoriteIds,
    favoritesFailed,
    loadFavoriteIds,
  } from '$lib/features/shared/favoritesStore';
  import { missingSavedIds, savedMapRows } from '$lib/features/explore/savedMaps';
  import { createGeoMapStores } from '$lib/map/shell/geoMapSetup';
  import type { Bbox } from '$lib/core/geo/mapBounds';
  import {
    layersStore,
    toHistoricalRef,
    isSheetLayer,
    hasSavedLayers,
    type SeriesRef,
  } from '$lib/map/stores/layersStore';
  import { fetchPublicStories } from '$lib/data/supabase/stories';
  import { fetchUserRole } from '$lib/data/supabase/role';
  import { trackMeasurement } from '$lib/data/measurement';
  import { createStoryPlayerStore } from '$lib/features/stories/shared/storyStore';
  import type { Story, StoryPoint } from '$lib/features/stories/shared/types';

  import MapWorkspace from '$lib/map/shell/MapWorkspace.svelte';
  import DualMapPane from '$lib/map/shell/DualMapPane.svelte';
  import GpsTracker from '$lib/map/shell/GpsTracker.svelte';
  import { pairedSheets } from '$lib/core/sheetPairs';
  import FocusPulse from '$lib/features/explore/FocusPulse.svelte';
  import GpsDot from '$lib/features/explore/GpsDot.svelte';

  import ExploreMapContextMenu from './ExploreMapContextMenu.svelte';
  import ExploreCiteBox from './ExploreCiteBox.svelte';
  import { citeBoxAvailable, requestCiteBox } from '$lib/map/stores/citeBoxStore';
  import SharePane from './SharePane.svelte';
  import type { CitedBox } from './citeBox';
  import { createExploreInspection } from './exploreInspection';
  import ExplorePrivacyNotice from '$lib/features/explore/ExplorePrivacyNotice.svelte';
  import PlaceMarker from '$lib/features/explore/PlaceMarker.svelte';
  import PlaceMarkPill from '$lib/features/explore/PlaceMarkPill.svelte';
  import ExploreOpacityButton from '$lib/features/explore/ExploreOpacityButton.svelte';
  import ExploreMapButton from '$lib/features/explore/ExploreMapButton.svelte';
  import PlaceMapsHint from '$lib/features/explore/PlaceMapsHint.svelte';
  import LinkCopiedPill from '$lib/features/explore/LinkCopiedPill.svelte';
  import { seriesFull, seriesOverviewIds } from '$lib/map/stores/seriesOverview';
  import { buildQuickGroups, type BrowseTarget } from '$lib/features/explore/exploreQuickActions';
  import ExploreSheet from '$lib/features/explore/ExploreSheet.svelte';
  import SheetBadge from '$lib/features/explore/SheetBadge.svelte';
  import {
    createPlaceMaps,
    neighbours,
    placeKey,
    sheetBbox,
  } from '$lib/features/explore/placeMaps';
  import { shouldShowTour } from '$lib/features/explore/exploreTourAck';
  import type { MapListItem } from '$lib/data/maps/types';
  import {
    SAIGON_CENTER,
    SAIGON_DEFAULT_ZOOM,
    bboxContainsPoint,
    type ResolvedMap,
  } from '$lib/features/explore/spatialLookup';
  import { createExploreRuntime } from './exploreRuntime';
  import { createExploreSearch } from '$lib/features/shared/exploreSearch';
  import { createExploreZoom } from '$lib/features/explore/exploreZoom';
  import {
    createExploreUrl,
    applyExploreUrlParams,
    hasHashCamera,
    parseMapRefs,
    MAX_LINK_SHEETS,
    LABEL_ZOOM,
  } from '$lib/features/explore/exploreUrl';
  import type { LabelHit } from '$lib/features/shared/catalogSearch';
  import { FEATURED_ID } from '$lib/features/explore/exploreFeatured';
  import { OPACITY_STEP } from '$lib/features/explore/exploreKeys';
  import { isTypingTarget } from '$lib/core/utils/commandPalette';
  import '$styles/layouts/mode-shared.css';

  type Mode = 'location' | 'all';

  const { supabase, session } = getSupabaseContext();
  const { mapStore, layerStore } = createGeoMapStores();
  const storyPlayer = createStoryPlayerStore(supabase, session?.user?.id);

  // ── MapWorkspace-managed state ─────────────────────────────────
  let mapList: MapListItem[] = [];
  let shellMap: Map | null = null;
  let sidebarCollapsed = false;
  let rightSidebarCollapsed = false;
  let isMobile = false;
  let openDrawer: 'none' | 'layers' | 'controls' | 'browse' | 'share' | 'legacy' = 'none';
  /** Which tab the desktop left rail shows. Here rather than inside the rail
   *  because the tour has to open the pane each of its steps talks about. */
  let sidebarTab: 'all' | 'picked' = 'all';

  // ── Explore-specific state ─────────────────────────────────────
  let choseMode = false;
  let mode: Mode | null = null;
  let userPosition: [number, number] | null = null;
  let matches: ResolvedMap[] = [];
  let loading = true;
  let gpsActive = false;
  let gpsAllowed = false;
  let gpsError: string | null = null;
  let stories: Story[] = [];
  let activeStory: Story | null = null;
  let role: 'user' | 'mod' | 'admin' = 'user';
  /**
   * The deeplink this page has already acted on, as `map|at|story`.
   *
   * It was a boolean, which latched: once anything had been applied — a shared
   * link on load, or just the first `syncMapParam` from tapping a row — the
   * guard below never opened again. So a command-palette pick made from /explore
   * itself changed the URL and nothing else, because SvelteKit reuses the
   * component for a same-route `goto`. Keying on the value means our own writes
   * still mark themselves applied (via `markApplied`), while a genuinely new
   * `?map=`/`?at=` re-opens the guard.
   */
  let appliedUrl = '';
  let mounted = false;

  const { addMapOverlay, setViewFromBounds, reveal, zoomToMap } = createExploreZoom(
    mapStore,
    () => shellMap
  );
  const { syncMapParam, syncAtParam, tallyMapOpen } = createExploreUrl({
    supabase,
    role: () => role,
    // Pin whatever $page.url currently holds, so our own shallow write is never
    // mistaken for a new inbound link. `syncMapParam` uses pushState, which
    // leaves $page.url alone — a real navigation is the only thing that moves it.
    markApplied: () => (appliedUrl = deeplinkKey),
  });
  const runtime = createExploreRuntime();
  const search = createExploreSearch();
  onDestroy(() => search.destroy?.());
  const runtimeMaps = runtime.maps;
  const runtimeError = runtime.error;
  const coverage = runtime.coverage;
  onDestroy(runtime.destroy);
  $: mapList = $runtimeMaps;
  $: matches = $coverage.matches;
  $: loading = $coverage.loading;
  $: if (mounted)
    runtime.pin([
      ...new Set([
        ...sheetOverlays.map((layer) => layer.ref.mapId),
        ...pairedSheets(inspectionMapId),
      ]),
    ]);
  $: if (userPosition) void runtime.locate(userPosition);

  // ── Reactive derivations ───────────────────────────────────────
  $: viewMode = $layerStore.viewMode;
  $: basemapSelection = $layerStore.basemap;
  $: dualPaneActive = viewMode === 'dual';
  // The stack can hold a raster archive as well as sheets. Everything below
  // means "the sheet on top", so it reads past one.
  $: sheetOverlays = $layersStore.overlays.filter(isSheetLayer);
  $: sideAlt = sheetOverlays[1] ?? null;
  $: stackCount = $layersStore.overlays.length;
  // Numbered-legend point overlay — gated to the active (top) overlay map.
  // The sheet in charge (year bar, droplet, Info, year steps): the top *visible*
  // one, so a sheet hidden with its eye never names or fades what you can't see.
  $: topSheet = sheetOverlays.find((o) => o.visible) ?? sheetOverlays[0] ?? null;
  $: activeOverlayMapId = topSheet?.ref.mapId ?? null;
  // The layer on top of everything, sheet or series: a series on top covers the
  // sheets under it, so the bar names the series and the droplet fades it.
  $: topLayer = $layersStore.overlays.find((o) => o.visible) ?? $layersStore.overlays[0] ?? null;
  // The opacity button and ↑/↓ act on the sheet the reader sees: the highest one that is
  // switched on and on screen, not the top of the stack (owner, 14 Dec: hidden or out-of-view
  // top sheets made the button do nothing). Null when no sheet is in view.
  $: shownSheet = visibleOnScreen(sheetOverlays, $mapStore);
  function visibleOnScreen(layers: typeof sheetOverlays, _camera: unknown) {
    const away = new Set(sheetsOffView(_camera, layers));
    return layers.find((o) => o.visible && !away.has(o.ref.mapId)) ?? null;
  }
  // The droplet fades the top layer the reader sees, sheet **or series**: it used to look at sheets
  // only, so with a series on the map it faded nothing, or a sheet hidden under the series.
  $: shownLayer = visibleLayer($layersStore.overlays, $mapStore);
  function visibleLayer(layers: typeof $layersStore.overlays, _camera: unknown) {
    const away = new Set(sheetsOffView(_camera, layers.filter(isSheetLayer)));
    const ext = viewExtent();
    return (
      layers.find((o) =>
        !o.visible
          ? false
          : o.ref.kind === 'series'
            ? !ext || intersects(o.ref.bounds, ext)
            : !away.has(o.ref.mapId)
      ) ?? null
    );
  }
  function viewExtent(): [number, number, number, number] | null {
    const view = shellMap?.getView();
    const size = shellMap?.getSize();
    if (!view || !size) return null;
    return transformExtent(view.calculateExtent(size), view.getProjection(), 'EPSG:4326') as [
      number,
      number,
      number,
      number,
    ];
  }
  $: shownLayerName =
    shownLayer?.ref.kind === 'series'
      ? shownLayer.ref.name
      : shownLayer
        ? (() => {
            const m = mapList.find((x) => x.id === shownLayer?.ref.mapId);
            return m ? [m.year, displayName(m)].filter(Boolean).join(' ') : '';
          })()
        : '';
  $: shownSheetMap = shownSheet
    ? (mapList.find((m) => m.id === shownSheet?.ref.mapId) ?? null)
    : null;
  let opacityNote = '';
  let opacityNoteTimer: ReturnType<typeof setTimeout> | undefined;
  function noteOpacity(text: string) {
    opacityNote = text;
    clearTimeout(opacityNoteTimer);
    opacityNoteTimer = setTimeout(() => (opacityNote = ''), 1400);
  }
  $: topSeries = topLayer?.ref.kind === 'series' ? topLayer : null;
  $: activeOverlayMap = activeOverlayMapId
    ? (mapList.find((m) => m.id === activeOverlayMapId) ?? null)
    : null;
  let inspectorTab: 'info' | 'legend' | 'control' | 'place' = 'info';
  /** On the phone, which control the Control pane shows: the Basemap and View mode tiles each own one. */
  let controlPart: 'all' | 'base' | 'display' = 'all';
  const inspection = createExploreInspection({
    supabase,
    maps: () => mapList,
    open: (tab) => {
      inspectorTab = tab;
      showLegendPoints = false;
      legendN = null;
      rightSidebarCollapsed = false;
      if (isMobile) openDrawer = 'controls';
    },
  });
  $: inspectionMapId = $inspection.mapId ?? ($inspection.series ? null : activeOverlayMapId);
  $: inspectionMap =
    [...mapList, ...$inspection.maps].find((item) => item.id === inspectionMapId) ?? null;
  // A sheet printed in two halves reads as one legend: both lists, both sets of pins.
  $: legendSheets = pairedSheets(inspectionMapId).map((id) => ({
    id,
    name: mapList.find((m) => m.id === id)?.name ?? id,
    onMap: $layersStore.overlays.some((o) => isSheetLayer(o) && o.ref.mapId === id),
  }));
  async function handleAddSheet(event: CustomEvent<{ mapId: string }>) {
    const map = await runtime.ensure(event.detail.mapId);
    if (map) addMapOverlay(map);
  }
  const handleInspectMap = (event: CustomEvent<{ mapId: string; tab: 'info' | 'legend' }>) =>
    void inspection.inspectMap(event.detail);
  const handleInspectSeries = (event: CustomEvent<{ ref: SeriesRef; tab: 'info' | 'legend' }>) =>
    void inspection.inspectSeries(event.detail);
  onDestroy(inspection.destroy);

  // ── Other maps of this place, by date ──────────────────────────
  // One lookup per place (placeMaps.ts). Follows the sheet on top; with none
  // open, the map's own centre, once the Browse pane can show it. Stepping
  // through the years keeps the list: a neighbour already in it does not
  // re-anchor the place on the neighbour's own (different) centre.
  const place = createPlaceMaps();
  onDestroy(place.destroy);
  let placeFor = '';
  // The list was asked for at a spot the reader chose (right-click "Find maps here"):
  // the sheet that was on top then. While it stays on top, the follow-the-sheet blocks
  // below leave that list alone even if the sheet is not in it.
  let placeHeld: string | null = null;
  // The sheet's place is looked up only once the reader asks: a year arrow, the
  // "Maps of this place" list, a Find. Opening a sheet asks for nothing (owner, 13 Dec).
  let placeWanted = false;
  // An arrow tapped before the place was known: it steps once the list lands.
  let pendingStep: -1 | 0 | 1 = 0;
  // Back on the sheet after a look elsewhere: follow it again, so the year
  // steps return.
  $: if (
    mounted &&
    placeWanted &&
    activeOverlayMap &&
    activeOverlayMap.id !== placeHeld &&
    onTopSheet &&
    !$place.loading &&
    !$place.failed &&
    !$place.maps.some((m) => m.id === activeOverlayMap?.id)
  )
    placeFor = '';
  $: if (mounted && placeWanted && activeOverlayMap && activeOverlayMap.id !== placeFor) {
    placeFor = activeOverlayMap.id;
    if (!get(place).maps.some((m) => m.id === activeOverlayMap?.id)) place.load(activeOverlayMap);
  }
  // With no sheet open there is no place to follow: the archive is asked only
  // when the reader asks (the "Maps of this place" tile, the "Find maps here"
  // pill), never on arrival (owner, 13 Dec: no lookups nobody asked for).
  $: placeSheets = $place.maps;
  $: placeKnown = !!activeOverlayMapId && placeSheets.some((m) => m.id === activeOverlayMapId);
  // Neighbours that also hold the spot the reader is looking at, not just the
  // first sheet's centre.
  $: placeSteps = placeKnown
    ? neighbours(placeSheets, activeOverlayMapId, [$mapStore.lng, $mapStore.lat])
    : { previous: null, next: null };

  $: if (pendingStep && !$place.loading && ($place.failed || placeKnown)) {
    const direction = pendingStep;
    pendingStep = 0;
    // After this update: a swap inside a $: block leaves the year bar's neighbours stale.
    if (placeKnown) void tick().then(() => swapPlace(direction));
  }

  $: if (pendingSide && !$place.loading && ($place.failed || sideKnown || placeKnown)) {
    const direction = pendingSide;
    pendingSide = 0;
    if (sideKnown) void tick().then(() => swapSide(direction));
  }

  // ── "Find maps here" where no open sheet reaches ──
  // The reader pans off the sheet onto other ground: a small pill offers the
  // list for that spot. Knowing "off the sheet" is local and free; the archive
  // is asked only when the pill is tapped (owner, 13 Dec: no lookup per pan).
  // Zoomed out past city level the pill says "Zoom in to find maps" and a tap
  // zooms in (owner, 13 Dec). x hides "Find maps here" for that ~1 km cell,
  // and "Zoom in" for the visit.
  const HINT_MIN_ZOOM = 12;
  let hintHidden = new Set<string>();
  let zoomHintHidden = false;
  $: hintKey = placeKey([$mapStore.lng, $mapStore.lat]);
  // What is on screen, in degrees; recomputed as the camera moves. Local maths only.
  function screenExtent(_camera: unknown): [number, number, number, number] | null {
    const view = shellMap?.getView();
    const size = shellMap?.getSize();
    if (!view || !size) return null;
    return transformExtent(view.calculateExtent(size), view.getProjection(), 'EPSG:4326') as [
      number,
      number,
      number,
      number,
    ];
  }
  $: screenBox = mounted ? screenExtent($mapStore) : null;
  // The bar names the top sheet only while you can see it: on screen and at
  // least a sixth of the screen wide. Zoomed out to the country, a city plan is
  // a speck, and a bar naming it contradicts the map (owner, 13 Dec).
  const READABLE_SHARE = 1 / 6;
  $: topSheetReadable = (() => {
    const box = sheetBbox(activeOverlayMap);
    if (!box) return false;
    if (!screenBox) return true;
    if (!intersects(box, screenBox)) return false;
    return (box[2] - box[0]) / (screenBox[2] - screenBox[0]) >= READABLE_SHARE;
  })();
  /** One bar at the top at most: the series on top, or the top sheet while readable. */
  $: barShown = !!topSeries || (!!activeOverlayMap && topSheetReadable);
  $: onTopSheet = (() => {
    const box = sheetBbox(activeOverlayMap);
    return !!box && bboxContainsPoint(box, $mapStore.lng, $mapStore.lat);
  })();
  $: hintZoomedOut = $mapStore.zoom < HINT_MIN_ZOOM;
  $: showHint =
    mounted &&
    openDrawer === 'none' &&
    (!onTopSheet || !topSheetReadable) &&
    !seriesCoversCentre &&
    (hintZoomedOut ? !zoomHintHidden : !hintHidden.has(hintKey));
  function openHint() {
    const { lng, lat } = get(mapStore);
    if (hintZoomedOut) {
      mapStore.setView({ zoom: HINT_MIN_ZOOM });
      return;
    }
    openBrowse('place', [lng, lat]);
    // On a phone the drawer covers the pill; on desktop the list is beside it, so it steps aside.
    if (!isMobile) hideHint();
  }
  function hideHint() {
    if (hintZoomedOut) zoomHintHidden = true;
    else hintHidden = new Set([...hintHidden, hintKey]);
  }
  // A series on top, zoomed out to its sheet outlines: the same pill says so and
  // a tap zooms in (owner, 13 Dec: one style for both prompts). It replaces
  // LayerRenderer's own box on this page.
  let seriesHintHidden = false;
  // Any shown series drawn as outlines: the outlines are what the reader sees,
  // so the pill speaks to them, not to "find maps".
  $: seriesOutlined = $layersStore.overlays.some(
    (o) => o.visible && o.ref.kind === 'series' && $seriesOverviewIds.includes(o.id)
  );
  $: seriesZoomPrompt = mounted && seriesOutlined && !seriesHintHidden;
  // A shown series whose area holds the screen centre: the ground has maps, so
  // "Zoom in to find maps" / "Find maps here" would contradict it (owner, 13 Dec:
  // the pills chained series -> find maps -> "no maps" over a series).
  $: seriesCoversCentre = $layersStore.overlays.some(
    (o) =>
      o.visible &&
      o.ref.kind === 'series' &&
      bboxContainsPoint(o.ref.bounds, $mapStore.lng, $mapStore.lat)
  );
  function zoomIntoSeries() {
    mapStore.setView({ zoom: get(mapStore).zoom + 2 });
  }
  function openSeriesDetails() {
    if (!topSeries || topSeries.ref.kind !== 'series') return;
    void inspection.inspectSeries({ ref: topSeries.ref, tab: 'info' });
    openSheetDetails();
  }

  /**
   * Writes the stack to the address: the sheets (top first, four at most) and the view mode.
   * Only SHEETS go in: a series has no catalogue row, so its id in `?map=` would resolve to
   * nothing — a share link that opens an empty page, with no error. The layer stack carries
   * uuids, so each slug comes back off the catalogue (read now, not through `mapList`, which
   * trails a store write by a tick); otherwise adding or removing a sheet would rewrite a
   * readable URL as an opaque one, which is the change this whole route is undoing.
   */
  function syncStack(known?: MapListItem) {
    const rows = get(runtimeMaps);
    const refs = get(layersStore)
      .overlays.filter(isSheetLayer)
      .slice(0, MAX_LINK_SHEETS)
      .map((o) => {
        const row = known?.id === o.ref.mapId ? known : rows.find((m) => m.id === o.ref.mapId);
        return row ? mapRef(row) : o.ref.mapId;
      });
    syncMapParam(refs, get(layerStore).viewMode);
  }
  // A sheet added, dropped or reordered below the top, or a new view mode, is a change to the
  // link too. The top-sheet actions above already wrote it; this catches the rest (the Layers
  // panel, the View mode tile) and then finds the address already right. The first run only
  // takes the stack as it was, so a plain visit writes no `?map=`.
  let lastStackKey: string | null = null;
  $: stackKey = mounted
    ? [...sheetOverlays.slice(0, MAX_LINK_SHEETS).map((o) => o.ref.mapId), viewMode].join(',')
    : null;
  $: if (stackKey !== null) followStack(stackKey);
  function followStack(key: string) {
    const first = lastStackKey === null;
    lastStackKey = key;
    // A link still being applied would be overwritten by half of itself.
    if (first || (hasDeeplink && appliedUrl !== deeplinkKey)) return;
    syncStack();
  }

  /** Put `next` where the top sheet was: add first, drop the old one after, so the map is never bare. */
  function swapTopSheet(top: (typeof sheetOverlays)[number], next: MapListItem): boolean {
    // A refused add (the sheet is already on the stack) must not remove anything:
    // swapping a sheet for nothing is worse than not swapping.
    const at = get(layersStore).overlays.findIndex((o) => o.id === top.id);
    if (!layersStore.addOverlay(toHistoricalRef(next), { opacity: top.opacity })) return false;
    // The add lands on top; put it in the old sheet's place (side-by-side's
    // lower half steps the second sheet, not the first).
    if (at > 0) layersStore.reorderOverlay(0, at);
    layersStore.removeOverlayByMapId(top.ref.mapId);
    // The stack carries the id, the page the row: keep it for the Info tab.
    runtime.remember(next);
    syncStack(next);
    tallyMapOpen(next.id);
    trackMeasurement('map_open', { surface: 'explore', map_id: next.id, action: 'open' });
    return true;
  }
  /**
   * Split has two sides and no third. A picked sheet takes the side the reader last used
   * (right by default); with one sheet up, it goes to the empty right side.
   */
  let splitSide: 'left' | 'right' = 'right';
  // Entering split with three or more sheets up keeps the top two; the rest go, so the
  // layer list and the screen agree (two sides, two sheets).
  $: if (viewMode === 'dual' && sheetOverlays.length > 2) trimToTwo();
  function trimToTwo() {
    for (const extra of sheetOverlays.slice(2)) layersStore.removeOverlayByMapId(extra.ref.mapId);
    // The link that brought three sheets is applied by now; write the two that stay.
    void tick().then(() => syncStack());
  }
  function addSheetFromPick(map: MapListItem): boolean {
    if (viewMode !== 'dual' || sheetOverlays.length === 0) return addMapOverlay(map);
    const ref = toHistoricalRef(map);
    if (!ref.allmapsId || layersStore.isOverlay(map.id)) return false;
    if (sheetOverlays.length === 1) {
      const old = sheetOverlays[0];
      layersStore.addOverlay(ref);
      const at = get(layersStore).overlays.findIndex((o) => o.id === old.id);
      layersStore.reorderOverlay(0, at);
      return true;
    }
    const target = splitSide === 'left' ? sheetOverlays[0] : sheetOverlays[1];
    // The new sheet lands in the old one's place, then the old one goes: the map is never bare.
    const at = get(layersStore).overlays.findIndex((o) => o.id === target.id);
    if (!layersStore.addOverlay(ref, { opacity: target.opacity })) return false;
    if (at > 0) layersStore.reorderOverlay(0, at);
    layersStore.removeOverlayByMapId(target.ref.mapId);
    return true;
  }

  /** The badge's arrows: the camera stays put, as with the keys. */
  function stepPlace(direction: -1 | 1): boolean {
    splitSide = 'left';
    if (!placeKnown) {
      // First tap on this sheet: ask now, step when the answer lands.
      placeWanted = true;
      pendingStep = direction;
      return true;
    }
    return swapPlace(direction);
  }
  /** The step itself, once the place is known. */
  function swapPlace(direction: -1 | 1): boolean {
    const top = topSheet;
    const next = direction < 0 ? placeSteps.previous : placeSteps.next;
    return !!top && !!next && swapTopSheet(top, next);
  }
  // Layers (phone pane and desktop tab): which sheets lie wholly outside the screen, so their rows dim
  // and one link can clear them (owner, 13 Dec: maps pile up as you travel).
  // Local maths on the bboxes already held; no request.
  // The desktop rail's Layers tab reads the same list, while that tab is showing.
  $: layersShowing = isMobile
    ? openDrawer === 'layers'
    : !sidebarCollapsed && sidebarTab === 'picked';
  $: offView = layersShowing ? sheetsOffView($mapStore, sheetOverlays) : [];
  function sheetsOffView(_camera: unknown, layers: typeof sheetOverlays): string[] {
    const view = shellMap?.getView();
    const size = shellMap?.getSize();
    if (!view || !size) return [];
    const ext = transformExtent(view.calculateExtent(size), view.getProjection(), 'EPSG:4326');
    return layers
      .map((o) => o.ref.mapId)
      .filter((id) => {
        const box = sheetBbox(mapList.find((m) => m.id === id));
        return !!box && !intersects(box, ext);
      });
  }

  // Side-by-side: the lower half shows the second sheet, with its own small
  // year bar so each half can step through the years on its own.
  $: sideAltMap = sideAlt ? (mapList.find((m) => m.id === sideAlt?.ref.mapId) ?? null) : null;
  $: sideKnown = !!sideAltMap && placeSheets.some((m) => m.id === sideAltMap?.id);
  $: sideSteps = sideKnown
    ? neighbours(placeSheets, sideAltMap?.id ?? null, [$mapStore.lng, $mapStore.lat])
    : { previous: null, next: null };
  let pendingSide: -1 | 0 | 1 = 0;
  function stepSide(direction: -1 | 1): boolean {
    splitSide = 'right';
    if (!sideKnown) {
      // Same rule as the top bar: the first tap asks for the place, then steps.
      placeWanted = true;
      pendingSide = direction;
      return true;
    }
    return swapSide(direction);
  }
  function swapSide(direction: -1 | 1): boolean {
    const next = direction < 0 ? sideSteps.previous : sideSteps.next;
    return !!sideAlt && !!next && swapTopSheet(sideAlt, next);
  }
  // The year bar's name: the sheet's Info, on a phone as on a desktop (owner,
  // 13 Dec: it used to open Layers on a phone).
  function openSheetDetails() {
    if (isMobile) openSheetTab('info');
    else {
      inspectorTab = 'info';
      rightSidebarCollapsed = false;
    }
  }

  let showLegendPoints = false;
  /** The spot a search hit sent us to, pulsed once so it is findable. */
  let focusPoint: { lng: number; lat: number } | null = null;
  /** The place a search or label pick marked: it stays on the map until cleared (`clearPlace`). */
  let placeMark: { lng: number; lat: number; label?: string } | null = null;
  /** Take the pin, its pulse and `?at=` away. */
  function clearPlace() {
    placeMark = null;
    focusPoint = null;
    syncAtParam(null);
  }
  /** Which legend row is lit, bound from the right rail so Escape clears it. */
  let legendN: number | null = null;
  /** Overlay maps whose reviewed footprints are drawn on the ground. */
  let vectorMapIds: string[] = [];
  /** The place and year the press panel is showing, if any. */
  let pressFor: { q: string; year: number | null } | null = null;
  $: if (!inspectionMapId) showLegendPoints = false;
  $: playerState = $storyPlayer;
  $: activeStoryProgress = activeStory ? (playerState.progress[activeStory.id] ?? null) : null;

  // URL deeplinks — auto-dismiss the welcome modal when present.
  $: paramMapId = $page.url.searchParams.get('map');
  $: paramView = $page.url.searchParams.get('view');
  $: paramAt = $page.url.searchParams.get('at');
  $: paramStoryId = $page.url.searchParams.get('story');
  // `?series=` is applied by ExploreBrowsePanel, which is where the series rows
  // are built — but the welcome chooser is this page's, and a reader arriving
  // on a survey link must not be asked how they would like to start.
  $: paramSeries = $page.url.searchParams.get('series');
  $: hasDeeplink = !!(paramMapId || paramStoryId || paramSeries);
  $: if (hasDeeplink && !choseMode) {
    choseMode = true;
    mode = 'all';
  }

  async function applyDeeplink() {
    const key = deeplinkKey;
    // Read before any await: while the sheet loads, the map writes its own opening camera into the
    // hash, which then looked like a camera the link had asked for, and the sheet was never shown.
    const arrivedWithCamera = hasHashCamera(location.hash);
    const selected = (
      await Promise.all(parseMapRefs(paramMapId).map((r) => runtime.ensure(r)))
    ).filter((m): m is MapListItem => !!m);
    if (key !== deeplinkKey) return;
    void applyExploreUrlParams({
      // The sheets' own current slugs, not the link's words: a retired slug (mig 129) resolves on
      // the server, and matching the link's old word against the list again would find nothing.
      mapId: selected.length ? selected.map((m) => m.slug ?? m.id).join(',') : paramMapId,
      view: paramView,
      at: paramAt,
      storyId: paramStoryId,
      maps: selected,
      orderStack: (ids) => {
        // The link's sheets, first on top: move each to its place, whatever the stack held before.
        ids.forEach((id, to) => {
          const from = get(layersStore).overlays.findIndex((o) => o.ref.mapId === id);
          if (from >= 0 && from !== to) layersStore.reorderOverlay(from, to);
        });
      },
      setViewMode: (m) => layerStore.setViewMode(m),
      stories,
      keepCamera: arrivedWithCamera,
      addMapOverlay,
      tallyMapOpen,
      zoomToMap,
      setView: (v) => {
        mapStore.setView(v);
        focusPoint = { lng: v.lng, lat: v.lat };
        placeMark = { lng: v.lng, lat: v.lat };
      },
      startStory: (story) => {
        activeStory = story;
        storyPlayer.startStory(story.id);
      },
    });
  }

  // Resolve only the requested sheet; stories can arrive independently.
  $: deeplinkKey = [paramMapId ?? '', paramAt ?? '', paramStoryId ?? ''].join('|');
  $: if (
    mounted &&
    appliedUrl !== deeplinkKey &&
    (paramMapId || (paramStoryId && stories.length > 0))
  ) {
    appliedUrl = deeplinkKey;
    // Deferred: this block runs inside Svelte's update pass, and a store write made there lands
    // after the `$:` statements that read it have already run. `activeOverlayMapId`, and with it
    // the Info rail, never saw the sheet the link had just added; a reload showed it only because
    // the stack was restored before first render.
    queueMicrotask(applyDeeplink);
  }

  // ── Guided tour ────────────────────────────────────────────────
  // Wait for coverage to resolve so step 1 (Browse) shows location-relevant
  // rows in location mode. In all-mode the catalogue is enough.
  let tourOpen = false;
  let tourPending = false;
  $: if (tourPending && !tourOpen) {
    const ready = mode === 'all' || (userPosition !== null && !loading);
    if (ready) {
      tourPending = false;
      tourOpen = true;
    }
  }
  // Right-click "Find maps here": the pill's path (`openBrowse('place')`), for the clicked spot.
  function handleFindHere(e: CustomEvent<{ lng: number; lat: number }>) {
    openBrowse('place', [e.detail.lng, e.detail.lat]);
  }
  function requestTour() {
    if (shouldShowTour()) tourPending = true;
  }

  // ── GPS ────────────────────────────────────────────────────────
  function handleGpsPosition(e: CustomEvent<{ lon: number; lat: number }>) {
    const pos: [number, number] = [e.detail.lon, e.detail.lat];
    // Snap the camera on the first fix only — the user may have panned away by
    // the time later updates land. A fix far from the archive (a visitor abroad)
    // would open the map on an empty basemap every visit: stay on Saigon.
    // ponytail: rough box round Vietnam, Cambodia and Laos; tighten if the archive grows past it.
    const nearArchive = pos[0] >= 99 && pos[0] <= 112 && pos[1] >= 7 && pos[1] <= 24;
    if (!userPosition && nearArchive) mapStore.setView({ lng: pos[0], lat: pos[1], zoom: 15 });
    userPosition = pos;
  }
  function handleGpsError(e: CustomEvent<{ message: string }>) {
    gpsError = e.detail.message;
  }
  function toggleGps() {
    gpsActive = !gpsActive;
    gpsError = null;
  }

  // ── Phone quick actions ────────────────────────────────────────
  // One bar at the foot of the phone opens a sheet of tiles (`exploreQuickActions.ts`);
  // each tile opens one of the three drawers, on the tab or the part it names.
  let privacy: ExplorePrivacyNotice | undefined;
  /** Which Find maps tile opened the Browse pane; the pane shows only that list. */
  let browseView: BrowseTarget | null = null;
  /** Open a drawer, then bring a part of it into reach once it has slid up. */
  async function openPane(
    pane: 'browse' | 'layers' | 'controls',
    part?: { selector: string; focus?: boolean }
  ) {
    if (pane === 'browse') sidebarTab = 'all';
    openDrawer = pane;
    if (!part) return;
    await loadPanes();
    await tick();
    await new Promise((done) => setTimeout(done, 300));
    const el = document.querySelector<HTMLElement>(`[data-tour="${pane}-mobile"] ${part.selector}`);
    // 'center' for the search field: 'start' would tuck it under the drawer's back row.
    el?.scrollIntoView({ block: part.focus ? 'center' : 'start', behavior: 'smooth' });
    if (part.focus) el?.focus({ preventScroll: true });
  }
  function openSheetTab(tab: 'info' | 'legend') {
    inspectorTab = tab;
    rightSidebarCollapsed = false;
    void openPane('controls');
  }
  const sheetRef = () =>
    inspectionMapId ? mapRef({ id: inspectionMapId, slug: inspectionMap?.slug ?? null }) : null;
  /** The phone's locate button and tile: ask the first time, re-centre once there is a fix. */
  function locateMe() {
    if (gpsActive && userPosition) {
      mapStore.setView({ lng: userPosition[0], lat: userPosition[1], zoom: 15 });
    } else if (!gpsActive) {
      privacy?.ask();
    }
  }
  // ── Saved maps (signed-in readers): the hearts, as rows ────────
  const userId = session?.user?.id;
  let savedStatus: 'idle' | 'loading' | 'ready' | 'failed' = 'idle';
  let savedFetched: MapListItem[] = [];
  // Rows the page already holds first; only the rest was fetched.
  $: savedRows = savedMapRows($favoriteIds, mapList, savedFetched);
  /** The ids, then rows for any the page does not hold. A failed read of either says so. */
  async function loadSaved() {
    if (!userId) return;
    savedStatus = 'loading';
    await loadFavoriteIds(supabase, userId);
    if ($favoritesFailed) {
      savedStatus = 'failed';
      return;
    }
    const missing = missingSavedIds($favoriteIds, mapList, savedFetched);
    try {
      for (let from = 0; from < missing.length; from += 100) {
        const rows = await fetchMapsByIds(supabase, missing.slice(from, from + 100));
        savedFetched = [...savedFetched, ...rows];
      }
      savedStatus = 'ready';
    } catch (err) {
      console.error('[explore] Could not load the saved maps:', err);
      savedStatus = 'failed';
    }
  }
  /** Desktop: bring the rail's Browse tab up with the place list open at the top. */
  let placeAsk = false;
  async function showPlaceInRail() {
    sidebarTab = 'all';
    sidebarCollapsed = false;
    placeAsk = true;
    // The pulse is one update long: the tab sees it as it mounts, then it drops.
    await tick();
    placeAsk = false;
  }
  /** A Find maps tile: the Browse pane, showing only that tile's list. */
  /** Ask again for the list last asked for: the screen's spot off the sheet, else the sheet's place. */
  function retryPlace() {
    if (activeOverlayMap && onTopSheet) place.load(activeOverlayMap);
    else {
      const { lng, lat } = get(mapStore);
      place.loadAt([lng, lat]);
    }
  }
  /** `at`: the spot to list (right-click, the pill); without it, the sheet's place or the screen centre. */
  function openBrowse(target: BrowseTarget, at?: [number, number]) {
    browseView = target;
    if (target === 'place') placeWanted = true;
    if (target === 'saved') void loadSaved();
    if (target === 'place' && at) {
      placeHeld = activeOverlayMapId;
      placeFor = activeOverlayMapId ?? '';
      place.loadAt(at);
    } else if (target === 'place') {
      placeHeld = null;
      // Off the open sheet (or with none), "this place" is where the reader is
      // looking, not where the sheet is.
      if (!activeOverlayMapId || !onTopSheet) {
        placeFor = '';
        const { lng, lat } = get(mapStore);
        place.loadAt([lng, lat]);
      }
    }
    if (!isMobile) {
      if (target === 'place') void showPlaceInRail();
      return;
    }
    // One scroller serves every list: a new tile starts at the top of its own,
    // once the new list is in the page (before that the old height holds the offset).
    void tick().then(() => {
      const pane = document.querySelector<HTMLElement>('[data-tour="browse-mobile"]');
      if (pane) pane.scrollTop = 0;
      if (pane?.parentElement) pane.parentElement.scrollTop = 0;
    });
    void openPane('browse');
  }
  /** The Share tile: the phone's share sheet when there is one, otherwise the link on the clipboard. */
  let linkCopied = false;
  let copiedTimer: ReturnType<typeof setTimeout> | undefined;
  onDestroy(() => clearTimeout(copiedTimer));
  /** Share and Cite: a quick-menu pane on a phone, a card on the map on desktop. */
  let shareCardOpen = false;
  /** The box on show in it, why the last one failed, and the sheet they are on (null: the top one). */
  let citedBox: CitedBox | null = null;
  let citeError = '';
  let citedSheetId: string | null = null;
  $: shareOpen = isMobile ? openDrawer === 'share' : shareCardOpen;
  $: citedMap =
    mapList.find((m) => m.id === (citedSheetId ?? activeOverlayMapId)) ??
    (citedSheetId ? null : (activeOverlayMap ?? null));
  function showShare(box: CitedBox | null = null, error = '', sheetId: string | null = null) {
    citedBox = box;
    citeError = error;
    citedSheetId = sheetId;
    if (isMobile) openDrawer = 'share';
    else shareCardOpen = true;
  }
  function closeShare() {
    shareCardOpen = false;
    if (openDrawer === 'share') openDrawer = 'none';
  }
  $: shareProps = {
    map: citedMap,
    box: citedBox,
    error: citeError,
    canBox: $citeBoxAvailable && sheetOverlays.some((o) => o.ref.kind === 'historical'),
    isMobile,
  };
  async function shareView(given?: { url: string; title: string }) {
    const site = 'Vietnam Map Archive';
    const url = given?.url ?? location.href;
    const top = activeOverlayMap;
    const title =
      given?.title ??
      (top ? `${top.year ? `${top.year} ` : ''}${displayName(top)} · ${site}` : site);
    // A mouse has no share sheet to want: desktop copies the link.
    if (isMobile && typeof navigator.share === 'function') {
      try {
        await navigator.share({ title, url });
      } catch (err) {
        // Closing the share sheet is a choice, not a fault.
        if (!(err instanceof DOMException && err.name === 'AbortError')) console.error(err);
      }
      return;
    }
    try {
      await navigator.clipboard.writeText(url);
    } catch (err) {
      console.error('[explore] Could not copy the link:', err);
      return;
    }
    linkCopied = true;
    clearTimeout(copiedTimer);
    copiedTimer = setTimeout(() => (linkCopied = false), 2000);
  }
  $: quickGroups = buildQuickGroups({
    l: {
      find: $t('Find maps'),
      place: $t('Maps of this place'),
      all: $t('Browse all'),
      series: $t('Series'),
      sheet: $t('This sheet'),
      info: $t('Sheet info'),
      legend: $t('Legend'),
      layers: $t('Layers'),
      sheetPage: $t('Sheet page'),
      view: $t('View'),
      basemap: $t('Basemap'),
      mode: $t('View mode'),
      findPlace: $t('Find a place'),
      whole: $t('Whole map'),
      you: $t('You'),
      locate: $t('Your location'),
      share: $t('Share'),
      saved: $t('Saved maps'),
    },
    signedIn: !!userId,
    hasSheet: !!inspectionMapId,
    hasStack: stackCount > 0,
    browse: openBrowse,
    sheetTab: openSheetTab,
    layers: () => void openPane('layers'),
    sheetPage: () => void goto(`/catalog/${sheetRef()}`),
    controls: (part) => {
      inspectorTab = 'control';
      controlPart = part;
      rightSidebarCollapsed = false;
      void openPane('controls');
    },
    findPlace: () => {
      inspectorTab = 'place';
      rightSidebarCollapsed = false;
      void openPane('controls', { selector: '.sb-search-input', focus: true });
    },
    // Fit the top sheet to the screen (owner, 13 Dec); with no sheet, the
    // default Saigon view. North-up either way.
    wholeMap: async () => {
      const top = topSheet?.ref.mapId;
      const m = top ? await runtime.ensure(top) : null;
      if (m) {
        mapStore.setView({ rotation: 0 });
        void zoomToMap(m, { force: true });
        return;
      }
      mapStore.setView({
        lng: SAIGON_CENTER[0],
        lat: SAIGON_CENTER[1],
        zoom: SAIGON_DEFAULT_ZOOM,
        rotation: 0,
      });
    },
    locate: locateMe,
    share: () => showShare(),
  });

  // ── Welcome chooser ────────────────────────────────────────────
  /** `asked`: the reader pressed the locate button. A desktop reader who did is not walked through a tour for it. */
  function chooseLocation(asked = false) {
    choseMode = true;
    mode = 'location';
    gpsAllowed = true;
    gpsActive = true;
    if (isMobile || !asked) requestTour();
  }
  /**
   * A phone's cold start: a bare modern basemap shows nothing the archive holds,
   * so open on one plan, centred where chooseShowAll put the camera. Only for a
   * visitor with no link, no camera in the URL and no stack saved from before —
   * and it is not a choice, so it is not tallied as an open. It does write `?map=`, like any
   * sheet on top, so the address names what is on screen.
   */
  async function openFeaturedSheet() {
    if (hasDeeplink || hasSavedLayers() || hasHashCamera(location.hash)) return;
    const map = await runtime.ensure(FEATURED_ID);
    // The visitor may have picked something while it loaded.
    if (map && $layersStore.overlays.length === 0) addMapOverlay(map);
  }
  /** `quiet`: the phone start, which takes the default view without a word and without the tour over it. */
  function chooseShowAll(quiet = false) {
    choseMode = true;
    mode = 'all';
    gpsAllowed = false;
    gpsActive = false;
    mapStore.setView({ lng: SAIGON_CENTER[0], lat: SAIGON_CENTER[1], zoom: SAIGON_DEFAULT_ZOOM });
    if (quiet) void openFeaturedSheet();
    else requestTour();
  }

  // ── Sheet CTAs ─────────────────────────────────────────────────
  function jumpToSaigon() {
    userPosition = [SAIGON_CENTER[0], SAIGON_CENTER[1]];
    mapStore.setView({ lng: SAIGON_CENTER[0], lat: SAIGON_CENTER[1], zoom: SAIGON_DEFAULT_ZOOM });
  }

  // ── Catalog / sidebar event handlers ───────────────────────────
  function handlePickLocation(
    e: CustomEvent<{ lat: number; lng: number; bbox?: Bbox; zoom?: number; label?: string }>
  ) {
    const { lat, lng, bbox, zoom, label } = e.detail;
    if (!reveal(bbox ?? [lng, lat, lng, lat])) {
      if (bbox) setViewFromBounds(bbox);
      else mapStore.setView({ lng, lat, zoom: zoom ?? 15 });
    }
    // The camera alone leaves the reader guessing which of the hundred things
    // under the crosshair they searched for — the same reason a label hit
    // pulses. A bbox pick pulses at its centre, which is where it centred.
    focusPoint = { lng, lat };
    // The pulse is a moment; the pin stays, with the name a result is listed
    // under (its first part: "Bến Thành, Quận 1, …" is too long for a pill).
    placeMark = { lng, lat, label: label?.split(',')[0]?.trim() || undefined };
    syncAtParam(focusPoint);
  }

  // Additive: tap a row → add to stack (if not on) + zoom to it. Never
  // clears — removal is explicit via Layers panel × or tap-again.
  async function handlePickMap(e: CustomEvent<any>) {
    const item = e.detail?.map ?? e.detail;
    if (!item?.id) return;
    const map = runtime.remember(item as MapListItem);
    addSheetFromPick(map);
    syncStack(map);
    tallyMapOpen(map.id);
    trackMeasurement('map_open', { surface: 'explore', map_id: map.id, action: 'open' });
    await zoomToMap(map);
  }
  /** A label hit from the browse pane: stack its map, then land on the spot. */
  async function handlePickLabel(e: CustomEvent<LabelHit>) {
    const h = e.detail;
    const map = await runtime.ensure(h.map_id);
    if (!map) return;
    addSheetFromPick(map);
    syncStack(map);
    tallyMapOpen(map.id);
    trackMeasurement('map_open', { surface: 'explore', map_id: map.id, action: 'open' });
    if (h.lng != null && h.lat != null) {
      if (!reveal([h.lng, h.lat, h.lng, h.lat])) {
        mapStore.setView({ lng: h.lng, lat: h.lat, zoom: LABEL_ZOOM });
      }
      focusPoint = { lng: h.lng, lat: h.lat };
      placeMark = { lng: h.lng, lat: h.lat, label: h.text };
      syncAtParam(focusPoint);
      // The label names the place, the sheet it came from dates it.
      pressFor = { q: h.text, year: h.year ?? map.year ?? null };
    } else {
      void zoomToMap(map, { force: true });
    }
  }
  /**
   * Keyboard time scrubber: ← / → walk the top overlay through the years,
   * ↑ / ↓ move its opacity. The camera deliberately stays put — holding one
   * spot still while the years change is the point.
   */
  async function handleKeydown(e: KeyboardEvent) {
    if (e.metaKey || e.ctrlKey || e.altKey || isTypingTarget(e.target)) return;

    // Escape puts out whatever is lit: the pulse, the pin and the legend row behind it.
    if (e.key === 'Escape') {
      if (shareOpen) closeShare();
      if (placeMark) clearPlace();
      focusPoint = null;
      legendN = null;
      return;
    }

    const top = topSheet;
    if (!top) return;

    if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') {
      e.preventDefault();
      const direction = e.key === 'ArrowLeft' ? -1 : 1;
      // The same place first; the archive-wide year order only until the place is known.
      if (placeKnown) {
        stepPlace(direction);
        return;
      }
      const next = await runtime.step(top.ref.mapId, direction);
      if (!next || $layersStore.overlays.find(isSheetLayer)?.id !== top.id) return;
      swapTopSheet(top, next);
      return;
    }

    if (e.key === 'ArrowUp' || e.key === 'ArrowDown') {
      e.preventDefault();
      const delta = e.key === 'ArrowUp' ? OPACITY_STEP : -OPACITY_STEP;
      const target = shownSheet ?? top;
      layersStore.setOpacity(target.id, target.opacity + delta);
    }
  }

  function toggleVectors(mapId: string) {
    vectorMapIds = vectorMapIds.includes(mapId)
      ? vectorMapIds.filter((id) => id !== mapId)
      : [...vectorMapIds, mapId];
  }
  const handleToggleVectors = (e: CustomEvent<{ mapId: string }>) => toggleVectors(e.detail.mapId);

  function handleRemoveOverlay(e: CustomEvent<{ mapId: string }>) {
    // A removed sheet takes its fabric with it.
    vectorMapIds = vectorMapIds.filter((id) => id !== e.detail.mapId);
    layersStore.removeOverlayByMapId(e.detail.mapId);
    syncStack();
  }
  async function handleZoomToOverlay(
    e: CustomEvent<{ mapId: string; bounds?: [number, number, number, number] }>
  ) {
    if (e.detail.bounds) {
      setViewFromBounds(e.detail.bounds);
      return;
    }
    const m = await runtime.ensure(e.detail.mapId);
    if (m) void zoomToMap(m, { force: true });
  }

  // ── Stories ────────────────────────────────────────────────────
  async function handleNavigatePoint(e: CustomEvent<{ index: number; point: StoryPoint }>) {
    const { point } = e.detail;
    if (point.coordinates) {
      mapStore.setView({ lng: point.coordinates[0], lat: point.coordinates[1], zoom: 17 });
    }
    if (point.overlayMapId) {
      const found = await runtime.ensure(point.overlayMapId);
      if (found) addMapOverlay(found, { clear: true });
    }
  }
  function handleCompletePoint(e: CustomEvent<{ storyId: string; pointId: string }>) {
    if (!activeStory) return;
    storyPlayer.completePoint(e.detail.storyId, e.detail.pointId, activeStory.points.length);
  }
  function closeStory() {
    storyPlayer.stopStory();
    activeStory = null;
  }

  // ── Code fetched when it is first needed ───────────────────────
  // Everything below is off the path to the first sheet being drawn. Each piece is imported the
  // first time the page would show it; until then `this={null}` renders nothing.
  const asComponent = (m: { default: unknown }) => m.default as ComponentType;
  let SidebarRail: ComponentType | null = null;
  let InspectorRail: ComponentType | null = null;
  let BrowsePane: ComponentType | null = null;
  let LayersPane: ComponentType | null = null;
  let railsLoad: Promise<void> | null = null;
  let panesLoad: Promise<void> | null = null;
  /** The desktop rails: on screen from the first frame, so asked for at once. */
  function loadRails(): Promise<void> {
    return (railsLoad ??= Promise.all([
      import('$lib/features/explore/ExploreSidebar.svelte'),
      import('$lib/features/explore/ExploreRightSidebar.svelte'),
    ]).then(([left, right]) => {
      SidebarRail = asComponent(left);
      InspectorRail = asComponent(right);
    }));
  }
  /** The phone's three panes: hidden under the map until a drawer opens (or a link needs one). */
  function loadPanes(): Promise<void> {
    return (panesLoad ??= Promise.all([
      import('$lib/features/explore/ExploreBrowsePanel.svelte'),
      import('$lib/features/explore/ExploreRightSidebar.svelte'),
      import('$lib/features/shared/LayerStackPanel.svelte'),
    ]).then(([browse, inspector, layers]) => {
      BrowsePane = asComponent(browse);
      InspectorRail = asComponent(inspector);
      LayersPane = asComponent(layers);
    }));
  }
  // `?series=` is applied by the Browse pane when it mounts, so a link that carries one needs it now.
  $: if (mounted && !isMobile) void loadRails();
  $: if (mounted && isMobile && (openDrawer !== 'none' || paramSeries)) void loadPanes();

  let TourGuide: ComponentType | null = null;
  let StoryLayer: ComponentType | null = null;
  let StoryMarkersLayer: ComponentType | null = null;
  let PressCard: ComponentType | null = null;
  let LegendPins: ComponentType | null = null;
  let FootprintsOverlay: ComponentType | null = null;
  const loads: Record<string, Promise<void>> = {};
  /** Run `fetch` once per `key`: the first ask starts it, later asks share it. */
  function once(key: string, fetch: () => Promise<void>): void {
    loads[key] ??= fetch();
  }
  function loadTour() {
    once('tour', async () => {
      TourGuide = asComponent(await import('$lib/features/explore/ExploreTour.svelte'));
    });
  }
  function loadStory() {
    once('story', async () => {
      const [playback, markers] = await Promise.all([
        import('$lib/features/stories/shared/StoryPlayback.svelte'),
        import('$lib/features/stories/shared/StoryMarkers.svelte'),
      ]);
      StoryLayer = asComponent(playback);
      StoryMarkersLayer = asComponent(markers);
    });
  }
  function loadPress() {
    once('press', async () => {
      PressCard = asComponent(await import('$lib/features/explore/PressPanel.svelte'));
    });
  }
  function loadLegendPins() {
    once('legend-pins', async () => {
      LegendPins = asComponent(await import('$lib/features/shared/LegendPointsLayer.svelte'));
    });
  }
  function loadFootprints() {
    once('footprints', async () => {
      FootprintsOverlay = asComponent(await import('$lib/features/shared/FootprintsLayer.svelte'));
    });
  }
  $: if (tourOpen || tourPending) loadTour();
  $: if (activeStory) loadStory();
  $: if (pressFor) loadPress();
  $: if (showLegendPoints) loadLegendPins();
  $: if (vectorMapIds.length) loadFootprints();

  onMount(async () => {
    mounted = true;
    // MapShell has already put the link's `#@lat,lng,zoomz` camera in the store
    // by now (child onMount runs first), so this default would throw it away.
    if (!hasHashCamera(location.hash)) {
      mapStore.setView({ lng: SAIGON_CENTER[0], lat: SAIGON_CENTER[1], zoom: SAIGON_DEFAULT_ZOOM });
    }
    role = (await fetchUserRole(supabase, session?.user?.id)) ?? 'user';
  });

  // Stories are read only for a `?story=` link: nothing else on this page lists them, and the
  // read fetched every approved story with its points on every visit.
  let storiesRequested = false;
  async function loadStories() {
    storiesRequested = true;
    try {
      stories = await fetchPublicStories(supabase);
    } catch (err) {
      console.error('[explore] Failed to load stories:', err);
    }
  }
  $: if (mounted && paramStoryId && !storiesRequested) void loadStories();
</script>

<svelte:window on:keydown={handleKeydown} />

<svelte:head>
  <title>Explore — Vietnam Map Archive</title>
  <meta
    name="viewport"
    content="width=device-width, initial-scale=1, viewport-fit=cover, maximum-scale=1"
  />
</svelte:head>

<div class="explore-mode" class:mobile={isMobile}>
  <MapWorkspace
    seriesNotice={false}
    northUp
    {supabase}
    {mapStore}
    {layerStore}
    tabOrder={['browse', 'layers', 'controls']}
    quickActions={quickGroups}
    {dualPaneActive}
    loadCatalog={false}
    {mapList}
    bind:shellMap
    bind:sidebarCollapsed
    bind:rightSidebarCollapsed
    bind:isMobile
    bind:openDrawer
  >
    <svelte:fragment slot="sidebar">
      <svelte:component
        this={SidebarRail}
        {search}
        {viewMode}
        {mapList}
        {matches}
        coverageTotal={$coverage.total}
        coverageHasNext={$coverage.hasNext}
        coverageLoading={$coverage.loading}
        coverageError={$coverage.error}
        coveragePage={$coverage.page}
        placeMaps={placeSheets}
        on:nextCoverage={() => runtime.nextCoverage()}
        on:retryCoverage={() => runtime.resetCoverage()}
        {role}
        topId={topLayer?.id ?? null}
        {offView}
        placeLoading={$place.loading}
        placeFailed={$place.failed}
        {placeAsk}
        signedIn={!!userId}
        savedMaps={savedRows}
        {savedStatus}
        on:openSaved={loadSaved}
        on:retrySaved={loadSaved}
        tracedIds={vectorMapIds}
        on:toggleVectors={handleToggleVectors}
        on:retryPlace={retryPlace}
        bind:tab={sidebarTab}
        tourActive={tourOpen || tourPending}
        on:pickLocation={handlePickLocation}
        on:zoomToOverlay={handleZoomToOverlay}
        on:inspectMap={handleInspectMap}
        on:inspectSeries={handleInspectSeries}
        on:pickMap={handlePickMap}
        on:pickLabel={handlePickLabel}
        on:removeOverlay={handleRemoveOverlay}
        on:toggleCollapse={() => (sidebarCollapsed = true)}
      />
    </svelte:fragment>

    <svelte:fragment slot="right-sidebar">
      <svelte:component
        this={InspectorRail}
        placeMarked={!!placeMark}
        on:clearPlace={clearPlace}
        {viewMode}
        {gpsActive}
        mapId={inspectionMapId}
        map={inspectionMap}
        {legendSheets}
        on:addSheet={handleAddSheet}
        {showLegendPoints}
        bind:selectedN={legendN}
        bind:tab={inspectorTab}
        series={$inspection.series}
        seriesMaps={$inspection.maps}
        seriesLoading={$inspection.loading}
        seriesTotal={$inspection.total}
        seriesPage={$inspection.page}
        seriesHasNext={$inspection.hasNext}
        seriesError={$inspection.error}
        on:nextSeriesPage={() => inspection.nextPage()}
        on:previousSeriesPage={() => inspection.previousPage()}
        on:retrySeriesPage={() => inspection.retry()}
        on:inspectMap={handleInspectMap}
        vectorsOn={!!inspectionMapId && vectorMapIds.includes(inspectionMapId)}
        on:changeViewMode={(e) => layerStore.setViewMode(e.detail.mode)}
        on:pickLocation={handlePickLocation}
        on:toggleGps={toggleGps}
        on:toggleLegendPoints={() => (showLegendPoints = !showLegendPoints)}
        on:clearFocus={() => (focusPoint = null)}
        on:toggleVectors={handleToggleVectors}
        on:toggleCollapse={() => (rightSidebarCollapsed = true)}
      />
    </svelte:fragment>

    <svelte:fragment slot="mobile-layers">
      <div class="mobile-pane" data-tour="layers-mobile">
        <svelte:component
          this={LayersPane}
          phone
          inspectionInRail={true}
          {viewMode}
          {mapList}
          topId={topLayer?.id ?? null}
          {offView}
          on:zoomToOverlay={handleZoomToOverlay}
          on:inspectMap={handleInspectMap}
          on:inspectSeries={handleInspectSeries}
        />
        <!-- Phone: no Traced / Studio / Share strip (owner, 13 Dec). The sheet's
             catalogue page is the "Sheet page" quick action; desktop keeps the strip. -->
      </div>
    </svelte:fragment>

    <svelte:fragment slot="mobile-controls">
      <div class="mobile-pane" data-tour="controls-mobile">
        <svelte:component
          this={InspectorRail}
          embedded
          placeMarked={!!placeMark}
          on:clearPlace={clearPlace}
          {controlPart}
          {viewMode}
          {gpsActive}
          mapId={inspectionMapId}
          map={inspectionMap}
          {legendSheets}
          on:addSheet={handleAddSheet}
          bind:tab={inspectorTab}
          bind:selectedN={legendN}
          series={$inspection.series}
          seriesMaps={$inspection.maps}
          seriesLoading={$inspection.loading}
          seriesTotal={$inspection.total}
          seriesPage={$inspection.page}
          seriesHasNext={$inspection.hasNext}
          seriesError={$inspection.error}
          on:nextSeriesPage={() => inspection.nextPage()}
          on:previousSeriesPage={() => inspection.previousPage()}
          on:retrySeriesPage={() => inspection.retry()}
          {showLegendPoints}
          vectorsOn={!!inspectionMapId && vectorMapIds.includes(inspectionMapId)}
          on:inspectMap={handleInspectMap}
          on:changeViewMode={(e) => layerStore.setViewMode(e.detail.mode)}
          on:pickLocation={handlePickLocation}
          on:toggleGps={toggleGps}
          on:toggleLegendPoints={() => (showLegendPoints = !showLegendPoints)}
          on:clearFocus={() => (focusPoint = null)}
          on:toggleVectors={handleToggleVectors}
          on:toggleCollapse={() => (openDrawer = 'none')}
        />
      </div>
    </svelte:fragment>

    <svelte:fragment slot="mobile-browse">
      <div class="mobile-pane" data-tour="browse-mobile">
        <svelte:component
          this={BrowsePane}
          {search}
          showFilters={true}
          compact={false}
          {matches}
          coverageTotal={$coverage.total}
          coverageHasNext={$coverage.hasNext}
          coverageLoading={$coverage.loading}
          coverageError={$coverage.error}
          coveragePage={$coverage.page}
          placeMaps={placeSheets}
          placeLoading={$place.loading}
          placeFailed={$place.failed}
          savedMaps={savedRows}
          {savedStatus}
          on:retrySaved={loadSaved}
          on:retryPlace={retryPlace}
          phoneView={browseView}
          on:nextCoverage={() => runtime.nextCoverage()}
          on:retryCoverage={() => runtime.resetCoverage()}
          {role}
          on:pick={handlePickMap}
          on:pickLabel={handlePickLabel}
          on:remove={handleRemoveOverlay}
        />
      </div>
    </svelte:fragment>

    <svelte:fragment slot="mobile-share">
      {#if openDrawer === 'share'}
        <SharePane
          {...shareProps}
          on:view={() => void shareView()}
          on:link={(e) => void shareView(e.detail)}
          on:whole={() => showShare(null, '', citedSheetId)}
          on:box={() => requestCiteBox(citedSheetId)}
        />
      {/if}
    </svelte:fragment>

    <svelte:fragment slot="map-children">
      <ExploreMapContextMenu
        {mapList}
        on:inspectMap={handleInspectMap}
        on:findHere={handleFindHere}
      />
      <ExploreCiteBox
        {mapList}
        topMapId={activeOverlayMapId}
        {isMobile}
        keepOutline={shareOpen && !!citedBox}
        on:start={closeShare}
        on:result={(e) => showShare(e.detail, '', e.detail.sheetId)}
        on:error={(e) => showShare(null, e.detail.message, e.detail.sheetId || null)}
      />
      <GpsTracker
        active={gpsActive && gpsAllowed}
        on:position={handleGpsPosition}
        on:error={handleGpsError}
      />
      {#each legendSheets as sheet (sheet.id)}
        <svelte:component this={LegendPins} mapId={sheet.id} enabled={showLegendPoints} />
      {/each}
      <GpsDot position={userPosition} />
      <FocusPulse point={focusPoint} />
      <PlaceMarker point={placeMark} on:remove={clearPlace} />
      {#if placeMark}
        <PlaceMarkPill label={placeMark.label} on:clear={clearPlace} />
      {/if}
      <svelte:component this={FootprintsOverlay} mapIds={vectorMapIds} />
      {#if activeStory}
        <svelte:component
          this={StoryMarkersLayer}
          points={activeStory.points}
          currentIndex={activeStoryProgress?.currentPointIndex ?? 0}
        />
        <svelte:component
          this={StoryLayer}
          story={activeStory}
          progress={activeStoryProgress}
          on:navigatePoint={handleNavigatePoint}
          on:completePoint={handleCompletePoint}
          on:close={closeStory}
          on:finish={closeStory}
        />
      {/if}
    </svelte:fragment>

    <svelte:fragment slot="dual-pane">
      {#if dualPaneActive && shellMap}
        <DualMapPane
          primaryMap={shellMap}
          basemap={basemapSelection}
          showOverlay={!!sideAlt}
          overlayOpacity={sideAlt?.opacity ?? 1}
          activeAllmapsId={sideAlt?.ref.allmapsId ?? ''}
        />
        <SheetBadge
          bottom={!isMobile}
          half={isMobile ? null : 'right'}
          map={sideAltMap}
          previous={sideSteps.previous}
          next={sideSteps.next}
          known={sideKnown}
          on:details={() => {
            splitSide = 'right';
            if (sideAltMap) void inspection.inspectMap({ mapId: sideAltMap.id, tab: 'info' });
            openSheetDetails();
          }}
          on:step={(e) => stepSide(e.detail.direction)}
        />
      {/if}
    </svelte:fragment>

    <svelte:fragment slot="map-overlay">
      {#if shareCardOpen && !isMobile}
        <SharePane
          {...shareProps}
          on:view={() => void shareView()}
          on:link={(e) => void shareView(e.detail)}
          on:whole={() => showShare(null, '', citedSheetId)}
          on:box={() => requestCiteBox(citedSheetId)}
          on:close={closeShare}
        />
      {/if}
      {#if linkCopied}
        <LinkCopiedPill label={$t('Link copied')} />
      {/if}
      {#if !isMobile}
        <!-- Desktop: Share, Your location and the year bar sit at the foot of the map (owner, 13 Dec). -->
        <ExploreMapButton
          bottom
          row={1}
          label={$t('Share')}
          on:click={() => (shareCardOpen ? closeShare() : showShare())}
        />
        <ExploreMapButton
          bottom
          row={0}
          icon="locate"
          label={$t('Your location')}
          pressed={gpsActive}
          on:click={locateMe}
        />
      {/if}
      {#if seriesZoomPrompt}
        <PlaceMapsHint
          below={barShown && isMobile}
          label={$t('Zoom in to see the sheets')}
          extra={role === 'admin' ? $t('Load all sheets') : null}
          on:open={zoomIntoSeries}
          on:extra={() => seriesFull.set(true)}
          on:dismiss={() => (seriesHintHidden = true)}
        />
      {:else if showHint && !topSeries}
        <PlaceMapsHint
          below={barShown && isMobile}
          label={hintZoomedOut ? $t('Zoom in to find maps') : $t('Find maps here')}
          on:open={openHint}
          on:dismiss={hideHint}
        />
      {/if}
      <SheetBadge
        seriesName={topSeries?.ref.name ?? null}
        on:series={openSeriesDetails}
        bottom={!isMobile}
        half={dualPaneActive && !isMobile ? 'left' : null}
        map={topSeries || !topSheetReadable ? null : activeOverlayMap}
        previous={placeSteps.previous}
        next={placeSteps.next}
        known={placeKnown}
        on:details={() => {
          splitSide = 'left';
          openSheetDetails();
        }}
        on:step={(e) => stepPlace(e.detail.direction)}
      />
      {#if choseMode && mode === 'location' && userPosition && !loading && !$coverage.error && matches.length === 0 && stackCount === 0}
        <ExploreSheet userLocation={userPosition} on:jumpToSaigon={jumpToSaigon} />
      {/if}
      {#if tourPending || (loading && mode === 'location' && choseMode)}
        <div class="resolving" role="status">
          <span class="spinner" aria-hidden="true"></span>
          {mode === 'location' ? 'Looking up maps at your location…' : 'Loading archive…'}
        </div>
      {/if}
      {#if $runtimeError}
        <div class="gps-error" role="alert">
          {$runtimeError}
          <button
            on:click={() => {
              runtime.retry();
              appliedUrl = '';
            }}>Retry</button
          >
        </div>
      {/if}
      {#if gpsError}
        <div class="gps-error" role="alert">{gpsError}</div>
      {/if}
      <svelte:component
        this={PressCard}
        q={pressFor?.q ?? null}
        year={pressFor?.year ?? null}
        on:close={() => (pressFor = null)}
      />
    </svelte:fragment>
  </MapWorkspace>

  <!-- Phone: the top sheet's opacity, hidden under an open pane. Locating lives on
       the "Your location" tile of the quick-actions sheet. -->
  {#if isMobile && $layersStore.overlays.length && openDrawer === 'none' && !dualPaneActive}
    <ExploreOpacityButton
      layerId={shownLayer?.id ?? null}
      opacity={shownLayer?.opacity ?? 1}
      name={shownLayerName}
      on:note={(e) => noteOpacity(e.detail)}
    />
  {/if}
  {#if opacityNote}
    <LinkCopiedPill label={opacityNote} />
  {/if}
  <!-- Always mounted: the quick-actions "Your location" tile asks it for the explainer. A shared
       link only switches off its arrival behaviour (`auto`). -->
  <ExplorePrivacyNotice
    bind:this={privacy}
    auto={!hasDeeplink}
    on:allow={(e) => chooseLocation(e.detail.asked)}
    on:skip={(e) => chooseShowAll(e.detail.quiet)}
  />
  <svelte:component
    this={TourGuide}
    open={tourOpen}
    {mapStore}
    {layerStore}
    {isMobile}
    on:close={() => (tourOpen = false)}
    on:setDrawer={(e) => {
      // The drawers are the mobile face of the same three panes; on desktop the
      // Browse and Layers steps live in the left rail's two tabs.
      if (isMobile) openDrawer = e.detail.drawer;
      if (isMobile && e.detail.drawer === 'controls') {
        inspectorTab = 'control';
        controlPart = 'all';
      }
      if (e.detail.drawer === 'browse') sidebarTab = 'all';
      else if (e.detail.drawer === 'layers') sidebarTab = 'picked';
    }}
  />
</div>
