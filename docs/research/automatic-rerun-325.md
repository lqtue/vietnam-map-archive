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
