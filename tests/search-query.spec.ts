/**
 * Pure checks for the shared search rule (`$lib/core/search`). No browser, no network.
 * The live scoring of the same rule is `scripts/search-eval.mjs`.
 */
import { test, expect } from '@playwright/test';
import {
  queryAlternatives,
  toTsQuery,
  wordsMatch,
  queryTokens,
} from '../src/lib/core/search/query';
import { rankMaps } from '../src/lib/core/search/rank';
import { isExactLabel, isFragment, judgeLabels } from '../src/lib/core/search/labelMatch';

const words = (s: string) => queryTokens(s);

test('accents fold and a decade is its prefix', () => {
  expect(queryTokens('Lạng Sơn')).toEqual(['lang', 'son']);
  expect(queryTokens('1920s')).toEqual(['192']);
});

test('two words typed apart are also tried together', () => {
  expect(queryAlternatives('Ha Long')).toContainEqual(['halong']);
  expect(wordsMatch(words('Plan de Hanoï'), queryAlternatives('Ha Noi'))).toBe(true);
  // digits are never glued on
  expect(queryAlternatives('plan 1882')).toEqual([['plan', '1882']]);
});

test('known names find their other spellings, both ways', () => {
  expect(wordsMatch(words('Ha Noi (E)'), queryAlternatives('Hanoi'))).toBe(true);
  expect(wordsMatch(words('Hai Phong (W)'), queryAlternatives('Haiphong'))).toBe(true);
  expect(wordsMatch(words('Da Nang [Tourane]'), queryAlternatives('Tourane'))).toBe(true);
  expect(wordsMatch(words('Tourane (E)'), queryAlternatives('Đà Nẵng'))).toBe(true);
  expect(wordsMatch(words('Lac Giao [Ban Me Thuot]'), queryAlternatives('Buôn Ma Thuột'))).toBe(
    true
  );
  expect(wordsMatch(words('Cochinchine Francaise'), queryAlternatives('Cochinchina'))).toBe(true);
  // the rest of the query still has to match
  expect(wordsMatch(words('Plan de Hanoï 1891'), queryAlternatives('Ha Noi 1891'))).toBe(true);
  expect(wordsMatch(words('Plan de Hanoï 1891'), queryAlternatives('Ha Noi 1950'))).toBe(false);
});

test('a known name of two words must stand side by side', () => {
  const alts = queryAlternatives('Gia Dinh');
  expect(wordsMatch(words('Plan de Gia Định et des environs'), alts)).toBe(true);
  expect(wordsMatch(words('Plan topographique de la province de Giadinh'), alts)).toBe(true);
  expect(wordsMatch(words('Qui Nhon (W) Gia Lai Bình Định'), alts)).toBe(false);
  expect(wordsMatch(words('Le My Tuyên Quang Phú Thọ'), queryAlternatives('My Tho'))).toBe(false);
});

test('the Postgres query ORs the alternatives, every token a prefix', () => {
  expect(toTsQuery('Ha Noi')).toBe('(ha:* <-> noi:*) | hanoi:*');
  expect(toTsQuery('Ha Long')).toBe('(ha:* & long:*) | halong:*');
  expect(toTsQuery('  ,, ')).toBeNull();
});

test('best match first, single maps before series sheets', () => {
  const rows = [
    { name: 'Phat Diem (W)', series_key: 'indochine', year: 1925 },
    { name: 'Tonkin', series_key: null, year: 1890 },
    { name: 'Carte du Tonkin', series_key: null, year: 1885 },
    { name: 'Tonkin (E)', series_key: 'indochine', year: 1930 },
  ];
  expect(rankMaps(rows, 'tonkin').map((r) => r.name)).toEqual([
    'Tonkin',
    'Tonkin (E)',
    'Carte du Tonkin',
    'Phat Diem (W)',
  ]);
});

test('a label is exact only when the words asked for stand in it', () => {
  const alts = queryAlternatives('Mac Mahon');
  expect(isExactLabel('Rue Mac-Mahon', alts)).toBe(true);
  expect(isExactLabel('Rue Mac Mahon No. 26', alts)).toBe(true);
  expect(isExactLabel('Đường Mạc Thiên Tích', alts)).toBe(false);
  expect(isExactLabel('lũy Cát Ngang', queryAlternatives('Catinat'))).toBe(false);
  expect(isExactLabel('Sài Gòn', queryAlternatives('Saigon'))).toBe(true);
  expect(isExactLabel('BẾN NGHÉ', queryAlternatives('ben nghe'))).toBe(true);
});

test('lone fragments are not results unless asked for', () => {
  expect(isFragment('Rue')).toBe(true);
  expect(isFragment('thôn')).toBe(true);
  expect(isFragment('I A')).toBe(true);
  expect(isFragment('Rue Catinat')).toBe(false);
  const hits = ['Rue', 'Canal Charner', 'Canal'].map((label) => ({ label }));
  expect(judgeLabels(hits, 'canal', (h) => h.label).map((j) => j.hit.label)).toEqual([
    'Canal Charner',
    'Canal',
  ]);
});

test('near spellings are kept only when exact rows are few, and come last', () => {
  const t = (h: { label: string }) => h.label;
  const few = [{ label: 'Tân Kiêm' }, { label: 'HỒ HOÀN KIẾM' }];
  expect(judgeLabels(few, 'Hoàn Kiếm', t).map((j) => [j.hit.label, j.exact])).toEqual([
    ['HỒ HOÀN KIẾM', true],
    ['Tân Kiêm', false],
  ]);
  const many = ['Rue Catinat', 'Catinat', 'Rue Catinat prolongée', 'lũy Cát Ngang'].map(
    (label) => ({ label })
  );
  expect(judgeLabels(many, 'Catinat', t).map((j) => j.hit.label)).toEqual([
    'Rue Catinat',
    'Catinat',
    'Rue Catinat prolongée',
  ]);
});

test('near rows are capped', () => {
  const hits = Array.from({ length: 20 }, (_, i) => ({ label: `Ấp Bến Thang ${i}` }));
  expect(judgeLabels(hits, 'Bến Thành', (h) => h.label)).toHaveLength(5);
});

test('an approved reading comes before an unchecked one', () => {
  const hits = [
    { label: 'Rue Catinat', ok: false },
    { label: 'Rue Catinat', ok: true },
  ];
  const out = judgeLabels(
    hits,
    'catinat',
    (h) => h.label,
    (h) => h.ok
  );
  expect(out[0].hit.ok).toBe(true);
});
