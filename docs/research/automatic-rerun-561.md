# What the human steps bought on the 2nd edition (rule, 11 Dec 2026, written before scoring)

**Question.** If the 2nd edition had been placed with no person in the loop, how much worse would it be?
**Bet.** Bet 2, measured gates. **Kill.** None: this is a measurement, not a candidate for publishing.

## Versions
- **A, published**: `publish-561/ready/*.json` (hand corners on 38 flagged sheets, catalogue fixes approved by Tuệ).
- **B, automatic corners**: `grid-trial-561-refined.json` (the refined finder's corners on all 348 sheets; same cells,
  same shift +514 / -27 m). The cells keep the catalogue fixes, which the printed-value reader found by itself; a person
  only approved writing them.
- **C, automatic corners, catalogue as filed**: B, with the sheets the catalogue misfiled left in their filed cell.
  Not built as annotations: their error is the cell displacement (37.5-78 km), stated, not scored.

## Measures (all fixed now)
1. Blind test, same 27 scored sheets, same first clicks, same scoring as `blind_561.py score` (median point miss per
   sheet): median sheet error with bootstrap interval (seed 1210), sheets over 600 m, for A and B; paired per-sheet change.
2. All 348 sheets, no clicks: ground distance between A and B at the four corners and the centre of each sheet
   (B's placement of A's pixels). Report count of sheets that differ by more than 50 m, median and max for those.
3. C: list of misfiled sheets among the 35 drawn, with displacement.

## What it can and cannot show
Measure 1 can only see sheets where A and B differ (expected: Pha Bo (E) only). Measure 2 sizes what the hand corners
changed but does not say which version is right; the hand corners themselves were checked on blind corner clicks
(`corner-clicks-561-r2-score.json`). The 1st edition is a separate run: most of its corners and its shift came from a person.
Script: `scripts/indochine100k/automatic_rerun_561.py` -> `work/indochine-100k/automatic-rerun-561.json`.
