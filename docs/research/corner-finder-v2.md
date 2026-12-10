# Frame-corner finder v2: measure the middle of the map's own frame line

Written 9 December 2026, before any v2 score. Local only: nothing is written to Allmaps, Supabase or the site, nothing is pushed.
Code (new, the frozen side finder is not changed): `scripts/indochine100k/corner_finder_v2.py`. Page: `scripts/indochine100k/corner_yn_v2.py`.
Starting point: `docs/research/side-finder-325.md` (whole-side finder for the 1st edition of the 1:100k) and its yes/no answers.

## Why

Tuệ wants accuracy and, above all, consistency at the edge. The side finder, read by Tuệ on 198 of its corners
(`work/indochine-100k/corner-audit-325/yn-union/`): 123 of 193 answered corners right (y), 70 wrong (n); of the 70, 9 are big misses (the wrong
line, 12 to 84 px) and 61 are small fixes with a median of 2.9 px, scattered in every direction (no steady bias). Two faults are mixed in that:
(1) the **line choice** (which of several parallel lines is the map's edge) and (2) the **centre measurement** (where the middle of that line is).
A small fix is fault 2. It is noise, not a shift, so it cannot be cancelled by a constant. The side finder takes a darkness-weighted centroid over
7 px, which a neighbouring line, a wash edge or a label pulls sideways by a few px. v2 attacks fault 2 and adds an honest per-corner
uncertainty and refusal; it keeps the proven line-choice logic of the side finder (fault 1) unchanged and does not claim to fix it.

## The true corner (unchanged)
The crossing of the **centres** of the map's own edge lines: the innermost line of the frame group (the neat line, where the map's colour
stops). Not a grid line running on into the margin, not an outer border line.

## Method

All lengths in px of the full-resolution scan. Parameters are `P2` and `C25` in the script; set on the development data, frozen by a commit before
the fresh test is fetched.

**Finding on the development data (9 Dec, after the first commit of this file):** a frame side is not one straight line. Fitting one line over a whole
side and extending it to the corner (what the side finder does, and what the first version of this rule said) misses the corner by a median of
3 px, because the printed frame wanders a few px along a side. Lines fitted only on the 40 to 280 px next to a corner put the same corners within
about 1 px of Tuệ's clicks. So v2 measures each corner from the lines **near that corner**, not from the whole side.

**0. A prior for each side** (a line position good to about 15 px; the finder needs one to know where to look).
- 1st edition: the live mask side (as in the side finder).
- Series with no mask (the 1:25,000): one overview of the sheet at 1/4 scale (one crop, R2 tiles); each side's outermost long dark rule (the thick
  outer border: a row or column dark over 60% of the middle 60% of the sheet) is found, and the prior is put 84 px inside it (on the 16 checked sheets the
  neat line lies 84 px (+-3) inside it). A side with no such rule (the cut edge of a half-sheet) takes the opposite side's prior + the frame size
  (2210 x 2925 px; the 16 sheets: 2197 to 2225 and 2920 to 2932). A sheet with neither of two opposite sides found is refused.
  Whole-side strips are then fetched at full resolution, 260 px across, centred on the prior (4 per sheet).

**1. Pick the line** (inherited from the side finder, same functions and values: cross-profiles every 10 px, peaks, lines that run along the side
in at least 3 pieces, map just inside and none just outside, innermost line of the frame group within 22 px). Output per side: a rough line good to
about 2 px at the middle of the side. A side with no eligible line is refused (blank ground or sea along the whole side), as before; no answer is
inferred from the opposite side. **v2 does not change the line choice; its errors where the wrong line is picked (the 12 to 84 px misses of the side finder)
remain.**

**2. Measure the line near each corner (new).** The rough corner is where the two picked side lines cross. For each of its two sides, in the window
40 to 280 px from that corner along the side: profiles every 4 px along (each averaged over 8 px along). The centre of each profile is found by fitting
`dark(x) = b0 + b1 x + A exp(-(x - mu)^2 / (2 s^2))` (a bump on a sloping background) by least squares on a grid of widths and centres, then a parabola
through the error curve for a fraction of a pixel. Pass A: window +-10 px, the line within 6 px of the rough line, robust line with a 1 px tolerance.
Pass B: window +-7 px centred on pass A's line, centre within 2.5 px of it, robust line with a 0.6 px tolerance. A profile is dropped when the bump's height
A is under 8 darkness units, when the residual is over 40% of A (pass A: 60%; a neighbouring line often sits in the window), or when the width or centre sits on its bound. The line width is `2.355 s`.

**2b. A double line (new).** Where the map's frame is drawn as two lines a few px apart, the side finder takes the outer one. After pass A, v2 looks 3 to
11 px further inside, one px step at a time, for another straight line that is present in at least 60% of the window's profiles (and passes the same
residual limit); the innermost such line is taken as the map's edge, repeating from the new line, 12 px in all at most. On the development data this
fixed every wrong-line corner of the 1:25,000 (five of five: all 7 to 10 px) and 4 of the 1st edition's 14 to 15 px misses, and with a 3 to 18 px reach it
spoiled 9 corners Tuệ had accepted (inner lines 14 to 18 px away that are not the edge); the reach was cut to 11 px for that reason. Not a general rule for
frames: it is the 1:25,000's frame (a thin neat line with another 8 to 10 px outside it).

**2c. Prior fallback (1:25,000 only).** A side that the pick refuses ("no line has map inside and none outside": the graticule band beside the neat line
carries ink), but whose prior came from a detected outer rule (good to +-3 px), is measured around the prior with the same two passes (pass A reaches 6 px).
A side whose prior was derived from the opposite side (cut edge, +-15 px) is not.

**3. Robust line.** RANSAC (fixed seed) then Huber re-weighted least squares on the inliers; residual scale = 1.4826 x MAD of the inlier residuals.

**4. Corner and its uncertainty.** The corner is the crossing of the two local lines. Standard error of each line at the corner: residual scale x
sqrt(1/n_eff + (t_c - mean t)^2 / Sxx), n_eff = n inliers / 2; the corner's is the two in quadrature. This is the measurement's own noise only; on the development
data it is about 0.1 px while the distance to Tuệ's points is about 1 px, so it **understates** the real error (the frame's own wander, the click's noise) and is
reported, not relied on. A split-half corner (the samples cut into alternate 60 px blocks, two fits, two corners) gives a model-free consistency read; its
distance is reported and used as a refusal.

**Refusals.** A side near a corner is refused when: the pick stage refuses (and no prior fallback applies); fewer than 20 samples are kept; fewer than half of the window's profiles are on
the line; the samples reach over less than 60% of the window; the residual scale is above 0.7 px; or the width is not between 1 and 9 px. (A limit on
how much the width varies was tried and dropped: on the development set it refused 20 corners and did not predict error.) A corner is refused when either side is,
when its local tilt differs from the picked side's by more than 0.01, when its standard error is above 1.0 px, when its split-half distance is above 2 px,
when the picked sides are not parallel (opposite) or not square (adjacent) within 0.006, or (1st edition) when it is more than 90 px from the live corner.

## Development results (9 December; NOT a test: v2's parameters were set on these corners)

Final parameters as committed in the freeze commit. Distances in px of the full-resolution scan; truth as described below.

| | 1st edition (Tuệ's y/n on the side finder's corners) | 1:25,000 (16 sheets, Tuệ's yes / clicks) |
|---|---|---|
| v2 corners answered | 188 of 203 (93%) | 57 of 64 (89%) |
| v2 vs Tuệ's click, `n` corners | 66 of 71 answered: median **0.99**, p90 3.3, none above 3 px: 58, above 6 px: 5 | (clicked corners, 20): median 1.00, p90 1.4, max 1.6 |
| side finder vs the same `n` corners | median **3.01**, p90 5.9, above 6 px: 7 | not run |
| v2 vs an accepted `y` point (side finder's own) | 122: median 0.97, p90 1.95, above 3 px: 4, above 6 px: 2 | (proposals answered yes, 37): median 0.65, max 1.8 |
| v2 split-half distance (consistency) | median 0.34, p90 0.73, max 1.6 | median 0.13, p90 0.30, max 0.52 |
| v2 reported standard error | median 0.09 px (understates the real error, see Method 4) | median 0.05 px |

The 5 misses above 6 px on the 1st edition's `n` corners are the wrong line (12 to 84 px): the pick stage is the side finder's, unchanged. The side finder's 3 px
median against Tuệ's clicks became about 1 px once the line was measured near the corner. 1 px is also about what a click at 4x is good for, so v2 is at the
truth's own noise: a second, finer truth would be needed to say more.

## Development data (this is NOT a blind test)

- **1st edition, 105 sheets of cached strips** (`work/indochine-100k/side-strips-325/`, and the corner windows of the audit). Tuệ's yes/no answers on the
  side finder's corners: 198 corners shown (+ 10 shown from the audit finder), 21 plants, 5 `s`. `y` means the cross was on the centre, so the truth for a `y`
  corner is the shown point (the side finder's own, good to what a person sees at 4x, about 1 to 2 px). `n` plus a click means the truth is the click
  (71 corners). Tuệ saw these before v2 was written, the side finder's points were the crosses shown, and v2's parameters are set on them. So: the `y` corners
  score the side finder at zero by construction, and the honest comparison is on the `n` corners (truth independent of the side finder) plus how far v2 moves
  from an accepted `y` point. These 203 corners are also a selected set (corners where the side finder moved the live corner a lot or disagreed with the audit
  finder or sat on a large seam), harder than average. Plants and `s` answers are left out. No number from this set is a test result.
- **1:25,000, 16 sheets** (`work/indochine-25k/frames-checked.json`): corners found by the v3 proposer and answered yes or clicked by Tuệ
  on 480 px windows (64 corners, 19 clicked). Used to check that the whole pipeline (prior, strips, pick, measure) works on a second series. Seen,
  so also development, not a test. These 16 sheets are left out of the fresh draw.

## Fresh test (blind in the sense that nothing was tuned on it)

**Series:** the Indochine 1:25,000 (Tonkin and Thanh Hoa half-sheets, 143 public rows in `work/indochine-25k/catalogue.json`, none live). It has no
mask and Tuệ's corner answers exist only for the 16 development sheets above. The 1:100k 2nd edition and the 1st edition both have Tuệ's labels.
L7014 has its own finder and a fresh sitting pending (port 8819), so it is left alone.

**Draw:** 30 sheets, `random.Random(20261209).sample(...)` from the catalogue sorted by id, after removing the 16 development sheets. The list is
committed (`work/indochine-25k/corner-v2/draw.json`) before any fetch. A sheet whose tiles are not all on R2 is skipped and the next in the same
shuffled order is taken; skips are reported.

**Fetch:** R2 tile host only (`VMA_TILES_R2=1`), never the iiif Worker. Per sheet: 1 overview crop (1/4 scale) + 4 whole-side strips at full
resolution = 5 crops; 30 sheets = 150 crops (the 16 development sheets another 80). The look-page windows are cut from these strips: no further fetch. Cached once, never refetched. Cap about 500 crops; tile requests
are counted and reported.

**Run:** v2 frozen (parameters committed), run once on all 120 corners; the answered corners (and none of the refused) go to Tuệ's page.

**The page** (`corner_yn_v2.py`, port 8825; smoke-tested on 8899 and stopped): 4x zoom of a 200 px window cut off-centre, a long red cross (arms
+-250 px in the 800 px view) on v2's corner; keys y (cross is on the centre of the crossing of the map's own edge lines) / n then click the right
spot + Enter / s can't tell / z undo; time per item in ms. About 10% planted crosses 6 to 15 px off, each inserted 8 to 40 places after
its source item. An accepted plant (`y`) **voids the sitting**: no result.

**Pass marks (fixed now; computed on the corners v2 answers, a refused corner is not scored but counts against coverage):**
1. **Coverage:** at least 80% of the 120 corners answered.
2. **Right as seen:** at least 85% of the answered corners shown to Tuệ marked `y` (y / (y + n + s); `s` counts as not right).
3. **Median:** the median of |v2 - Tuệ's point| at most 1.5 px (`y` = 0, `n` = distance to the click; `s` answers are not scored here, and are reported).
4. **No big miss:** no answered corner more than 6 px from Tuệ's point (a click).
5. **Consistency without Tuệ:** over the answered corners, the split-half distance median at most 1.0 px and none above 3 px (the refusal limit is 2 px, so the
   last part holds by construction; the number refused for it is reported).
6. **Plants:** none accepted.
All six must pass. A fail is reported as a fail; nothing is changed after the read and re-scored on the same corners (a change makes version 3, tested
on another fresh draw). Tuệ's clicks are good to 1 to 2 px at 4x, so mark 3 sits near the truth's own noise; a miss there may say as much about the
clicks, and it is reported as a fail all the same.

**Cost estimate for the page:** y about 1.4 s, a click about 9 s (audit page timings); with 100 answered corners + 10 plants and 15% `n`: about 6 to 9 minutes.

## Fresh test: run and page (9 December; Tuệ's sitting not done)

**Fetch (R2 tile host only, no Worker call):** development sheets 78 crops (16 overviews + 62 strips), 1,634 tile requests; fresh sheets 140 crops
(30 overviews + 110 strips; 10 sheets lacked a vertical outer rule, so some sides were not fetched), 2,977 tile requests; 218 crops in all (cap 500). No
reserve sheet was needed: every drawn sheet answered its overview. Three fetch processes ran side by side (each sheet once, cached).

**Run (once, frozen finder, `corner_finder_v2.py run25`; `work/indochine-25k/corner-v2/run-test.json`):** 30 sheets, 120 corners, **92 answered (77%)**, 28 refused.
**Mark 1 (coverage at least 80%) fails** before Tuệ looks. Refusals: 20 corners on 5 sheets where the coarse stage found no outer rule on the left or right
(4 sheets of 1905 to 1927 where the thick vertical border was not detected, and `quat-lam-e`, a double-resolution scan of 5,446 x 7,808 px for which the
frame-size constants do not hold); 4 `no line has map inside and none outside` (not rescued by the prior fallback); 2 `no line seen in 3 pieces`;
1 line missing along the window; 1 with too few samples. Split-half distance over the 92 answered: median 0.14 px, p90 0.29, max 0.75 (mark 5's number: would pass).
Reported standard error median 0.05 px.

**Page:** `corner_yn_v2.py draw` made `yn/items.json` and `plants.json` (git-tracked; crops are cut from the cached strips and not tracked):
**101 items = 92 real corners + 9 plants** (6 to 15 px off, 8 to 40 places after their source), random order (seeds 20261211, 20261212). Smoke-tested on port 8899
with a copy of the draw (y, n with a click, an `n` without a click refused, undo, `s`, plants answered `n`; the score command read it) and stopped; the copy was deleted.
Not started on 8825.
Start: `CORNER_YN_PORT=8825 python3 scripts/indochine100k/corner_yn_v2.py page 8825`, then `... score` after. Keys y / n + click + Enter / s / z / arrows.
Estimate 5 to 8 minutes (101 items; y about 2 s, a click about 9 s; if 15% are `n`, about 5 minutes). Marks 2, 3, 4 and 6 wait on that sitting.

## Departures from the first version of this rule (committed 4b3d3a42, before any v2 score)
- A whole-side line replaced by lines measured in the 40 to 280 px next to each corner (the straight-side assumption failed on the development data: 3 px median).
- Added the double-line step (2b) and, for the 1:25,000, the prior fallback (2c) and a +-25 px pick window (the prior is good to +-3 px).
- Dropped the line-width-variation refusal; the bump height limit went from 15 to 8 and the residual limit from 25% to 40% of the height, the sample minimum
  from 25 to 20, split-half refusal from 3 to 2 px; the development set was 105 sheets, not 25 as the first version said.
- Marks 2 and 3 clarified (s counts as not right; s is not scored in the median). Pass marks and the draw are unchanged.

Added after the freeze commit (commands only, finder unchanged): `fetch25 ... k/n` (share the sheet list between processes), `run25` (writes `run-test.json`, refuses
to overwrite), `corner_yn_v2.py` options for a trial copy.

## What happens next
If all marks pass, v2 may answer corners for the next series without a person; a corner is still never written without Tuệ's yes. If they fail,
v2's corners are a "look here" list as before.

## Fresh test: Tuệ's sitting, scored (10 December 2026)
**Verdict: FAIL by the rule, on coverage alone.** 101 of 101 items answered, 9.3 min, median 0.8 s per item. Plants: 9 of 9 caught, so the sitting counts.

| Mark | Needed | Got | |
|---|---|---|---|
| 1 coverage | 80% | 92 of 120 (77%) | **fail** |
| 2 marked `y` | 85% | 91 of 92 (99%) | pass |
| 3 median miss | 1.5 px | 0 (a `y` counts as 0) | pass |
| 4 worst miss | 6 px | 1.0 px | pass |
| 5 split-half | 1.0 median, 3 max | 0.14, 0.75 | pass |
| 6 plants accepted | 0 | 0 | pass |

Corners more than 6 px off: 0 of 92, one-sided 95% bound 3.2% if corners are independent; corners of one sheet are not, and by sheet it is
0 of 25, bound 11.3%. Limits: the plants were 6 to 15 px off, so the sitting does not show that a miss under 6 px would be seen; the cross was shown, which pulls
towards `y`; one reader. On this series the finder is right where it answers; the 28 refused corners need a person. Nothing is changed or re-scored on these corners.
