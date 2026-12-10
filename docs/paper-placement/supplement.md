# Supplementary material: Can a placed map check itself?

*Detail moved out of the main text. Every number has a row in `docs/paper-placement/claim-ledger.md`.*

## S1 Projection and placement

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
graticule of the time is read as if it were WGS 84; any part of the shift that comes from this is not separated from the measured shift.

**From cell to ground.** For $(u, v)$ on an even grid over the cell ($5 \times 5$ points on the first edition, $3 \times 3$ on the second) the pixel point $\mathbf{p}(u,v)$
is the bilinear blend of the four neatline corners and the grid point is
$\mathbf{g}(u,v) = (X_W + u(X_E - X_W),\; Y_N - v(Y_N - Y_S))$. Each grid point goes through the inverse projection and
the edition shift; the 25 or 9 pairs are stored as a thin-plate spline (Allmaps) with the neatline as mask. On the second edition the
published ground points come from a first-order fit of the cell to the four found corners, so they leave the exact grid by a few metres
(main text §7, *Corners as published*).

**The shift** is applied after the inverse projection: $\lambda \mathrel{+}= \delta_e / (R_N \cos\varphi)$,
$\varphi \mathrel{+}= \delta_n / R_M$, with $R_N, R_M$ the prime-vertical and meridian radii.

## S2 The height fit

The scan is reduced 3 times. With $c = R - B$ and $\tilde c$ its 15 px local median, $d = c - \tilde c$ and
$F = G_{2} * \max(d, 0) - G_{2} * \max(-d, 0)$ (brown relief positive, blue drainage negative; $G_\sigma$ a Gaussian
of $\sigma$ reduced px), kept inside the neatline inset by 25 px. The modern elevation $z$ (Copernicus GLO-30) is
resampled into the sheet's pixel frame and band-passed, $D = G_4 * z - G_{12} * z$. The sheet's offset is
$\hat{\mathbf t} = \arg\max_{\|\mathbf t\|_\infty \le 80} \mathrm{NCC}(F, D_{\mathbf t})$ (about $\pm 2$ km). Accepted
only if the peak beats every null: $D$ displaced by 6, 9 and 12 km in 8 directions (24 nulls; nulls over sea or flat
ground skipped). Edition shift = median of accepted sheets' offsets; 95% interval from 5,000 bootstrap resamples of
sheets. Code: `scripts/indochine100k/terrain_pool_561.py`.

## S3 Statistics and their rules

| Quantity | Statistic | Interval or test | Rule file in `docs/research/` (committed before the data) |
|---|---|---|---|
| Edition shift from heights | median of accepted sheets' offsets | bootstrap, 5,000 resamples of sheets | `terrain-coast-561.md` |
| Height fit accepted | peak NCC above all 24 nulls | per sheet | same |
| Blind sheet error $e_s$ | median over the sheet's points | - | `blind-test-561.md`, `grid-test-325.md`, `blind-test-25k.md` |
| Blind test | median of $e_s$ over sheets | bootstrap, 10,000 resamples of sheets, seeded | same |
| Grid turn | slope of fitted against predicted turn | 95% interval; pass if it holds 1 and not 0 | `terrain-coast-561.md` |
| Three-parameter datum | leave-one-out error against the flat shift | bar: at least 10% lower | `terrain-coast-561.md` |
| Corner finders | per-corner pixel error against blind clicks | median, p90, worst; refusal = no answer | `edge-finder-561.md`, `place-61-325.md` |
| Lineage (S4) | residual of each sheet's offset from the edition shift | Mann-Whitney U, one-sided; pass $p < 0.05$ and median ratio ≥ 1.5 | `lineage-100k.md` |
| Reader repeatability | median distance between a click and its repeat | - | in each blind-test rule |

## S4 Exploratory: does a sheet's offset follow its survey source?

Rule first (`docs/research/lineage-100k.md`). On the second edition, each sheet's own offset from its height fit was
compared with the source its margin prints. Unclear on the pre-set test: air-photo and mosaic sheets 84 m from the
shared shift at the median, ground-survey sheets 64 m (ratio 1.31, p = 0.07); the year of the ground survey explains
none of the spread. Looked at afterwards, the difference is in the tail: 1 of 49 ground-survey sheets lies over 300 m
from the shared shift, against 8 of 51 air-photo sketches and 2 of 4 mosaics, most of them sketches from the RAF
missions of 1950. One shift per series holds; the margin note says which sheets a person should look at.

## S5 The second-edition far-off sheets (exploratory)

All four second-edition blind-test sheets over 600 m print that they have no ground survey (two air-photo sketches,
two photo mosaics). Grouped by that note after scoring, the 11 ground-survey sheets have median 217 m and none over
321 m; the three mosaics median 1,380 m. A lead for a fresh test, not a result.

## S6 Detail moved from the main text

**Kilometre values (§4, step 2).** A model read the kilometre values from crops while seeing the expected value and
answering agree or disagree, so those reads are not blind. A blind check afterwards, set first, had the author type the
printed values on 40 random corners of the 152 sheets placed this way, plus 4 crops with an edited digit. 1 of 40
disagreed (exact one-sided 95% upper bound 11%), and there the print shows the model was right; all 4 edits were caught.

**1:25,000 corner page (§5.4).** Both automatic frame finders failed on these frames because the neatline runs past the
corner into the margin. An AI agent proposed each corner and the author answered yes or no, clicking where the answer was
no: 64 corners, 19 clicked, 4.5 minutes. The page held planted wrong items: five wrong corner marks were all refused;
one wrong value was accepted, which changes nothing here because corner values come from the sheet's transcription,
never from a yes.

**Blind-audit sheet error (§4, step 5).** $e_s = \operatorname{median}_j \lVert \mathbf{x}_{sj}^{\mathrm{ground}} -
\mathbf{x}_{sj}^{\mathrm{placed}} \rVert$ over the points $j$ of sheet $s$; the test statistic is the median of $e_s$
over sheets, with a 95% interval from a seeded bootstrap over sheets (S3).

**Origin-error pattern (§7).** Rule set first. The 112 accepted sheets within 250 m of the median sit at a constant 17.5"
east (sd 1.7"), with no trend with distance from Hanoi (+0.02" per 100 km, 95% interval -0.10 to +0.14) or with
latitude, as an origin-longitude error predicts. With the 13 far sheets of southern Laos and the Annamite border
included, the east offset trends with distance (+0.43" per 100 km, 0.03 to 1.02) and the test fails. Among the 112, the
north offset rises 0.40" per 100 km (0.27 to 0.52), found after the split: an origin error is not the whole of the shift.

**Rule and result files (§9)**, all in `docs/research/`: `edge-finder-561.md`, `terrain-coast-561.md`,
`osm-check-561.md`, `blind-test-561.md`, `first-edition-325.md`, `place-61-325.md`, `grid-test-325.md`,
`blind-test-25k.md`.

## S7 How automated placements are judged, all eight works

The full form of Table 1; column names as there.

| Work | Route | Reported quality | Abstains | Fresh threshold | Independent random check |
|---|---|---|---|---|---|
| Allord et al. 2014 (USGS) | control marks | residual under one line width | yes (fails gate) | yes | no |
| Heitzler et al. 2018 | read coordinates | 95.6% of symbols; person checks every sheet | no | - | no |
| Gede et al. 2022 | sheet number | corner detection, judged by the frame's own proportions: error under 1% of sheet size on 89% | rejects unread IDs | - | no |
| Milleville et al. 2022 | place names | 316 m mean at corners vs official outlines | no | - | no (outlines) |
| Luft and Schiewe 2021 | symbols | 101 m median at corners, inside the assumed frame | - | - | no |
| Wu et al. 2026 | road junctions, VLM-named | error at the matched control points | - | - | no |
| Vaienti et al. 2025a | keypoints | RMSE under 1% of diagonal on 71 of 86 | yes (100 points) | no (set on the test maps) | no (hand placements) |
| This paper | printed cell + heights | blind median per sheet (end to end); finder errors on blind clicks | yes (steps 1-3), not each bounded | audit yes; step gates mixed | yes (random sheets) |
