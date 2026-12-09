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
(to be filled)
