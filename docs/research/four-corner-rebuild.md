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

Each point: scan pixel on the sheet, modern position clicked by Tuệ; error = ground distance between the annotation's warp at that pixel and the click (live and candidate
the same). Scorers reused: `blind_561.py` (`warp`, the hand-point loader of `check_score`, `points.json`), `osm_check_561.py` (items, answers), `corner_fix_325.ground`
(1st edition, `first-325/points.json`), `grid_test_325.py` (its points; the placement scored is the live annotation as it is, shift included, so no shift is subtracted).

## Not in this task

Any write to Allmaps, Supabase, R2 or the site; a fresh live read; Tuệ's look at the result; an edit of the paper draft or the claim ledger (rows that would change are only listed);
the 1:25,000; a cross-edition seam check (no scorer exists); L7014.

## Result (10 December 2026)

Run: `four_corner_rebuild.py v2run | build | score | ledger2`. Files (not committed, `work/indochine-100k/four-corner-rebuild/`): candidates `c2/`, `a/`, `b/` (`ready/`, `held/`), `v2-all.json`,
`build-*.json`, `score.json`, `ledger-2nd.json`, `v2-over-6px-listed.json`. The numbers below were reread from those files. Nothing was written anywhere else.
**No candidate passes every mark.** All three fail (c); C2 also fails (d) by one sheet, A fails (a) on one set.

### What the live files are (found while building; changes how C2 reads)
In the 2nd edition the live control points already sit on the found corners (corner control point to found corner: median 0.4 px, max 0.7), and their ground positions are the
placement's first-order image of those pixels. Only the **mask** is the parallelogram (the grid rectangle through the same map). So moving the control points by
(found minus mask corner) puts the found corner on the grid corner while the ground coordinates stay as they are: this is C2 as built (the warp at a found corner
becomes the grid corner; check: C2's corner-pair gap, 6.0 m median with pixels to two decimals, equals the live gap at the mask corners, 5.9 m). In the 1st edition the control points are the
parallelogram (shared grid corners: ground disagreement between neighbours 0.0 m), so A and B move them off it, as the earlier candidate did.
Pixels are integers in both (as live); two decimals instead gives the C2 figures marked "dec" below.

### The two odd sheets (2nd edition), left live
Vang Vieng (W) (found corner 1,139 px from live on the left) and Quan-Ba (E) (165 px). Both are on the list `CORNER_ERROR` in `grid_trial_561.py` ("corner finder off the frame:
scale kept"): the finder's left edge is wrong on them, and the live mask is the printed 37.5 km frame cut through the grid (`frame()`, `publish_561.mask`), added so the nine corner-finder sheets
"do not draw their margins" (`terrain-coast-561.md`). Seven of the nine got hand corners on the printed frame (`fitted_to_printed_frame`); these two never did (their hand corners equal the
refined finder's). So the found corner there is the known-wrong one: deliberate cut, not an overlap and not an off-size scan as such. Live mask and points kept; C2 has 346 sheets rebuilt,
345 ready. A third sheet is held: **Bi-Nhi (W)**, top-right corner not square by 0.0103 (limit 0.01); its found frame is simply not square. Left live, with its four corners listed.

### 2nd edition, C2 (found corners; 345 of 348 sheets rebuilt)
Corner moves 1.4 px median (12 m), p90 2.9 px, max 6.0 px.

| | live | C2 |
|---|---|---|
| Fourth-corner miss, 348 sheets, px median / p90 / max | 1.0 / 1.1 / 1.4 | 5.4 / 11.1 / 24.1 (found frame: 5.4 / 11.1 / 23.6) |
| Blind corner clicks, round 2 (n 77; fresh for the refined finder), px median / p90 / max | 1.75 / 3.52 / 10.2 | 1.17 / 2.50 / 13.2 |
| Blind corner clicks, round 1 (n 78; development of the refined finder) | 1.88 / 3.32 / 4.9 | 1.17 / 2.24 / 3.7 |
| Ground, `blind-561` (80 points, 27 sheets), m median / p90 | 209.3 / 1,061 | 207.1 / 1,060 |
| Ground, OSM round 1 (39 points) / round 2 (18 points) median | 103.6 / 337.9 | 105.3 / 336.7 |
| Ground, pooled blind + OSM (137 points), median / p90 | 187.2 / 1,001 | 188.6 / 1,001 |
| Ground, hand points (122 on rebuilt sheets; not blind) | 216.0 / 1,269 | 216.0 / 1,270 |
| Corner-pair gap, 1,672 pairs, m median / p90 / max | 17.7 / 33.7 / 57.1 | 9.4 / 16.9 / 73.0 (dec: 6.0 / 11.1 / 71.7) |
| Side-point gap, 1,656 points on 552 shared sides | 7.0 / 15.4 / 29.4 | 5.3 / 9.7 / 27.5 |

Corner clicks: no click of either round fed `corners-hand-561.json` (the hand rounds are other windows), so all 155 first clicks remain; 4 per round are on sheets whose found corner is a hand click.
Truth for the join is the found corner, so the corner-pair fall is partly circular (the candidate puts the found corner on the grid corner); the side points are not zero by construction.
Corner pairs: 370 get worse by any amount, **7 by more than 20 m** (worst +28.0 m): two are Bi-Nhi (W) (left live next to a moved neighbour), the other five are shared corners
where the two sheets' grid corners disagree already in live (live gap at the mask corners: Haut-Donnaï (E)/Dalat (W) 17, Chong Kal (E)/(W) 32, Tang Phloch (W)/Trapeang Kraleng (E) 12,
Sam Teu (W)/Muong Vène (E) 18, Lai Châu (W)/Luân Châu 72 m); the rebuild exposes them. No side point worsens by over 20 m (worst +15.3 m).
My pair count (1,672, control corners within 50 m) is not the 10 Dec note's 1,163 and its 14 / 27 / 54 m; not reconciled.

### 1st edition (218 sheets): A (Tuệ's answers) and B (A plus frozen v2, provisional)
v2 ran on all 218 sheets from cached strips (3 workers, no fetch): 617 of 872 corners answered. A rebuilds 73 sheets, 153 corners (move median 9.0 px, p90 18.6, max 39.9): the same as the existing candidate.
B rebuilds 200 sheets, 512 corners (359 from v2; median 3.1 px, p90 11.0 px). **Four v2 moves over 6 px are not applied and are left for a look**: Bac-Ninh (W) SE 13.9 px, Vientiane Ban Keun NW 11.1,
Ha-Giang (E) NW 6.2, Khong (W) SW 6.1.

| | live | A | B |
|---|---|---|---|
| Fourth-corner miss, 218 sheets, px median / p90 / max | 1.0 / 1.4 / 2.0 | 1.0 / 8.3 / 26.3 (rebuilt 73: 5.8 / 13.2 / 26.3) | 4.1 / 9.3 / 26.3 |
| Ground `first-325` (rebuilt sheets: A 25 points on 10, B 60 on 23), median / p90 | A: 196.8 / 538.9; B: 197.7 / 617.2 | 186.3 / 544.4 | 193.5 / 615.2 |
| Ground `grid-test-325` (blind; A 25 points on 9, B 57 on 21), median / p90 | A: 197.8 / 1,148.6; B: 165.3 / 712.8 | 219.7 / 1,154.0 | 169.1 / 719.3 |
| Ground pooled (A 50, B 117 points), median / p90 | A: 197.3 / 891.8; B: 196.1 / 712.8 | 194.6 / 904.5 | 193.1 / 719.3 |
| Corner-pair gap, 844 pairs, T1 (Tuệ, else side finder), m median / p90 / max | 32.6 / 112.8 / 356.0 | 18.4 / 43.7 / 81.4 | 11.2 / 26.2 / 59.0 |
| Side-point gap, 876 points, T1 | 25.6 / 95.2 / 298.8 | 14.2 / 32.3 / 63.2 | 11.2 / 22.2 / 56.6 |
| Corner-pair gap, T2 (Tuệ, else v2), B only | 30.7 / 115.3 / 366.1 | | 4.9 / 18.4 / 122.3 |

A reproduces the 9 Dec figures: first-order gap rerun 32.6 / 112.7 before, 18.5 / 43.9 after; ground check 196.8 -> 186.3 and 538.9 -> 544.4. Circular: A's looked corners (the candidate is the answer); B's v2 corners under T2.
B on the same points as A (the 25 + 25 on A's sheets): B minus A median +4.3 m (`first-325`) and -0.9 m (`grid-test`), p90 +1.2 / +0.2 m.
Pairs worse by more than 20 m (corner, side points): A 3, 3 (Lai-Châu (W) NE/(E) NW 16 -> 41, Luc-An-Chau (W) SW/Yên-Bay (W) NW 22 -> 43, Lao-Kay (E) NE/Pa-Kha (E) SE 11 -> 43: the three of 9 Dec); B 4, 4 under T1 (worst +25.0, +25.5 m: Phu-My (W)/Bong-Son (W), Savannakhet/Keng-Kabao,
Pnom Koulen (E)/Angkor (E), Cheo-Reo (W)/Ban-Tur (E), and four side points); under T2 1 and 3, the corner pair being Bac-Ninh (W) SE / Hanoi (W) NE, 13 -> 121 m: the corner whose 13.9 px v2 move was not applied.
That pair is the unresolved piece: its neighbour Hanoi (W) NE moved 12.6 px west in B and v2 puts Bac-Ninh (W) SE 13.9 px west too (live 4727 -> 4713), so the move not applied looks plausible, and is the first corner to look at.

### Marks
| Mark | C2 (2nd) | A (1st) | B (1st, provisional) |
|---|---|---|---|
| (a1) ground clicks, median <= +10 m, p90 <= +20 m, sheets <= +50 m | **pass** (largest: +1.7 m median, +5.3 m sheet) | **FAIL** on `grid-test-325` (median +21.9 m, p90 +5.4; the per-point change has median -0.2 m, max 35 m; 25 points, 9 sheets); `first-325` -10.5 / +5.5 pass; pooled -2.7 / +12.7 pass | pass (largest +3.8 m median, +6.5 m p90, sheet +47 m) |
| (a2) corner clicks, median <= +0.5 px, p90 <= +1.0 px | **pass** (round 2: -0.59 / -1.02 px; round 1: -0.70 / -1.08) | n/a | n/a |
| (b) joins improve at median and p90 | pass (corner pairs partly circular; side points not) | pass | pass (T1 and T2) |
| (c) no join worse by more than 20 m | **FAIL**: 7 corner pairs (worst +28.0 m); 0 side points | **FAIL**: 3 corner pairs, 3 side points (worst +34.2 m) | **FAIL**: 4 + 4 (T1, worst +25.5 m); T2 1 + 3 (worst +107.7 m) |
| (d) frame sanity, no sheet held | **FAIL** (strictly): 1 held, Bi-Nhi (W), not square by 0.0103; 345 ready | pass: 73 ready, 0 held | pass: 200 ready, 0 held |
| (e) B not worse than A on (a1) | | | pass (+4.3 / -0.9 m median on A's points) |

The ground clicks are hundreds of metres from other causes (datum, grid); a corner move of 10 to 50 m reaches a click only through the blend, so (a1) is a "not worse" check, not evidence of gain. The only clear gains are the
joins (b) and, for the 2nd edition, the blind corner clicks (a2): C2's corners lie nearer a person's blind click than the parallelogram corners do. A fixed pass mark cannot be waived after the fact; each fail above has its cause.

### Ledger rows that would change (not edited)
- 2nd edition, "Published, on hand points (not blind)": 223 m (126 points, 35 sheets) -> 222 m under C2; "29 on the site: 565 -> 210 m, closer 29 of 29" unchanged (210, 29).
- 2nd edition, "Blind test": median 201 m (interval 123-304) -> 199 m (123-303); "4 of 27 over 600 m", "25 of 27 closer", "8 of 35 left" unchanged. (The live annotation reproduces 201 / 123-304, 223, 565 -> 210 exactly.)
- No 1st-edition row changes: "Ground check of the old placement", "Blind test of the grid placement" and "Edge check" score the pre-write placement or the grid placement, not the live annotation; "Live write ... centre median 477 m" and "Published 5 Dec ... 503 m" record events.
- The edge-finder rows (round 1 and 2) score the finder against clicks and do not change; new rows would be needed for: live-vs-C2 distance to the blind corner clicks (above), the fourth-corner miss (5.4 / 11.1 px found frame vs 1.0 live), and the join gaps.

### Departures and doubts
- The first-order gap of 9 Dec is rerun for A as given; the new gap uses each annotation's own thin-plate warp. They agree to 0.2 m.
- (a1) sets are on the sheets each candidate rebuilt, so A and B are scored on different points (10 against 23 sheets); the same-points comparison is the (e) line.
- v2's floor (1 px) and ceiling (6 px) were fixed in the rule; v2's accuracy on fresh 1st-edition sheets is still untested, and the four listed moves show it can pick a wrong line.
- The 2nd-edition corner pair gap has a floor: neighbouring sheets' grid corners already disagree in live (5.9 m median, 71.6 m max at the mask corners). The rebuild cannot remove that.
- Not done: cross-edition (no scorer), any look by Tuệ, any write.

## Round 2: Tuệ's answer replaces the candidate corner (written 10 December 2026, before any corner is shown)

Round 2 is a repair of the failing joins, not a new test. Tuệ looks only at corners that take part in a join that failed mark (c) in round 1, at the four v2 moves left for a look,
and at the corners of the three sheets that C2 held or left out. Round 1's fails (C2: c and d; A: a1 and c; B: c) **stay on record as fails**. Nothing below can turn them into passes.
Marks reported for C2r and Br are "round 2, repair", and a pass there is not an independent result: the corners that failed a check were looked at by the person whose answer is now the truth.

**Page** (`scripts/indochine100k/four_corner_round2.py`, one sitting, port 8826 when Tuệ sits). The page shows one corner at a time, with no sheet name, edition, source or reason, and the browser receives
only: the item number, the corner name, the picture, the window size, the cross position and the saved answer. Items, one per (sheet, corner), no repeat:
1. both ends of every join pair and of every side point that failed (c): C2 (2nd edition, 7 corner pairs, 0 side points) and B (1st edition, 4 corner pairs and 4 side points under T1; 1 and 3 under T2; the union of both lists).
   For a side point, the two corners at the ends of that side on both sheets.
2. the four v2 moves over 6 px (Bac-Ninh (W) SE, Vientiane Ban Keun NW, Ha-Giang (E) NW, Khong (W) SW).
3. all four corners of Bi-Nhi (W); NW and SW of Vang Vieng (W) and of Quan-Ba (E).

The cross is the candidate's corner: C2's found corner, B's corner (Tuệ's round 1 answer, else v2, else live); for the four v2 corners, the v2 corner (B left them live); for group 3, the found corner.
Window: 200 px of the scan at 4x, cut off centre by a random shift of up to 40 px, as before. For the left corners of Vang Vieng (W) and Quan-Ba (E), where the found corner is 165 to 1,139 px from the live mask corner,
the window is wider (the distance between the two corners plus 300 px each side) and scaled to the same 800 px picture, centred on the midpoint of the two corners and shifted by a random amount, so that the
centre gives no hint of where the printed corner is. About 10% of the items (at least 5) are plants: a cross 6 to 15 px off its corner, never on a wide window. Random order, fixed seed.
Keys: y = the cross is on the crossing of the centres of the map's own edge lines; n = click the right spot, then Enter (Esc cancels); s = can't tell; z = undo.

**What an answer does.** y = keep the candidate corner (for the four v2 corners: take the v2 corner); n = the click; s = the live mask corner. The answer replaces the candidate corner at that corner and nowhere else; a corner
not shown keeps its round 1 candidate. Floors: for the 2nd edition none (as C2); for the 1st edition a click within 3 px of live is not applied (as A); a y keeps the candidate as it is.
**Sheets**: C2r = C2 with the answers laid over it. A sheet C2 held or left out (Bi-Nhi (W); Vang Vieng (W); Quan-Ba (E)) starts from its live corners, and only the corners Tuệ answered move; the rest stay live. Br = B the same way. A (1st edition,
Tuệ's round 1 answers only) is unchanged and used as before for mark (e). Frame sanity (d) is run on every rebuilt sheet, as in round 1.

**Marks (a) to (e): the same thresholds, the same sets, the same code** (`four_corner_rebuild.py score`, pointed at `work/indochine-100k/four-corner-round2/`). One change in the truth `T` of the join check: at a corner Tuệ answered in
round 2, `T` is his answer (y: the cross, n: the click, s: live), because it is now the best-known printed corner; everywhere else `T` is as in round 1. The join check at those corners is therefore circular for the candidate,
as it was for A. The a2 blind corner clicks are untouched (they are Tuệ's round 1 and 2 clicks of other windows).

**Refusal.** `score` and `rebuild` refuse to run if any item, real or plant, has no answer, or if any plant was accepted (answer y on a plant): the sitting is void and no corner is used (house rule). A plant answered n or s counts as caught.

**What the sitting cannot settle: sheets whose ground corners already disagree in the live files.** At a corner shared by two sheets, each live annotation puts its own control-grid corner on the ground, and the two positions can differ.
The rebuild keeps those ground positions, so when both corners are put on the printed corner, the join gap ends at that difference D, whatever Tuệ clicks. Of the 7 C2 corner pairs that failed (c), **6 have D over 10 m**
(Haut-Donnaï (E)/Dalat (W) 10.1 m, Bi-Nhi (W)/Thât Khê (E) 16.4 and 16.5, Chong Kal (E)/(W) 11.6, Sam Teu (W)/Muong Vène (E) 12.9, Lai Châu (W)/Luân Châu 49.6; Tang Phloch (W)/Trapeang Kraleng (E) 9.6 is the seventh);
**1 of 7 has D over 20 m** (Lai Châu (W)/Luân Châu, whose live gap at the found corner was already 52.5 m). For the 6, a fall in the gap to below the round 1 figure is possible only where the live gap at the printed corner was above D.
The 10 m cut is a description fixed here, not a pass mark. Round 2 does not move any ground position, so these pairs are the part of the failure that the sitting leaves.

**Not in this task**: any write to Allmaps, Supabase, R2 or the site; a fresh live read; a push; an edit of the paper draft or the claim ledger.

### Round 2, note made during the sitting (10 Dec 2026, 12 of 60 answered; Tuệ's point)
One wide item (Vang Vieng (W), NW) shows a **stepped frame**: the sheet runs past its standard cell on the left, below a step. The cross there is the corner of the
box around the whole sheet, where nothing is printed. The printed crossing at the step carries `325K` and `1250K`: that is the corner of the standard grid cell,
and it is where the live mask sits. So round 1's reading ("the finder's left edge is wrong") is right about the corner but misses why: the frame is a polygon with more than four corners.
Answer agreed with Tuệ for the wide items: click the corner of the standard cell (the crossing with the two kilometre values) where it is printed; `s` where none is printed.
This is guidance given mid-sitting on up to 4 wide items, none of them a plant; they are repairs, not evidence. A `y` on such a cross would fail the frame-shape check and leave the sheet as live.
Not handled yet: the live mask hides the strip outside the standard cell. A stepped mask would show it. How many sheets have a step has not been counted.

### Round 2 result (10 December 2026)
Sitting valid: 54 real items (38 y, 16 n, 0 s), 6 of 6 plants caught, median 1.8 s per item. Marks as `rebuild` printed them:

| Mark | 2nd edition (C2r, 347 sheets ready) | 1st edition (Br, 202 sheets, provisional) |
|---|---|---|
| (a) ground and blind clicks not worse | pass | pass |
| (b) joins, median / p90, m | pass: 17.8 / 33.7 -> 9.4 / 16.9 | pass: 33.4 / 111.8 -> 10.3 / 24.1 |
| (c) no join worse by over 20 m | **fail**: 6 corner pairs, worst +28 | **fail**: 2 side points on one join, worst +25.7 |
| (d) frame shape | **fail**: Bi-Nhi (W) held | pass |
| (e) B close to A | - | pass |

Causes found after scoring. Bi-Nhi (W), 2 joins: Tuệ said yes to all four corners, so the print itself is out of square past the 0.01 limit and the sheet stayed as live.
Lai Châu (W) / Luân Châu and Chong Kal (E) / (W), 2 joins: long frames whose outer edge was sized from the scan's scale, not from a printed kilometre value (Luân Châu's west edge lies
70 m off the grid; the two Chong Kal sheets disagree by about 30 m). Haut-Donnaï (E) / Dalat (W) and Tang Phloch (W) / Trapeang Kraleng (E), 2 joins: not explained.
1st edition, Stung-Treng (W) / Khong (W): fails with the old side finder as the yardstick at corners nobody looked at, none fails with v2 as the yardstick; the rule named both, so it stays a fail.
Quan-Ba (E) is, like Vang Vieng (W), clicked by Tuệ at its live standard-cell corner, 168-171 px inside the found one.
Live mask corners of the 2nd edition lie 3.8 m (median), 6.4 m (p90) from the exact grid corner, which is whole-pixel rounding.

## Round 3 (C3): every printed corner at its exact grid corner (written 10 December 2026, before any C3 file is built)

Rounds 1 and 2 moved the control points and **kept the live ground coordinates**. Those carry two faults the rebuild cannot remove:
(i) whole-pixel rounding (live mask corners lie 3.8 m median, 6.4 m p90 from the exact grid corner), and (ii) on long frames, an outer edge sized from the
scan's scale, not from a printed kilometre value (Lai Châu (W) / Luân Châu and Chong Kal (E) / (W) are failing joins for this reason). Round 3 builds the sheet
from the grid itself. Round 3 is a **new candidate**, scored with the same marks. It does not edit rounds 1 and 2; their fails stay on record.
Local only: nothing is written to Allmaps, Supabase, R2 or the site; no service key; `georef_write.mjs` is not run; nothing is pushed.
Code: `scripts/indochine100k/four_corner_round3.py`. Files (git-ignored): `work/indochine-100k/four-corner-round3/`.

### What was published (checked 10 Dec, before any build)
Trial `4f8a9adeaf0d` (`grid-trial-561-hand.json`): shared shift **514 m east, -27 m north** for every sheet; **no sheet takes its own shift** (`own-shift-withdrawn-561.json`, no `shift_m`
in the trial file, `OWN_SHIFT` empty); `ON_FRAME` = 7 sheets; ellipsoid Clarke 1880 IGN, Bonne `lat_1 = 17.1`, `lon_0 = 105.8372291667`, `x_0 = 700 km`, `y_0 = 1000 km`;
`thinPlateSpline`; 9 control points, integer pixels, longitude and latitude to 6 decimals; `publish-561-verify.json`: live file equals the file for 348 of 348. The frame values
(`rectangle()` and `frame()` of `grid_trial_561.py`, rebuilt with the same `ON_FRAME` and `use_corners` setup as `publish_561.py`) reproduce the trial file's `frame_km` to 0.005 km (its rounding).
C3 uses the same shift and ellipsoid, and the same transformation.

### Construction
For each of the 348 sheets:
1. **Pixel corners P** (NW, NE, SE, SW): the found corner (`corners-hand-561.json`); where Tuệ answered in round 2 (`four-corner-round2/round2-corners.json`), his answer (y = the cross, n = his click, s = the live mask corner).
   So Vang Vieng (W) and Quan-Ba (E) take his clicks at the standard-cell corner on the left (`NW`, `SW`), and the found corner on the right.
2. **Ground corners G**: the exact Bonne grid corners of the sheet's printed frame, in kilometres: the frame of `grid_trial_561.frame()` (standard cell; the published `rect` for the 24 sheets with a non-standard edge, see Printed values) shifted by 514 E, -27 N through the same
   conversion as `grid_trial_561.placement` (Bonne to longitude, latitude; then metres to degrees at that latitude). Edges are **not rounded**.
3. **Control points**: the 3 x 3 nodes `(u, v)` in `{0, 1/2, 1}^2`. Pixel = bilinear blend of P; ground = bilinear blend of G in kilometres, then the same conversion. The four corner nodes are P and G exactly; the other five lie on the straight lines between
   the printed corners. Pixels are kept to **2 decimals** and longitude, latitude to 7 (the annotation format does: `georef_annotation.annotation(ndigits=2)` writes them, `@allmaps/annotation` `parseAnnotation` reads them back unchanged, which was run on a C2 sensitivity file;
   `georef_write.mjs` calls that same parser and does no rounding of its own). Mask polygon = P (2 decimals), clipped to the scan as before.
4. Same IIIF source, same size, `thinPlateSpline`, 9 control points, mask clipped to the scan.
No sheet is left out for a found-corner problem. **Bi-Nhi (W)** is built as C3v only (below).

### Printed values (the outer edges that are not on a standard cell)
About 26 of the 348 sheets (all listed in the Result) have a frame that differs from the standard 37.5 x 50 km cell. For each outer edge that is **not on a standard cell**, the printed kilometre value at that edge is read from the image.
- Order of work, to keep the check honest: (1) list the edges **without** the value the placement implies; (2) read the printed value at each end corner of the edge from cached pictures first (`corner-refine-561` windows, `trial-cache`), then
  `fetch_crop` with `VMA_TILES_R2=1` only (the tiles host, never the IIIF Worker), **at most 150 crops in all**; (3) write the reads to `printed-reads.json` **before** looking at the implied value; (4) compare.
- A read is used only if both end corners of the edge were read and agree with each other (within 0.1 km), and it lies **within 300 m** of the published edge value. Then the edge takes the printed value. Disagreement over 300 m, a value not printed or unreadable, or the two ends disagreeing: **flagged**, the edge stays as published.
- The reader is an AI (me), **not blind-tested here**; a misread of a digit gives a flag, not a silent change, because of the 300 m cap. A read that agrees is no proof of the print: it shows that the scale-sized edge and the printed value agree to 300 m.
- Stepped frames (frame with more than four corners): for the same sheets, plus Vang Vieng (W) and Quan-Ba (E), the overview of each sheet is looked at, and the sheets with a step are listed with the extra strip (km) that the live mask hides. For them a mask polygon that follows the step is **proposed, not applied** in C3.

### Marks (a) to (d): unchanged, all reported
Thresholds, sets and code are those of round 1 (`four_corner_rebuild.score` with `T` as in round 2: the found corner, or Tuệ's round 2 answer). Nothing is moved, loosened or dropped. (e) is for the 1st edition and does not apply.
**Which marks are now circular.** C3 puts every corner on its exact grid corner, so:
- (b) and (c), **corner pairs**: the gap at a shared corner is the distance between the two sheets' exact grid corners. It is **zero by construction** wherever both sheets are on standard cells (the neighbours' exact corners are the same point).
  It stays above zero only where a neighbour has a non-standard edge, so it is informative only there (the failing joins of rounds 1 and 2).
- (b) and (c), **side points**: the two ends are circular; the quarter, half and three-quarter points are not (they test the bilinear interpolation of two ends against the other sheet's). A fair test of the blend, not of the corners.
- (a2), **blind corner clicks**: independent of the candidate (Tuệ's blind clicks of rounds 1 and 2, other windows). The C3 mask corners are the C2r corners (to rounding), so a2 is expected to equal C2r's, and this is not a new result.
- (a1), **ground clicks** (`blind-561`, OSM rounds 1 and 2, pooled; the hand points are reported and not used): independent of the corners. This is the main test that C3 is not worse where it counts. Live ground coordinates change by rounding (about 4 m) and, on the sheets whose edge takes a printed value, by the edge move.
- (d) frame sanity: same code, same limits. **The out-of-square limit (0.01) is not changed.** Bi-Nhi (W), whose four corners a person has confirmed (round 2: y on all four), is a sheet that **fails the old limit**: it is reported as failing, and C3 leaves it live (so C3's (d) reads "1 held", as C2r's). Separately a variant **C3v** builds Bi-Nhi (W) from its confirmed corners regardless of the limit, to show what the sheet's print does to the joins and to the ground check. C3v is **not** a candidate for writing: its sheet fails (d), and a pass of C3v on (b) or (c) does not turn the fail of (d) into a pass.
- Sensitivity beside C3, not a candidate: the same C3 with integer pixels (the format of the live files), to say how much of the join gap is pixel rounding.

Departures from the round 1 and 2 files (all reported, none a change of a mark): the join truth `T` is the pixel corner as before; join gaps use each annotation's own warp; ground for C3 is computed, not copied from live.

### Not in this task
Any write; any look by Tuệ at C3; a push; an edit of the paper draft or the claim ledger (rows that would change are only listed); a stepped mask in C3 (proposed only); a rebuild of the 1st edition (for Stung-Treng (W) / Khong (W) the corners Tuệ has not looked at are listed only); cross-edition joins; L7014.

### Round 3 result (10 December 2026)
Run: `four_corner_round3.py build | score | causes`. Files (git-ignored, `work/indochine-100k/four-corner-round3/`): `printed-reads.json`, `c2/` (C3: 347 ready, 1 held), `c2v/` (C3v: 348), `c2dec/` (C3 with integer pixels),
`build-c3.json`, `score-main/`, `score-v/` (`score.json`, `marks.txt`), `causes.json`, `overview/` (26 sheet overviews). The numbers below were reread from those files. Nothing was written anywhere else; no service key; no push.
(The directory names `c2`, `c2v`, `c2dec` are the ones the round 1 scorer reads; they hold C3. The marks printout labels its 2nd-edition column "C2r": it is C3.)

**Checked on the written files:** 347 C3 files, each 9 control points, `thinPlateSpline`, pixels with decimals; the four corner nodes and the warp at the four mask corners reproduce the exact grid corners to 0.007 m (the 7th decimal of longitude, latitude).
The published setup was reproduced (shared shift 514 E / -27 N, no own shift, trial `4f8a9adeaf0d`); `frame()` matches the trial file to 0.005 km.

#### Printed values (the 24 edges not on a standard cell)
Edges listed first, reads written to `printed-reads.json`, then compared. **0 fresh crops for the corners** (all 48 corner windows were in the 600 px cache); 19 whole-sheet crops at one quarter size from the tiles host (679 tile requests, never the Worker) for the overviews. The reader is an AI, not blind-tested.
- **Read and agreed, 8 edges, all exactly equal to the published value** (both ends read, both agree): Keng Kabao W 580; Savannakhet W 580.5; Tourakom (W) W 305; Phnom Leach E 475; Phu Diên Châu (E) E 710.5; Poste du Lac E 1000; Ron (E) E 790; Söng Cau (E) E 1085.
  These are the sheets whose edge the placement already took from print (`PRINTED_X`), so no edge moved: the read confirms that rule, it did not change any value. Disagreements over 300 m: none.
- **Not printed at the corner, 16 edges, left as published (flagged):** Anlong Veng (E) N, Cheom Ksan (E) N, Cheom Ksan (W) N, Chong Kal (E) N, Chong Kal (W) N, Kompong Som (W) W, Luân Châu W, Nha Trang (E) E, Phan Rang (W) S, Phan Thiet (E) S, Phan Thiet (W) S,
  Quang Ngai E, Qui Nhon (E) E, Thanh Hoa (E) E, Vientiane Ban Keun (E) S, Vinh (E) E. These frames carry only the grade longitude and latitude ticks, no kilometre labels (the 1st-edition style of print is on the other 8). So the long-frame fault of
  rounds 1 and 2 is **not removed**: those edges are still sized from the scan's scale.
- Seen only after the reads: all 16 published values lie within 0.1 km of a multiple of 0.5 km (for example 710.005, 709.988, 709.955, 399.926, 1084.954, 345.476, 291.937, 713.099). Proposed, **not applied**: take the nearest 0.5 km for those 16 edges (or take the kilometre from the printed grade ticks through the Bonne grid), then read one corner of each against it.

#### Stepped frames (looked at the overviews of the 26 odd sheets, which include Vang Vieng (W) and Quan-Ba (E))
| Sheet | Step? | Strip hidden by the live mask |
|---|---|---|
| Vang Vieng (W) | **yes**, 8 corners (a tab on the left of the frame) | about **10 km wide x 26 km tall** (about 260 km2, 14% of the cell): its west edge lies about 10 km west of the cell edge, from about 4.4 km below the NW cell corner to about 30 km below it |
| Vinh (E) | **yes**, small: a flap of sea with Hòn Mát and Hòn Truon crosses the east frame, which is broken for about 3 km | about **4 km wide (to the scan edge) x 3 km tall**, about 12 km2 |
| Quan-Ba (E) | **no**: a plain frame with its corner labels (587K.5 / 1700K, 1650K) at the cell corner; the finder's left edge was the fault | none |
| the other 23 | none seen (plain frames; Phnom Leach, Poste du Lac, Luân Châu are plain wide frames) | none |
Limits: overview size (a step under about 1 km would not show); nothing outside these 26 sheets was looked at.
**Proposed mask for Vang Vieng (W), not applied in C3** (full-scan pixels, eyeballed from the overview, each step corner needs a click): NW cell corner (1,463, 617) -> NE (5,868, 635) -> SE (5,848, 6,550) -> SW (1,437, 6,533) -> up the left edge to about (1,437, 4,100) -> out to about (230, 4,100) -> up to about (230, 1,070) -> in to about (1,463, 1,070). The control points would then need the left strip's ground from the print (the strip's west edge is a printed value, not a scan scale). For Vinh (E) the step is a notch of about 470 x 350 px (4 x 3 km at 8.5 m per px) at the east edge.

#### Cause of the two unexplained joins (`causes.json`)
Both pairs are standard cells whose **exact grid corners are the same point** (Haut-Donnaï (E) SE and Dalat (W) SW at (925, 400) km; Tang Phloch (W) SE and Trapeang Kraleng (E) NW at (512.5, 400) km, apart 0.0 m). In the live files, each sheet's control point at that corner sits off its exact grid corner:
Haut-Donnaï (E) 3.9 m, Dalat (W) 9.8, Tang Phloch (W) 19.0, Trapeang Kraleng (E) 10.4. Cause: the live ground coordinates are the **least-squares first-order image of the found corners** (a parallelogram fitted to a frame that is not one: fourth-corner miss 1.8, 4.6, 5.4, 4.9 px found)
and then whole-pixel rounding. Two such offsets in different directions make a gap of 10.1 and 9.6 m; C2 and C2r kept them, and exposed them once both corners were put on one printed point (27 and 23 m). C3 removes them (gap 0 by construction at these corners).
Of the 6 round 2 fails, the other four are not of this kind: Lai Châu (W)/Luân Châu (exact corners 74.1 m apart, Luân Châu's west edge 399.926 against 400.000), Chong Kal (E)/(W) (exact corners 32.0 m apart: north edges 709.955 and 709.987) and Bi-Nhi (W)/Thât Khê (E) (the held sheet).

#### 2nd edition, live / C2r / C3 / C3v
| | live | C2r (round 2) | C3 (347 built, Bi-Nhi (W) live) | C3v (348, Bi-Nhi (W) built) |
|---|---|---|---|---|
| Fourth-corner miss, px median / p90 / max | 1.0 / 1.1 / 1.4 | 5.4 / 11.1 / 23.6 | 5.4 / 11.0 / 23.6 | 5.4 / 11.1 / 23.6 |
| Blind corner clicks, round 2 (n 77), px median / p90 / max | 1.75 / 3.52 / 10.2 | rise -0.59 / -1.02 | 1.05 / 2.27 / 13.5 | 1.05 / 2.27 / 13.5 |
| Blind corner clicks, round 1 (n 78, development) | 1.88 / 3.32 / 4.9 | | 1.11 / 2.38 / 3.2 | same |
| Ground `blind-561` (80 points), m median / p90 | 209.3 / 1,061 | rise -2.2 / -0.7 | 209.1 / 1,058 (rise -0.2 / -2.8) | same |
| Ground OSM round 1 (41) / round 2 (18), median rise | | -5.5 / -1.2 | -8.9 / +0.6 | same |
| Ground pooled blind + OSM (139), median / p90 | 184.8 / 985 | rise -4.6 / +0.2 | 180.2 / 987 (rise -4.6 / +1.7) | same |
| Ground hand points (not blind, 126), median | 223.0 | | 222.9 | same |
| Corner-pair gap, 1,672 pairs, m median / p90 / max | 17.8 / 33.7 / 57.1 | 9.4 / 16.9 / 73.0 | **0.0 / 0.0 / 74.1** (integer pixels: 4.4 / 7.7 / 75.4) | 0.0 / 0.0 / 74.1 |
| Side-point gap, 1,656 points | 7.0 / 15.4 / 29.4 | 5.3 / 9.7 / 27.5 | 2.5 / 4.4 / 27.0 (integer pixels: 4.4 / 7.7 / 27.7) | 2.5 / 4.4 / 25.8 |

Marks (thresholds unchanged; live is the baseline, so it has no mark):
| Mark | C2r | C3 | C3v |
|---|---|---|---|
| (a1) ground clicks, median <= +10 m, p90 <= +20 m, no sheet +50 m | pass | **pass** (largest median rise +0.6 m on OSM round 2; worst sheet +6.6 m) | pass (same files, one more sheet) |
| (a2) blind corner clicks, round 2, median <= +0.5 px, p90 <= +1.0 px | pass (-0.59 / -1.02) | **pass** (-0.71 / -1.24; round 1: -0.76 / -0.94) | pass |
| (b) joins improve at median and p90 | pass | **pass**, but the corner-pair fall is **circular** (0.0 by construction); side points 7.0 / 15.4 -> 2.5 / 4.4 | pass |
| (c) no join worse by over 20 m | FAIL: 6 pairs, worst +28.0 | **FAIL: 4 corner pairs, worst +33.8 m**; 0 side points | **FAIL: 2 corner pairs, worst +22.0 m**; 0 side points |
| (d) frame sanity, no sheet held | FAIL: Bi-Nhi (W) held | **FAIL** (strictly): Bi-Nhi (W) not square by 0.0103 (limit 0.01), left live | the sheet is built, so no sheet is held, but it **fails the old limit** and stays a fail of (d) |

The four C3 pairs over 20 m: Bi-Nhi (W) / Thât Khê (E), two pairs (19.8 -> 42.6 and 14.2 -> 47.9 m; the left-live sheet next to a moved neighbour; both gone in C3v); Chong Kal (E) / (W) (10.0 -> 32.0 m) and Lai Châu (W) / Luân Châu (52.5 -> 74.1 m), both because the
two sheets' exact grid corners differ (north edges 709.955 against 709.987; west edge 399.926 against 400.000): an edge sized from the scan, not from a print. **A fixed pass mark is not waived; the fail of (c) stands, and its cause is the unprinted long-frame edges.**
Which marks are circular, as written in the rule: the corner-pair gap and its (b) fall; (a2) repeats C2r by construction. Not circular and passing: (a1) ground clicks, the side points.
Effect of Bi-Nhi (W) (C3 against C3v): its four confirmed corners make the sheet out of square by 0.0103. Leaving it live next to a moved neighbour (C3) leaves two corner pairs over 20 m; building it (C3v) removes them, and no ground or click check changes by more than rounding. The effect is only on its own joins, and the print itself is out of square.
Integer pixels (the live format): corner-pair gap 4.4 / 7.7 m, side points 4.4 / 7.7 m, still better than live on both; four corner pairs over 20 m as in the decimal C3. So whole-pixel rounding costs about 4 m median, and the rest of the gain is the exact corner.

#### 1st edition (no rebuild). Stung-Treng (W) top side / Khong (W) bottom side
The join that fails under the old side finder (side points at 1/2 and 3/4: 6.5 -> 28.0, 19.5 -> 45.2 m). Corners Tuệ has **not** looked at (round 1 audit, round 2): **Stung-Treng (W) NW and NE** (no answer in either sitting; the frozen v2 finder refuses both), and **Khong (W) SE** (v2 answers, no sitting).
Khong (W) SW was looked at in round 2 (n, a click). Br is unchanged.

#### Ledger rows that would change (not edited)
2nd edition "Published, on hand points": 223.0 -> 222.9 m (126 points, 35 sheets) under C3. `ledger2` (the blind_561 own score: 201 m, 223 m, 565 -> 210 m) was not rerun for C3. New rows would be needed for the fourth-corner miss, the join gaps, and the corner-click distances (as in round 1).

#### Apply command (a dry run; **not run**, it needs the service key; an apply needs Tuệ's yes)
From the main checkout root, after copying `work/indochine-100k/four-corner-round3/c2/ready/` (347 files; Bi-Nhi (W) stays live), with the read-only guard as for the 5 Dec publish:

    node --env-file=.env --import ~/Work/Projects/vma-indochine/scripts/indochine100k/guard_readonly_561.mjs \
      scripts/georef_write.mjs --replace-public --origin script --method catalogue+calibration \
      --method-ref scripts/indochine100k/four_corner_round3.py@<sha> \
      --datum "Bonne grid as printed (Clarke 1880 IGN, lat_1 17.1, lon_0 105.8372291667), shared shift 514 m E, -27 m N; frame corners on the exact grid corners" \
      ~/Work/Projects/vma-indochine/work/indochine-100k/four-corner-round3/c2/ready/*.json

(no `--apply`, no `VMA_ALLOW_WRITES`; the apply is the same with `VMA_ALLOW_WRITES=1` and `--apply`, only with Tuệ's yes.)

#### Doubts
- (c) and (d) fail for C3 as for C2r; C3 does not turn them into passes. (c) fails for three causes the sitting and the build cannot fix: the unprinted long-frame edges (2 joins) and the confirmed out-of-square sheet (2 pairs, gone in C3v).
- The 0.0 m corner-pair median is circular: it shows the construction works, not that the joins are right. The honest gain is in the side points (2.5 m median) and in the blind clicks and ground checks not getting worse.
- The ground checks are hundreds of metres from other causes (datum, grid), so (a1) is a "not worse" check, not evidence of gain. The sets are small (80, 41, 18 points).
- The printed reads were by an AI, not blind-tested; the 8 reads agree exactly with values the placement already used, so they test the reader on 8 edges and say nothing about the 16 unprinted ones.
- The step survey is from overviews only; the proposed Vang Vieng (W) polygon is eyeballed.
- C3 keeps one shared shift (514, -27) for all 347 sheets: the corners are exact on the grid, the grid is not exact on the ground (hundreds of metres, see the ground checks).

## Round 4 (C4): half-kilometre edges and Bi-Nhi (W) (written 10 December 2026, before any tick was measured or C4 file built)
Asked and agreed by Tuệ on 10 December. Two changes to C3, nothing else:
1. **Edges.** The 16 outer edges with no printed kilometre value take the nearest 0.5 km. The idea came from seeing round 3's values, so it is not a prediction. Of the 16, two were already exact
   by an earlier rule (Qui Nhon (E), Kompong Som (W)); the other 14 were measured from the scan, so only 14 carry evidence.
2. **Bi-Nhi (W)** is built from the four corners Tuệ confirmed, as a named exception to the 0.01 squareness limit (0.0103). Mark (d) is still reported against the old limit.

**Tick check on the edges.** On the two sides that run towards the outer edge, find each printed 0.1-grade tick (`tick_edges_561.tick_x`, its settings unchanged, transposed for latitude); turn each tick into km
through the Bonne grid (no shift); fit km = k x pixel + b from the ticks alone; read off the outer corner and, as a control, the inner corner, whose km is known.
- A side counts with 3 or more ticks and no residual over 5 px, and only if its control corner comes out within 125 m of its known value.
- The edge value is the mean of the sides that count. **Confirmed:** within 125 m of the rounded value (a quarter of the step). **Contradicted:** further than that; the edge then stays as published and is listed.
  **Not checked:** no side counts; the edge is rounded and flagged.
- If more than 3 of the 16 are contradicted, the rounding is dropped for all.
- This finder failed its own pair test on 4 December (76.8% against 80%), so it is a check that can contradict, not a measurement to publish. No label is read: a tick is taken for the nearest 0.1 grade (about 10 km), which the published frame already fixes.

**Marks (a) to (d):** unchanged, same scorers, all reported. Corner joins stay circular. If (c) passes, that is after three repairs made on seen failures, and the text must say so.

### Round 4 result (10 December 2026)
**Ticks:** 14 of 16 edges confirmed, 1 contradicted (Thanh Hoa (E) E: ticks 713.128 against 713.0, 3 m over the 125 m limit; left as published, 713.099), 1 not checked (Phan Rang (W) S: rounded to 345.5, flagged).
**Marks, C4 with Bi-Nhi (W) built (348 sheets):** (a1) pass, (a2) pass (-0.71 / -1.24 px), (b) pass, (c) **pass**: no join worse by over 20 m; side points 7.0 / 15.4 -> 2.5 / 4.3 m, largest 5.9 m, worst rise 3.7 m.
Corner pairs 0.0 m by construction. (d) strictly still a fail: Bi-Nhi (W) is over the old limit and is built as the named exception.
Ground error, blind-561: 209.3 -> 209.1 m median. (c) passes only after three repairs made on failures we had seen, so it shows the files are consistent, not that a fresh test was passed.
