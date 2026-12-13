# 1st edition: blind harm test of the automatic placement (rule, 13 Dec, written before the draw; Tuệ: "ok set up ... harm test")

## Why
The 1st-edition gate measures harm as distance from the live placement, but about 5% of live corners are 100-270 m
off, so live is not truth. Blind ground points decide.

## Sample
- Population: the 150 sheets run v0.7 places automatically, minus the sheets of the earlier blind test
  (`grid-test-325/draw.json`, drawn or reserve within its first 28). Seed "325:harm-test", 30 sheets.
- 3 points per sheet (the blind_561 page: a quarter of the sheet and the modern map; features that still exist), plus
  8 repeats of earlier clicks as the check on the clicker (as in the 2nd-edition blind test). The modern view is
  centred with the live placement, which can only pull clicks toward live and so inflates harm (conservative).
- Pictures: half-size scans from the tile host only (estimate 1,500 requests).

## Measures (per sheet, median over its points; metres)
- e_auto: the automatic placement (corner finder v2 corners -> cell, shift 514 E, -27 N) at the clicked pixels, against the modern point.
- e_live: the live placement (shift removed and the same shift added, as in `route_325.blind`).
- **Harm on a sheet:** e_auto - e_live > 50 m, or e_auto > 5 km (wrong cell).

## Bars
- **Pass:** at most 1 harmed sheet of 30 and median(e_auto) - median(e_live) <= 30 m.
- **Kill:** 4 or more harmed sheets, or a wrong cell.
- Otherwise FAIL. Repeats: median repeat distance reported; over 2 of 8 repeats more than 500 m apart voids the sitting.
