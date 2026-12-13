# Components of the placement pipeline: state, target, next step (11 Dec 2026)

Goal (Tuệ, 11 Dec): one automated pipeline for French map series, placement first, local models at zero cost per
sheet; each component developed and measured on its own before it is joined. Contract: `DESIGN.md`. This file is the
work list; one row per component, replaced in place.

## How every component is measured
- **Three numbers, always together:** coverage (share answered), wrong answers among the answered (count and exact
  one-sided 95% upper bound), and error of the answered (median, p90). A component may decline; declining is not wrong.
- **Fixed splits.** Each label set is split once into dev (tune freely) and test (frozen, scored once per version).
  A test set that has been looked at becomes dev; a new test set is drawn.
- **Series, from near to far:** Indochina 1:100k 2nd edition (561), 1st edition (325), Tonkin 1:25k, then a French
  series outside Vietnam (Sénégal 100.000, degrees) as the transfer test, and L7014 only as a different-style check.
- **Bars** (fixed per component below) decide when a component is "done for now"; failing a bar is reported, not tuned away on test.

## Components
| # | Component | Measured now | Bar to reach | Main gap | Next step |
|---|---|---|---|---|---|
| 0 | **Scout and triage**: one card per sheet (frame type, printed coordinate kind, edition, oddities), routes each sheet to a finder/reader or to a person | 1:25k cards made by a model; no accuracy number; frame types handled by hand-coded lists (`SCAN_SIZE`, `CORNER_ERROR`, `PRINTED_X` in `grid_trial_561.py`) | frame type and coordinate kind right on >= 95% of a blind sample, wrong routing bound <= 5% | not measured; routing lives in code, not in cards | define the card fields; blind-label 40 sheets across 3 series; score a local classifier and a rule set |
| 1 | **Corners** | 561 refined: all answered, median 1 px, 1 of 77 wrong (12 px bar). 325 finder v2 (U-Net, 13 Dec): 97.4% of corners answered, 7 of 382 wrong (bound 3.4%); automatic 1st edition 0 of 30 sheets harmed on blind points. L7014 whole-edge: 152 of 152, 0 wrong on fresh sheets. MapEdge on 561: 52% answered, 0 wrong | one finder for all frame types: >= 90% of corners answered, wrong bound <= 3% per corner, median <= 2 px | three finders, one per series; 325 coverage | run the L7014 whole-edge finder frozen on the 561 and 325 test corners; then a 2-corner + sheet-size fallback |
| 2 | **Printed-value reader** (km, grades, degrees) | 561 tick reader v3 (local): 0 of 299 wrong (bound 1.0%), places 261 of 348 alone. 325 corner km: local reader v11 accepts 0 planted cells, fixes 150 of 218 sheets; a person types the rest blind with fillers (18 of 18). L7014: Gemini 46 of 50, 1 wrong (bound 9.1%) | local, >= 90% of values answered, wrong bound <= 2% | 325 and degrees not covered by a local model; Claude/Gemini cost money | assemble the labelled values of all series (blind typed sets); train one local reader with abstention; test per series |
| 3 | **Cell and catalogue check**: printed values vs catalogue vs neighbours | found 16 misfiled sheets on 1:100k (7 + 9) and 1 misprint (no blind count of misses) | every planted misfiling caught; false flags <= 5% | no planted test | plant misfilings in a copy of the catalogue; score |
| 4 | **Witnesses and the shared correction** (relief match, feature check) | relief: 127 of 131 hilly sheets accepted against 24 displaced copies; automatic shift as good as the person's (186 vs 190 m) | shift stable within 50 m between halves of the sheets | flat sheets have no relief witness | split-half stability; feature witness from OSM for flat sheets |
| 5 | **Join gate** (edges between neighbours) | run 1 FAILED: coverage 29 of 81, false flags 12 of 29; planted tears caught 8/8, 24/27 | coverage >= 80%, false flags <= 10%, tears caught >= 95% | fails | new run on fresh joins after a fix to the edge sampling |
| 6 | **Blind test** (person) | 2nd 201 m, 1st 190 m, 1:25k 77 m; repeat test: median 56 m, 3 of 20 not repeated | stays human by design; < 1 hour per series | point choice: only well-defined features | page accepts junctions and bridges only; repeat 10 points in every test |

## Order
1 corners -> 2 reader -> 0 scout (needed before the transfer series) -> 3 -> 5 -> 4; then wire them into `vma_place`
stages and run Tonkin 1:25k end to end, then Sénégal as the transfer test.
