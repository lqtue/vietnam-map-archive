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

All lengths in px of the full-resolution scan. Parameters are `P` in the script; set on the development data, frozen by a commit before the
fresh test is fetched.

**0. A prior for each side** (a line position good to about 15 px; the finder needs one to know where to look).
- 1st edition: the live mask side (as in the side finder).
- Series with no mask (the 1:25,000): one overview of the sheet at 1/4 scale (one crop, R2 tiles); each side's outermost long dark rule
  (the thick outer border, where there is one) is found from its row or column ink profile and the prior is put 40 px inside it. Long strips
  are then fetched along each side at full resolution, 160 px across, centred on the prior, over the whole length of the side.

**1. Pick the line** (inherited from the side finder, same functions and values: cross-profiles every 10 px, peaks, lines that run along the side
in at least 3 pieces, map just inside and none just outside, innermost line of the frame group within 22 px). Output: a coarse line good to
about 2 px. A side with no eligible line is refused (blank ground or sea along the whole side), as before; no answer is inferred from the opposite side.

**2. Measure the centre (new).** Around the coarse line, along the whole side, at a profile every 4 px along (each averaged over 8 px along):
fit a model across the line, window +-5 px: `dark(x) = b0 + b1 (x - c) + A exp(-(x - mu)^2 / (2 s^2))`, a bump on a sloping background, by bounded
least squares (mu within 4 px of the coarse line, s between 0.7 and 2.5 px). The centre is `mu`, to a fraction of a pixel. The line's width is
`2.355 s`. A profile is dropped when A is under 15 darkness units, when the fit's residual is above 25% of A, or when a parameter sits on its
bound. Samples fall in pieces (the pre-cut strips); the pieces are only a way of holding the pixels.

**3. Robust line.** Over all kept (position along, mu) samples: RANSAC (tolerance 0.6 px, 300 draws from a fixed seed), then Huber
re-weighted least squares on the inliers. Residual scale = 1.4826 x MAD of the inlier residuals. A line is `v = a + b t`.

**4. Corner and its uncertainty.** The corner is the crossing of one fitted horizontal and one fitted vertical line. Each line's standard
error at the corner is the residual scale times sqrt(1/n_eff + (t_c - mean t)^2 / sum (t - mean t)^2), with n_eff = n inliers / 2 (profiles
overlap along the side). The corner's standard error is the two combined in quadrature. Reported for every answer. A split-half corner (the
samples cut into alternate 60 px blocks, two fits, two corners) gives a second, model-free read of consistency; its distance is reported.

**Refusals.** A side is refused when: the pick stage refuses; fewer than 25 samples are kept, or under half of the profiles in the line's
neighbourhood; the samples reach over less than 35% of the side; the residual scale is above 0.7 px; the line's width varies (MAD / median
above 0.4); or the line's width is not between 1.5 and 9 px. A corner is refused when either side is, when its standard error is above 1.0 px,
when its split-half distance is above 3 px, when opposite sides are not parallel within 0.006 or adjacent sides not square within 0.006
(a failing pair refuses the corners that use it), or (1st edition) when it is more than 90 px from the live corner.

## Development data (this is NOT a blind test)

- **1st edition, 25 sheets of cached strips.** Tuệ's yes/no answers on the side finder's corners: 198 corners shown. `y` means the cross was
  on the centre, so the truth for a `y` corner is the shown point (the side finder's own, good to what a person sees at 4x, about 1 to 2 px).
  `n` plus a click means the truth is the click (71 corners incl. 1 audit-finder corner). Tuệ saw these before v2 was written, the side finder's
  points were the crosses shown, and v2's parameters are set on them. So: the `y` corners score the side finder at zero by construction, and the
  honest comparison is on the `n` corners (truth independent of the side finder) plus how far v2 moves from an accepted `y` point.
  Plants and `s` answers are left out. No number from this set is a test result.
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
resolution = 5 crops; 30 sheets = 150 crops (the 16 development sheets another 80). Cached once, never refetched. Cap about 500 crops; tile requests
are counted and reported.

**Run:** v2 frozen (parameters committed), run once on all 120 corners; the answered corners (and none of the refused) go to Tuệ's page.

**The page** (port 8825, same as the audit page; smoke-tested on 8899 and stopped): 4x zoom of a 200 px window cut off-centre, a long red cross (arms
+-250 px in the 800 px view) on v2's corner; keys y (cross is on the centre of the crossing of the map's own edge lines) / n then click the right
spot + Enter / s can't tell / z undo; time per item in ms. About 10% planted crosses 6 to 15 px off, each inserted 8 to 40 places after
its source item. An accepted plant (`y`) **voids the sitting**: no result.

**Pass marks (fixed now; computed on the corners v2 answers, a refused corner is not scored but counts against coverage):**
1. **Coverage:** at least 80% of the 120 corners answered.
2. **Right as seen:** at least 85% of answered corners (y/(y+n)) marked `y`.
3. **Median:** the median of |v2 - Tuệ's point| at most 1.5 px (`y` = 0, `n` = distance to the click; `s` answers are counted as not right and not scored in the median, and reported).
4. **No big miss:** no answered corner more than 6 px from Tuệ's point (a click).
5. **Consistency without Tuệ:** the split-half distance median at most 1.0 px and none above 3 px (refusal makes the last one true by construction; it
   is reported as the number of corners refused for it).
6. **Plants:** none accepted.
All six must pass. A fail is reported as a fail; nothing is changed after the read and re-scored on the same corners (a change makes version 3, tested
on another fresh draw). Tuệ's clicks are good to 1 to 2 px at 4x, so mark 3 sits near the truth's own noise; a miss there may say as much about the
clicks, and it is reported as a fail all the same.

**Cost estimate for the page:** y about 1.4 s, a click about 9 s (audit page timings); with 100 answered corners + 10 plants and 15% `n`: about 6 to 9 minutes.

## What happens next
If all marks pass, v2 may answer corners for the next series without a person; a corner is still never written without Tuệ's yes. If they fail,
v2's corners are a "look here" list as before.
