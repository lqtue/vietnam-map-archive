# Series 325: a frame finder for the label boxes (v3), and why v2 stays

Written 2026-12-02. Local only: no fetch, no reader run, nothing from `tick-325-blind/` read. Every number
below comes from `scripts/indochine100k/frame325.py`, `eval_frame325.py` (output `work/indochine-100k/frame325-eval.json`,
`frame325-results.json`).

## Question

Can the nested frame (outer border, graduation band, neat line) be found on the work-scale overview well enough
to place each longitude label box on the label band, and to refuse the sheets where it cannot?

## Answer

No. The finder passes its own reject checks on **47 of 220 sheets (21%)**, far under the 80% bar. Of the 9 problem
crops (3 corner, 6 "different tick"), **1 passes** (#120), and that one was never a real miss. Where it passes,
v3 is not clearly better than v2. Kill result met: **keep `label_boxes_v2` for the next blind gate.**

## So what

- The 116 of 123 longitude crops that v2 already got right need no change. The 3 corner crops (#85, #96, #216)
  are not fixed: v3 refuses all three and falls back to v2.
- The "different tick" crops are not a box-placement problem (see below). A new frame finder will not fix them;
  a catalogue and sheet-identity check would.
- If someone tries again: the frame template (band line 6.5 mm out, outer border 12 to 17 mm out) holds on the
  top and left of most sheets but not on the bottom and right, and map hatching and contours produce false
  matches. Use the full-resolution scan (not the 900 px overview) and a printed-frame line model; do not widen
  windows.

## Method

Overview PNG (about 900 px wide, 5.5 full-res px per overview px) and the sheet JSON.

1. Per side, 8 strips along the side; peaks of the 1D dark-pixel profile across the side (Meijers & Schoonman 2024).
2. Straight lines through the peaks across strips (exhaustive pairs, inliers within 2.5 px, tilt up to 0.015, at least
   5 of 8 strips), then refit.
3. Template: a neat line has a band line 4.5 to 10 mm outward and an outer border 11.5 to 20 mm outward ("full";
   one of the two only is "partial"). Offsets measured on the 159 sheets where `status` is `ok`: peaks at 0, 6 to 7
   and 12 to 16 mm on top and left.
4. The four neat lines are chosen jointly: pattern score minus a penalty on the width/height ratio against the
   catalogue extent (tolerance 2%), sizes within 8% of the prior (Gede & Varga 2021 idea: known size picks the line).
5. A missing side is looked for near the place the opposite side and the expected size predict ("recovered") or
   marked "predicted".
6. Reject checks: any side partial/predicted; size and aspect against the catalogue; top = bottom and left = right
   within 1.5%; diagonals within 1.5%; and `border_candidates` must lie on one of the found lines of its side (1.5 mm).

Expected size: catalogue extent in metres times a per-sheet prior `0.877 x image width / catalogue width in metres`
(0.877 is the median neat width over image width on the 159 `ok` sheets; `python frame325.py calibrate`). Scan widths
run 2,900 to 9,900 px, so one px-per-metre for all sheets would not do. The prior only selects; the measured frame
sets corners.

`label_boxes_v3(res)`: x from the tick's longitude (Paris grade x 0.9 + 2.3372 degrees) interpolated along the found
top or bottom neat line between the corners; y at the middle of band line and outer border (10.5 mm out if one is
missing); box 400 x 220 px (v2: 400 x 480). A rejected sheet, or a tick outside the catalogue extent, gets v2's box.
Latitude boxes are v2's.

## Results

### a. All 220 sheets (`frame325-results.json`)

| | Sheets |
|---|---|
| Pass all checks | 47 (21%) |
| Pass all except the `border_candidates` cross-check | 122 (55%) |
| Fail | 173 |

Reasons (a sheet can hit several; sides are summed): `border_candidates` matches none of the frame lines 285 sides;
band line or outer border missing 62 sides; opposite sides unequal 44 sheets; aspect off the catalogue 24; size off 13;
no `border_candidates` in the JSON 5; no line near the predicted place 2; diagonals unequal 2; no frame found 2.

The 55% figure is not trustworthy: without the cross-check the finder often locks on map hatching or contours
inside the map and still satisfies size and aspect (by eye, see b). The cross-check removes most of those, and
many good sheets with them. So the finder is precise where it passes and has low recall: it is not a frame finder
for the series.

### b. The 123 gate longitude crops (`frame325-eval.json`)

- Frame passes for 29 crops; 94 fall back to v2. (Without the cross-check: 68.)
- For the 29 v3 boxes: area is 0.46 of v2's on average; 92% of the v3 area lies inside v2's box (min 79%), so the
  crops the by-eye check scored are mostly the same pixels. Mean absolute x shift of the centre 27 px; median y
  shift of the centre 121 px (v3 sits on the label band, v2 centred on the line).
- Problem crops:

| Crop | Group | v3 used? | Note |
|---|---|---|---|
| 85, 96, 216 | frame corner | no, frame rejected | not moved off the corner |
| 4, 61, 83, 202, 287 | "different tick" | no, frame rejected | |
| 120 | "different tick" | yes | v3 x is 10 px (0.007 tick spacing) from v2's; the crop reads 113G,60, the expected value, so no miss |
| 31, 86, 229, 284 | no label | no, frame rejected | not a placement fault |

- The five rejected "different tick" crops: both v2 and v3 take x from the same catalogue extent, so v3 could not
  have moved x by one tick spacing (a tick spacing is about 0.2 grade, half the sheet width). By eye on the v2
  crops, the printed value differs from the expected one by the same step for both ticks of a sheet: #4 and #202
  (112.4 and 112.6 expected) read 112G,00 and 112G,20, so 0.4 grade low; #83 reads 112G,20 for 113.0, 0.8 low;
  #287 reads 114G,40 for 114.8, 0.4 low. 0.4 grade is about one sheet width. So the labels belong to another
  sheet position than the catalogue says: a catalogue extent or sheet identity error, not box placement. #61 reads
  115G,20 against 113.2 expected; the third digit is hard to read at this size, so I leave it open.
- Visual check, 22 sheets (top-left and bottom-right corner views with the found lines drawn, `frame325_montage.py`):
  the 10 sheets of the 13 problem crops plus 12 others (11 passing at random, seed 1, and 1c72e59e).
  The 12 sheets that pass (11 at random, plus #120's sheet): the green neat line sits on the map's inner frame line,
  band line and outer border where they should be, at both corners. The 10 that fail: the "neat" line is inside
  the map (hatching, contours) or one band line out, on 9; one (a94ca672, rejected only by the cross-check) was close. Images not kept in git.

### c. Refetch estimate (no fetch)

- v3 boxes, 29 crops: 59 tiles of 256 px not yet in the local tile cache, about 1.3 MB (mean cached tile 21.9 KB).
- For reference, v2 boxes of all 123 crops: 892 unique tiles, 636 already cached.
- 94 crops would not change.

## Failures

- Overview resolution: 1 overview px is about 5.5 full-res px, so thin band lines fade.
- Map content: hatch, contours and graticule lines at 4 to 20 mm spacing look like the template.
- The frame is not one template: the bottom band is wider than the top on several sheets, and some sheets
  (small partial sheets, e.g. 1c72e59e) have a printed frame that does not match the catalogue extent, yet passed
  size and aspect with wrong lines.
- The legacy `border_candidates` cross-check is itself unreliable, which is why it removes so many sheets.
- No ground truth for the neat line exists on disk; the eye check on corner views is the only test.

## What a fresh blind gate should use

- `label_boxes_v2` (400 x 480 around the detected top/bottom line). It found the label in 116 of 123 gate crops.
- Draw the gate from other sheets than the spent gate's, as planned. v3 was not tuned on any reader output; the
  3 corner crops stay a known weak spot of both v2 and v3 (frame corners with km annotations).
- Before the gate, drop or flag sheets where the printed values disagree with the catalogue (the five sheets above),
  so a catalogue fault is not counted as a reader miss.
