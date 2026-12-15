// @ts-nocheck — a plain script module, like regionOf.mjs.
// Provinces of Laos, Cambodia and southern China that a sheet covers, from the same geoBoundaries pin as
// regionOf.mjs. They are stored in `maps.regions` / `regions_2025` as "<province>, <country>" so every
// reader of those lists (filters, Explore, search, place pages) finds them with no schema change; the
// country suffix keeps them apart from Vietnam's provinces, which carry none.
import { makeLocator } from './regionOf.mjs';

export const ABROAD = { LAO: 'Laos', KHM: 'Cambodia', CHN: 'China' };
export const ADM1_URL = (iso) =>
  `https://github.com/wmgeolab/geoBoundaries/raw/9469f09/releaseData/gbOpen/${iso}/ADM1/geoBoundaries-${iso}-ADM1_simplified.geojson`;

/** The file's spellings that are not the usual English name. The China file labels Guangdong "Guangzhou". */
const FIX = {
  'Bantey Meanchey': 'Banteay Meanchey',
  'Ratanakiri Province': 'Ratanakiri',
  'Guangzhou Province': 'Guangdong',
  'Guangxi Zhuang Autonomous Region': 'Guangxi',
};
export const abroadName = (raw) =>
  FIX[raw] ??
  raw.replace(/ (Province|Municipality|Autonomous Region|Special Administrative Region)$/, '');

/** Share of the sheet a foreign province must cover to be listed (Vietnam's border rule uses the same 5%). */
export const ABROAD_SHARE = 0.05;
const GRID = 20;

export async function makeAbroadLocators(get) {
  const out = [];
  for (const [iso, country] of Object.entries(ABROAD)) {
    const geo = await get(ADM1_URL(iso));
    for (const f of geo.features) f.properties.shapeName = abroadName(f.properties.shapeName);
    out.push({ country, locate: makeLocator(geo) });
  }
  return out;
}

/** "<province>, <country>" for each foreign province covering ABROAD_SHARE of the bbox, largest first. */
export function abroadProvinces(bbox, locators) {
  if (!Array.isArray(bbox) || bbox.length !== 4 || bbox.some((n) => !Number.isFinite(n))) return [];
  const [w, s, e, n] = bbox;
  if (w >= e || s >= n) return [];
  const counts = new Map();
  for (let i = 0; i < GRID; i++)
    for (let j = 0; j < GRID; j++) {
      const x = w + ((i + 0.5) / GRID) * (e - w);
      const y = s + ((j + 0.5) / GRID) * (n - s);
      for (const { country, locate } of locators) {
        const p = locate(x, y);
        if (p) {
          const k = `${p}, ${country}`;
          counts.set(k, (counts.get(k) ?? 0) + 1);
          break;
        }
      }
    }
  return [...counts.entries()]
    .filter(([, c]) => c / GRID ** 2 >= ABROAD_SHARE)
    .sort((a, b) => b[1] - a[1])
    .map(([k]) => k);
}
