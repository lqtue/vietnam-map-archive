import { test, expect } from '@playwright/test';
import { isCopy, type SpotRow } from '../src/lib/core/ocr/sameSpot';

// The same cases are pinned in work/core/vma_core/test_core.py: the rule exists twice.
const at = (
  run: string,
  text: string,
  x = 100,
  y = 100,
  extra: Partial<SpotRow> = {}
): SpotRow => ({
  run_id: run,
  text,
  global_x: x,
  global_y: y,
  global_w: 120,
  global_h: 30,
  ...extra,
});
const stored = [
  at('r1', 'Hồ Hoàn Kiếm'),
  at('r1', 'Rue Catinat', 900, 900, { text_corrected: 'Rue Catinat N° 16' }),
];

test('same words from another run at the same spot are a copy', () => {
  expect(isCopy(at('r2', 'Hồ Hoàn Kiếm', 104, 98), stored)).toBe(true);
  expect(isCopy(at('r2', 'HO HOAN KIEM', 104, 98), stored)).toBe(true);
  expect(isCopy(at('r2', 'Rue Catinat Nº 16', 900, 900), stored)).toBe(true);
});

test('the same run, another reading, or another spot is not a copy', () => {
  expect(isCopy(at('r1', 'Hồ Hoàn Kiếm', 104, 98), stored)).toBe(false);
  expect(isCopy(at('r2', 'Hồ Hoàn', 104, 98), stored)).toBe(false);
  expect(isCopy(at('r2', 'Hồ Hoàn Kiếm', 600, 100), stored)).toBe(false);
  expect(isCopy(at('r2', '', 100, 100), stored)).toBe(false);
});
