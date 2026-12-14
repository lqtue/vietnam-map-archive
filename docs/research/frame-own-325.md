# 1st edition: each sheet's frame from its own evidence, not from the live placement (rule, 14 Dec, written before any number)

## Why
Review round 6 of draft 10 found that `route_325.sheets()` builds each sheet's frame (`rect`, the ground km of its four
corners) from the live Allmaps annotation: ground points, shift removed, rounded to 100 m. The run never computed a
frame. Everything downstream (the fit of corners to km, the shape check S11b, the scale check S14, the opposite-sides
check S10, the twin offset) used a frame that Claude's earlier reads of the corner km had put there. Here the run
computes the frame. The live placement stays in the code only as a comparison.

## Frame source, per sheet (first match wins; same evidence the cell rule already accepts)
- **(a) Standard sheet, cell confirmed.** The cell is confirmed when (1) the print reader's verdict is `fixed`, or
  (2) the reader declined and the 2nd-edition twin confirms the catalogue cell (`twin_verdict`), or (3) the cell values
  were typed by a person and scored `fixed by typing` (`km-type-325/score.json`). The frame is then the catalogue cell
  on the 37.5 x 50 km lattice: west edge = `record_nw` x, north edge = `record_nw` y, width = `record_wkm` (37.5 where
  that is 0), height = 50.
- **(b) Odd sheet placed from typed frame values** (`km-type-odd-325/score.json` = `fixed by typing`). The frame is
  built from the typed values alone (`answers.json`, `key.json`): (i) per sheet, assign each typed pair to
  (across, up) so that corners sharing an edge share a value (0.5 km); where two assignments are consistent
  (a whole-sheet swap) take the one whose frame aspect is closer to the pixel aspect of the sheet's own corners;
  (ii) the sign of an axis comes from the order of its two typed values (across: the west value is the larger one
  = negative, the smaller = positive; up: the north value larger = positive, smaller = negative); (iii) the frame
  needs both edges of both axes typed. If an axis has fewer than two typed values (a sheet with only its west or only
  its east corners read), the extent and sign are not in the print: no frame.
- **(c) Anything else: no frame.** The sheet goes to a person with reason `S16 no frame of its own` (stage: frame
  checks). The live placement is never a fallback.

Nothing else changes: cell rule, S3, S10, S11b, S14, S15, the typed and twin logic, the corner finder, the fit, the
shift. The twin file (`twin-check-325.json`) was fitted around the frame that existed then; `twin_verdict` converts the
catalogue cell into that file's candidate index through that basis (kept as `rect_live`), so the witness is the same
as before. I will report whether any verdict moves.

## What the run is compared with
Reference run `runs/indochine-100k/unify-b-1st` (v0.4.0). Live is read only to measure: per sheet, the largest distance
between the new frame's four corners and the live-derived frame's corners (km).

## Pass
All of:
1. The new run places the same sheets or fewer (no sheet placed that the reference routed).
2. No placed sheet has a frame corner more than 1 km from live, unless the print or the typing says so (each such
   sheet listed with the reason; "the print says so" = the printed values, as typed or read, differ from live).
3. Every sheet the new run drops from "placed" is listed with the reason (no frame, or a check that now fires).
4. Matched-shift harm rescore (the `harm_matched_325.py` logic, 30 sheets, 480 E / -26 N on both sides) shows no
   harmed sheet (auto - live > 50 m or auto > 5 km) among the sheets still placed, and median auto - median live
   <= 30 m (the harm-test bar).
5. No use of the live annotation's pixels or ground points to place a sheet (code review of `place`, `sheets`,
   `route`; live points may only feed `deviation_m`, the blind comparison and `rect_live`).

## Fail
Any of: a sheet placed that the reference routed; a placed sheet more than 1 km from live with no print/typing
reason; a harmed sheet or a harm-test median over the bar; a sheet's frame that cannot be explained from its own
evidence. If a frame rule cannot be applied without live (for example the sign of an axis typed once), the sheet goes
to a person; that is a cost, not a fail, and the count is reported.

## Not done here
No tiles, no Colab, no network. Not the reference: `references.json` is untouched; the new run lives in
`work/placement/runs/indochine-100k/2026-12-14-frame-own-1st`. `verify --all` will report the 1st edition as different
from the reference by design if any routing changes (the route version moves to 0.5.0).
