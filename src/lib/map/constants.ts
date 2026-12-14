import TileLayer from 'ol/layer/Tile';
import { INK } from '$lib/core/ink';
import XYZ from 'ol/source/XYZ';
import OSM from 'ol/source/OSM';
import VectorLayer from 'ol/layer/Vector';
import VectorSource from 'ol/source/Vector';
import LayerGroup from 'ol/layer/Group';
import Feature from 'ol/Feature';
import Point from 'ol/geom/Point';
import { fromLonLat } from 'ol/proj';
import Style from 'ol/style/Style';
import Text from 'ol/style/Text';
import Fill from 'ol/style/Fill';
import Stroke from 'ol/style/Stroke';
import Collection from 'ol/Collection';
import type BaseLayer from 'ol/layer/Base';

export const DEFAULT_ANNOTATION_COLOR = INK.blue;

export const DRAW_TYPE_MAP = {
  point: 'Point',
  line: 'LineString',
  polygon: 'Polygon',
} as const;

export interface BasemapDefinition {
  key: string;
  label: string;
  layer: () => BaseLayer;
}

function buildVnClaimsLayer(): VectorLayer<VectorSource> {
  const source = new VectorSource({
    features: [
      new Feature({
        geometry: new Point(fromLonLat([112.0, 16.5])),
        name: 'Quần đảo Hoàng Sa\n(Việt Nam)',
      }),
      new Feature({
        geometry: new Point(fromLonLat([114.0, 9.5])),
        name: 'Quần đảo Trường Sa\n(Việt Nam)',
      }),
    ],
  });
  return new VectorLayer({
    source,
    zIndex: 10,
    declutter: false,
    style: (feature) =>
      new Style({
        text: new Text({
          text: feature.get('name'),
          font: '600 13px "Inter", system-ui, -apple-system, sans-serif',
          fill: new Fill({ color: INK.red }),
          stroke: new Stroke({ color: INK.paper, width: 3 }),
          textAlign: 'center',
          textBaseline: 'middle',
          overflow: true,
        }),
      }),
  });
}

function buildStreetsGroup(visible: boolean): LayerGroup {
  // Optional regional archive; OpenStreetMap supplies the default global coverage.
  const group = new LayerGroup({
    visible,
    properties: { name: 'g-archive', base: true },
    zIndex: 0,
  });
  // The vector-tile reader, the PMTiles client and the decompressor (about 40 kB) are fetched
  // the first time the Archive basemap is shown, not with every map page that owns the group.
  let filled = false;
  const fill = async () => {
    if (filled) return;
    filled = true;
    const { buildPmtilesBasemapLayer, buildPmtilesRegionLayer } = await import('./basemapStyle');
    // Two archives, one style: the wide thin one below z8, the Vietnam one above
    // it. Their zoom ranges do not overlap, so only one draws at any zoom.
    group.setLayers(
      new Collection<BaseLayer>([
        buildPmtilesRegionLayer(true),
        buildPmtilesBasemapLayer(true),
        buildVnClaimsLayer(),
      ])
    );
  };
  if (visible) void fill();
  else
    group.on('change:visible', () => {
      if (group.getVisible()) void fill();
    });
  return group;
}

export const BASEMAP_DEFS: BasemapDefinition[] = [
  {
    key: 'g-streets',
    label: 'OpenStreetMap',
    // Retain the saved streets key so existing readers also receive the new default.
    layer: () =>
      new TileLayer({
        source: new OSM({ crossOrigin: 'anonymous' }),
        visible: true,
        properties: { name: 'g-streets', base: true },
        zIndex: 0,
      }),
  },
  {
    key: 'g-archive',
    label: 'Archive streets',
    layer: () => buildStreetsGroup(false),
  },
  {
    key: 'g-satellite',
    label: 'Esri Satellite',
    layer: () =>
      new TileLayer({
        source: new XYZ({
          urls: [
            'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
          ],
          attributions:
            'Tiles &copy; Esri &mdash; Source: Esri, Maxar, Earthstar Geographics, and the GIS User Community',
          maxZoom: 19,
          crossOrigin: 'anonymous',
        }),
        visible: false,
        properties: { name: 'g-satellite', base: true },
        zIndex: 0,
      }),
  },
  {
    key: 'g-custom',
    label: 'Custom URL',
    layer: () =>
      new TileLayer({
        // Source is assigned dynamically by MapShell from layerStore.customBaseUrl.
        visible: false,
        properties: { name: 'g-custom', base: true },
        zIndex: 0,
      }),
  },
];
