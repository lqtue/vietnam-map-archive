# Supplementary material: Semi-automated georeferencing of the Indochina 1:100,000 map series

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

**From cell to ground.** For $(u, v) \in \{0, \tfrac14, \tfrac12, \tfrac34, 1\}^2$ the pixel point $\mathbf{p}(u,v)$
is the bilinear blend of the four neatline corners and the grid point is
$\mathbf{g}(u,v) = (X_W + u(X_E - X_W),\; Y_N - v(Y_N - Y_S))$. Each grid point goes through the inverse projection and
the edition shift; the 25 pairs are stored as a thin-plate spline (Allmaps) with the neatline as mask.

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

| Quantity | Statistic | Interval or test | Rule file (committed before the data) |
|---|---|---|---|
| Edition shift from heights | median of accepted sheets' offsets | bootstrap, 5,000 resamples of sheets | `docs/research/terrain-coast-561.md` |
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
