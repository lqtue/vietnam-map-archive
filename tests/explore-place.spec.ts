import { test, expect } from '@playwright/test';
import { narrowToPlace, neighbours } from '../src/lib/features/explore/placeMaps';
import { mapTypeShortLabel } from '../src/lib/core/mapTaxonomy';
import type { MapListItem } from '../src/lib/data/maps/types';

// A box `size` degrees square, so area ratios are easy to read.
const sheet = (id: string, year: number | null, size: number, series_key: string | null = null) =>
  ({ id, name: id, year, series_key, bbox: [0, 0, size, size] }) as unknown as MapListItem;

test('a plan keeps plans of its own size and drops regional maps and big survey sheets', () => {
  const current = sheet('now', 1959, 0.1);
  const rows = [
    sheet('later', 1968, 0.15),
    current,
    sheet('earlier', 1799, 0.05),
    sheet('country', 1888, 20),
    sheet('survey-sheet', 1952, 0.4, 'indochine'),
    sheet('survey-small', 1943, 0.15, 'indochine'),
  ];
  // Oldest first; the small survey sheet qualifies (within 4x), the big one and the country do not.
  expect(narrowToPlace(rows, current).map((m) => m.id)).toEqual([
    'earlier',
    'survey-small',
    'now',
    'later',
  ]);
});

test('with no sheet open, city plans and series sheets count; a country map does not', () => {
  const rows = [
    sheet('plan', 1923, 0.2),
    sheet('survey', 1943, 0.2, 'indochine'),
    sheet('country', 1888, 20),
  ];
  expect(narrowToPlace(rows, null).map((m) => m.id)).toEqual(['plan', 'survey']);
});

test('neighbours are the dated sheets either side, null at the ends', () => {
  const list = [sheet('a', 1799, 1), sheet('b', 1923, 1), sheet('c', 1959, 1), sheet('d', null, 1)];
  expect(neighbours(list, 'b')).toMatchObject({ previous: { id: 'a' }, next: { id: 'c' } });
  expect(neighbours(list, 'a').previous).toBeNull();
  expect(neighbours(list, 'c').next).toBeNull(); // the undated sheet is not "next year"
  expect(neighbours(list, 'zzz')).toEqual({ previous: null, next: null });
});

test('a neighbour that misses the spot in view is skipped', () => {
  // `west` holds the point (0.05, 0.05) at its centre but not (0.5, 0.5); `wide` holds both.
  const list = [sheet('west', 1900, 0.1), sheet('wide', 1930, 1), sheet('now', 1959, 1)];
  expect(neighbours(list, 'now', [0.5, 0.5]).previous?.id).toBe('wide');
  expect(neighbours(list, 'wide', [0.5, 0.5]).previous).toBeNull();
  expect(neighbours(list, 'now').previous?.id).toBe('wide');
});

test('type words are plain, and an old or unknown value never shows raw', () => {
  expect(mapTypeShortLabel('city_plan')).toBe('City plan');
  expect(mapTypeShortLabel('plan')).toBe('City plan');
  expect(mapTypeShortLabel('hydrographic')).toBe('Hydrographic chart');
  expect(mapTypeShortLabel('something_new')).toBe('');
});
