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
- **(c) Anything else: no frame.** The sheet goes to a person with reason `S17 no frame of its own` (stage: cell checks; the first draft of this rule said `S16`, which the 2nd-edition hand-list
  rule had already taken: corrected in the code and here before any run; the frame is the cell step's output). The live placement is never a fallback.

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

## Result (14 Dec; run `work/placement/runs/indochine-100k/2026-12-14-frame-own-1st`, route-325 0.5.0)

Code: `route_325.py` `sheets()` keeps the live-derived frame as `rect_live` (comparison; basis of the twin file) and sets
`rect` = `own_frame(s)`: `catalogue_frame` (source a), `typed_frame` (source b), else `None` (source c, signal
`S17 no frame of its own`; S10 and S11b still run without a frame, S14 needs one). `place`, `checks`, `route` take
`rect` only. All four profile stages were cache hits (no stage script reran, no file under `work/indochine-100k/`
written, 0 tile requests). `references.json` untouched.

**Placed and routed: same sets.** 188 placed -> 188 placed, 30 to a person -> 30. Same sheets, same `how`
(150 automatic, 16 typed cell, 18 typed frame, 4 twin cell). Same `corners`, same `deviation_m` on all 188. Median
px per km is unchanged (117.947).

**Frame against live, 188 placed sheets:** median 0 m, max 0 m (every placed sheet's own frame equals the live-derived
frame to the 100 m rounding; the live frame was the catalogue lattice or the typed values all along). Sources: 150
catalogue cell (print), 4 (twin), 16 (typed cell), 18 typed frame values. **No placed sheet is more than 1 km from live.**

**Over 1 km from live: 3 sheets, none placed** (Cao - Bang (W) 3.0 km, Phan - Rang (E) 4.5 km, Phan - Rang (W) 4.6 km).
The catalogue frame is 50 km tall; the live frame is 53 to 54.6 km tall (the catalogue record says 60 km). All three
stop at "S11b shape vs record" in both runs; their reasons do not change.

**Sheets with no frame: 19, all already routed.** The cell is not confirmed for 14 of them (print or typed print
contradicts the catalogue, or cell not read), 3 are odd sheets typed on one axis only (Phan - Thiet (W), Phan -Thiet (E),
Quang Ngai: the print gives one edge on the other axis, so neither its sign nor its extent), Thakhek (typed values
contradict the live frame; see below) and Haut - Donnaï (S3, fewer than 2 corners). Each now carries
`S17 no frame of its own` after its old signals (18 routing entries differ in this way). Two further changes in
reasons: **Oudong (E)** loses its S14 (it needed a frame) and moves from "frame checks" to "cell checks"; **Ron (W)**,
**Quang Ngai** keep S10 (no frame needed); **Phan - Thiet (W), (E)** and **Cao -Bang (E)** keep S11b (the catalogue
record gives the size). Nothing else in routing differs.

**`twin_verdict`.** The twin file was fitted around the live-derived frame (its candidate `0,0` is that frame), so the
catalogue cell is looked up by its offset from that basis (`rect_live`), which is the only way the file's cells line up.
Against the frame the run now computes the offset would be 0 by construction for every sheet whose frame is the
catalogue cell, so the witness would no longer test anything. Checked: for every sheet with a catalogue cell and a
frame, the catalogue offset from the run's own frame and from the live basis is the same (0 differences), and the
verdict counts are unchanged (197 silent, 19 confirm, 2 contradict). **No verdict changes.**

**Gate (`route-325`, recorded in the new run's manifest; `verify` of the run passes).** Verdict pass, blind harm test
numbers identical (they come from `harm-test-325/score.json`). Old distance-from-live fields (retired 13 Dec) move
because 19 sheets without a frame cannot be fitted: placeable 217 -> 199, "harmed" 63 -> 60, caught 12 -> 9, false flags
17 -> 2. Blind part of the gate: 21 sheets, median auto 227 m vs 208 m, unchanged.

**Harm test, matched shift.** `harm_matched_325.py` cannot take a run folder (it imports the current code and writes a
fixed path under `work/indochine-100k/`), so its source was run unedited with only the output path replaced; result in
the run folder (`harm-matched.json`): byte-identical to the 13 Dec `score-matched.json` (30 sheets, 0 harmed, auto
146.45 m vs live 140.05 m, paired median -5.9 m). Expected: every one of those sheets has the same frame and the same
fit.

**Verdict on the pass marks.** 1 pass (no sheet newly placed). 2 pass (0 placed sheets over 1 km; the 3 over 1 km are
routed). 3 pass (no sheet dropped from placed). 4 pass (identical to 13 Dec). 5 pass: `place`, `checks`, `route` read
`rect` only; the live annotation feeds `px`, `ground` (deviation, blind comparison) and `rect_live` (twin basis).
**PASS.**

## What this does not fix
- **The typed odd-sheet score still compares typed values with the live frame** (`km-type-odd-325/score.json` was scored
  once, in `km_type_odd_325.py`, against live `rect_km`; scripts are frozen here). A sheet is "fixed by typing" only if its
  typed values agree with live. The frame itself is built from the typed values alone, but a sheet where the typing
  and live disagree is routed, not placed from the typing. Thakhek is the case: the typed west values (112.5) say 37.5
  km wide, the live frame says 52.5 km, the scan says 52.5 km (`type-odd-325.md`), so the typing is the misprint and
  the sheet stays with a person either way.
- **The cell step's crops** (`cell_325.targets`, cached; the stage was a hit) were cut at the finder's corners and, where
  the finder had none, at positions taken from the live frame. What the reader reads there must still equal the
  catalogue's expected values; nothing was re-fetched. `cell_325.targets()` calls `route_325.sheets()` and would
  break on a sheet without a frame if run again (`fetch` only); `cell_325.py` is not edited because the stage cache
  reads it and a rerun would rewrite `cells-325.json`.
- **Other scripts that call `route_325.sheets()` / `place()`** (`twin_check_325.py fit`, `harm_matched_325.py`,
  `km_plant9_325.py`, `km_type_odd_325.py fetch`, `odd7_325.py`) now see the own frame; two of them (`twin_check`, `fetch`)
  assume a frame on every sheet. Not run here.
- **Signs of a typed frame** come from the order of the two typed edge values. A sheet that crosses the origin
  meridian or parallel with values of the same magnitude on both sides would read wrong. None of the 18 placed odd sheets
  does (their frames equal live).
- **The test is not blind.** Every placed frame equals live exactly, so the run shows the old frame was right; it does
  not show a case where the own-evidence frame is right and live wrong. That case does not occur in this series.
- `verify --all`: 2nd edition ok; 1st edition differs from the reference (routing.json: the new frame fields and S17
  signals; gate result: the retired fields above), as intended while `references.json` still points at `unify-b-1st`.
