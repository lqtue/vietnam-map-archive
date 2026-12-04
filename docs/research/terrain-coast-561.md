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

## Results
(none yet)
