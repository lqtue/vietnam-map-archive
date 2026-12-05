# 2nd edition: can terrain or coast place a sheet better than the shared shift?

Written 4 Dec 2026, before any fit was run. Rules below are fixed first; results are appended under "Results".

## Question
After the shared correction (option C) a typical sheet is still about 230 m off OSM, and it differs sheet to sheet.
Roads and rivers move. Terrain and rocky coast do not. Can one of them find each sheet's own offset?

## Witnesses
- **Terrain.** Copernicus GLO-30 height map (open, no account). The scan's brown contour lines (25 m) are compared to the
  height map's slope. The height map is independent of the French survey.
- **Coast.** The sea edge on the scan against OSM coastline or a Sentinel-2 water mask, on rock coast only.

## Sheet choice (fixed by data that involve no fitting; `terrain-pick-561.json`)
The 36 sheets with OSM clicks (`osm-check-561-score.json`, `-r2-score.json`).
- Terrain: sheets with at least 3 clicks and relief (p95 - p5 of height inside the rim quad) of at least 300 m, top 3 by relief:
  **Nong-Het (W)** 1056 m, **Saravane (E)** 964 m, **Muong Het (W)** 957 m. (An Diem (E), 917 m, is fourth.)
- Coast: sheets with sea at least 15% of the quad and relief at least 300 m (relief is the proxy for rock, not dune or delta),
  top 3 by clicks then relief: **Quang Ngai** (2 clicks), **Qui Nhon (E)** (2), **Mon-Cay (W)** (1).
  Dong-Hoi (W) is out (relief 255 m, dune coast).

## What is fitted
Translation only, on the **raw** stored placement (printed corners fix scale and rotation). The score rows' `de`, `dn` are
raw placement minus OSM, so the clicks and the fit are in the same frame. Expected shared offset to recover: the sheet
should move **+480 m east, -26 m north** (`origin-shift-561.json`).

Terrain: blurred brown-line density on the scan against slope magnitude of the height map, search +-1.5 km; then a chamfer
match of the contour mask near the peak, with a vertical offset of 0 to 20 m free (canopy bias in the surface model).
Peak sharpness = best cost against the best cost at least 200 m away.

## What the scan actually shows (looked at one full-resolution piece of Nong-Het (W) before building the matcher)
The upland sheets are not printed with 25 m contours. They carry brown branching ridge and spur lines, blue dashed
drainage lines, printed spot heights and green height tints. So the terrain witness matches **brown ridge-line density
and blue drainage-line density** to the height map, not contour lines at printed levels. This changes the method, not
the pass rules. Implementation: field = blur(brown mask) - blur(blue mask) at 1/3 scan size (about 26 m per pixel);
height-map feature = band-pass of the elevation (sigma 4 px minus sigma 12 px: ridges positive, valleys negative);
normalised correlation over +-80 px (about 2 km) of translation; peak cost = 1 - correlation; "cost ratio" = best cost
over best cost at least 200 m from it (clear peak: at most 0.85). Also fitted on the top and bottom halves separately,
as a stability check (not a pass rule).

## Pass rules
**Primary (large compared with the noise): recover the shared offset.** A sheet passes if its fit lands within 300 m of
(+480, -26) and the peak is clear (best cost at most 0.85 of the best cost 200 m or more away).
- Terrain passes if at least 2 of 3 sheets pass. Coast passes if at least 2 of 3 pass.
- Kill: fewer than 2 of 3 pass. That witness is dropped for this edition.

**Secondary: agree with the clicks, judged against click noise.** Per-point spread is about 230 m, so a sheet with k clicks
has a mean error of about 230/sqrt(k) m (3 clicks: 133 m; 2: 163 m; 1: 230 m). A sheet agrees if the fit is within twice
that of the mean click offset. Also reported, not a pass rule: is the fit closer to the clicks than the shared shift is?

## Why the rule differs from what Tue was offered
The offer said "within about 150 m of the clicks". With 1 to 4 clicks per sheet, click noise alone is 130 to 230 m, so a
correct fit would fail that test about half the time. Recovering the known shared offset is the cleaner test.

## Results (4 Dec 2026)
All numbers are in `work/indochine-100k/terrain-fit-561.json` and `coast-fit-561.json`; the script is `scripts/indochine100k/terrain_fit_561.py`.
"East / north" is how far the sheet must move; the shared shift is +480 / -26.

**Terrain, 3 sheets** (fit on the raw placement; no OSM used)

| Sheet | East m | North m | Within 300 m of shared | Peak ratio (rule: <= 0.85) | Clicks say (k) | Fit vs clicks (tolerance) |
|---|---|---|---|---|---|---|
| Nong-Het (W) | 360 | -26 | yes (120 m) | 0.99 | 222 / -130 (3) | 173 m (266) |
| Saravane (E) | 536 | -51 | yes (62 m) | 0.99 | 465 / -10 (3) | 83 m (266) |
| Muong Het (W) | 508 | -51 | yes (38 m) | 0.92 | 474 / -36 (3) | 37 m (266) |

- Location rule: 3 of 3 within 300 m. Mean of the three: +468 east, -43 north. This is a second witness, independent of
  OSM and of the clicks, that the sheets sit about 480 m west of the ground.
- Peak-clarity rule as written: **0 of 3 pass**. The rule is badly scaled: cost = 1 - correlation, and a correlation of
  0.08 to 0.23 leaves the ratio near 1 whatever the peak looks like. By the letter, the terrain fit fails the primary rule.
  I did not change the rule. A better one would test the peak against a null (a fit to the wrong place), and that has not been run.
- Agreement with clicks: 3 of 3 inside tolerance. The fit is closer to the clicks than the shared shift only for Nong-Het (W)
  (173 m against 278 m); for the other two the shared shift is closer (22 m and 12 m against 83 m and 37 m).
- Stability: top and bottom halves of the same sheet differ by 515 m (Nong-Het), 179 m (Saravane), 51 m (Muong Het).
  So one sheet's terrain fit is good to about 100 to 250 m. That is the size of the error we want to remove, so terrain
  confirms the shared shift but does not yet correct a single sheet.

**Coast, 3 sheets** (sheet sea colour taken from the scan where the height map says open sea 1.5 km or more from land;
sea mask against height-map sea)

| Sheet | East m | North m | Within 300 m of shared | Clicks say (k) | Note |
|---|---|---|---|---|---|
| Qui Nhon (E) | 281 | -102 | yes (213 m) | 1100 / 136 (2) | fit and clicks 853 m apart |
| Quang Ngai | 514 | -437 | no (412 m) | 1190 / -376 (2) | fit and clicks 679 m apart |
| Mon-Cay (W) | 2064 | -2064 | no (edge of search) | 454 / 63 (1) | sea is 6% of the sheet, islands; the fit failed |

- Location rule: **1 of 3**. Peak-clarity rule: 0 of 3 (same scaling problem). By the pre-set rule, **coast is dropped**.
- Two of the three sheets have clicks about 1.1 to 1.2 km east of where the shared shift is. Either the clicks are bad
  there (two each) or the coast is. These sheets need a look before any conclusion about coast in general.
- Method changes made while running, both listed here: the sea colour first came from fixed thresholds (found empty on two
  sheets, since the printed tint differs by sheet), then from the per-sheet rule above; the open-sea distance was 3 km, then
  1.5 km so that Mon-Cay could run. Mon-Cay still failed.

**Verdict by the pre-set rules:** terrain meets the location rule on all three sheets and misses the peak rule on all
three because of how the rule is scaled; coast is killed. Neither corrects a single sheet better than the shared shift
yet.

## Step 2 (4 Dec 2026, option A): pool the terrain fit over every hilly sheet. Rules fixed before the run
Question: does the east/north shift vary across the edition (region, latitude, longitude)? If it does, a regional
correction beats one number. If not, the shared shift stays.

**Sheets.** All 348 stored placements; relief (p95 - p5 of height inside the rim quad) at least 300 m; the 3 sheets
already fitted are included. Height map: Copernicus GLO-30 tiles downloaded once to `work/indochine-100k/dem-glo30/`
(untracked, free, no account), so the null below is cheap.

**A proper peak test replaces the mis-scaled ratio.** For each sheet, besides the real fit (best correlation within +-2 km),
fit the same sheet field against the height-map feature map taken from 8 other places: offsets of 8 km in the 8 compass
directions (the terrain next door, the same search). A sheet is **accepted** if its real best correlation is higher than all 8
null bests. (Chance of passing with no signal: 1 in 9.) Also kept per sheet: top-half and bottom-half fits.

**Reads.** On the accepted sheets only:
1. Pooled median and 95% bootstrap interval of east and north (5000 resamples, seed 20261204). Compare with the shared
   +480 / -26.
2. Does it vary? Per-sheet east (and north) against latitude and longitude of the sheet centre (least squares slope with a
   bootstrap interval) and between the groups Laos, Cambodia, Vietnam (centre in the country's box, listed in the script).
   Between-sheet spread against measurement noise, from the half-to-half differences (noise of one sheet's fit is the
   standard deviation of half differences over 2).
3. Sheets that also have clicks: fit against clicks, as before (k clicks, tolerance 2 x 230 / sqrt k).

**Kill.** Fewer than 30 sheets accepted: the pool is too thin to say anything regional; stop and keep the shared shift.
**Region verdict.** A slope or group difference counts only if its 95% interval excludes zero AND the between-sheet
spread is at least 1.5 times the measurement noise. Otherwise: one shared shift is enough, and the per-sheet scatter
(about 230 m) is not terrain-visible.
Nothing is applied to any sheet from this step. It tells us which correction is worth building.

### Amendments before any pooled run (after the advisor read the plan; nothing pooled has run yet)
1. **Height-map sampling uses the real geotransform.** The first three fits assumed the stitched array spans the box exactly,
   which is wrong by up to 1 or 2 height-map pixels (30 to 60 m) and worse where a sheet crosses a 1-degree tile line.
   Tiles go local and are read through a VRT with `ds.index`. The three fitted sheets are rerun; if any moves by more
   than one pixel (about 26 m), the numbers above were biased and are marked so.
2. **Drawing style is recorded per sheet and the region verdict must hold within one style.** Some sheets print 25 m
   contours (the Qui Nhon legend says so), others form lines. A contour sheet's brown density follows slope size, not
   ridge sign. Each pooled sheet gets a style flag; the target for contour sheets is slope magnitude, for form-line
   sheets the signed band-pass. If both targets are tried on a sheet, the null takes the best of both.
3. **The three known catalogue faults are excluded** (Phu Dien Chau W, Ban Khana W, Kralanh W): they are tens of
   kilometres out and a 2 km search cannot find them.
4. **Null strengthened:** 24 nulls (8 directions x 6, 9 and 12 km), skipping any null window that is mostly sea or flat
   (relief under 50 m), refilled from the next ring. Accept = real best correlation above all of them (1 in 25 by chance).
5. **Sub-pixel peak** by a parabola through the correlation peak, east and north separately.
6. **Region test in the physical frame.** East in arc-seconds of longitude (the sourced error is a constant in
   arc-seconds; in metres it shrinks about 7% from 10 to 23 degrees). Regressors: distance and bearing from the Hanoi
   origin (21.033 N, 105.835 E), instead of country boxes.
7. **Per-sheet log:** brown share and blue share of the mask, so a sheet that is not accepted is labelled "mask failed",
   "terrain disagrees" or "flat", not left ambiguous. The list of non-accepted sheets is kept as a risk order for the
   approve page.
8. **Report pooled numbers with and without the three design sheets** (Nong-Het W, Saravane E, Muong Het W).

### Before the pooled run: what four more sheets showed (4 Dec 2026, `terrain_soft_exp_561.py`)
Looked at full-resolution pieces of four Vietnam-side hilly sheets. There are **four drawing styles**, not two:
- Cua Rao E (E): fine brown contours at 10 to 25 m, blue streams (a contour sheet).
- Kon Plong (E) and Nong-Het (W): thick brown ridge lines, dashed blue drainage (form lines).
- Quan-Ba (E) and Lang Son (E): almost blank paper, a few streams and trails, no terrain drawn (unsurveyed). Nothing to fit.

**The hard colour masks are nearly empty at 1/3 scale** (blue under 0.1% of pixels even on the three sheets that fitted;
brown 0.3 to 1.2%), because thin lines blur into the paper. The first three fits therefore rest on few pixels. Mask
shares do not separate the styles (Nong-Het 0.54% brown, Lang Son blank 0.29%), so they cannot be the style flag.
A soft field (colour difference from the local background, signed brown minus blue) replaces the hard masks.

Soft field, 5 sheets, signed target (ridges positive, valleys negative); expected about +480 east, -26 north:

| Sheet | Style | East m | North m | Correlation |
|---|---|---|---|---|
| Nong-Het (W) | form line | 412 | -51 | 0.16 |
| Saravane (E) | form line | 409 | -77 | 0.07 |
| Muong Het (W) | form line | 508 | -76 | 0.37 |
| Cua Rao E (E) | contour | 512 | -26 | 0.09 |
| Kon Plong (E) | form line | 181 | -155 | 0.16 |

- The signed target works on the contour sheet too (512 east). The slope-magnitude target the advisor suggested for
  contour sheets never found anything (every sheet hit the edge of the search window), so it is dropped.
- Four of five land within about 100 m of +480 east. Kon Plong is 300 m off, with no sign yet whether that is noise or real.
- Still needed before a pooled run: a style flag that works (blank sheets excluded by a measured rule, not by eye), the
  null test, and the sub-pixel peak. The height-map download to disk is slow (about 15 MB a minute, 96 tiles).

### Pool selection, fixed 4 Dec 2026 before any pooled fit
Coarse relief (8x overview of the height map, p95 - p5 inside the quad; `terrain-relief-561.json`) for the 343 placed
sheets that are not catalogue faults: 214 reach 300 m, 175 reach 500 m, 130 reach 700 m. The plan said 300 m; that is
about twice the scan fetch Tue was told (about 100 sheets). **The pool is the 130 sheets at 700 m or more** (strongest
terrain signal, and the fetch stays near what was approved). The other 84 sheets between 300 and 700 m can follow later.
The three design sheets and Cua Rao E, Kon Plong (E) are in it if they pass this cut.

### Pooled terrain result (4 Dec 2026): 131 sheets fitted, 127 accepted
Files: `terrain-pool-561.part*.json` (rows), `terrain-pool-read-561.json` (the pre-set reads), `terrain-pool-wide-561.json`
(follow-up). Script: `terrain_pool_561.py` (`fit`, `read`). Pool: the 130 placed sheets with coarse relief of 700 m or more
(plus Quan-Ba (E), fitted earlier). East/north = how far the sheet must move.

**Accepted.** 127 of 131 beat all 24 nulls (Dien Bien Phu (W), Luan Chau, Vang Vieng (W), Ya Li (E) did not). The kill
rule (under 30 accepted) is not met. The null test passes nearly everything, blank-flagged sheets included (20 flagged;
a blank sheet still draws rivers), so acceptance says "there is terrain signal", not "the fit is right".

**Pooled shift (median, 95% bootstrap, 5000 resamples, seed 20261204).**

| Set | n | East m | North m | East, arc-seconds |
|---|---|---|---|---|
| All accepted | 127 | 471 (455 to 498) | -56 (-69 to -39) | 16.0 (15.6 to 17.0) |
| Without the 3 design sheets | 124 | 472 (455 to 498) | -55 (-71 to -36) | 16.0 (15.6 to 17.0) |
| Drawn terrain only (not blank-flagged) | 107 | 471 (455 to 498) | -52 (-66 to -35) | 16.0 (15.6 to 17.0) |

- **East agrees with the OSM check without sharing a witness.** OSM round 1: 16.29" (95% 14.95 to 17.15), n = 41. Terrain: 16.0".
  So the leftover of about 5" after the sourced 11.25" is not a click or OSM bias. It is in the sheets, or in the shared frame.
- **Option C (+480 east, -26 north) is within 10 m of terrain in the east.** North differs by 30 m (terrain -56, interval
  -69 to -39 excludes -26). About one height-map pixel and the half-pixel convention; not resolved.
- **Only upland sheets** (relief 700 m or more) were tested: southern Cambodia, the deltas and the coastal plains are not in the pool.

**Region verdict by the pre-set rule: no regional variation found.** East in arc-seconds on distance and bearing from the
Hanoi origin: the cos(bearing) term is -2.5" (-5.0 to -0.4) and the north term rises 12 m per 100 km (1.3 to 24.4), so two
intervals exclude zero; but the between-sheet spread (robust, MAD) is 100 m against a one-sheet noise of 189 m, ratio 0.53,
under the 1.5 needed. The rule needs both, so no region verdict. The noise figure comes from half-sheet fits, which are
poorer than whole-sheet fits, so it is an over-estimate. Better read: whole-sheet fits repeat within about 100 m.
Style (contour or form line) was **not** flagged, so the "holds within one style" condition was not tested.

**A coherent cluster the rule does not see.** 104 of 127 sheets sit within 250 m of the pool median in both axes. 23 do not.
Seven in southern Laos and the Annamite border (about 14.6 to 16.0 N, 106.7 to 107.4 E) sit 1.0 to 1.9 km east:

| Sheet | East m | North m | Correlation |
|---|---|---|---|
| Attopeu (W) | 1606 | 32 | 0.13 |
| Attopeu (E) | 1611 | 488 | 0.12 |
| Haute-Se Kong (W) | 1808 | -576 | 0.10 |
| Haute Se Kong (E) | 1521 | -337 | 0.11 |
| Ban Phone (E) | 1725 | -314 | 0.08 |
| Ban Keng Say (E) | 1915 | -829 | 0.14 |
| Dak Sut (W) | 1064 | -779 | 0.14 |

A search of +-5 km (instead of +-2 km) gave the same peaks, so these are not clipped by the search window. (The null test
is not valid in that wide run: a null at 6 km now falls on the real peak. The positions are what is compared.) Other
outliers: Kon Plong (W) and (E) (+157 and +180 east), Son Ha (W) and (E), Quan-Ba (E) (-31), Sam-Neua (E) (north -1338, correlation 0.03).
For Kon Plong (E) and Quan-Ba (E) the OSM clicks independently agree with the terrain fit (within 90 m and 80 m). The
cluster has no OSM clicks. Cause not known: a different survey network, a placement fault on those sheets, or a different
printed-longitude convention. Not tested.

**Clicks.** 12 accepted sheets have clicks: 9 agree with terrain inside tolerance; terrain is closer to the clicks than the
shared shift on 4 of 12. The three misses are one-click sheets (Luang Prabang (E), Son La (W), and Chhuk (W) at 330 m against 325).

**What this does and does not say.**
- Does: one shared shift of about +471 m east / -56 m north holds for 82% of the upland sheets (within 250 m), and it is
  confirmed by a second witness that does not use OSM. The OSM check's 230 m per-sheet scatter is mostly noise in the
  witness, not sheet error, because terrain fits repeat within about 100 m.
- Does not: say anything about lowland sheets; explain the 5" leftover; explain the southern Laos cluster.
- Per-sheet correction by terrain is not worth building for most sheets: the shared shift is as good as the per-sheet fit
  within the noise. It is worth building for the 23 outliers, as a flag and a check.

### Correction D, dry run (4 Dec 2026): terrain for the outliers, option C for the rest
Files: `correction_561_d.py`, `correction-561-d-table.csv`. Copies only; nothing in production or Allmaps changed.
- 348 sheets: 23 take their own terrain shift, 104 take option C with a terrain check behind them, 221 take option C with
  **no terrain check** (outside the pool, or not accepted).
- The outlier cut (more than 250 m east or north from the pool median) was chosen after seeing the results. It picks what
  to look at; it is not a test.
- Chhuk (W) is the one outlier whose clicks disagree with terrain (option C is closer to its clicks).
- 10 of the 23 have top-half and bottom-half fits more than 600 m apart, so their own shift is shaky.
- Moving one half-sheet and not the other changes how the pair meets (`move_diff_m`, `edge_east_live_m`,
  `edge_east_after_m`). Live halves already overlap by about 280 m (median of 150 pairs). After D, Ban Phone (E) leaves
  a 1.0 km strip with no map, the Dak Sut pair overlaps by 1.0 km (live 0.4), and Sam-Neua (E) moves 1.3 km north of its
  other half. In such a pair, one move is wrong or the other half has the same error and was not moved.
- Ban Ko Kieng is an artefact of the cut: the two halves' own terrain fits agree within 166 m, but only the W half passes
  250 m, so W moves by terrain and E by option C.
- Approve page: outliers come first (Chhuk first), each with its other half, shown in the terrain placement; key `c` switches to option C and live.

### Hand points on the approve page (added 4 Dec 2026, before any were clicked)
`serve_annotations_561.py`, key `p`: click a feature on the old sheet, then the same feature on the satellite. Saved to
`approve-561-points.json` as the move from the LIVE placement (`east_m`, `north_m`, same sign as the terrain fit and the
shared shift), with the scan pixel, so the pairs survive a re-placement. The page shows the sheet's median and can show
the sheet moved by it. While measuring, the sheet is shown in its LIVE placement and the terrain, shared-shift and
median figures are hidden until 3 pairs.

**Rule, written before any point was clicked.** A sheet is a hand check if it has 3 or more pairs and all lie within
150 m of their median. Its median supports terrain if within 250 m of the terrain fit in both east and north, supports
option C if within 250 m of option C in both; if both or neither, no verdict. Otherwise the pairs are correction points
only. The reader has already been told the cluster's terrain figures (1.0 to 1.9 km east), so this is a check that could
fail, **not a blind test**.

### First hand points: three southern Laos sheets, 3 pairs each (4 Dec 2026)
`score_hand_points_561.py` -> `hand-points-score-561.json`. All three: **correction points only** (farthest point 301, 354
and 832 m from the sheet's median; the rule needs 150). No verdict on terrain or option C.
Seen after scoring, not part of the rule: all 13 points move east by 638 to 1939 m, more than option C (about 490).
A fourth sheet came in later, Haute Sé Kong (E), 4 pairs: median 1580 E / -312 N (terrain 1521 / -337), farthest 378 m, so
also correction points only.
East changes with position inside a sheet (Attopeu (W) 1354 m in the west to 1876 m in the east), so one shift may not fit
these sheets; 3 points cannot tell a stretch from click error.

### Can a neighbour's offset stand in for a sheet's own? (exploratory, 4 Dec 2026)
`neighbour_test_561.py` -> `neighbour-test-561.json`. Terrain fits only, median miss:

| Sheets | n | Shared shift | Neighbours' median |
|---|---|---|---|
| Near the shared shift | 101 | 83 m | 89 m |
| Outliers | 20 | 504 m | 349 m (better on 17) |

**The split rows are not fair and show nothing.** Outliers were picked because their terrain value is more than 250 m
from the shared shift, then the shared shift is scored against that same value, so it must lose there (and the other row
leans the other way). The only fair row is all 121 sheets: median miss 102 m shared, 99 m neighbour, better on 62.
So on average a neighbour is no better than the shared shift. This test cannot speak to the 221 sheets with no terrain
fit, which is where borrowing would matter.

One pair, hand points (exploratory): Attopeu (W) and (E) medians are about 370 m apart, against about 1,390 m from (E) to
option C. That supports borrowing inside the Laos cluster, on one pair. All six Attopeu points lie in the top half.

### "From neighbour" view on the approve page (4 Dec 2026, added before any use)
A sheet with no points and no mark opens moved like the sheet(s) beside it that have 3+ points, or that were marked ok.
`o` saves the move with `from` and `steps` (sheets away from hand points) and jumps to the next one beside it.
- A sheet whose own terrain fit differs from the borrowed move by more than 250 m (east or north) does not borrow by
  default. Found on a test with copied state: three `o` presses carried a shaky 1107 m two sheets on, to Saravane (E),
  whose terrain says about 409 m.
- Borrowing stops 2 sheets from hand points, and the source's disagreement figure is carried with each borrowed move.
  Any sheet with 3+ points lends, however far apart they are; on 4 Dec all four measured sheets fail the 150 m rule.
- A sheet on the hand-check list counts only if measured with `p` (live view, answer hidden); a borrowed `o` is not one.
- A borrowed `o` is an **eyeball confirmation, not a measurement**. It cannot show a stretch inside a sheet, and on the
  221 sheets with no terrain fit nothing else checks it. Do not quote it as accuracy.

### Spread-out hand set: why, which sheets, and the rule (4 Dec 2026, before any of them is measured)
**Can a few spread-out sheets stand in for the rest?** `anchor_sim_561.py` -> `anchor-sim-561.json` (terrain fits, upland).
No better than one shared shift: with 20 picks the median miss is 105 m using the picks' median against 101 m with the one
shift from all 127; nearest pick 170 m, distance-weighted 149 m, plane 146 m. So no regional fitting from neighbours, and
nothing to gain in the hills. About 1 sheet in 10 is over 500 m off whatever the method: those are individual.

**Where it does pay: the sheets terrain never checked** (218, mostly flat). `anchor_pick_561.py` -> `anchor-pick-561.json`:
24 areas, one sheet drawn at random from each, with replacements. The reader measures them on the live placement (`p`),
4 points, top and bottom, answer hidden.

**Rule** (`refit_561.py`, committed before any of them is measured):
1. A sheet counts with 3 or more live pairs; its value is the median of its pairs. Spread is reported, not used to drop
   sheets (all four sheets measured so far fail the 150 m rule, so such a filter would likely leave nothing).
2. Fewer than 18 of the 24 areas measured: no verdict.
3. Option C **stands** for the unchecked sheets if the median of the sheet values is within 150 m of option C in both east
   and north, and at least 4 sheets in 5 are within 500 m of option C.
4. If the median is further than 150 m but 4 in 5 sheets are within 500 m of the new median: **refit**, one shift = that
   median, for these sheets only, as a dry run.
5. If fewer than 4 in 5 are within 500 m: **no single shift** fits these sheets. Apply nothing blanket.
6. A plane in latitude and longitude is used instead of one shift only if its leave-one-out median miss is at least 50 m lower.
7. Any measured sheet over 500 m from the chosen shift keeps its own hand value and is listed.
These are correction points by one reader, not a blind accuracy test.

### What gap should halves show? Printed longitude ticks, ONE pair so far (4 Dec 2026)
`tick_edges_561.py` -> `tick-edges-561.json`, Attopeu (W) and (E). Fit residuals 0.8 to 2.7 px.

| Longitude of the neatline, grades | W half, left | W half, right | E half, left | E half, right |
|---|---|---|---|---|
| Top edge, from ticks | 115.77388 | 116.16147 | 116.16136 | 116.54836 |
| Bottom edge, from ticks | 115.77233 | 116.15831 | 116.15884 | 116.54472 |
| Stored (one value, top and bottom) | 115.7725 | 116.1614 | 116.1589 | 116.5485 |

- **The halves meet.** The shared edge agrees to about 10 m at the top and 50 m at the bottom, so the expected gap is 0
  and the live overlap (about 230 m on this pair) is a placement error.
- **The stored box is the wrong shape.** It gives the top and bottom of a side one longitude. The printed meridians lean
  against the frame (150 to 310 m between top and bottom), as on a conic projection, and the stored width is also off.
  Stored minus ticks: -234 m to +363 m at the corners. No single shift fixes that.
- The mean over the four corners is small (about +40 m), so this does **not** explain the 5" left in the shared shift.
- Not done: latitude (side ticks), any other pair, the whole series.
- It also means careful hand points on one sheet can disagree by a few hundred metres, so the failed 150 m spread rule
  does not by itself mean bad clicking.

**Measuring page (4 Dec, before any of the 24 was measured):** `http://127.0.0.1:8797/measure`
(`measure_page_561.html`). One job: old sheet left, today right, both at the live placement, no offsets shown. It takes the
reader to the busiest part of each quarter (4 points). Same pair records as `p` on the approve page. `x` skips a sheet
(saved as a `place` mark with note "skipped on the measure page": a skip, not a judgement of the placement).
The two panes always show the same place, so a click at the same screen spot records no move: any pull is toward the live
placement, that is, against option C and terrain.

**Later the same day:** the same method, run on all 348 sheets, failed its own pair test (see below). Read this one
pair as an example from a method not trusted, not as a finding.

## Spread-out hand set: result (4 Dec 2026)

All 24 areas measured (Thmar Puok skipped on the page; Lovéa (E) took its place). Rule as written above, unchanged.
Points: `work/indochine-100k/hand-points-561-2026-12-04-spread.json`. Score:
`python3 scripts/indochine100k/refit_561.py work/indochine-100k/hand-points-561-2026-12-04-spread.json` → `refit-561.json`.

**Verdict: option C stands.** No plane (leave-one-out median miss 300 m against 175 m for one shift).

| | east | north |
|---|---|---|
| Median of the 24 sheet values | +455 m (95% 341 to 520) | −7 m (95% −64 to +60) |
| Option C, median of the same sheets | +492 m | −26 m |

* 20 of 24 sheets lie within 500 m of option C. The bar is 4 in 5 (19.2), so **it passes by one sheet**.
* North stays open: the hand range holds both option C (−26 m) and terrain (−56 m).
* Over 500 m from option C: Phong-Saly (W) 820 m, Tri Binh (W) 595 m, Russey Chrum (W) 598 m, Kompong Som (W) 3.6 km.
  The rule says they keep their own hand value. **Kompong Som (W)'s value is not a usable correction**: its three pairs
  disagree by up to 3.1 km, and the georef run had already flagged the sheet ("shape off by 11.3%"). It needs
  placing again, not shifting.
* Wide spreads that still count (rule: spread reported, not used to filter), each from one stray pair:
  Phnom Leach (E) 2.4 km, Svay-Rieng (W) 1.6 km.
* Limits: one reader; correction points, not a blind accuracy test; the page's locked panes pull a click toward the
  live placement, which works against option C.

**Shape faults a shift cannot fix.** 19 of the 348 sheets in correction D have a stored box whose shape differs from
the printed frame by more than 2% (`work/indochine-100k/shape-gap-561.json`; cut at 2% chosen after seeing the
values): Tourakom (W) 34%, Vang Vieng (W) 19%, Kompong Som (W) 11%, Keng Kabao 10%, Svay-Rieng (E) 9%,
Savannakhet 6%, Sam-Neua (E) 4% and 12 more under 4.5%. Sam-Neua (E) was marked "map off to the north" by eye.
The list comes from the georef run's own `scale_gap` value, not from the tick reads.
These should be left out of any blanket shift until each is looked at. The cause is not yet checked sheet by sheet.

## Tick check on all sheets: rule, written before the run (4 Dec 2026)

Report only. East-west only (top and bottom longitude ticks). Population: the 348 sheets of `correction-561-d-table.csv`.
Only the two Attopeu halves had been read when this was written.

* **Edge accepted:** 3 or more ticks, largest fit residual at most 5 px (as before); a window with any missing tile is
  ignored. **Sheet read:** both edges accepted.
* **The check that can fail:** two sheets side by side print the same meridian at their shared corners. Partners are
  found from the stored grades (top latitude and shared longitude each within 0.02 grade). A pair agrees if the
  tick values differ by at most 100 m at the top and at the bottom.
* **Method trusted** only if at least 4 in 5 pairs with both sheets read agree. If not, report that and nothing else.
* **A sheet's read counts** if it agrees with at least one partner. Read sheets with no read partner, and read sheets
  that agree with none, are listed apart.
* **Reported:** read, rejected and failed counts; at the four corners, stored minus ticks: the mean (a shift could
  absorb it) and the largest departure from the mean (no shift can); median and 90th percentile of both; the 19
  shape-gap sheets as their own group.
* **Limits:** the search window is about 460 m either side, so a sheet further out comes back "not read", never
  "fine". No label is read, so a sheet wrong by a whole 0.1 grade looks right (Ban Khana (W), Kralanh (W) in
  longitude). Latitude is not checked.

### Tick check on all sheets: result (4 Dec 2026). The method fails its own check

`tick_edges_561.py --all` then `tick_report_561.py` -> `tick-edges-561.json`, `tick-report-561.json`.
2,919 tile requests (53 MB) from tiles.maparchive.vn in the full run.

* Sheets: 348. Read (both edges) 167, rejected 180, one failed to fit (Hà Giang (W), `LinAlgError`; the
  JSON counts it under `failed_to_load`).
* Edges of the 347 fitted: 380 accepted, 176 with fewer than 3 ticks, 138 with a residual over 5 px.
* Pairs side by side: 301; both read 112; **agree 86 (76.8%)**. The bar was 80% (90 pairs). **Not trusted.**
* The checker's own numbers: gap at the shared meridian, median 44 m and 90th percentile 114 m from ticks,
  against 303 m and 504 m from the stored boxes. The rule is not met, so **no corner
  offsets are quoted and nothing is built on these reads.** The threshold stays as written.
* A better tick finder would be tuned on these same sheets, so its pair test would no longer be a fresh one.

## Set-aside sheets: hand round and fit rule, written before the clicks (4 Dec 2026)

`work/indochine-100k/aside-561.json`: 22 sheets to click (4 far from the hand points, 19 shape-gap, one in both).
The three catalogue faults are not clicked; their fix is the record, read from the print.

Why a new rule: the scan's ground scale is steady on clean sheets (262 sheets, median 8.539 m/px east, 8.487 m/px
north), so where a stored box is the wrong shape, a shift in scan pixels may serve. This holds only where the box is
shown to be wrong; for several sheets an earlier review found real print distortion and the box right.

* Points: the new ones only (tagged `round: 2`), 4 or more per sheet, none dropped. Earlier points are kept, not used.
* Positions in metres; scan pixels as stored with each point. No rotation fitted.
* **Check that can fail, 1:** fit shift plus separate east and north scale. Both scales within 3% of the clean-sheet
  values (click noise alone gives about 1.3%).
* **Check 2:** shift only, at the clean-sheet scale: each point against the median of the others. Median miss at most
  500 m and largest at most 1000 m.
* Both pass: the proposed placement is shift only at the clean-sheet scale. Otherwise "no verdict, needs a look".
* Report only. Nothing is applied.
* Script: `aside_fit_561.py` -> `aside-fit-561.json`, written before the clicks. On made-up points (2,000 trials each):
  a good sheet passes 100% at 100 m click noise per axis, 96% at 200 m, 66% at 300 m; a 2 km stray point or a 6%
  scale error passes at most 2%.
* 15 of the 19 shape-gap sheets have a frame more than 3% off the normal pixel size (41 of all 348 do).

### Amendment, before any round-two click (4 Dec 2026): which sheets 4 clicks can resolve

Check 1 cannot reject a stored scale that is itself close to 3%. Cut written before this simulation was run:

* For each of the 22 sheets, take its **stored** scale as the truth. Points: one per quarter of its frame. Noise: drawn
  from the round-one residuals (point minus sheet mean, times sqrt(n/(n-1)), the sheets within 500 m of option C;
  strays included as they fell). 20,000 trials, seed 20261211.
* A sheet stays on the click list only if check 1 rejects its stored scale in **at least 80%** of trials.
  Phong-Saly (W), Tri Binh (W) and Russey Chrum (W) stay whatever the number: their question is the shift (check 2).
* A dropped sheet goes to the approve list on option C, labelled "shape gap below what 4 clicks can resolve".

**Result** (`aside_power_561.py` -> `aside-power-561.json`; 60 residuals, median 241 m, 6.7% over 1 km):

* **10 sheets stay on the click list:** Phong-Saly (W), Tri Binh (W), Russey Chrum (W) (shift question); Kompong Som (W),
  Savannakhet, Svay-Rieng (E), Keng Kabao, Vang Vieng (W), Tourakom (W) (stored scale 10% to 34% off, rejected in every
  trial); Phan Thiet (E) (3.7%, at the 80% cut).
* **12 go back to the approve list** on option C, labelled "shape gap below what 4 clicks can resolve"
  (`aside-561.json`, `to_approve_below_resolution`). Most of them are in `SOURCE_REVIEWED_AXES_DISAGREE`: real print
  distortion, box confirmed. Sam-Neua (E) keeps its "map off to the north" mark.
* **Expect strays:** check 2 fails about 28% of good sheets from noise alone, so about 3 of the 10 may come back
  "needs a look".
* **Bias:** the right pane opens at the live placement and then carries the first pair's offset. Both pull a click
  toward the stored box, which works against the idea under test.
* **Correction:** only 6 of the shape-gap sheets are clearly wider or taller than their box allows (10% and over); it
  is not "most of them".

### Heights on the measure page (added during round two, 4 Dec 2026)

The right pane now shows the Copernicus GLO-30 height under the pointer and offers a contour map (OpenTopoMap), so
a printed spot height can be matched to a summit. It is a surface model (tree tops count). Round-two points picked
this way lean on the same height data as the terrain fit, so they are not independent of it.

## Lead, NOT tested: the sheets print a kilometre grid, and the frame sits on it (5 Dec 2026)

Seen on one scan, Phong-Saly (W): header "Projection Bonne (Mo: 115 G, Lo: 19 G)", "Quadrillage kilométrique Bonne,
origine de la chiffraison 700 km Ouest, 1000 km Sud"; frame corners labelled 250 K to 287 K 5 and 1500 K to 1550 K
(37.5 by 50 km, which at 8.54 m per pixel is the usual 4,400 by 5,900 px frame). Meridians cross the frame at a lean.
So the frame is a rectangle in the grid, not a latitude/longitude box, which is what the stored placement assumes.
Smallest test: place the 24 hand sheets from their grid values (inverse Bonne) and see whether the hand points then
scatter less around one shift than they do now. Kill: no smaller. Not run; the datum, the ellipsoid and whether every
sheet follows this index are all unchecked.

## Ways to improve placement, from Tuệ's clicking (5 Dec 2026). Ideas, none tested as a method

Tuệ found these while measuring round two. Each works by hand; each could later be tried by machine.

| Clue on the old sheet | What matches it today | Possible machine version | Smallest test | Kill |
|---|---|---|---|---|
| Named hill with a spot height (Núi Rễ 247, seen as Núi Rễ 244 m) | OpenStreetMap peak: same name, near height. Best clue seen | Read hill names and heights off the sheet, match to OSM peaks | One sheet: how many named hills have an OSM peak with the same name | Fewer than 4 spread over the sheet |
| Spot height with no name | Height under the pointer; contour map | Find the summit near that height in the height tiles | One sheet: does the nearest summit match the hand pick | Several summits fit equally well |
| International border (crosses) | Border on the street map | Fit the printed border line to the OSM border | One border sheet against its hand points | Misses by more than the hand points scatter |
| Rivers and streams | Relief shading shows the valleys | Match printed streams to valleys from the height tiles | One hill sheet against its hand points | No clear best fit |

Limits: the height clues use the same height data as the terrain fit, and the name and border clues use OpenStreetMap,
as the OSM check does. A machine version of either is therefore not an independent check of that witness. Today's
border may differ in places from the old one.

## Squeezed sheets on the measure page, and two things noticed with them (5 Dec 2026)

* The page drew shape-gap sheets squeezed (Tourakom (W) at two thirds of its width). It now draws them in their true
  shape. Points are still stored as live-placement positions and scan pixels, so the fit rule is unaffected.
* Six sheets are 3.2 to 3.4% off the usual scan scale **in both directions equally** (Mu Gia, Ron, Mahaxay, both
  halves): not stretched, probably scanned at a slightly different size. They were not on the shape list (it compared
  east with north).
* **Noted before Savannakhet is clicked:** its stored north scale is also 0.966 of usual. If its fit fails check 1 with
  both scales near 0.967, that is the likely reason. The rule is not changed; the verdict would stay "needs a look".

## Round two: result (5 Dec 2026)

Points `work/indochine-100k/hand-points-561-2026-12-05-round2.json`; `aside_fit_561.py` on that file ->
`aside-fit-561.json`. Rule as written before the clicks.

* **Fitted (4):** Tri Binh (W), Savannakhet, Svay-Rieng (E), Keng Kabao.
* **No verdict, needs a look (6):** Phong-Saly (W), Russey Chrum (W), Phan Thiet (E), Kompong Som (W), Vang Vieng (W),
  Tourakom (W). About 3 were expected from noise; 6 came. Tourakom (W) misses check 2 by 20 m (median 520 m, bar 500);
  its scales are within 1% of the scan scale. It stays "no verdict".
* Nothing applied.

**Seen after the result, not tested (exploratory).** In the five over-wide sheets (Savannakhet, Keng Kabao, Tourakom,
Vang Vieng, Kompong Som; only the first two passed) the proposed east edge is 25 to 630 m east of the live one, as an
ordinary sheet would be, while the west edge moves 3.9 to 19.3 km further west: the extra width is all on the west.
Svay-Rieng (E) keeps its north edge and its south edge comes 5 km north. So these look like sheets of another size,
placed in a standard box held at the east or north edge. The printed grid numbers (see the lead above) could settle
each frame without clicks.

## Does the printed grid turn the sheets? Test written before any rotation was computed (5 Dec 2026)

A frame that is a rectangle on the Bonne grid (Mo 115 G Paris, Lo 19 G, read off one header) is turned against true
north by an angle that grows with distance from the central meridian. The round-two fit had no rotation.

* **Predicted angle** per sheet: bearing of grid north from the spherical Bonne formulas at the sheet's centre.
  No ellipsoid or datum needed.
* **Confirming set:** the 24 round-one sheets of `hand-points-561-2026-12-04-spread.json` (live pairs, none dropped).
  Their rotation has never been computed.
* **Fitted angle** per sheet: least-squares rigid fit (rotation and shift, scale fixed at the scan scale) from scan
  pixels to modern positions.
* **Slope** of fitted on predicted, through the origin, by weighted least absolute deviations: the weighted median of
  fitted/predicted, weight = |predicted| x root of the sum of squared point distances from their centre.
  95% interval from 5,000 bootstrap draws of sheets (seed 20261212).
* **Pass:** the interval excludes 0 and includes 1. Otherwise the idea is dropped for rotation.
* Round two, exploratory only: the same fitted angles, and its verdicts stand whatever comes out.

### Result: the turn is real (`grid_turn_561.py` -> `grid-turn-561.json`, 5 Dec 2026)

* **Passes.** Slope of fitted on predicted over the 24 round-one sheets: 1.13, 95% 0.99 to 1.78. 22 of 24 turn the
  predicted way. Predicted turns run from -1.5 degrees (Phong-Saly) to +0.8 (Qui Nhon).
* Per-point scatter about each round-one sheet's own shift: median 213 m without the turn, 169 m with it (not part of
  the pre-set test).
* **Round two, second reading** (made after the test passed, same rule, no free parameter): **6 of 10 pass**, first
  reading 4. Gained: Phan Thiet (E), Tourakom (W). Still no verdict: Phong-Saly (W) (east scale, map covers only the
  east third), Russey Chrum (W), Vang Vieng (W), Kompong Som (W) (stray points). The first reading stays on record.
* The Bonne grid is not conformal, so a frame is sheared as well as turned; one angle is an approximation (on made-up
  grid points, predicted and rigid-fit angles differ by 4 to 8%).
* **So what:** the live placement draws each frame as a north-up latitude/longitude box. That cannot hold a frame that
  sits on the grid. Option C alone leaves this error in. Next: place frames from the grid itself. Datum, ellipsoid and
  the grid numbers of each sheet are still to be settled.

## Grid placement, step 1: predictions written before the run (5 Dec 2026)

Correction to the "lead" above: the projection was already on record (`osm-check-561.md`: Bonne, Clarke ellipsoid,
origin 115 G east of Paris; `indochine100k_georef.py` notes the slanted graticule and fixes a few sheets). What is new
is that the other sheets are still drawn as north-up boxes, and the test showing the turn in the hand points.

Setup: stored grades (Paris) -> degrees Greenwich; Bonne, Clarke 1880 IGN, `lat_1` 17.1, `lon_0` 115 G Paris,
`x_0` 700 km, `y_0` 1000 km. Sheet cells: x from 25 + 37.5k km (37.5 wide), y from 50m km (50 tall), anchored on the
labels read on Phong-Saly (W) (250 to 287.5, 1500 to 1550).

* **Prediction 1:** stored width in grades is within 2% of 37.5 km at the sheet's latitude, height within 2% of 50 km.
* **Prediction 2:** for those sheets, the stored box centre projects to within 1 km of a cell centre.
* Sheets failing either are odd sizes, catalogue faults, or evidence against the idea. Counted and listed.

### Step 1 result, and the printed check (5 Dec 2026)

Step 1 reads the stored catalogue boxes, not the frames on the scans: a sheet whose odd frame was forced into a
standard box (Kompong Som (W), Svay-Rieng (E)) passes it. The frame test is the grid mapping's ground size per pixel.

* `grid_cells_561.py` -> `grid-cells-561.json`: **all 291 standard-size sheets sit on the one lattice** (centre off by
  15 m median, 0.31 km at most). 57 are odd-size or slanted-corner records.
* Printed corner km read by eye: Kampot (E) 512.5 to 550, 250 to 300; Dinh-Lâp (E) 812.5 to 850, 1450 to 1500;
  Phong-Saly (W) 250 to 287.5, 1500 to 1550. All three match exactly. Ban Tur (W) and Ha Tinh (W) print no km figures
  (grade ticks only); Ha Tinh's left edge, grid x 700 km, is labelled 115 G, the central meridian.

## Grid placement, step 2: comparison test, written before any grid position was compared with a hand point

* **Set:** the 24 round-one sheets, their live pairs, none dropped.
* **Grid placement:** the four stored frame pixel corners -> the sheet's grid rectangle (least-squares affine; its
  largest residual and ground size per pixel are reported) -> inverse Bonne, Clarke 1880 IGN -> latitude/longitude.
  Rectangle: the lattice cell of `grid-cells-561.json`. One exception fixed from the stored record, not from points:
  Qui Nhon (E) runs wider than a cell: left edge 1037.5, top 650, size = frame pixels x scan scale.
* **Live placement:** today's stored box (the offsets saved with each pair).
* **Shift:** each placement gets its own shared shift = median over the OTHER 23 sheets of each sheet's median offset
  (leave one sheet out). Option C's numbers are not reused.
* **Pass:** median per-point miss (all points pooled) at least 25% lower with the grid than with the live box, AND the
  grid's median miss lower on at least 16 of the 24 sheets. **Kill:** pooled median not lower. In between: no verdict.
* Reported, not tested: the grid placement's shared shift; round two and the four south Laos hand sheets
  (exploratory; odd frames there are held at their east and north edges, a pattern found after round two).
* These 24 already confirmed the turn, so this is a fresh test of the whole grid placement (position, size, shear),
  not of the turn. Phong-Saly (W) had a reviewed slanted quad already in the live placement.

### Step 2 result: **pass** (`grid_place_561.py` -> `grid-place-561.json`, 5 Dec 2026)

72 points, 24 sheets, one shared shift each, left-one-sheet-out.

| | Grid | Live box |
|---|---|---|
| Median point miss | **173 m** | 266 m |
| 75th percentile | 360 m | 536 m |
| Sheets where it is closer | **22 of 24** | |
| Shared shift (east, north) | +453, +34 m | +454, -7 m |

* Bar was 25% lower and 16 of 24; got 35% lower and 22.
* **Round two (exploratory; frames held east and north, no points of their own used):** median miss, live -> grid:
  Tourakom (W) 9,213 -> 435 m, Vang Vieng (W) 5,308 -> 495, Kompong Som (W) 3,406 -> 1,545, Svay-Rieng (E) 3,031 -> 215,
  Keng Kabao 2,605 -> 313, Savannakhet 2,074 -> 282, Tri Binh (W) 550 -> 97, Phan Thiet (E) 541 -> 179.
* **South Laos (4 sheets) is not explained:** still 1.1 to 1.3 km from the shared shift. A separate cause.
* Limits: one reader's points; the shared shift is fitted to the same clicks (left one sheet out); no datum is named on
  the sheets, so one shift for the whole series is an assumption; the north shift moved from -7 to +34 m, so the
  north value is still not settled. Frame residual is zero because the stored pixel corners form a parallelogram: it
  is not a check.
* Nothing applied. Next: grid corners for all 348 as a dry run, with odd frames settled from the print.

* Frame check on the 24 (more than 2.5% from the scan scale after mapping to the cell): Kompong Som (W) (7.48, 8.45 m/px).
  They were scored as mapped, as the rule said.

## Grid placement, step 3: the height witness (rule written before any grid terrain fit, 5 Dec 2026)

The terrain witness uses no hand clicks. `grid_terrain_561.py` runs the same fit as `terrain_pool_561.py` with one
change: a scan pixel's latitude/longitude comes from the grid mapping instead of the live box. Old result files are not
touched. Check first: its `live` mode must reproduce stored rows.

* **Set:** sheets accepted by the stored live fit AND by the grid fit AND whose frame fits its cell (grid ground size
  per pixel within 2.5% of the scan scale). Each sheet is compared with itself. Odd frames are exploratory (held at
  east and north edges).
* **Primary:** spread = median over sheets of the distance of the sheet's shift from the pooled median shift.
  **Pass:** the spread is lower under grid AND fewer sheets lie over 250 m east or north of the pooled median.
  **Kill:** the spread is not lower (then no 348 dry run).
* **Secondary, with the expected direction:** median paired change in correlation peak is above 0; no fewer sheets pass
  the null test; Vang Vieng (W) passes; of the 23 old terrain outliers, at least 12 are turned 0.4 degrees or more or
  have an odd frame, and at most half stay outliers.
* **Turn test:** slope (Theil-Sen) of top-half minus bottom-half east shift on the predicted turn. Expected: under
  live, about +436 m per degree with the 95% interval excluding 0; under grid, the interval contains 0. If so, the old
  one-sheet noise figure (188.6 m, from half differences) was partly the turn.
* **North drift:** Theil-Sen slope of the grid north shift on latitude. Only if its interval excludes 0, fit a
  3-parameter datum shift; keep it only if its leave-one-out median miss is at least 10% below a flat shift's.

### Step 3 result: **pass** (`grid_terrain_read_561.py` -> `terrain-grid-read-561.json`, 5 Dec 2026)

131 sheets fitted, no errors; the set has 119. The `live` mode reproduced three stored rows to within 1.5 m (north up to 5 m).

| | Live box | Grid |
|---|---|---|
| Spread of sheet shifts about their median | 103 m | **66 m** |
| Sheets over 250 m east or north of it | 20 | **11** |
| Pooled shift (east, north) | +471, -56 m | +514, -27 m |

* Correlation peak higher under grid on 91 of 119 sheets (median +0.03). Vang Vieng (W) now passes the null test.
* **One prediction failed:** 125 of 131 pass the null test under grid, 127 under live.
* Turn test: top-minus-bottom east against predicted turn, live +254 m per degree (166 to 331), grid +10 (-13 to 35).
  Live excludes 0 as predicted but is below the 436 expected; the frame is sheared as well as turned. Scatter of the
  half difference falls from 282 to 60 m, so the old "one-sheet noise 188.6 m" was largely this fault.
* 23 old outliers: 16 turned 0.4 degrees or more or odd-framed; **11 still out, all in one region** (south Laos and the
  central highlands next to it). Sam-Neua (E), marked "off to the north" by eye, moves from -1,338 to +83 m north.
* North drift: -10 m per degree of latitude (-13 to -7). The 3-parameter datum lowers the leave-one-out miss from 67 to
  61 m, 9%: under the 10% bar, so **the flat shift is kept**.

## Trial placement of all 348 (dry run): rules written before it is built (5 Dec 2026)

**Frames.** 45 sheets have a frame more than 2.5% off a standard cell. The step-3 height fits of those among them
(exploratory) show two kinds, so the anchoring used there is replaced. These rules are made after seeing those fits.

1. Width and height off by the same ratio (within 1.5%): a different scan size, not an odd sheet. Whole cell.
2. A sheet about 75 km wide is a whole sheet: two cells, centred on the stored record.
3. If one half of a pair is case 1, its factor is applied to the other half before rule 4.
4. An axis longer or shorter than the cell: if the stored record's centre is moved by half the difference (within
   1.5 km, and more than 1 km), anchor as the record says. Otherwise hold the east or north edge, **provisional**.
5. The three catalogue faults and any cell claimed by two sheets are read off the printed corners or listed as open.

**Shift.** One flat shift, the pooled grid shift of the height witness: **+514 m east, -27 m north** (119 sheets). No
hand point enters it.

**Test that can fail.** On every hand point (round one, round two, south Laos), median miss of the trial placement
against the live box and against the last dry run (correction D). **Pass** if the trial's median is below correction
D's. Sheets with provisional anchors are also reported apart.

### Amendment before the build, after reading the print (5 Dec; no hand point was used)

Reading the printed corners showed that frame rules 1-4 rested partly on wrong premises. Replaced by, in order:

**Faults found** (title strips of every sheet that neither heights nor the tick reader confirmed, `grid_unwitnessed_561.py`,
52 sheets; read by eye):

| Sheet as filed | Stored cell x, y (km) | Printed cell | Evidence |
|---|---|---|---|
| Ban Khana (W) | 362.5, 1450 | 325, 1450 | ticks; heights 0.41 against 0.01 |
| Khong (W) | 625, 650 | 700, 650 | ticks, north neighbour, sheet 154 W; heights too weak |
| Kralanh (W), (E) | 475 and 512.5, 600 | 400 and 437.5 | ticks, north neighbour, sheet 159 |
| Banteai Srei (W), (E) | 400 and 437.5, 600 | 475 and 512.5 | ticks, sheet 159b |
| "Ya Li (E)" | 887.5, 650 | 962.5, 650 | title reads Plei Ku Est; ticks; north neighbour |

So seven sheets are 37.5-77 km wrong. **Phu Dien Chau (W) is not one of them:** its side latitudes print 20.x, but its
north and west neighbour names, sheet number and heights (0.11 against 0.01) all put it at 21.x. The map is misprinted.
This contradicts `tick-sheet-gate.md` and the tick preprint, which call it a sheet placed one grade wrong.
Name faults, position right: "Ha Tinh (E)" is Huong Khe (E); one of two "Phnom Penh (W)" is Prey Veng (W).

**Frames.** The printed kilometre labels or corner lines decide. (a) On nine sheets (eight read on the corners, plus Cam Pha (W), found by its width) the corner finder took a border
line 1-2 km (or more) outside the map frame: keep the scan scale and hold the correct corner. (b) Sheets longer or wider in
print (corner labels): use the printed kilometres. (c) Width and height both about 3% over with correct corners: a
different scan size, whole cell. (d) Grade-tick sheets with a long frame: the stored record's side, as before.
Scale for held sheets is taken from the 303 standard sheets (median sides 37.692 x 50.196 km at the old scale).

**Printed grid lines against the cell** (no clicks, no heights): on 156 standard sheets the frame edge computed from the
printed grade ticks lies within a median -5 m of the cell edge (MAD 12 m), none over 400 m. The four south-Laos sheets
are among them (-29 to -2 m). **Exploratory:** this reuses the tick reader that failed its own pair test at 100 m, here
only at a loose tolerance. The south-Laos corners were also checked by eye and are right, so their 1-1.4 km error is
in the map content (my reading, not a measured result).

### Trial placement result: **pass** (`grid_trial_561.py` -> `grid-trial-561.json`, `grid-trial-test-561.json`, 5 Dec)

348 sheets; no two halves share a cell. Rules used: 296 standard cell, 15 scan size, 14 long frame from the record,
9 corner-finder errors, 7 printed kilometres, 6 moved (the seventh, "Ya Li (E)", counts under scan size), 1 printed ticks.

| 126 hand points, 35 sheets | Live | Correction D | Grid trial |
|---|---|---|---|
| Median miss | 654 m | 415 m | **231 m** |
| 75th percentile | 1,715 m | 1,273 m | **540 m** |

The trial beats correction D on the sheet median for 25 of 35 sheets. No hand point entered the trial; the shift is the
height witness's. The point sets were seen before the frame rules were amended, so this is not blind: the amendment
rests on printed labels only.

**Warp form.** Four corners with an order-1 warp drift up to 59 m (median 22 m, over the 20 m bar) because web mercator
stretches across 50 km. Nine points with an order-2 warp: at most 0.3 m. The trial file uses nine.

**Where it is still far out.** South Laos (Attopeu W/E, Haute Se Kong W/E, Ban Phone E): 1.0-1.4 km; correction D does
better there because it fitted each of them to the heights. Kompong Som (W): its seven points disagree by up to 4 km, so
no single placement fits (its legend says it is compiled from two sources). Russey Chrum (W): one point of seven pulls
the other way.

**Not done.** Nothing is applied. Allmaps masks are not built. The nine corner-finder sheets keep their stored (wrong)
corners; the placement allows for them, a mask must not use them.

### Splits and checks asked after the result

| Hand points | Sheets | Points | Trial | Correction D | Live |
|---|---|---|---|---|---|
| Standard cell (nothing adjusted by eye) | 27 | 92 | **231 m** | 267 m | 563 m |
| Moved, odd or corner-error sheets | 8 | 34 | 218 m | 3,280 m | 2,790 m |
| of which provisional | 1 | 4 | 173 m | 511 m | 912 m |

So most of the gain over correction D comes from the frame fixes. On ordinary sheets the trial is still ahead, by a little.

**Provisional (14; side of the long frame taken from the stored record, no printed kilometres):** Phan Thiet (W) and (E),
Anlong Veng (E), Thanh Hoa (E), Cheom Ksan (W) and (E), Phan Rang (W), Chong Kal (W) and (E), Quang Ngai, Vinh (E),
Luan Chau, Nha Trang (E), Vientiane Ban Keun (E). Quang Ngai and Nha Trang (E) agree with their printed ticks.

**Overlaps between neighbours over 0.5 km (12):** six are a whole sheet over its two halves; six are corner-finder sheets,
where the rectangle reaches into the margin by 0.6-1.7 km. No other pair overlaps.

### Correction owed to the tick preprint (draft; not applied)

`tick-sheet-gate.md` and `docs/paper-ticks/draft.md` read Phu Dien Chau (W) as filed one grade wrong. If its printed side
latitudes were right it would sit in the cell Huong Khe (W) holds. Its neighbours' names, sheet number and the heights
put it where the record has it. Proposed wording: "On Phu Dien Chau (W) the reader accepted a latitude one grade below
the expected one on all ten crops. The reader read the print correctly; the print is wrong (the sheet's neighbours,
number and relief place it at the expected latitude)." The stop test stays failed. Of the three 2nd-edition finds, two
were real misfilings and one a misprint, and five other misfiled sheets were missed.

### Heights at the old and new cell of each moved sheet (`grid_faults_561.py` -> `grid-faults-561.json`)

Correlation peak (best null) and shift east, north. The usual shift is +514, -27 m.

| Sheet | Stored cell | Printed cell | Reading |
|---|---|---|---|
| Ban Khana (W) | 0.011 (0.017) | **0.406** (0.019), +508, -118 | agrees |
| Banteai Srei (W) | 0.010 (0.014) | **0.040** (0.021), +631, +67 | agrees |
| Banteai Srei (E) | 0.009 (0.014) | **0.029** (0.018), +462, +92 | agrees |
| Plei Ku (E) | 0.015 (0.022) | **0.224** (0.022), +69, +94 | agrees on the cell; 450 m off the usual shift |
| Kralanh (W) | 0.017 (0.025) | 0.024 (0.011), +534, +32 | agrees, weakly |
| Kralanh (E) | 0.018 (0.020) | 0.018 (0.012), -57, +810 | no verdict |
| Khong (W) | 0.011 (0.017) | 0.012 (0.017), +436, +111 | no verdict |

No stored cell passes its null. The two with no verdict rest on the print alone.

### Look-over page for the trial (not a test)

`serve_trial_561.py` (127.0.0.1:8799) draws each sheet from the trial file's nine points over a modern map, clipped to
the printed frame (`frame_km`, added to the file so that the nine corner-finder sheets do not draw their margins).
With `frame_km` the only neighbour overlaps left are the six whole-sheet-over-halves pairs. Order: moved, corner-finder,
provisional, south Laos, two disagreeing sheets (37), then the rest. Marks: `trial-check-561.json`, with the file's sha.

### Tue's look-over, first round (`trial-check-561.json`, 5 Dec; trial file sha256 7caf774e3dd5)

33 sheets marked: 32 yes, 1 no (**Kompong Som (W)**). Of the 37 listed first, 29 were marked (28 yes, 1 no) and 8 had
no picture. All 7 moved sheets: yes. The 5 south-Laos sheets: yes, although hand points put them about 1 km off.
So a yes means nothing grossly wrong; it is not a check of accuracy to a few hundred metres, and the page is not blind.

### Kompong Som (W): "maybe stretched" (Tue, 5 Dec). Exploratory

The frame is not. Its printed graticule, read off the whole-sheet picture (to about 0.5 km), puts the frame at
x 394.5-437.4, y 299.4-350.1 km; the trial uses 395-437.5, 300-350. It is a wide special cut ("Coupure speciale",
"Edition provisoire").

The content is uneven. The legend shows it compiled in north-south bands: air-photo sketches (a) on both sides, a staff
document (b) in the middle, which is mostly blank. The four hand points on the western band fit within 140-210 m with
their own shift, turn (-2.3 deg) and scale (+3.5%); that is fitted to those same points, with no independent check. The
two distinct points on the eastern band differ by 2.6 km north over 36 km. One placement cannot fit the sheet.

### Kompong Som (W), bent to points: rule written before the new clicks (Tue chose this, 5 Dec)

Six new points: four on the eastern band, two on the western, at places not clicked before. They join the seven old
pairs (six places).

* **Candidates** (`kso_fit_561.py`): the printed grid as in the trial; one shift-turn-scale for the whole sheet; one
  affine; one thin-plate spline; one shift-turn-scale for each band.
* **Score:** miss on a left-out place (a place clicked twice is left out whole).
* **Adopt** the candidate with the lowest median, only if that median is 500 m or less and no place misses by more than
  1,000 m (the round-two bar). Otherwise the sheet goes out on its printed grid with a note.
* **One clean check:** the western band fitted on the four old places predicts the two new western ones.
* **Publish form** (added before any real new click, as are the next two lines): shift-turn-scale or affine = 9 control
  points, order 1; thin-plate spline = the clicked places as control points with Allmaps `thinPlateSpline`. "Each band
  its own" would need two masks on one image, so it is **reported only** and cannot be adopted.
* **Reported, not a criterion:** how far each candidate moves the four frame corners from the printed grid.
* The click page is not blind: TODAY opens aimed from the nearest earlier click.

### Kompong Som (W): result on the new clicks (5 Dec, `kso-fit-561.json`, points `hand-points-561-2026-12-05-kso.json`)

12 places, 8 western and 4 eastern (the page asked for four new eastern ones; two landed there).

| Candidate | Left-out median | Worst |
|---|---|---|
| printed grid | 1178 m | 3965 m |
| one shift-turn-scale | 1447 m | 3205 m |
| one affine | 1356 m | 3112 m |
| thin-plate spline (best publishable) | 447 m | 2046 m |
| each band its own (reported only) | 333 m | 1418 m |

**Rule: not adopted** (worst place over 1,000 m). The sheet goes out on its printed grid with a note: provisional
sketch, content off by about 1.2 km typically and up to 4 km.

Clean check, western band fitted on its four old places, four new ones: 715, 16, 354, 1470 m. The earlier "western
band fits within 140-210 m" did not hold. The eastern band alone (shift-turn-scale) predicts each of its four places
within 315 m, so the earlier "the two eastern places disagree by 2.6 km" was a turn or stretch, not a contradiction.
Both lines are exploratory (read after the result).

### Publish package (5 Dec; `publish_live_561.mjs`, `publish_561.py`, `publish-561-report.json`, `publish-561-dryrun.log`)

**Warp form changed.** The site's map library (`@allmaps/transform` beta.52, `render` beta.83) reads `polynomial` with
`options.order: 2` as first order, so the trial file's curved fit would have been drawn straight (worst point per sheet
over the drawn frame, median 23.5 m, max 60 m). The package uses `thinPlateSpline` on the same nine points: median
5.7 m, max 9.1 m. The earlier "order-2, at most 0.3 m" holds only for a true order-2 fit. Tue's look-over page used
that fit; the difference is under 60 m.

Live annotations (337) each have an identical history copy in storage; a local copy of what is live is in
`vma-snapshots/261205-561-live-before-publish.json`.

**Dry run** (`publish-561-dryrun.log`): 340 ready, 0 refused; the writer compared every file's image size with the R2
`info.json` (340 reads, no Worker requests). A preload refused every request that was not a read. Held: the 8 listed
sheets not yet marked. `--method catalogue+calibration` is the closest allowed value; the shift goes in `--datum`.

| Ready, against what is live now | |
|---|---|
| Public sheets | 329 (none moves under 100 m; 147 by 100-500 m, 172 by 500 m-1 km, 4 by 1-10 km, 6 by about 75 km) |
| Draft sheets with no georeference yet | 11 (stay drafts; Kompong Som (W) and Ban Khana (W) are among them) |
| Never looked at on the check page | 307 |

**Public and about 75 km wrong today:** Khong (W), Kralanh (W) and (E), Banteai Srei (W) and (E), Plei Ku (E).

**Not done by the writer:** accuracy notes (no field the site shows; proposed texts are in the report), the name
corrections, catalogue region fields of the moved sheets, any Allmaps push, publishing the drafts.

**Checked before any apply (5 Dec, against `origin/main`).** The site prefers `annotation_url` over `allmaps_id`
(`mapBounds.ts`, `annotationUrl.ts`), so the stored file is what is drawn. `package-lock.json` has the same
`@allmaps` versions as the ones the warp test used. The site shows no note field the writer fills.

**Apply command, only with Tue's yes** (from the main checkout root; the preload keeps the size check off the Worker):

    VMA_ALLOW_WRITES=1 node --env-file=.env --import <wt>/scripts/indochine100k/guard_readonly_561.mjs \
      scripts/georef_write.mjs --apply --replace-public --origin script --method catalogue+calibration \
      --method-ref scripts/indochine100k/publish_561.py@<sha> --datum "<as in the dry run>" <files>

Roll back by storing the old annotations from `vma-snapshots/261205-561-live-before-publish.json` with the same writer
(each also has an identical history copy in storage).

### Fault found by Tue on the look-over page (5 Dec): a side taken one frame line out (exploratory)

**Pa-Kha (W)**, east side: the stored corners sit on the second frame line, about 20 px (170 m) outside the map edge
(printed 2 km grid: the neatline is the inner line). The sheet passed as "standard cell" because the odd-frame rule
only caught sides over 2.5% long. Effect: a strip of margin is drawn, and the content is squeezed by up to about 170-230 m
at that side. The earlier "trim lines follow the map edge on the sheets drawn" was judged on pictures too small to see this.

`frame_check_561.py` on the 141 sheets with a 1/3 picture, flags viewed by Claude: wrong on Pa-Kha (W) E, Cua Rao W (W) E,
Bac-Kan (W) W, Muong-Tè (W) S and W (inside the map), Lao-Bao (E) E (smaller). It can miss a side that sits on a grid
line inside the map. Of the 296 standard sheets, 80 have a side length 100 m or more off the median and 24 170 m or more;
some of that is paper, some this fault. 207 sheets are unchecked. The six public sheets filed about 75 km wrong were not
flagged. **Nothing is changed yet; the publish files still carry these errors.**

### Refined corners for all 348: rule written before the finder runs on them (Tue chose this, 5 Dec)

**What was missed.** `edge-finder-561.md` round 2 (3 Dec) froze a better corner finder (`refine_corner_561.py`,
`a4ac196e`): on 20 fresh sheets of Tue's blind clicks, median 1.0 px, p90 2.2, max 13.5, against 3.4 / 11.1 / 17.2 for
the stored corners. It failed its own bar on the max (13.5 > 12). The trial placement and the publish files used the
stored corners anyway.

**Application.** The frozen finder, unchanged, on all four corners of all 348 (it only looks within 60 px of the stored
corner). The trial rules are unchanged except that corners are the refined ones; the two scale constants are re-derived
the same way (median standard sheet); the shift stays (514, -27). The sheet JSONs are not edited.

**Checks that can fail** (`corners_all_561.py`):
1. Over the 296 standard sheets, the number with a side 12 px or more off the median must fall (now 80), and so must the
   count 20 px or more (24). The finder works corner by corner, so equal sides are not built in. If either does not
   fall, the refined set is not adopted.
2. The median miss on the 126 hand points must not rise by more than 10 m.

**Not decided by the machine.** A sheet where any side ends up 12 px further from the median than before is listed for a
look. Every sheet with a corner moving more than 12 px (about 100 m) is listed too. Pa-Kha (W) is the case that started
this, so it is not a test of it.

### Refined corners: result (5 Dec 2026; `corners_all_561.py refine | trial` -> `corners-all-check-561.json`)

All 1,392 corner windows fetched from the tiles host (3,724 requests in the last run). The finder reproduced the 20
frozen round-2 sheets to 0.0 px.

| Check written beforehand | Stored | Refined | |
|---|---|---|---|
| Standard sheets (296) with a side 12 px or more off | 80 | 66 | pass |
| ... 20 px or more off | 24 | 16 | pass |
| Median miss, 126 hand points (m) | 231 | 223 | pass (not over +10) |

So the rule adopts the refined set (`grid-trial-561-refined.json`). The median absolute side deviation rose, 4.42 to
4.63 px (not part of the rule). 63 sheets have a corner moved more than 12 px (130 corners).

**Look at all 130 moved corners (Claude, one reader, not blind).** Most land on the map's inner corner, where the stored
corner did not. Not all:
- **Made worse:** Phsar Oudong (E) and (W), Kompong-Cham (W): three corners each pushed 50-77 px into the margin; Pa-Kha
  (E) NE moved off a good corner.
- **Wrong before and after:** Savannakhet, Phu Dien Chau (E), Lang Son (E), Cam Pha ouest (W), Sam-Neua (E).
- **Unclear:** Paksane (W), Ha-Lang (W), Luan Chau.
- **Pa-Kha (W), the case that started this, is half fixed:** SE now on the inner line (x 4736), NE still on the outer
  one (x 4756; blank paper at that corner, so the finder had no colour to choose by).
- The other four known sheets (Cua Rao W, Bac-Kan W, Muong-Te W, Lao-Bao E): the moved corners are right, and one
  unmoved corner of each, looked at, is right too.

**Frame shape (exploratory, found after the checks passed; `corner_shape_561.py` -> `corner-shape-561.json`).** The
stored corners are exact parallelograms on every sheet, so they cannot show a single wrong corner. |NW+SE-NE-SW|:

| | sheets | median px | p90 px | max px |
|---|---|---|---|---|
| Tue's hand-clicked frames (rounds 1, 2) | 38 | 5.0 | 9.8 | 13.8 |
| Refined | 348 | 5.8 | 11.7 | 117.0 |

25 refined frames are further from a parallelogram than any hand-clicked one. The written checks counted side lengths
over many sheets and did not see this. With the by-eye list and the standard sheets still 20 px off on a side, **37
sheets need their corners looked at** (`to_click`).

**Not done:** marks not carried, publish files not rebuilt, nothing applied.

### Hand corners: rule written before any click (Tuệ chose this, 5 Dec; `corner_fix_561.py`)

This is a **fix, not a test**: these sheets were picked because the finder failed or cannot be trusted on them, so the
clicks are not pooled into any edge-finder score.

- **Sheets:** the 37 in `corner-shape-561.json` (`to_click`). All four corners of each, plus 10 repeats for click noise.
- **Blind:** 480 px windows moved off the expected corner by a random jitter; no sheet name or machine corner is sent to
  the page. The target is the corner of the thin inner frame line that the ticks stand on.
- **Use:** a clicked corner replaces the refined one on these sheets only (`corners-hand-561.json`; the refined file is
  not edited). A corner marked not found keeps the refined value. Where the trial treats a sheet as a corner-finder error
  and all four corners are clicked, they are fitted to the printed frame, not to the margin rectangle.
- **Checks afterwards:** (1) any of the 37 frames further than 13.8 px from a parallelogram is listed for a second look;
  (2) the hand-point median must not rise by more than 10 m; (3) the Pa-Kha (W) mask's east edge should be within 6 px
  of x 4737.

### Hand corners, round two: rule written before its clicks (5 Dec)

Round one: 126 of 148 corners clicked. My page instruction failed on sheets whose map is left blank at the corner, and
Tuệ marked those not found. After round one I looked at every saved click: two sit on the next line over (Sam-Neua (E)
SE, on the edge of the colour; Lang Son (E) SE, on the line below the 1500K line), the rest on their corners. This
choice of two is by eye, not blind. Round one's score (hand-point median 223 -> 226 m) is not applied.

- **Round two:** the 22 corners not found and those 2, same pictures, new order, own answers file (round one is not
  edited). The page says: click the corner of the small km-number box that points into the map; no box, where the two
  thin lines meet. A round-two answer replaces the round-one answer.
- **A corner still not found:** if it is the only one on its sheet, it completes the parallelogram of the other three,
  never the refined value. If two or more are missing, the whole sheet keeps its refined corners and is listed.
- **Corner-error sheets** with all four corners (clicked or completed) are fitted to the printed frame.
- **Reported in addition:** hand-point median per sheet, before and after, for the 37 that have hand points.
- **Check 1, second look at the 10 fully clicked sheets over 13.8 px:** every click is on its corner. Those frames are
  uneven by 14-24 px on the print or scan; the clicks are kept. The 13.8 px bar came from ordinary sheets.

### Hand corners, round three: rule written before its clicks (5 Dec)

After round two (147 of 148 corners; Lang Son (E) NW not found) I found two things.

- **A sheet my list missed.** Two sheets are catalogued as Phnom Penh (W) (one prints Prey Veng (W)). Both had a side
  over 20 px off, but `to_click` went by name and held one. The other (`00fecb6f`) gets its four corners now, so the
  hand set is **38 sheets**, not 37.
- **Lang Son (E) SE** was clicked, both rounds, on a second line 20 px below the one the SW click is on. Both bottom
  corners must be on one line, and the line that runs on into the 1500K box is the cell edge the placement fits. It is
  asked once more. This pick is by eye and by side length, not blind.

One page of five pictures; the instruction adds: two lines close together, take the one that runs on into the box.
Answers replace earlier ones, whichever line is clicked. Nothing earlier is edited.

### Hand corners: result (5 Dec 2026)

- 151 of 152 corners clicked over three rounds (38 sheets; click noise on 9 repeats at most 1.6 px). Lang Son (E) NW not
  found: completed as a parallelogram.
- **Check 1:** 13 sheets stay over 13.8 px from a parallelogram (14-24 px). I looked at the clicks on all 13: each sits
  on its corner, so the unevenness is in the print or scan.
- **Check 2:** hand-point median 223 m with the refined corners, 223 m with the hand corners (pass). Only two of the
  hand-clicked sheets have hand points: Savannakhet 182 -> 195 m, Svay-Rieng (E) 79 -> 83 m.
- **Check 3:** Pa-Kha (W) mask east edge at x 4737 (pass).
- **Trial from the final corners** (`grid-trial-561-hand.json`, sha 4f8a9adeaf0d): against the stored corners,
  standard sheets (296) with a side 12 px off 80 -> 62, 20 px off 24 -> 14; hand points median 231 -> 223 m, 75th
  percentile 540 -> 525 m. Seven corner-error sheets are now fitted to their printed frame.
- **Open:** Lang Son (E) SE sits on the lower of two lines in all three rounds; the SW corner is on the upper one, which
  is the line into the 1500K box. The click is kept, as the rule says. Choosing the upper line would move that sheet's
  SE and NW corners by 173 m and leave the other two and the centre.
- Marks: 32 carried, 11 sheets to look at again. Publish files rebuilt: 337 ready, 11 held, none applied.

## South Laos with each sheet's own height shift: rule written before the comparison (Tuệ chose this, 5 Dec)

**Not blind.** On 4 Dec, in the live placement, the height fits of these sheets and Tuệ's hand points roughly agreed
(Haute Sé Kong (E): 1521 / -337 against 1580 / -312). The grid-placement height values (`terrain-grid-561.part*.json`)
exist but I have not compared them with the points.

- **Sheets:** the five with hand points: Attopeu (W) and (E), Haute-Sé Kong (W), Haute Sé Kong (E), Ban Phone (E)
  (one point only).
- **A:** the trial from the final corners (`grid-trial-561-hand.json`), shared shift +514 E, -27 N m.
  **B:** the same, with each sheet's own height shift in place of the shared one, if it passes the null test.
- **Measure:** median miss over each sheet's hand points.
- **Pass:** B is closer than A on at least 4 of the 5 sheets, **and** the median over all their points is under 500 m.
  Otherwise no sheet takes its own height shift.
- **Reported:** the top-half and bottom-half fits (how shaky the shift is), and how far the corners moved since the
  height fit was made (it used the stored corners).

**Result: pass** (`laos-height-561.json`). Own shift closer on 5 of 5; median over the 14 points 1157 -> 370 m.
Haute Sé Kong (E) 1050 -> 174, Attopeu (E) 1242 -> 200, Attopeu (W) 1293 -> 544, Haute-Sé Kong (W) 1180 -> 797,
Ban Phone (E) 1364 -> 986 (one point). Where the miss stays high, the top and bottom halves also disagree (500-770 m on
Attopeu (W) and Haute-Sé Kong (W)): one shift cannot fix uneven drawing. Not blind. **Nothing applied.**

Thirteen of the 125 passing height fits sit more than 250 m from the shared shift. Eight without hand points: Kon Plong
(W) and (E), Son Ha (W), Dak Sut (W), Ban Keng Say (E), Bên Giang (W), Mu Gia (W) and (E). Their height values are on
record (`terrain-grid-561.part*.json`) before any point is clicked on them, so points there would be a forward test.
Mu Gia and Bên Giang look shaky (halves differ by over 1 km, weak correlation).

## Forward test of the own height shift: rule written before any click (Tuệ chose this, 5 Dec)

- **Sheets:** Dak Sut (W), Ban Keng Say (E), Kon Plong (E). No hand points exist on them.
- **Predictions, frozen:** each sheet's `east_m`, `north_m` in `terrain-grid-561.part0.json` (sha256 18345b2b9ca6) and
  `part1.json` (ad3db12008c1). They are not shown on the page.
- **Points:** Tuệ clicks 4 per sheet, old sheet then satellite, one in each quarter (`/measure?set=fwd`, round 4 in
  `approve-561-points.json`). The old sheet is shown in its live placement. A sheet needs at least 3.
- **A:** trial from the final corners with the shared shift. **B:** the same with the sheet's own height shift.
  Median miss per sheet.
- **Pass:** B closer than A on all 3 sheets, **and** the median over all points under 500 m. Fewer than 3 points on a
  sheet: no verdict. If it fails, no sheet takes its own shift without a new decision.
- **If it passes:** sheets whose height fit passes the null test, sits over 250 m from the shared shift and whose
  halves differ by under 1 km take their own shift. That leaves out Bên Giang (W) and Mu Gia (W) and (E).

**Result: pass** (`laos-forward-561.json`; copy of the points beside it). Own shift closer on 3 of 3; median over the 12
points 1062 -> 440 m. Per sheet: Dak Sut (W) 1103 -> 388, Ban Keng Say (E) 1683 -> 1170, Kon Plong (E) 461 -> 303.
Two points are 6-7 km from both placements (the fourth on Dak Sut (W) and on Ban Keng Say (E)) and look like pairs that
are not the same feature. Both are kept; the medians barely feel them. Ban Keng Say (E) stays poor in the north-south
direction (its halves differ by 759 m).

**Applied to the trial (not to the site), 5 Dec.** The ten sheets the rule names took their own shift: Kon Plong (W),
(E), Son Ha (W), Dak Sut (W), Ban Keng Say (E), Ban Phone (E), Attopeu (W), (E), Haute-Sé Kong (W), Haute Sé Kong (E).
Trial sha cbf6a4ba04f3. Notes on the test: the page told Tuệ the old placement could be about 1 km out, not which way.

- Same 126 hand points (round-4 points are not among them): median 223 -> 211 m, 75th percentile 525 -> 388 m. These
  points helped choose the rule. Leaving out the five south Laos sheets that have points (112 left): 201 m.
- **Seams opened** (shift difference at a shared edge; + gap, - overlap): up to +1360 m (Haute-Sé Kong (W) / Ban Song
  Kon (E)), +-1180 m (Ban Phone (E)), -1120 m (Attopeu (E) / Ban Keng Say (E)), -1030 m (Attopeu (E) / Dak To (W)). The
  neighbours stay on the shared shift; moving them would need its own rule.
- Ban Keng Say (E) still misses by about 1.2 km, mostly north-south; it moves because it meets the rule.
- Marks: 56 carried, the ten wait for Tuệ. Publish files: 338 ready, 10 held; the ten will go to `ready-own/`, which
  needs its own `--datum` text.
- Corners moved since the height fit was made (largest per sheet): Dak Sut (W) 5.8 px, Son Ha (W) 4.8 px, Ban Keng Say (E) 5.9 px, Kon Plong (E) 4.4 px, Kon Plong (W) 6.0 px (the south Laos five: 4-8 px).

## What the south Laos sheets are, from their own headers (5 Dec, found after Tuệ asked why they look wrong)

- All ten own-shift sheets print **"Edition Provisoire"** and were compiled from **1950 R.A.F. air photos at 1:50,000**:
  a planimetric sketch ("esquisse planimétrique") or a photo mosaic; Kon Plong (W) is part ground survey (1935-38), part
  sketch. They show general ridge lines. The pale tilted bands across Haute-Sé Kong (W), (E) and their neighbours are on
  the paper (I looked at the scans): ground left blank, which I read as gaps between photo strips.
- Neighbours read: Lao-Bao (W) (ground survey 1911-13) and Saravane (E) (survey 1929-31, part updated) sit within 70 m
  of the shared shift. But photo-based sheets are not all off: An Diêm (W), a mosaic, sits within 120 m too.
- **Ban Song Kon (E)** is a mosaic from the same missions (68 and 69) as Haute-Sé Kong, and **Ban Phone (W)** is a sketch.
  Neither has a height fit or a hand point. They stay on the shared shift, so their seams with the moved sheets may be
  our doing rather than the map's. Untested.
- Reading (exploratory): this fits the earlier finding that the error is in the map content. A sketch laid down from
  photo strips need not share one offset, which would explain halves of a sheet disagreeing.

## The own shifts tear sheets from their neighbours (Tuệ, 5 Dec: "this should meet")

- On the scans, Haute-Sé Kong (W)'s north edge joins the ground-surveyed Lao-Bao (W): two river crossings and a path
  carry straight across (read by me on 1/3 pictures, about +-30 m).
- On the ground, with the lower sheet on the **shared** shift they meet within 12-105 m east and 26-32 m south. With its
  **own** height shift it lands 1.26-1.35 km east and 540 m south of the join.
- The hand points already showed it: the one point near that north edge (3% down) needs +34 E, +11 N beyond the shared
  shift; the two lower down need +700 to +1,590 E. The sheet's median hid this.
- So the error varies inside the sheet. Both own-shift tests scored points inside sheets and never looked at an edge:
  their pass does not support moving a whole sheet. I should have checked the seams before applying it.
- Not checked: the edges of the other nine. Nothing applied to the site.

**Withdrawn (5 Dec):** the whole-sheet own shift. The two point-test results stand as written, but nothing takes an own
shift (`own-shift-withdrawn-561.json`); the ten sheets are back on the shared shift. The 211 m figure above no longer
applies: the trial's hand-point median is 223 m again. No bend is fitted to these sheets after the fact.
- Restored (5 Dec): trial file byte-identical to 4f8a9adeaf0d; 61 of Tuệ's marks valid again; publish files 348 ready,
  0 held; test run 348 ready, 0 refused, nothing written.
- Joins among the nine sheets Tuệ pointed at (top row and left column read by Tuệ as right): shared corners differ by
  at most about 60 m on the ground (0.6 mm on paper).
- **Warning notes do not go public.** `publish_561.py` writes its notes only into the report (`notes_proposed`);
  the annotation files carry none and `georef_write.mjs` has no field for one. This includes Kompong Som (W), whose
  rule says "with a note". Adding them is a separate edit to the map records, not written.
- The joins evidence is the two river crossings and a path at Haute-Se Kong (W) / Lao-Bao (W) (12-105 m); frame
  corners meeting is mostly built into one grid and one shift. Ban Song Kon (E) and Ban Phone (W) are unmeasured.

## Published, 5 Dec (Tuệ's yes)

- 348 sheets written with `georef_write.mjs --apply --replace-public`: trial `4f8a9adeaf0d`, method-ref
  `scripts/indochine100k/publish_561.py@838ff783`. Nothing sent to Allmaps.
- The first run stopped at sheet 208 on a network error (`publish-561-apply.log`); the other 141 were run again
  (`publish-561-apply-2.log`, 141 stored, 0 refused). Sheet `9931b535` has two version rows from this run for that reason.
- Checked after, against live data (`publish-561-verify.json`): live annotation equals the file for 348 of 348; map box
  and annotation address set on all; 337 public and 11 draft, no status changed; public sheet centres moved by a median
  503 m; the six misfiled sheets moved 74.5-75.5 km and maparchive.vn serves their new placement.
- Rollback: the live state from before is kept outside the repo (checked unchanged just before writing).
- No warning notes were published.

## Correction, 5 December: what "before" meant in the 654 m figure
The "live" view the points were clicked on drew our pipeline's stored corners. 29 of the 35 sheets had that placement on
the site. **Six were drafts that had never been placed on the site** (median miss of their stored corners 3,153 m).
On the 29 sheets the site showed (99 points): **before 565 m, published 210 m, closer on 29 of 29**. The all-sheet pair
(654 -> 223 m) mixes the two. Checked by `blind_561.py check-score` (backup file against the recorded misses: 4 m at worst).
