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
RESULT (8 Dec 2026; `python3 scripts/indochine100k/origin_pattern_561.py` -> `work/indochine-100k/origin-pattern-561.json`, `origin-pattern-561.png`)

**Verdict by the rule above: KILL on the primary set (125 sheets).** The origin-only explanation is not confirmed as a
complete account. The kill comes from 13 sheets in one region; read the sensitivity before quoting it.

Primary set: 125 accepted sheets on the grid placement. Distance from the origin, 5th / 50th / 95th percentile: 168 / 349 /
1,058 km; latitude 11.9 to 22.7 N (5th to 95th). Median offset +17.65" east (sd 9.4") and -0.78" north (sd 6.7"); pooled
median in metres +514.3, -24.1. R (5th to 95th range) is 8.9 (in units of 100 km) for distance and 10.9 deg for latitude.

| Model, primary set (n = 125) | Slope (95% interval) | Implied change over R | Status |
|---|---|---|---|
| M1 east" on distance | +0.43" per 100 km (+0.03 to +1.02) | +3.8" (+0.3 to +9.1) | kill |
| M2 east" on latitude | -0.49" per deg (-1.00 to -0.09) | -5.3" (-10.8 to -1.0) | kill |
| M3 north" on distance | +0.23" per 100 km (-0.03 to +0.45) | +2.1" (-0.3 to +4.0) | unclear |
| M5 rotation theta | +27.0" (+11.5 to +47.0) | 139 m at 1,058 km (59 to 241) | kill |
| M5 scale s | -8e-6 (-7.5e-5 to +7.6e-5) | -9 m at 1,058 km (-79 to +80) | unclear |

Theil-Sen slopes (robust check): east on distance +0.11" per 100 km; east on latitude -0.03" per deg; north on distance
+0.35" per 100 km. M4 (distance and latitude together, descriptive): east -0.86" per 100 km (-1.87 to -0.15) and -1.12" per
deg (-2.11 to -0.33), north -0.54" per 100 km (-1.78 to +0.32) and -0.67" per deg (-1.66 to +0.09); the two regressors are
nearly collinear, so these are not read separately.

**The 13 sheets over 250 m from the pooled median** (all but one or two in southern Laos and the Annamite border, 14.6 to
17.8 N, 105.3 to 108.4 E; the same cluster the earlier reads found): Attopeu (W, E), Haute Se Kong (E, W), Ban Phone (E),
Ban Keng Say (E), Dak Sut (W), Ben Giang (W), Kon Plong (E, W), Son Ha (W), Mu Gia (E, W). Their east offsets run from 4" to
64"; eight are 37" to 64" (1.1 to 1.9 km). In the figure they are the red points, and they alone make the primary slopes.

| Sensitivity 1: without those 13 (n = 112) | Slope (95% interval) | Implied change over R | Status |
|---|---|---|---|
| M1 east" on distance | +0.02" per 100 km (-0.10 to +0.14) | +0.2" (-0.9 to +1.2) | pass |
| M2 east" on latitude | +0.003" per deg (-0.09 to +0.10) | +0.04" (-0.95 to +1.06) | pass |
| M3 north" on distance | +0.40" per 100 km (+0.27 to +0.52) | +3.6" (+2.5 to +4.7) | kill |
| M5 rotation theta | +8.9" (+4.0 to +13.7) | 46 m at 1,067 km (20 to 71) | unclear |
| M5 scale s | -7.6e-5 (-1.0e-4 to -5.1e-5) | -81 m at 1,067 km (-106 to -55) | kill |

Without the 13: median east offset +17.5" with sd 1.7" (flat; the east offset is a constant to within the scatter, as an
origin longitude error predicts); median north -0.78" with sd 2.3". The north offset rises with distance (and falls with
latitude, -0.42" per deg, -0.65 to -0.19, M4), about 3.6" (about 110 m) over the series, and the radial scale term is about
-75 parts per million. Rotation is +8.9" and not excluded from zero; it is 46 m at 1,000 km.

Sensitivity 2, old stored placement (n = 127): same pattern, larger: east on distance +0.89" per 100 km (+0.47 to +1.38),
rotation +40" (+22 to +60), scale +3e-5 (-4e-5 to +1.3e-4), verdict kill. The old placement has per-sheet corner errors the
grid placement removed (spread 103 against 66 m), so the grid placement is the cleaner set.

**What it means, in plain words.**
1. The east offset of the main body of the edition is a constant in arc-seconds: 17.5" (sd 1.7"), no trend with distance or
   latitude. That is what an origin-longitude error predicts, and an azimuth or scale error of 2" or more would have shown.
2. By the pre-set rule the claim still fails, because 13 sheets in southern Laos and the Annamite border sit 1 to 2 km east
   (and some 0.5 to 1.6 km north or south), and they tilt every slope. This cluster is old news: the ledger already lists
   "11 of 119 over 250 m, all in one region (south Laos and the central highlands next to it)"; the origin error does not
   explain them, and nothing here says what does (I did not check their drawing style here).
3. Without them a different pattern shows: north offset and the radial scale change with distance (3.6" north; -80 m
   along the radius at 1,000 km). That is not an origin-longitude error. This is exploratory (found after the verdict
   split), so it is a lead, not a result. Candidates, none tested here: the Clarke 1880 to WGS 84 ellipsoid change
   (semi-major axes differ by about 17 parts per million, too small by itself), the Bonne parameters used for the grid, a
   height-fit or DEM bias that varies with latitude, a north-south scale error in the triangulation.
4. The tested sheets are upland only. The result does not speak for the deltas or the coast.

---
## Proposed for the paper (not applied to `draft.md`; another agent may be editing near it)

**For §6 (cause of the shift), replacing the sentence that says the distance test was not run (draft line 442-443):**

"We then tested the pattern an origin error predicts. On the grid placement the offsets of the 112 accepted sheets within 250
m of the median are a constant 17.5" east (sd 1.7") with no trend with distance from Hanoi (+0.02" per 100 km, 95% interval
-0.10 to +0.14) or with latitude, as an origin-longitude error predicts and an azimuth or scale error of 2" would not. Thirteen
sheets in southern Laos and the Annamite border sit 1 to 2 km east; with them included the east offset does trend with
distance (+0.43" per 100 km, 0.03 to 1.02) and the test, set beforehand, fails. Among the 112, the north offset rises 0.40"
per 100 km (0.27 to 0.52) and the radial scale term is about -80 m at 1,000 km, so an origin longitude error is not the
whole of the shift. These two trends were found after the sheets were split, and are leads. The tested sheets are upland only."

**Claim-ledger rows (grade A: rerun by the script):**

| Claim | Value | Command / source | Grade |
|---|---|---|---|
| Pattern set: grid-placement accepted sheets | 125; 112 within 250 m of the pooled median; pooled median +514.3, -24.1 m | `python3 scripts/indochine100k/origin_pattern_561.py` -> `work/indochine-100k/origin-pattern-561.json` (`primary_grid`, `no_far`, `pooled_median_m`) | A |
| East offset, main body | 17.5" median, sd 1.7" (n = 112) | same, `no_far.east_as_median`, `east_as_sd` | A |
| East on distance, main body | +0.02" per 100 km (-0.10 to +0.14), 5,000 resamples, seed 20261208 | same, `no_far.M1_east_on_dist100` | A |
| East on distance, all 125 | +0.43" per 100 km (+0.03 to +1.02); rule outcome kill | same, `primary_grid.M1_east_on_dist100` | A |
| North on distance, main body | +0.40" per 100 km (+0.27 to +0.52); 3.6" over the 5th-95th range | same, `no_far.M3_north_on_dist100` | A |
| Radial scale, main body | -7.6e-5 (-1.0e-4 to -5.1e-5); -81 m at 1,067 km | same, `no_far.M5_rot_scale.scale` | A |
| Rotation, main body | +8.9" (+4.0 to +13.7); 46 m at 1,067 km; unclear | same, `no_far.M5_rot_scale.theta_arcsec` | A |
| Rule committed before data | `docs/research/origin-pattern-561.md`, commit f4a19440 | `git show f4a19440 --stat` | A |
