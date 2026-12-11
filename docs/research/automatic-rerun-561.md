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

## Result (11 Dec 2026, run once after rule commit e6efa20c)
Both versions drawn as thin-plate splines through the same 9 points per sheet, as published (the trial file stores
order 2; the site draws thin-plate splines).

1. **Blind test: no difference.** A and B both 201 m (123-304), 4 of 27 over 600 m. Only Pha Bo (E) changes (2,112 ->
   2,114 m): its error is not in the corners.
2. **All 348 sheets: the hand corners moved 14 sheets by more than 50 m** (median 142 m among them). Three moved about
   1 km: Kompong-Cham (W) 1,179 m, Phsar Oudong (E) 954 m, Phsar Oudong (W) 817 m (all three odd-size scans); then Paksane
   (W) 357 m; ten more 59-189 m. 334 sheets are the same within 50 m.
3. **Catalogue as filed (C):** of the 27 scored sheets, Ya Li (E) (really Plei Ku (E)) and Khong (W) were misfiled, 75 km
   from their place; with all 7 2nd-edition misfiled sheets, a placement that trusted the catalogue would put them 37.5-75 km off.

**Reading.** On the 2nd edition, a fully automatic run would match the published one on 334 of 348 sheets and on the blind
test. The person's corner work changed 14 sheets, three by about a kilometre; the random sample of 27 happened to hold
none of them (14 of 348 is 4%, so about 1 expected). The larger saving was the catalogue fixes, which the machine found
and a person only approved. The 1st edition is where most of the person's time went.
