# Four-corner rebuild: put each printed frame corner where it was found (both editions)

Written 10 December 2026, **before any candidate is built or scored**. Local only: nothing is written to Allmaps, Supabase, R2 or the site,
`georef_write.mjs` is not run with `--apply`, nothing is pushed. Candidates stay under `work/indochine-100k/four-corner-rebuild/` (not committed).
Code: `scripts/indochine100k/four_corner_rebuild.py` (build, score). Background: `docs/research/corner-fix-325.md` (1st edition candidate A and the
10 December note), `corner-finder-v2.md` (frozen v2), `side-finder-325.md`, `terrain-coast-561.md` (2nd edition corners).

## Why

Every live frame in both editions is an exact parallelogram: the placement fitted the three corners and put the fourth where the first-order fit
says. The printed frames on the scans are not parallelograms: the fourth-corner miss |NW + SE - NE - SW| is about 5 px median (1 px is about 8.5 m).
This rebuild lets each of the four corners sit where it was found, and keeps the ground coordinates of the control points and the transformation.
Question: does that make the placement better, the same, or worse, on checks that did not feed it?

Naming: 1st edition = series 325 (218 live annotations, 25 control points, `thinPlateSpline`). 2nd edition = series 561 (348 live annotations,
9 control points, `thinPlateSpline`).

## Inputs (fixed)

- 1st edition live: `first-325/live-after-write-2026-12-07.json` (key `ann`). 2nd edition live: `publish-561-live.json` (`sheets[id].annotation`).
  The live corner of a sheet is the mask polygon NW, NE, SE, SW (integer px).
- 2nd edition found corners: `corners-hand-561.json` (refined finder, and the 38 hand-clicked sheets).
- 1st edition: Tuệ's look sitting `corner-audit-325/yn-union/{items,answers,plants}.json`; side finder run `side-strips-325/run.json`;
  frozen v2 finder `corner_finder_v2.py`, imported, run from the cached strips only (no fetch).

## The candidates

**Common build** (as `corner_fix_325.build_one`): the ground position of every control point is unchanged; each control point's pixel moves by the
bilinear blend over the control grid (5 x 5 for the 1st edition, 3 x 3 for the 2nd; `u = i/(n-1)`, `v = j/(n-1)`) of the four corner moves
(corrected minus live corner); the mask polygon takes the corrected corners (rounded, clipped to the scan); same IIIF source, size, transformation.
A sheet with no corner moved is not rebuilt (live stays).

**2nd edition, candidate C2.** Every live corner moves to the found corner of `corners-hand-561.json`. No floor (live corners are integer-rounded parallelograms;
the move is the point). Two sheets are left out and keep their live mask and control points: **Vang Vieng (W)** (found frame differs by 1,139 px on the left)
and **Quan-Ba (E)** (165 px). The reason is read from the repo in the Result (deliberate cut to the printed frame, or not).

**1st edition, candidate A** (Tuệ's answers only; the existing candidate, reproduced): corrected corner = Tuệ's shown point (`y`) or click (`n` with click);
`s`, no answer, `n` without a click, no item: live. A corrected corner within 3 px of live is not applied. Plants are never used.

**1st edition, candidate B (PROVISIONAL)**: A, plus, at every corner Tuệ did **not** look at (no non-plant item with an answer record), the frozen v2 finder's corner
where it answers (all its own refusals stand: a refused corner stays live). Tuệ's answer always wins: where he looked (`y`, `n`, `s`) v2 is not used.
v2 move limits, fixed now: a v2 move under **1 px** from live is not applied (v2's own noise against Tuệ's clicks is about 1 px); a move **above 6 px** is not applied
and is **listed for a look** (v2 keeps the side finder's line choice and can pick a wrong line, 12 to 84 px, at 5 of 66 corners on its development data). v2's accuracy
is not confirmed on fresh 1st-edition sheets (its fresh test was on another series). B is a "look here" candidate and no more.

## What each check can and cannot tell (independent or circular)

| Check | Truth | Independent of the candidate? |
|---|---|---|
| Fourth-corner miss | none: it is a shape measure of the corners themselves | not a pass mark; it shows what the change does. A candidate's miss should move from about 1 px toward the found frame's 5 px |
| Corner-pair join (shared printed corner of two sheets) | each printed corner's best-known pixel `T`; gap = ground distance between where the two annotations put their `T` | **Circular** where a candidate moved both corners to `T`: the gap is 0 by construction. Not circular only at corners a candidate did not move |
| Join along the shared side (points at 1/4, 1/2, 3/4 of a side that two sheets share) | `T` of the two ends, joined by a straight line (printed sides leave a straight line by about 1.3 px) | **Half circular**: the ends are circular, the middle is the bilinear interpolation of two ends. A fair test of the blend, not of the corners |
| 2nd edition blind corner clicks (`corner-clicks-561`, `-r2`) | Tuệ's blind click in a 480 px window | Independent of the live and found corners **as positions**. Round 1 sheets were also the development set of the refined corner finder (`refine_corner_561.py dev`), so round 1 is development; round 2 sheets were fresh for it. No click in either round fed `corners-hand-561.json` (the hand rounds are `corner-fix-561*`, other windows) |
| Ground clicks, 2nd edition: `blind-561` (83 points, blind), OSM check rounds 1 and 2 (clicks of the old feature at an OSM node) | modern imagery or OSM | Independent of the corners. They measure the placement's ground error, which is hundreds of metres from the datum shift and the grid; a corner move of tens of metres reaches a point only through the blend |
| Ground clicks, 2nd edition: hand points (126 points, 35 sheets) | modern imagery | **Not blind**: they helped choose the placement rule. Reported, not used in a mark |
| Ground clicks, 1st edition: `first-325/points.json` (63 points) and `grid-test-325/points.json` (blind) | modern imagery | Independent of the corners (made before the corners were looked at) |
| 1st edition, Tuệ's looked corners | his answer | **Circular** for A (the candidate is the answer). Nothing independent exists for B's v2 corners |

## Checks and pass marks (fixed now)

Each candidate is scored against live with the same code. "Worse by more than X" is candidate minus live.

- **(a) Independent checks do not get worse.**
  - a1, ground clicks on rebuilt sheets only: the median error rises by at most **10 m** and the 90th percentile by at most **20 m** (2 px), for each blind set of the edition
    (2nd: `blind-561`, OSM rounds 1 and 2; 1st: `first-325`, `grid-test-325`) and for the pooled points; no single sheet's median rises by more than **50 m**
    (listed). A set with fewer than 10 points on rebuilt sheets is description only, no verdict.
  - a2 (2nd edition only), blind corner clicks: the median distance from the corner to the click rises by at most **0.5 px** and the 90th percentile by at most **1.0 px**.
    Round 2 carries the verdict; round 1 is reported (development). The clicks counted: first click of each window, found by the existing scorer's rule, "unfound" left out;
    the number on hand-corner sheets and elsewhere is stated.
- **(b) Joins improve.** Over all pairs of the edition, the median and the 90th percentile of the gap both fall: for corner pairs and for side points, separately. Where a fall is
  zero by construction the table says so.
- **(c) No join gets worse by more than 20 m** (corner pair or side point, after minus before). Every pair that gets worse by any amount is counted; those over 20 m are listed.
- **(d) Frame sanity** (`corner_fix_325.side_checks`, reused): per rebuilt sheet: mask at most 25 px outside the scan; each side within 2.5% of the live side's length; opposite sides
  parallel within 0.01 in slope and adjacent sides square within 0.01; no corner moves over 100 px; every control point inside the scan; the warp reproduces the 25 (9) control
  points within 1 m and has no fold (9 x 9 grid in the mask: east rises along x, north falls along y). Pass = no sheet held. A held sheet goes to `held/`, not `ready/`, and is listed.
- **(e) B only:** B passes (a) to (d) as A does, **and** on a1 it is not worse than A by the margins above. A v2 move above 6 px is never applied; the count is reported.

The fourth-corner miss, for live and candidate, is reported with median, 90th percentile, maximum (px and m).

## Truth for a printed corner, join definition

`T` = the best-known printed corner pixel. 2nd edition: the found corner (`corners-hand-561.json`). 1st edition, **T1** (existing): Tuệ's corner where he gave one, else the side
finder's corner where it answered, else the audit finder's, else live (`s` counts as live). **T2** (reported for B): Tuệ's corner, else the v2 corner where it answers, else T1.
Pairs of corners of two sheets on one ground point: control points of the two annotations within 50 m. Join gap of a pair under an annotation = ground distance between
`warp(annotation a)(T_a)` and `warp(annotation b)(T_b)`, the annotation's own thin-plate warp (not a first-order estimate). Side points: for two sheets that share a side
(two corner pairs, at adjacent corners of both), pixel at 1/4, 1/2, 3/4 of the segment between the `T` of its two corners, on each sheet; gap as above. The earlier 1st-edition
first-order gap (`corner_fix_325.join`, T1) is rerun and given beside, to reproduce A's recorded 32.6 / 112.7 m before and 18.5 / 43.9 m after.

## Ground check method

Each point: scan pixel on the sheet, modern position clicked by Tuédl; error = ground distance between the annotation's warp at that pixel and the click (live and candidate
the same). Scorers reused: `blind_561.py` (`warp`, the hand-point loader of `check_score`, `points.json`), `osm_check_561.py` (items, answers), `corner_fix_325.ground`
(1st edition, `first-325/points.json`), `grid_test_325.py` (its points; the placement scored is the live annotation as it is, shift included, so no shift is subtracted).

## Not in this task

Any write to Allmaps, Supabase, R2 or the site; a fresh live read; Tuệ's look at the result; an edit of the paper draft or the claim ledger (rows that would change are only listed);
the 1:25,000; a cross-edition seam check (no scorer exists); L7014.
