/**
 * Is a new OCR reading a copy of one already stored?
 *
 * The table's unique key carries `run_id`, so running a sheet again stored every word again: by
 * Dec 2026 there were 811 copies of the same word at the same spot (768 from re-runs; the 1878 plan
 * held 274 extra of 630 rows, after 4 runs), and reviewers rejected the copies one by one.
 *
 * A copy is the same text (accents, case and spacing ignored), from **another** run, at the same
 * spot: the boxes overlap by IoU over 0.2, or their centres are closer than half the larger box's
 * longest side. A different reading of the same spot is not a copy; it goes to review as before.
 *
 * Mirrored by `is_copy` in work/core/vma_core/db.py, which the hand-run write path uses. Keep the
 * two in step; `tests/ocr-same-spot.spec.ts` and `work/core/vma_core/test_core.py` pin the same
 * cases.
 */
import { foldForSearch } from '$lib/core/utils/unaccent';

export interface SpotRow {
  run_id: string;
  text: string;
  text_corrected?: string | null;
  global_x: number;
  global_y: number;
  global_w?: number | null;
  global_h?: number | null;
}

/** Overlap needed to call two boxes one spot. */
export const SAME_SPOT_IOU = 0.2;

export const compactText = (s: string | null | undefined): string =>
  foldForSearch(s ?? '')
    .replace(/đ/g, 'd')
    .replace(/[^a-z0-9]/g, '');

type Box = [number, number, number, number];
const boxOf = (r: SpotRow): Box => [
  r.global_x,
  r.global_y,
  r.global_x + (r.global_w ?? 0),
  r.global_y + (r.global_h ?? 0),
];

export function sameSpot(a: Box, b: Box): boolean {
  const ix = Math.max(0, Math.min(a[2], b[2]) - Math.max(a[0], b[0]));
  const iy = Math.max(0, Math.min(a[3], b[3]) - Math.max(a[1], b[1]));
  const inter = ix * iy;
  const union = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter;
  if (union > 0 && inter / union > SAME_SPOT_IOU) return true;
  const dx = (a[0] + a[2]) / 2 - (b[0] + b[2]) / 2;
  const dy = (a[1] + a[3]) / 2 - (b[1] + b[3]) / 2;
  const side = Math.max(a[2] - a[0], a[3] - a[1], b[2] - b[0], b[3] - b[1], 20);
  return Math.hypot(dx, dy) < 0.5 * side;
}

/** True when `row` repeats, from another run, a reading `stored` already holds at that spot. */
export function isCopy(row: SpotRow, stored: SpotRow[]): boolean {
  const t = compactText(row.text);
  if (!t) return false;
  const box = boxOf(row);
  return stored.some(
    (s) =>
      s.run_id !== row.run_id &&
      (compactText(s.text) === t || compactText(s.text_corrected) === t) &&
      sameSpot(box, boxOf(s))
  );
}

/** The bounding box of a batch, grown by `margin` px: where its copies could be stored. */
export function batchWindow(rows: SpotRow[], margin = 200): Box {
  const boxes = rows.map(boxOf);
  return [
    Math.min(...boxes.map((b) => b[0])) - margin,
    Math.min(...boxes.map((b) => b[1])) - margin,
    Math.max(...boxes.map((b) => b[2])) + margin,
    Math.max(...boxes.map((b) => b[3])) + margin,
  ];
}
