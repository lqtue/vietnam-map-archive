# What the human steps bought on the 1st edition (rule, 11 Dec 2026, written before scoring)

**Question.** If the 1st edition had been placed with no person in the loop, how much worse would it be on the 20 blind
sheets of `grid-test-325.md`? **Bet.** Bet 2. **Kill.** None (a measurement, not a candidate to publish).

## Versions
- **A, tested**: `place-61-325/grid-place.json` rows (corners marked or checked by a person), shift +480 / -26 m (from the
  operator's feature measurements). As scored in `grid_test_325.py score`.
- **B, automatic**: the same rows and the same corner coordinates (cell from the printed-value reader), but each corner's
  pixel replaced by the 9 Dec corner finder's answer (`corner-audit-325/audit.json`, `ok` true, field `new`), matched to the
  row's point by the nearest `live` pixel within 60 px. Shift +514 / -27 m, the 2nd edition's automatic relief value.
  A point the finder refused is dropped. A sheet with fewer than 3 points left is **unplaced**. Transform as A
  (first order).
- **B-shift only** (to split the two effects): A's corners with B's shift.

## Measures
Per scored sheet, the median point miss on the same first clicks. For A, B and B-shift: sheets placed, median sheet error
with bootstrap interval (seed 1210) over the sheets B places, sheets over 600 m; B's unplaced sheets listed and also
counted as failures. Per-sheet change B - A.

## Limits
The finder was frozen on 9 Dec and was tuned on 1st-edition sheets, possibly including some of these 20, so B may be
better than a finder on an unseen series. The cells still rest on the model's reading of the printed values, which a
person checked on a sample only.
Script: `scripts/indochine100k/automatic_rerun_325.py` -> `work/indochine-100k/automatic-rerun-325.json`.

## Result (11 Dec 2026, run once after rule commit cf3da6aa)
| | Sheets placed | Median sheet error | Over 600 m |
|---|---|---|---|
| A, tested (person's corners, person's shift) | 20 | 190 m (135-260) | 2 |
| B-shift (person's corners, automatic shift +514 / -27) | 20 | 186 m (143-263) | 2 |
| On the 9 sheets B places: A / B-shift / **B (no person)** | 9 | 146 / 155 / **142 m** (88-253) | 0 / 0 / 0 |
| B with its 11 unplaced sheets counted as failures | 20 | fails (upper end infinite) | 11 |

- **Shift:** the automatic relief value does as well as the one from the person's feature clicks (186 against 190 m).
- **Corners:** where the finder answers, its corners are as good as the person's (142 against 146 m on the same 9 sheets).
- **Coverage:** the finder places only 9 of 20 sheets. On the other 11 it answered 0-2 of 4 corners (mostly "no map edge,
  low contrast"). Every placed sheet had exactly 3 answered corners; none had 4.

**Reading.** On the 1st edition the person bought coverage, not accuracy: 11 of 20 sampled sheets would stay unplaced
without one. A finder that places a sheet from two corners plus the known sheet size, or one that reads the faint
edge, is the place to cut human time. Small sample (9 sheets compared); the finder may have been tuned on some of them.
