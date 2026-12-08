# Origin pattern on the 2nd edition (561): does the shift look like an origin error? (8 Dec 2026)

Rule written and committed before the pattern was computed. Result goes below the line "RESULT" later, with this text unchanged.

## Question

The paper says the 2nd edition's offset (about +514 m east, -27 m north) is mostly an error in the longitude of the
survey's origin (the Hanoi Belvedere/Mirador), plus an unexplained leftover. Review finding W2
(`docs/paper-placement/review-2026-12-08/03-domain.md`) asks the test that explanation predicts and the paper never ran:

- **Origin error** (longitude, and a little latitude): every sheet's offset is the same number of arc-seconds. It does not
  grow with distance from the origin, and the east offset in arc-seconds does not trend with latitude. (In metres the east
  offset shrinks with the cosine of latitude, so metres are the wrong unit for this test.)
- **Azimuth error** at the origin: the network turns about Hanoi. The offset grows with distance and points at right
  angles to the radius.
- **Scale error**: the offset grows with distance along the radius.

## What is already known, stated before computing

- The pooled shift is known (+514 / -27 m, grid placement; `terrain-grid-read-561.json`). This test is not about it.
- Per-sheet trends have been looked at in part, so this is **not a blind test**. (a) `terrain-coast-561.md` (step 2, region
  verdict): on the old placement, east in arc-seconds on distance and bearing from Hanoi gave a cos(bearing) term of
  -2.5" (-5.0 to -0.4) and a north term of +12 m per 100 km (1.3 to 24.4); the rule there ended with no verdict because the
  between-sheet spread was under 1.5 times the noise. I have not read the distance coefficient of that fit. (b) On the grid
  placement, `grid_terrain_read_561.py` reports a Theil-Sen slope of north on latitude of -10.0 m per degree (-13.4 to
  -6.7). This rule is a new, tighter version of those looks with the pass mark fixed first, and it adds the rotation and
  scale fit, which has not been run.
- Not looked at: any per-sheet arc-second offset against distance on the grid placement; any rotation or scale fit.

## Data

- `work/indochine-100k/terrain-grid-561.part0.json` and `.part1.json`: the height fit of each 2nd-edition sheet placed on
  its printed km grid (the current placement). Primary set: the sheets with `accepted` true (peak beats all 24 nulls; 125 of
  131 by the ledger). Each row gives the sheet centre (`centre_lat`, `centre_lon`) and the offset the sheet needs
  (`east_m`, `north_m`). The 3 catalogue-fault sheets are already outside the pool.
- Secondary set (robustness only): the same read on the old stored placement, `terrain-pool-read-561.json` rows with
  `accepted` true (127).
- Only upland sheets (relief 700 m or more) were height-fitted, so the delta and coastal sheets are not in either set.
  A pattern could hide there. The distance range tested is that of the upland sheets.
- Origin: Hanoi Belvedere, 21 deg 01' 58.414" N (`osm-check-561.md` §origin), longitude 105.8372291667 E (the grid's
  `lon_0`, `draft.md` §3). Distance and bearing are WGS 84 geodesics from there to the sheet centre.

## Conversion

East offset in arc-seconds = `east_m` / (N cos(lat) x pi/648000), N the WGS 84 prime-vertical radius at the sheet centre.
North offset in arc-seconds = `north_m` / (M x pi/648000), M the WGS 84 meridian radius. (Metres per arc-second are about
30.9 north and 30.9 cos(lat) east.) Dist100 = distance / 100 km.

## Models (all OLS, sheets as the unit)

- **M1** east" = a + b x distance. **M2** east" = a + b x latitude. **M3** north" = a + b x distance.
  **M4** (descriptive, not tested: distance and latitude are close to collinear) east" = a + b x distance + c x latitude, and the
  same for north".
- **M5 rotation and scale about the origin** in metres, with (rx, ry) the sheet centre's metres east and north of the
  origin on a local plane: east_m = e0 - theta x ry + s x rx; north_m = n0 + theta x rx + s x ry. Parameters e0, n0 (the
  constant shift), theta (rotation, radians; positive turns counter-clockwise) and s (scale, parts per unit). Offset at
  distance r from rotation = |theta| x r; from scale = |s| x r.
- Intervals: percentile 95% intervals from 5,000 bootstrap resamples of sheets with replacement, `numpy.random.default_rng`
  seed 20261208. A Theil-Sen slope is reported beside M1 to M3 as a check on outliers.

## Pass mark (fixed now)

Let R = the 5th to 95th percentile range of the tested regressor over the primary set (distance for M1, M3, M5; latitude
for M2). "Implied change" = slope x R, in arc-seconds. The pass size is 2" (about 60 m).

- **Pass for a model:** the slope's 95% interval includes 0 AND both interval ends x R lie inside +-2" (inside +-60 m at
  the 95th-percentile distance, for theta and s in M5, with theta x r and s x r).
- **Kill for a model:** the interval excludes 0 AND the slope's point estimate x R is 2" or more in size (60 m or more in M5).
- **Otherwise: unclear** for that model (interval too wide to rule out 2", or a real slope too small to matter).

**Verdict:** the origin-error pattern **holds** if M1, M2, M3 and both theta and s of M5 pass. It is **killed as a complete
explanation** if the M1 east slope is killed (the offset grows with distance by 2" or more) or theta or s is killed. Anything
else is **unclear**. Whatever the verdict, report each model.

## Sensitivity (exploratory, not part of the verdict)

1. Without the sheets whose offset lies more than 250 m from the pooled median in either axis (the south Laos and central
   highlands cluster; 11 of 119 on the older count). Same models, same intervals.
2. The secondary set (old stored placement).
3. Theil-Sen slopes.
Differences between these and the primary set are reported as they come out; they do not change the verdict above.

## What the result would and would not show

A flat pattern is what an origin error predicts. It does not separate an origin longitude error from any other constant
shift: the datum change, the deflection of the vertical at the origin, a bias of the height fit or of the DEM convention
are all flat too. A flat result lets us say "no sign of an azimuth or scale error at this size, and the offset is constant
in arc-seconds"; it does not give the cause.

---
RESULT: not yet run.
