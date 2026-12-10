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
