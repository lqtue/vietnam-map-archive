import { expect, test } from '@playwright/test';
import { abroadName, abroadProvinces } from '../scripts/lib/abroadProvinces.mjs';
import { areaLabel, geographicRegions, isAbroad } from '../src/lib/core/catalogRegions';

// A square "province" for the locator: [x0, y0] to [x1, y1].
const square = (x0: number, y0: number, x1: number, y1: number) => (x: number, y: number) =>
  x >= x0 && x <= x1 && y >= y0 && y <= y1 ? 'Champasak' : null;

test('foreign provinces carry their country, and the file spellings are fixed', () => {
  expect(abroadName('Guangzhou Province')).toBe('Guangdong');
  expect(abroadName('Yunnan Province')).toBe('Yunnan');
  expect(abroadName('Ratanakiri Province')).toBe('Ratanakiri');
  expect(abroadName('Attapeu')).toBe('Attapeu');
  const loc = [{ country: 'Laos', locate: square(0, 0, 0.5, 1) }];
  expect(abroadProvinces([0, 0, 1, 1], loc)).toEqual(['Champasak, Laos']);
  // One grid column, half its height: 2.5% of the sheet, under the 5% bar.
  expect(
    abroadProvinces([0, 0, 1, 1], [{ country: 'Laos', locate: square(0, 0, 0.04, 0.5) }])
  ).toEqual([]);
  expect(abroadProvinces(null, loc)).toEqual([]);
});

test('a foreign province files the map under its country, never under a Vietnamese region', () => {
  expect(geographicRegions({ regions: ['Quảng Bình', 'Khammouane, Laos'] })).toEqual([
    'central-coast',
    'laos',
  ]);
  expect(geographicRegions({ regions: ['Preah Vihear, Cambodia'] })).toEqual(['cambodia']);
  expect(isAbroad('Kon Tum')).toBe(false);
  expect(areaLabel('Attapeu, Laos', 'vi')).toBe('Attapeu, Lào');
  expect(areaLabel('Attapeu, Laos', 'en')).toBe('Attapeu, Laos');
});
