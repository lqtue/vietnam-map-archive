# Supplementary material: Automatic georeferencing of the Indochina 1:100,000 topographic map series and an assessment of its positional accuracy

*Detail moved out of the main text. Every number has a row in `docs/paper-placement/claim-ledger.md`.*

## S1 Projection and georeferencing

**Grades to degrees.** A printed longitude $G_\lambda$ and latitude $G_\varphi$ (centesimal grades east of Paris)
convert to degrees east of Greenwich as $\lambda = 0.9\,G_\lambda + \lambda_P$, $\varphi = 0.9\,G_\varphi$, with
$\lambda_P = 2.3372291667^\circ$ (2°20′14.025″).

**Bonne.** Clarke 1880 (IGN) ellipsoid ($a = 6\,378\,249.2$ m, $1/f = 293.4660213$, $e^2 = 2f - f^2$), central
meridian $\lambda_0 = 115^\mathrm{g}$ east of Paris ($105.8372291667^\circ$ E), standard parallel
$\varphi_1 = 19^\mathrm{g} = 17.1^\circ$ N. With $m(\varphi) = \cos\varphi / \sqrt{1 - e^2 \sin^2\varphi}$ and
$M(\varphi)$ the meridian arc from the equator (Snyder 1987, pp. 138-140):

$$\rho = \frac{a\,m(\varphi_1)}{\sin\varphi_1} + M(\varphi_1) - M(\varphi), \qquad
\theta = \frac{a\,m(\varphi)\,(\lambda - \lambda_0)}{\rho},\qquad
E = \rho \sin\theta, \qquad N = \frac{a\,m(\varphi_1)}{\sin\varphi_1} - \rho\cos\theta .$$

Printed values are $X = E + 700$ km, $Y = N + 1\,000$ km. PROJ:
`+proj=bonne +lat_1=17.1 +lon_0=105.8372291667 +x_0=700000 +y_0=1000000 +ellps=clrk80ign`. The Clarke 1880
graticule of the time is read as if it were WGS 84; any part of the offset that comes from this is not separated from the measured offset.

**From grid cell to geographic position.** For $(u, v)$ on an even grid over the cell ($5 \times 5$ points on the first edition, $3 \times 3$ on the second) the pixel point $\mathbf{p}(u,v)$
is the bilinear blend of the four neatline corners and the grid point is
$\mathbf{g}(u,v) = (X_W + u(X_E - X_W),\; Y_N - v(Y_N - Y_S))$. Each grid point goes through the inverse projection and
the correction of the edition; the 25 or 9 pairs are stored as a thin-plate spline (Allmaps) with the neatline as mask. On the second edition the
published ground points come from a first-order fit of the cell to the four found corners, so they leave the exact grid by a few metres
(main text §7, *Frame geometry*).

**The correction** is applied after the inverse projection: $\lambda \mathrel{+}= \delta_e / (R_N \cos\varphi)$,
$\varphi \mathrel{+}= \delta_n / R_M$, with $R_N, R_M$ the prime-vertical and meridian radii.

## S2 Relief matching

The scan is reduced 3 times. With $c = R - B$ and $\tilde c$ its 15 px local median, $d = c - \tilde c$ and
$F = G_{2} * \max(d, 0) - G_{2} * \max(-d, 0)$ (brown relief positive, blue drainage negative; $G_\sigma$ a Gaussian
of $\sigma$ reduced px), kept inside the neatline inset by 25 px. The modern elevation $z$ (Copernicus GLO-30) is
resampled into the sheet's pixel frame and band-passed, $D = G_4 * z - G_{12} * z$. The sheet's offset is
$\hat{\mathbf t} = \arg\max_{\|\mathbf t\|_\infty \le 80} \mathrm{NCC}(F, D_{\mathbf t})$ (about $\pm 2$ km). Accepted
only if the peak beats every null: $D$ displaced by 6, 9 and 12 km in 8 directions (24 nulls; nulls over sea or flat
ground skipped). Edition offset = median of accepted sheets' offsets; 95% interval from 5,000 bootstrap resamples of
sheets. Code: `scripts/indochine100k/terrain_pool_561.py`.

## S3 Statistics and their rules

| Quantity | Statistic | Interval or test | Rule file in `docs/research/` (committed before the data) |
|---|---|---|---|
| Edition offset from relief matching | median of accepted sheets' offsets | bootstrap, 5,000 resamples of sheets | `terrain-coast-561.md` |
| Relief match accepted | peak NCC above all 24 nulls | per sheet | same |
| Blind sheet error $e_s$ | median over the sheet's points | - | `blind-test-561.md`, `grid-test-325.md`, `blind-test-25k.md` |
| Blind test | median of $e_s$ over sheets | bootstrap, 10,000 resamples of sheets, seeded | same |
| Grid turn | slope of fitted against predicted turn | 95% interval; pass if it holds 1 and not 0 | `terrain-coast-561.md` |
| Three-parameter datum | leave-one-out error against the single translation | criterion: at least 10% lower | `terrain-coast-561.md` |
| Corner detectors | pixel error per corner against blind measurements | median, p90, maximum; abstention = no answer | `edge-finder-561.md`, `place-61-325.md` |
| Lineage (S4) | difference of each sheet's offset from the edition offset | Mann-Whitney U, one-sided; pass $p < 0.05$ and median ratio ≥ 1.5 | `lineage-100k.md` |
| Operator repeatability | median distance between a point and its repeat | - | in each blind-test rule |

## S4 Exploratory: does a sheet's offset follow its survey source?

Rule first (`docs/research/lineage-100k.md`). On the second edition, the individual offset of each sheet from relief matching was compared with the source its margin prints. The test set in advance was inconclusive: air-photo and mosaic sheets lie 84 m from the common offset at the median, ground-survey sheets 64 m (ratio 1.31, p = 0.07); the year of the ground survey explains
none of the spread. Looked at afterwards, the difference is in the tail: 1 of 49 ground-survey sheets lies over 300 m from the common offset, against 8 of 51 air-photo sketches and 2 of 4 mosaics, most of them sketches from the RAF
missions of 1950. One offset per series remains adequate, and the margin note indicates which sheets deserve inspection.

## S5 Second-edition sheets with large errors (exploratory)

All four second-edition blind-test sheets over 600 m print that they have no ground survey (two air-photo sketches,
two photo mosaics). Grouped by that note after scoring, the 11 ground-survey sheets have median 217 m and none over
321 m; the three mosaics median 1,380 m. This grouping is a hypothesis for a new test and not a result.

## S6 Detail moved from the main text

**Kilometre values (§4, step 2).** A model read the kilometre values from crops while seeing the expected value and
answering agree or disagree, so those reads are not blind. In a later blind check, with its rule written in advance, the author typed the
printed values on 40 random corners of the 152 sheets placed this way, plus 4 crops with an edited digit. 1 of 40
disagreed (exact one-sided 95% upper bound 11%), and there the print shows the model was right; all 4 edits were caught.

**1:25,000 corner page (§5.4).** Both automatic frame detectors failed on these frames because the neatline runs past the
corner into the margin. An AI agent proposed each corner and the author accepted or corrected it: 64 corners, 19 corrected, 4.5 minutes. The page held planted errors. All five wrong corner marks were rejected. One wrong value was accepted. This does not affect the result, because the corner values came from a separate transcription.

**Sheet error in the blind tests (§4, step 5).** $e_s = \operatorname{median}_j \lVert \mathbf{x}_{sj}^{\mathrm{ground}} -
\mathbf{x}_{sj}^{\mathrm{placed}} \rVert$ over the points $j$ of sheet $s$; the test statistic is the median of $e_s$
over sheets, with a 95% interval from a seeded bootstrap over sheets (S3).

**Origin-error pattern (§7).** Rule fixed in advance (`docs/research/origin-pattern-561.md`). A model passes if its 95%
interval includes 0 and both ends imply less than 2" (60 m) over the range of the data; it is killed if the interval excludes
0 and the point estimate implies 2" or more. The pattern holds only if M1, M2, M3 and both terms of M5 pass. Verdict on the
primary set: **kill**.

| Model | Primary, 125 sheets | Status | Without the 13 far sheets, 112 | Status |
|---|---|---|---|---|
| M1 east on distance | +0.43" per 100 km (+0.03 to +1.02) | kill | +0.02" (-0.10 to +0.14) | pass |
| M2 east on latitude | -0.49" per deg (-1.00 to -0.09) | kill | +0.003" (-0.09 to +0.10) | pass |
| M3 north on distance | +0.23" per 100 km (-0.03 to +0.45) | unclear | +0.40" (+0.27 to +0.52) | kill |
| M5 rotation | +27.0" (+11.5 to +47.0), 139 m at 1,058 km | kill | +8.9" (+4.0 to +13.7), 46 m | unclear |
| M5 scale | -8e-6, -9 m at 1,058 km | unclear | -7.6e-5, -81 m at 1,067 km | kill |

The 13 far sheets (over 250 m from the pooled median of the 125) lie in southern Laos and along the Annamite border. The
112-sheet set is a sensitivity analysis chosen after the primary result. Eleven of the 119 pool sheets of §5.2 are among
the 13; the two sets differ because the pool also requires acceptance under both placements and a standard frame.

**Clarke 1880 read as WGS 84 (§7; post hoc, after the north trend was seen; `docs/research/review-analyses-2026-12-10.md`).**
The sheets are placed by reading Clarke 1880 (`clrk80ign`) latitudes and longitudes as WGS 84. We modelled this as a local
datum whose origin, the Mirador (taken as the Flag Tower of Hanoi, 21.0325 N, 105.8397 E), has the same coordinates and
ellipsoidal height 0 on both ellipsoids, with the geocentric translation solved there. At the centres of the 112 sheets the
model predicts east offsets of -9 to +8 m and north offsets of -13 to +80 m (5th-95th percentile), and a north slope of
+0.32" per 100 km from Hanoi (+0.30 to +0.34 for an origin height of -30 to +30 m), against the measured +0.40". Other
models of the same substitution (for example, keeping geodesic distance and azimuth from the origin) give different
slopes, and the effect follows change in latitude more than distance. The model is a candidate for the north trend, not a
test of it. Deflection of the vertical was not computed.

**Frame geometry (§7).** On the second edition, the printed corner lies a median of 12 m from the published parallelogram
corner (90th percentile 25 m). On the first edition, a later review moved 153 corners on 73 of 218 sheets, by a median of 9 px
and up to 40 px. Rebuilt from the printed corners after the blind tests, the ground error stayed at 209 m over the 80 points of
the second edition and changed from 197 to 195 m over 50 points of the first. One of the two first-edition point sets became
worse, from 198 to 220 m, and failed its criterion.

**Rule and result files (§9)**, all in `docs/research/`: `edge-finder-561.md`, `terrain-coast-561.md`,
`osm-check-561.md`, `blind-test-561.md`, `first-edition-325.md`, `place-61-325.md`, `grid-test-325.md`,
`blind-test-25k.md`.

**Clarke 1880 read as WGS 84 (§7).** After seeing the north trend, we modelled one possible cause: our method reads Clarke 1880 coordinates as WGS 84. With a datum fixed at the Mirador, this substitution gives 0.32" per 100 km in the north (0.30-0.34 for an origin height of -30 to +30 m), close to the measured trend. Its size depends on how the substitution is modelled, so it remains a candidate, not an explanation.

**Frame geometry (§7).** The printed frames are not exact parallelograms, although the published frames are. On the second edition, the printed corner lies a median of 12 m from the published one. On the first edition, a later review moved 153 corners on 73 of 218 sheets, some of which had been placed on the wrong line of the frame. We rebuilt both editions from the printed corners after the blind tests. The gaps between sheets became smaller, but the ground error did not clearly change (Supplement S6). These rebuilt versions are not published, and the figures in this paper do not refer to them.

## S7 Evaluation of automated georeferencing, all studies

The full form of Table 1; column names as there.

| Study | Route | Reported quality | Abstains | Threshold set in advance | Independent check on random sheets |
|---|---|---|---|---|---|
| Allord et al. 2014 (USGS) | control marks | residuals within one line width | yes | yes | no |
| Heitzler et al. 2018 | printed coordinates | 95.6% of symbols read correctly | no | - | random sheets, but no ground error |
| Gede et al. 2022 | sheet number | corner detection, judged by the frame's own proportions: error under 1% of sheet size on 89% | rejects unread IDs | - | no |
| Milleville et al. 2022 | place names | mean corner error 316 m against official outlines | no | - | no (official outlines) |
| Luft and Schiewe 2021 | symbols | 101 m median at corners, inside the assumed frame | - | - | no |
| Wu et al. 2026 | road junctions, VLM-named | error at the matched control points | - | - | no |
| Meijers and Schoonman 2025 (MapEdge) | sheet frame and index | corners within a few pixels of manual corners; its checks decline doubtful sheets | yes | yes | no |
| Chazalon et al. 2021 (ICDAR MapSeg) | benchmark: map frame and graticule intersections | Hausdorff distance (frame); F0.5 area under the threshold curve (intersections) | - | - | held-out test sheets, no ground error |
| Goldman et al. 2025 (DARPA/USGS 2022) | benchmark: maps of unknown location | median RMSE 1.1 km | - | - | held-out maps |
| Vaienti et al. 2025 | image keypoints | RMSE under 1% of the diagonal on 71 of 86 maps | yes (100 matches) | no (derived from the evaluation maps) | no (manual georeferencing) |
| This paper | printed coordinates, sheet index, relief and a second edition as witnesses | planted errors accepted; median ground error per sheet, blind | yes (every step) | yes for the tests; not for development steps | for the published placements; not yet for the pipeline's output |

## S8 Checks that failed or were withdrawn

*Table S8. Checks that failed or were withdrawn (moved from the main text, draft 9.2).*

| Check | Edition | Result |
|---|---|---|
| Corner detector, two rounds | 2nd | failed on the largest error (§5.1) |
| Printed coordinate ticks as a second position | 2nd | 86 of 112 sheet pairs agree, 80% required: failed |
| Coastlines as a check of the offset | 2nd | 1 of 3 sheets: dropped |
| Individual offsets from relief, southern Laos | 2nd | passed two point tests, failed at the edges: withdrawn |
| Local deformation of Kompong Som (W) to its points | 2nd | failed |
| Corner detectors 1 and 2 | 1st | failed (median 8.1 px against 8; whole sheets missed) |
| Ron (W) from grade crossings | 1st | failed: the page asked for a line outside the frame |
| Automatic score for edge matching | both | failed: 52 of 81 good edges unscored, 12 of 29 wrongly flagged |
| Survey keys transcribed by the model, checked yes or no | 1:25k | both planted errors accepted: not used as evidence |


## S9 An earlier first-edition test

Before the grid placement, a blind test drew 20 sheets from the 155 first-edition sheets then published from their grade lines. The same correction reduced the median point error from 512 to 177 m and was closer on 18 of 20 sheets, which met its criteria. The 90th percentile did not improve (995 to 1,015 m). With its unscorable sheets counted as not closer, the result was 18 of 25, which would have failed. The rule is in `docs/research/first-edition-325.md`.


## S10 Pull toward the imagery window, and departures from the rules

**Pull toward the imagery window (§5.3).** Because the imagery window follows a placement, the operator might be drawn toward it. We tested this after the fact. We regressed each point's error on the hidden displacement of its window. No test showed a pull toward the placement under test. On the second edition the estimate pointed away from it (slope -0.07, 95% interval -0.18 to 0.01). On the 1:25,000 series there was a small pull toward the uncorrected placement (0.09, 0.00 to 0.21), which works against the correction. This test cannot reach the unscorable sheets.

**Departures from the rules (§7).** Four departures occurred. (1) The second-edition test stopped at 27 scored sheets. The rule required three more reserve sheets, but their images had not been prepared. The decision was recorded before any error was computed, and 27 exceeds the required minimum of 25. (2) On the 1:25,000 series, the rule allowed replacement only for an unreadable corner. Viet Tri (W) had one usable point and was replaced by Nam Dinh (W). If Viet Tri counts as not closer, the result is 10 of 11. (3) The 1:25,000 corner page was used although its single planted value error was accepted. The values came from a separate transcription, not from that page. (4) The author began the first-edition test without explicitly confirming its criteria. None of these departures changes a verdict.

## S11 The first edition in the pipeline's stages

The step-and-check chart and the sheet flow of the first edition (reference run `2026-12-14-frame-own-1st`) are kept as
code in `work/placement/ARCHITECTURE.md` §3.2-3.3: 218 sheets in the run; corner check stops 1, frame checks 16, cell
checks 1 (Oudong (E), whose print contradicts the catalogue); the print confirms the cell of 150, the twin 4; 46 go to
the typing page, of which 34 are placed from typed values and 12 stop at the cell checks. Each frame is computed from the
sheet's own evidence (confirmed cell or typed values); every placed frame equals the published one.

## S12 One cell rule for both editions

Rule and results: `docs/research/cell-rule-corpus.md`. The catalogue cell stands if the print or the twin confirms it and
neither contradicts it. Planted cells placed: 0 of 1,568 (1st edition) and 0 of 2,784 (2nd). Placed against today's
rules: +4 on the 1st edition, -12 on the 2nd (302 against the 314 of the run at the time). The twin is therefore used only inside the first
edition's rule.
