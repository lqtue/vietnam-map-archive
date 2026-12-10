# 1st edition (series 325): corner fix candidate from Tuệ's look sitting

Written 9 December 2026, before any candidate is built. Code: `scripts/indochine100k/corner_fix_325.py` (build, join check,
independent check, figure). **Candidate only.** Nothing is written to Allmaps, Supabase, R2 or the site; the files stay under
`work/indochine-100k/corner-fix-325/` (git-ignored). Applying them needs Tuệ's yes and a fresh live read first.
Background: `docs/research/corner-audit-325.md` (the true corner, the audit), `docs/research/side-finder-325.md` (the finder,
the look page).

## Input

- The look sitting: `work/indochine-100k/corner-audit-325/yn-union/` (`items.json`, `answers.json`, `plants.json`). 229 items:
  208 real corners on 107 sheets, 21 plants. Valid: 21 of 21 plants caught `n`, 0 accepted (`score.json`).
- The live snapshot: `work/indochine-100k/first-325/live-after-write-2026-12-07.json` (218 annotated sheets, 872 corners; 25 control
  points per sheet, thin-plate spline, mask = the four frame corners NW, NE, SE, SW). It is the state written on 7 December.

## The rule

**Corrected corner** of a (sheet, corner), non-plant items only (plants are never used):

| Answer | Corrected corner |
|---|---|
| `y` | the point shown (the finder's corner; for a few items the audit's or the live corner, as drawn: `shown_full`) |
| `n` with a click | Tuệ's click: `(x0 + x, y0 + y)` full-resolution px |
| `s`, no answer, `n` without a click, or no item | keep the live corner |

A corrected corner within **3 px** of the live corner is not applied: 3 px is the noise of a hand click on a half-size picture, and a
move below it only swaps one noisy point for another. The corner stays live. (This is the only addition to the rule given.)

**Candidate annotation.** For every sheet with at least one applied corner. Same format as live (`scripts/lib/georef_annotation.py`:
5 x 5 control points, `thinPlateSpline`, integer px, mask = the four corners, same IIIF source and size):
1. The 25 ground positions (lon, lat) are unchanged: they are the grid-cell positions, and a map corner belongs on the grid corner.
2. Each control point's pixel moves by the bilinear blend (over the 5 x 5 grid, `u = i/4`, `v = j/4`) of the four corner moves
   (corrected minus live corner; 0 for a corner not applied). A corner control point lands exactly on its corrected corner; edge
   points stay on the straight corrected edge; the inside keeps the live (graticule-fitted) shape.
3. The mask polygon takes the corrected corners, clipped to the scan.

Sheets with no applied corner are not rebuilt (the live file stays).

**Checks on each rebuilt sheet (any fail: the sheet goes to `held/`, not `ready/`):**
- The mask lies no more than 25 px outside the scan (the 7 December writer's own hold rule).
- Each side of the corrected frame is within 2.5% of the live side's length.
- Opposite sides are parallel within 0.01 in slope and adjacent sides square within 0.01 (live frames are printed rectangles; the
  side finder used 0.006 for its own fits, and a click is good to ~0.001 of a side).
- No corner moves more than 100 px from live (larger would need a second look).
- Every control point stays inside the scan, and the spline fit has no fold: the warp maps the 25 points back to their
  lon/lat within 1 m, and the four mask corners map to the grid corners within 1 m (rounding).

## Join check (all 218 sheets)

Pairs of corners of two sheets on one ground point (the control points within 50 m: as in the audit, `seam_pairs`). A four-way
junction gives six pairs. Per corner, a **best-known corner** `T`: Tuệ's corner where he gave one (`y` or `n` with a click, at any distance, also under 3 px), else the side
finder's corner where it answered, else the audit's, else live (`s` counts as no answer). The error of an annotation at a corner is the ground vector (east, north in m, using the
sheet's own m/px; up = north, right = east) from its corner (live or new) to `T`.
**Gap** of a pair = length of (error at a) minus (error at b). Reported before (live) and after (candidate), for every pair, and per
neighbouring sheet pair as the larger of its two shared corners.
- The figures are comparable with the audit's (median 42 m, p90 144 m on 559 pairs): same pairs, but `T` now holds Tuệ's answers.
- **After is not independent.** Where both corners of a pair were answered by Tuệ and applied, after = 0 by construction (both sit on one
  grid corner). So the "after" is split in two: pairs with both corners applied (zero by construction; shows what the fix closes) and
  pairs where at most one is applied (not zero by construction; here the candidate can make a seam worse).

**Pass:** (a) the median and the 90th percentile of the gap, over all pairs, both fall; (b) **no pair gets worse by more than 20 m**
(after minus before); every pair that gets worse by any amount is listed; (c) every rebuilt sheet passes the checks above, and the
number held is reported (held sheets do not go in `ready/`).

## Independent check

The ground-check clicks of the 7 December test (`work/indochine-100k/first-325/points.json`: Tuệ's blind clicks of ground features on
modern imagery, 63 points on 24 sheets, made before the corners were looked at and not used to place or move any corner). At each
click's picture pixel, the ground distance between the annotation's position and the click, for the live file (the 7 December state,
shift included) and for the candidate. Only sheets that are rebuilt. Report: the number of sheets and points, median and 90th
percentile for live and for candidate, and per sheet the change in median. **Pass:** the median over those points does not rise by more
than 20 m, and no sheet's median rises by more than 100 m. If fewer than 10 points fall on rebuilt sheets this is description only: it
cannot confirm the fix. Control points are near the grid corners, edges and inside the sheet; a corner move of tens of px reaches a
click point only through the blend, so a change of tens of m at the points is expected, not a large one. The earlier km-read and
tick checks read printed numbers, not positions, and do not apply; the corner clicks of `place-61-325` are what the live corners
came from, so they are not independent.

## Not in this task

Any write to Allmaps, Supabase, R2 or the site; a fresh live read; Tuệ's look at the result; the unlooked corners (the 245 corners the
finders refuse and the many sides that stayed unviewed); an edit of the paper.

## Result

Run 9 December 2026 (`corner_fix_325.py build`, `join`, `ground`, `figure`). Files (git-ignored): `work/indochine-100k/corner-fix-325/`
(`ready/<id>.json` x 73, `held/` empty, `build.json`, `join.json`, `ground.json`, `before-after.png`).

**What was built.** Of the 208 real corners looked at, 203 had a usable answer (132 `y`, 71 `n` with a click, 5 `s`). 153 of them
move more than 3 px and are applied; 50 are under the noise floor and stay live. **73 sheets are rebuilt** (105 sheets had an answer;
the 3 px floor leaves 73 with a corner to move). Corner moves: median 9.0 px (76 m), 90th percentile 18.6 px, largest 39.9 px (Hai -Phong (E)
NE, 339 m); 119 over 6 px, 15 over 20 px. **0 held, 73 ready**: every sheet passes the mask, side-length, parallel/square, 100 px, control-point
and fold checks. Pa -Kha (E) NE: the finder's cross was 84 px off; Tuệ's click is 6 px from the live corner, so the applied move is 6 px, on the
crossing of the map's own edge lines (see the figure).

**Join check (844 corner pairs on 552 neighbouring sheet pairs).**

| Gap at a shared corner, m | before | after |
|---|---|---|
| All 844 pairs: median / p90 / max | 32.6 / 112.7 / 356.5 | 18.5 / 43.9 / 81.5 |
| Over 50 / 100 / 200 m | 285 / 114 / 24 | 46 / 0 / 0 |
| 552 sheet pairs (larger of the shared corners): median / p90 / max | 39.2 / 136.3 / 356.5 | 22.4 / 47.8 / 81.5 |
| 52 pairs with both corners applied: median / p90 | 114 / 228 | 0 / 0 (by construction) |
| 251 pairs with one corner applied: median / p90 / max | 80 / 175 / 357 | 14.5 / 36 / 49 |
| 541 pairs with no corner applied: median / p90 | 21.3 / 47 | unchanged |

The "before" here is not the audit's 42 / 144 m: `T` now holds Tuệ's answers and the 's' corners are left at live (below), and it covers all 844
pairs. The "after" is zero only for the 52 pairs where both corners were applied. For the 541 untouched pairs `T` is the finder's unreviewed
reading (a median 2.4 px off live), so their 21 m is the finder's own scatter, not a seam known to exist. Worst 15 after (all unchanged
pairs, none touched by a fix): 61-82 m, led by Mu-Gia (W) SW / Pak-Hin-Boun (E) SE 82 m, Thakhek NE / Mu-Gia (W) SW 73, Hanoi (W) SE / Hanoi
(E) SW 72, Kompong-Cham (W) NE / Krau-Chmar (W) SE 71 (full list in `join.json`).

**Joins that get worse.** 14 corner pairs, by up to 38 m; **3 by more than 20 m**, so **pass rule (b) fails**: Lao-Kay (E) NE / Pa -Kha (E) SE
10.6 -> 48.5 m; Luc-An-Chau (W) SW / Yên-Bay (W) NW 21.6 -> 45.9; Lai-Châu (W) NE / Lai-Châu (E) NW 16.3 -> 38.8. In each, Tuệ moved one side
by 6-8 px, and the neighbour is a corner nobody looked at (the finder moved it under 6 px, so it was not on the page) whose finder reading sits
4-6 px the other way. The two are now 40-50 m apart: within a click's noise, but not closed. Two sheet pairs get worse by more than 20 m. The
fix: look at those neighbours, or accept the finder's small moves on corners next to an applied one.

**Independent check (7 December ground-check clicks, 25 points on 10 rebuilt sheets).** Median error 197 m (live) -> 186 m (candidate);
90th percentile 539 -> 544 m. Per sheet, change in median: Pho Bình Gia (W) 252 -> 66 m (three points, -91, -222, -186), Van - Yên (W)
409 -> 456 (+47; points +47, -97, +63), Mahaxay (W) 115 -> 144 (+29), the other seven within 25 m. **Pass** by the rule (median rise at most
20 m: it falls 11 m; worst sheet rise at most 100 m: +47 m). Weak: 25 points, 10 sheets, errors of hundreds of metres from other causes,
and a point moves by a blend of corner moves, not by one: it neither confirms nor refutes the fix beyond "not worse", except on Pho Bình Gia (W).

### Departures from the rule
- **`s` corners use the live corner as the best-known corner `T`** (the rule said they count as no answer, falling back to the finder's reading).
  Changed after the first join run: the 5 `s` corners (Pa -Kha (E) NW 75 px, Pha-Lane (W) NW 73 px and NE 62 px among them) had finder readings
  60-80 px from live that were the very ones Tuệ could not confirm, and one such finder reading (Pa -Kha (E) NE, 84 px) was wrong. With the
  finder's value as `T` they made seams of 470-640 m that no one believes. Not applied to any sheet; it changes only the join numbers.
- 73 sheets, not about 100: the 3 px floor (in the rule) leaves 73 of the 105 sheets with an answer.
- Fold check: the rule's "no fold" is done as the warp's local direction (east rises along x, north falls along y) on a 9 x 9 grid in the mask.
- Not looked at: the 245 corners both finders refuse and the unlooked small moves; those stay live.

### The write that would apply it (not run)
After a fresh live read (the snapshot is the 7 December state), a dry run, and Tuệ's yes; from the repo root:

    node --env-file=.env scripts/georef_write.mjs --origin script --method printed-corners --replace-public \
      --method-ref corner_fix_325.py@<sha> work/indochine-100k/corner-fix-325/ready/*.json        # dry run: no --apply
    ... the same with --apply added

The 7 December write used `--origin script --method printed-corners --replace-public` (`dryrun-325/write-*.log`); whether it also passed
`--datum` is not recorded in the logs and must be checked first. Rollback: the 73 annotations of `first-325/live-after-write-2026-12-07.json`.

## Note, 10 December 2026: the printed frame is not an exact rectangle on the scan (Tuệ's point)
Checked on the saved corners, nothing changed live. "Fourth-corner miss" = |NW + SE - NE - SW|: lay three corners, how far the fourth is off.
- Live frames are exact parallelograms in both editions (miss 1 px, rounding): the placement was a first-order fit.
- Found corners are not: miss 5.4 px median in the 2nd edition (348 sheets), 5.1 px in the 1st (115 sheets with four side-finder corners). Off square by 0.06 and 0.04 degrees median. No steady sign, so not a projection effect
  (the sheets are rectangles on the Bonne kilometre grid); print, paper or scan. The three causes are not separated here.
- Sides are close to straight: 367 sides of the 1st edition leave a straight line by 1.3 px peak to peak (median), 2.7 px (p90).
- Cost, 2nd edition: live corner to found corner 12 m median, 25 m p90; at shared corners 14 m median, 27 m p90, 54 m max (1,163 pairs).
  This is in the found corners' own error as well; it is not an independent measure.
- The 1st-edition candidate moves each corner on its own (bilinear over the 25 points), so it already keeps a skewed frame.
