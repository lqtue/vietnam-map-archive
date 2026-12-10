# Three analyses asked by the mock review of draft 7.1 (rule, 10 Dec 2026)

Written and committed before any of the three was computed. All use data already held; no new clicks, nothing written
to the site. Script: `scripts/indochine100k/review_analyses.py`. These are post-hoc checks of finished tests: they can
qualify a reported verdict, never flip one.

## 1. Was the click pulled toward where the satellite view opened?
The page's view followed a base placement, moved by a hidden shift s (0.8-2.0 km, random direction, stored per point).
Base: 2nd edition = the published placement under test; 1st edition and 1:25k = the *unshifted* placement (the
comparison, not the candidate). For each scored point, d = click minus base position (east, north, metres), centred
by the test's median d. Shift per point = the last stored shift for that point's key.
- Statistic: pooled slope b = sum(d.s) / sum(s.s) per test and over all three; 95% interval from 5,000 resamples of
  sheets (seed 1210).
- Reading fixed now: b > 0 with the interval above 0 = a pull toward the view; b >= 0.10 (about 140 m at the mean
  shift) = material. Interval inside -0.05 to 0.05 = no material pull. Anything else = not resolved.
- Direction of any pull: on the 2nd edition it favours the tested placement; on the 1st edition and 1:25k it favours
  the unshifted comparison.
- Not testable here: whether unscorable sheets are badly placed ones (they have no points).

## 2. The 2nd-edition blind test without the sheets that set the correction
Pool = the 119 sheets behind +514 / -27 m (`grid_terrain_read_561.py`: accepted by the relief match under both the old
and the grid placement, frame within 2.5% of 37.5 x 50 km). Recompute the blind-test median sheet error, its bootstrap
interval (seed 561, as the test) and the count over 600 m for the scored sheets not in the pool, and for those in it.
Reported beside the verdict.

## 3. What does reading Clarke 1880 coordinates as WGS 84 predict?
Model: a local datum on Clarke 1880 (`clrk80ign`) whose origin, the Mirador of Hanoi (taken as the Flag Tower,
21.0325 N, 105.8397 E), has the same latitude, longitude and ellipsoidal height 0 on both ellipsoids (geocentric
translation solved at that point). The field this predicts at each of the 112 pattern sheets (`origin-pattern-561.json`)
is compared with the measured offsets: predicted east and north (m and arc-seconds), and the predicted slope with
distance from Hanoi against the measured north slope (+0.40" per 100 km, 0.27-0.52) and east slope (+0.02").
Sensitivity: origin height +/-30 m. Reading fixed now: if the predicted north slope lies inside 0.27-0.52, the north
trend is explained by the ellipsoid; if it is under 0.14 (half the lower bound), it is not. Deflection of the vertical
is not computed (needs a gravity-model grid download).

## Results (10 Dec 2026, run once after the rule commit 4f0cab11)
`python3 scripts/indochine100k/review_analyses.py` (run from the main checkout, which holds the per-sheet frame files)
-> `work/indochine-100k/review-analyses.json`.

**1. Pull toward the view.** Slope b of click error on the hidden shift (95% interval over sheets):

| Test (view base) | Points / sheets | b | Interval | Reading |
|---|---|---|---|---|
| 2nd edition (tested placement) | 80 / 27 | -0.07 | -0.18 to 0.01 | not resolved; the estimate points away from the view, not toward it |
| 1st edition (unshifted) | 60 / 20 | 0.12 | -0.04 to 0.37 | not resolved |
| 1:25k (unshifted A) | 30 / 10 | 0.09 | 0.00 to 0.21 | pull, under 0.10; toward A, so it works against B |
| All three, each centred | 170 / 57 | 0.02 | -0.06 to 0.13 | not resolved |

No test shows a pull toward the tested placement. On the 1:25k a small pull toward the unshifted comparison would make
B-vs-A conservative. Limits: the last stored shift per point is taken as the one in use; unscorable sheets cannot be
tested this way.

**2. 2nd edition without the relief pool.** 10 of the 27 scored sheets were among the 119 pool sheets (Borikhane (E),
Saravane (W), Sam Teu (W), Dong-Van (W), Russey Chrum (E), Chhuk (W), An Khê (W), Ban-Calan (W), Luang Prabang (E),
Pha Bo (E)). Outside the pool: 17 sheets, median 187 m (bootstrap 108-480), 3 over 600 m. In the pool: 10 sheets,
234 m (131-316), 1 over 600 m. The result does not rest on the pool sheets; the 17-sheet interval is wide.
(The review counted 15 of 35 tried sheets; the count here is over scored sheets.)

**3. Clarke 1880 read as WGS 84, datum fixed at the Mirador.** Over the 112 pattern sheets the model predicts east
offsets of -9 to +8 m (5th-95th percentile) and north offsets of -13 to +80 m, with slopes of +0.04" (east) and +0.32"
(north) per 100 km from Hanoi (+0.30 to +0.34 for origin height -30 to +30 m). Measured with the same regression: +0.12"
and +0.39". **Reading: the ellipsoid explains the north trend** (0.32 lies inside 0.27-0.52). It explains almost none
of the east remainder of 3.3-4.9" (about 100-150 m), which stays open (deflection of the vertical, Paris longitude,
measurement bias; deflection not computed).

# Round-3 analyses (rule, 10 Dec 2026, written before computing)

Same data, same scripts' scoring; post hoc, reported beside the verdicts, never changing one.
4. **Worst case for unscorable sheets.** Median sheet error with every unscorable sheet set to an infinite error
   (2nd edition 27 + 8, 1st edition 20 + 8, 1:25k 10 + 1), and its bootstrap interval (same seeds).
5. **Without two-point sheets.** Median, interval and count over 600 m over sheets scored on 3 points only.
6. **Gross mismatch of the operator.** Share of repeated points more than 500 m from the first click, all repeats held
   (1st edition, 1:25k), with an exact 95% interval.
7. **Prediction bound for a new sheet.** For n scored sheets, the k-th smallest sheet error bounds a new sheet's error
   with probability k/(n+1); report the k for 90% (or the nearest below) and its value, per test.
Script: `scripts/indochine100k/review_analyses_r3.py` -> `work/indochine-100k/review-analyses-r3.json`.

## Round-3 results (run once after rule commit d4c85a84)
| | 2nd edition | 1st edition | 1:25k |
|---|---|---|---|
| 4. Worst case (unscorable = infinite) | 266 m (187-1,050), 35 sheets | 260 m (175-761), 28 | 78 m (64-927), 11 |
| 5. Three-point sheets only | 200 m (117-284), 26 sheets, 3 over 600 m (drops Pha Bo (E)) | unchanged (all 3-point) | unchanged |
| 6. Repeats over 500 m | not measured | 0 of 8 (0-37%) | 2 of 8 (3-65%): 1,827 and 4,470 m |
| 7. New-sheet bound | 1,380 m with probability 25/28 = 89% | 311 m, 18/21 = 86% | 927 m, 9/11 = 82% |

The worst-case medians stay under 300 m, but their upper ends exceed the 400 m mark. Bootstrap seed 1210 (not the tests'
own seeds). Repeats pooled over both tests: 2 of 16 over 500 m.

# Deflection of the vertical at the Mirador (10 Dec 2026, post hoc estimate, no rule fixed before)
Asked by the round-2 and round-3 domain review: the SGI's 12.72" correction is an astronomic longitude, so the
deflection of the vertical at the origin enters the comparison with the measured (WGS 84) offset.
`PROJ_NETWORK=ON python3 scripts/indochine100k/deflection_mirador.py` (EGM2008 2.5' grid via the PROJ CDN, a few tiles):
geoid -28.25 m; xi +2.40", eta -3.87 to -3.91" (steps 0.02-0.1 deg). Astronomic minus geodetic longitude = eta sec phi =
**-4.2"**: the astronomic longitude of the Mirador lies 4.2" west of its geodetic (WGS 84) longitude.

**Reading.** If the survey took the astronomic longitude of its origin as geodetic, every sheet lies a further 4.2"
west. Records plus this term: 11.25 + 4.2 = 15.4" and 12.72 + 4.2 = 16.9", against 17.65-17.7" measured: **87-96%**,
remainder 0.7-2.3" (about 20-70 m). Both sums lie inside the range set before the records were read (14-20").
The same model puts the astronomic latitude 2.4" (about 75 m) north of the geodetic one; the measured north offset is
smaller (sheets about 27 m north of the ground), so the origin latitude cannot be treated the same way without more
sources. Limits: post hoc; a global model whose detail is about 5' (9 km); assumes no deflection correction at the
origin, which no source we read states either way.
