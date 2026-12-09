# 1st edition (series 325): audit of the four frame corners of every live sheet

Written 9 December 2026, before the audit was run over all sheets. Code: `scripts/indochine100k/corner_audit_325.py`
(finder, audit, report, overlay) and `scripts/indochine100k/corner_yn_325.py` (yes/no page). Local only: nothing is
written to Allmaps, Supabase or the site. A fresh live read is needed before any write: the snapshot used here is
`work/indochine-100k/first-325/live-after-write-2026-12-07.json`.

## Question

Live 1st-edition sheets are placed with the four frame corners forced onto grid-cell corners. Neighbours share a corner
on the ground, yet visible seams show strips of 80-300 m. Tuệ found it on 9 Dec; checked by eye on:

- Hai -Phong (W) `f6dad58d-...`: mask NW (341, 507) lies about 20 px west of the map corner, in the margin; NE (4745, 483)
  about 35 px off; SW correct.
- Pho Bình Gia (W) `d51c7031-...` NE (4707, 651) lies on a grid line in the margin, about 9 px above the map's top edge,
  while its neighbour Thât-Khê (W) `c8d3e7fa-...` SE sits on the map's own edge.
- Hanoi (E), An -Châu (W), Bac - Ninh (E): their corners at the Hai-Phong junction are right.

The frame has several parallel lines close together: the map's own edge line (where the map content stops), grid lines
that run on past it into the margin, and margin border lines. The old corner step took the wrong one on some sheets.

**Question:** on how many live corners does the mask corner differ from the true corner by more than 3 px, and how big
are the seams that follow?

## The true corner (Tuệ agreed)

The crossing of the **centres** of the map's own edge lines: the lines that bound the map content. Not a grid line that
runs on into the margin, not an outer border line. The centre of the line, not its inner or outer edge (an earlier
finder on another series locked on an edge and ran 2-4 px biased).

A grid line can also be the map edge (on some sheets the neat line and the grid line are one line, e.g. Mon-Cay (E) SE).
Then the corner is where they cross. A line that runs on into the margin is therefore not refused for that alone (see
"Choosing the line").

## Data and fetch rules

- Sheets: every 1st-edition row of the live snapshot that has an annotation (`ann`): 218 sheets, 872 corners. The corner
  is the mask polygon's point, in full-resolution pixels of the IIIF image. Order in the polygon: NW, NE, SE, SW.
- Metres per pixel: per sheet, from the annotation's own control points (ground distance over pixel distance along the
  top and bottom sides). About 8.5 m per pixel.
- Crops: one window of 600 x 600 px per corner, at full resolution, centred on the live corner (moved in at the image
  border). Fetched with `vma_core.iiif.fetch_crop_level0` and `VMA_TILES_R2=1`, so the tiles come from the R2 tile host.
  The Worker's region endpoint is never called. At most 1,000 crops (872 needed). Cached under
  `work/indochine-100k/corner-audit-325/crops/` (git-ignored); never fetched twice.
- Sent to the host: the tile address and our image key header only. No other identifier.

## Development set, and what is held out

- **Development (tuned on):** the 7 sheets named above with their Hai-Phong neighbours (Hai -Phong W and E, Pho Bình Gia W,
  Thât-Khê W, Hanoi E, An -Châu W, Bac - Ninh E) and the 17 sheets of `place-61-325/corner-dev.json` whose corners Tuệ
  clicked first. 23 sheets, 92 corners. Tuệ's clicks serve as development truth where they exist (17 sheets, 68 corners):
  they equal the live mask corners (median 1.4 px, they were put into the mask), and the finder agrees with them
  to 2-3 px on the lines it answers, so they sit on the map edge, not on a grid line. They were made on half-size
  pictures, so they are good to about 2 px; this is the noise floor of the comparison.
- **Held out (read once, after the finder is frozen and committed):** the 34 sheets of `corner-test.json` and
  `corner-test2.json`, 136 corners, all with Tuệ's clicks. Bars on the corners the finder answers: median at most
  3 px, 90th percentile at most 6 px, none above 10 px; and at least 40% of the corners answered. Reported, not tuned on.
  If a bar fails, the audit still runs, but the finder's corners are only a "look here" list: nothing moves because of them.
- The other sheets (all the rest) are not read until the audit run.

## Finder

Input: the 600 px window and the live corner. Output: a corner, or "no answer" with the reason. Lengths in px.

1. **Ink and rules.** Pixels darker than Lab L 65 are ink. Straight runs of ink at least 41 px long, horizontal or
   vertical, are rules; rules and 4 px around them are cut out of the picture (they count neither as map nor as margin).
   What remains is map ink (contours, names, symbols, rivers). It is grown by 2 px to close the gaps between contour
   lines. A pixel set this way is "map".
2. **Cross-profiles.** For the horizontal and then the vertical edge: 25 darkness profiles across the line, one every
   10 px along it, from 40 to 280 px inward of the live corner, each averaged over a strip 10 px wide. The search runs
   within 60 px of the live corner, on both sides.
3. **Candidate lines.** Peaks of the median of the 25 profiles that stand at least 8 darkness units over the profile's
   median and reach 35% of the strongest peak.
4. **Choosing the line.** For each candidate, the share of map in a band 4 to 12 px on the map side, and in a band 4 to
   12 px on the other side (cut-out pixels left out; the band needs 40% of its pixels). A line bounds the map when the
   map-side share minus the other share is at least 0.20 and the other-side share is at most 0.10. Eligible lines within
   8 px of each other are one thick or double line (the one with most contrast is kept). If two eligible lines lie further
   apart, both are kept and the crossing tests below decide.
5. **Centre of the line.** In each profile that sees the line (peak within 4 px of the candidate), the darkness-weighted
   centre of the 7 px around the peak, with the profile's median taken off. A robust straight line (largest set of centres
   within 1.5 px of one line, then least squares on them) through the 25 centres.
6. **Corner.** The crossing of the two fitted lines.
7. **Grid line test, used to choose and never to veto alone.** When two or more lines are eligible on an axis, a line that
   stays dark over at least 60% of the 10-80 px beyond the crossing, out into the margin, is a grid line and is dropped.
   If this does not leave exactly one pair of lines, the finder refuses. When each axis has one eligible line, it is taken
   (the neat line may be the grid line).

### Refusal rules (the finder gives no answer)
- No candidate line, or none with the map-side share it needs ("no map edge (low contrast)"). This is what a sheet with
  sea or blank ground at the corner gives: nothing marks the edge but the line itself.
- The map runs on past the line (outside share above 0.10): a coastal sheet whose content overflows the frame.
- Two lines bound the map and the grid line test does not settle which.
- Fewer than 15 of the 25 profiles agree on one line; fit residual above 1.0 px; tilt above 0.02.
- Window clipped by the image border.

### Fixed parameters
`PRM` in the script (the values above). Set on the development set; not changed after the freeze commit. A change after the
held-out read starts a new version, run again on everything, named as such.

### Development result (before the freeze; not a test)
On the 92 development corners the finder answers 45. Against Tuệ's clicks (31 answered corners with a click): median 2.35 px,
90th percentile 4.5, worst 5.8; a steady 0.7 px east and 1.0 px south of the clicks, which is the half-pixel of clicking on a
half-size picture. On the examples Tuệ named it puts Hai -Phong (W) NW 20 px and NE 35 px from the live mask (SW 0.6 px; SE refused: sea),
Pho Bình Gia (W) NE 33 px and SE 36 px (NW 2.8), and within 3 px of the live mask on Thât-Khê (W) NW, NE and SE, Hanoi (E)
NW, NE and SW, An -Châu (W) NW and SW, Bac - Ninh (E) NE and SE. Looked at by eye, the new corner is on the map's own corner
in the four Hai-Phong (W) and (E) NW and NE cases. Earlier versions of the finder picked
lines 85-125 px away or margin lines 14-19 px away; those versions were dropped.

## The audit

Run on every live corner (872). Reported:
- corners, answered, refused (with reasons);
- the distance between the finder's corner and the live mask corner, in px and m (median, 90th percentile, worst);
- **flagged:** a corner is flagged if the finder's corner is **more than 3 px** from the live mask corner, or the finder
  refuses. Also reported: how many are over 6 px (3 px is near the finder's own noise against hand clicks: 2.35 px median);
- the worst corner of each sheet;
- the seams: pairs of corners of two sheets that sit on one ground point (their control points give the same longitude
  and latitude within 50 m). The estimated gap is the difference of the two corners' errors, new minus live, in metres,
  with the sign for east and north taken from the pixel axes (up = north, right = east). Only for pairs where the finder
  answers on both. This is an estimate: the sheets are not exactly north-up;
- which flagged sheets were in the paper's 1st-edition blind tests (`docs/paper-placement/claim-ledger.md`, 1st edition:
  ground check `first-325/draw.json`, grid placement test `grid-test-325/draw.json`, edge check `edge-test-325`, corner finder
  v3 test `v3-test-325`, km read `km-read-blind-325/draw.json`). Report only: the paper is not edited here.

## The yes/no page (port 8822)

`corner_yn_325.py`, modelled on `l7014_gates/edge_yn.py`. One window of about 200 x 200 px per flagged or refused corner,
shown at 4x with a red cross. For a corner the finder answered the cross sits on the **finder's corner**; for a refused
corner it sits on the **live corner**. The question: is the cross on the centre of the crossing of the map's own edge lines?
Keys: `y` yes; `n` no, then click the right spot and press Enter; `s` can't tell; `z` undo; arrows move between items.
Answers save to a JSON after every key. The window is cut at random off-centre (so the cross is not always in the middle).
The browser gets the item number, corner name, crop and cross position. Never the sheet, the source of the cross
(finder or live), or the plant list.

**Plants:** about 1 in 10 of the shown crosses is a plant: an extra window on a real item whose cross is moved 6 to 15 px
(random direction) from the corner it would have shown. **Any plant answered `y` voids the sitting** (numbers become
description only; the sitting is run again on a fresh draw). Planted offsets are recorded in a separate file the page never
reads. Seeds are fixed in the script.

## What counts as done (this task)

1. This rule committed before the audit runs over all sheets.
2. Finder written; development result and held-out check (once) written down.
3. Audit run on all 872 corners; numbers, per-sheet worst, seam estimates and blind-test overlap in the Result section.
4. Page built and smoke-tested on another port, then stopped. Not started for real.
5. Picture of the 12 worst corners (live red, new green) in the corner-audit folder.
6. Code, rule and result committed on `tick-publish`. The crops are not.

Not in this task: Tuệ's sitting, any fix of the mask or the control points, any write to Allmaps or the site, any edit of the
paper.

## Result

### Held-out check (9 December, run once after the freeze commit 5c193336)
34 sheets, 136 corners, truth = Tuệ's clicks. The finder answered 62 (46%) and refused 74. On the 62 answers: median 1.98 px,
90th percentile 3.92 px, worst 12.4 px. Bars: median at most 3 (pass), 90th percentile at most 6 (pass), answered at least 40%
(pass), **none above 10 px: fail** (one corner).
The one: Tu - Lê (W) NW, 12.4 px. The finder took a grid line 12 px west of the map's left edge; the map's thick edge line is
15 px east of it, and the live corner (the click) sits on the map edge. A wrong answer the finder did not refuse. Looked at after
the score; nothing changed. Per the rule the finder's corners are a "look here" list, and nothing moves because of them.
Second look at the next worst, Saravane (E) NW (6.8 px): the finder is on the map's top edge line; the click is 5 px above it.
Hand clicks on half-size pictures are good to about 3-5 px, so the finder is nearer the true corner than the clicks on the
cases looked at (Bac - Ninh (E) SW, Thât-Khê (W) SW, Cao - Bang (W) SE: live 4-6 px off, finder on the crossing).

### Audit over all live corners (9 December)
`python3 scripts/indochine100k/corner_audit_325.py audit` then `report` (full text: `work/indochine-100k/corner-audit-325/report.txt`;
per-corner rows: `audit.json`). 218 sheets, 872 corners, 872 crops fetched (tile host only; one crop re-fetched after a killed run
left it half written).

| | |
|---|---|
| Corners answered / refused | 391 (45%) / 481 (55%) |
| Refusals | 698 line-readings with "no map edge (low contrast)" (sea, blank ground or wash at the corner), 71 "map runs on beyond the line", 8 no line, 2 fit disagrees, 2 tilt, 1 window clipped, 1 ambiguous |
| New minus live, answered corners | median 2.6 px (22 m), 90th percentile 11.0 px (92 m), 99th 35.6 px, worst 49.6 px (709 m, one sheet with 14 m per px) |
| Flagged (over 3 px, or refused) | 648 corners: 167 moved + 481 refused; 210 of 218 sheets have one |
| Moved over 6 / 10 / 20 px | 80 / 48 / 10 corners; over 100 m: 36; sheets with a corner over 6 px: 50; over 3 px: 104 |

Worst corner per sheet, top of the list (px, m): Oudong (W) NE 49.6, 709 (see below); Hai -Phong (E) NE 40.1, 343; Van - Yên (W) NW 37.7, 321;
Pho Bình Gia (W) SE 35.6, 304; Hai -Phong (W) NE 34.6, 294; Thanh -Hoa (W) SE 27.9, 237; Pak-Hin-Boun (E) NE 25.6, 211; Dong-Hoi (W) SW 22.7, 192
(the full top 25 is in `report.txt`). The picture `work/indochine-100k/corner-audit-325/worst12.png` shows the 12 worst, live red and new green.
Seen by eye: in 11 of the 12 the new corner is on the crossing of the map's own edge lines and the live corner is not. In **Oudong (W) NE the
finder is wrong** (a margin line 50 px above the map corner; the live corner is right): a second wrong answer the finder did not refuse. So the
top of the list needs a person; the finder alone is not a corrector.

**Read the 3 px flag with care.** On the 51 sheets whose corners Tuệ clicked, the live corner is a hand click good to 3-5 px, and the finder is
nearer the true corner on the cases looked at. So many of the 167 "moved" corners at 3-6 px (87 of them) are click noise, not seams. The corners
that matter for the seams are the 80 over 6 px.

**Seams.** Pairs of corners on one ground point (control points within 50 m): 844 pairs (a four-way junction gives six), 310 with both corners
answered. Estimated live gap there (difference of the two corners' errors): median 37 m, 90th percentile 148 m, worst 665 m (Oudong, the wrong
finder answer above); over 50 m: 128 pairs; over 100 m: 59; over 200 m: 19. The big ones are the ones Tuệ saw: Hai -Phong (E) NE / An - Châu (E)
SE 331 m; Pho Bình Gia (W) NE / Thât- Khê (W) SE 281 m; Hai -Phong (W) NE / An - Châu (E) SW 261 m; Van - Yên (W) NW against three neighbours
314-318 m. This is an estimate: it uses finder corners, two of which are known wrong, and the sheets are not exactly north-up.
Corners the finder refuses (55%) have no estimate; the real seam count is higher than the 310 pairs show.

**Paper's 1st-edition blind tests (report only).** Sheets with a flagged corner are nearly all of them (a refusal flags a corner), so the useful
count is sheets with a moved corner over 6 px: ground check (`first-325`, 24 sheets with clicks): 8 (Trang - Bang W, Van - Yên W, Kompong -Cham W,
Tchépone W, Pho Bình Gia W, Dalat W, Borikhane E, Kompong - Chhnang E); grid placement test (23): 1 (Tu - Lê W, a known wrong finder answer);
corner finder v3 test (15 drawn): 2 (Kompong -Cham W, Thanh-Ba E); km read blind check (40): 13; edge check of the left sheets (19): 1 (Porong E).
The ground check measured sheet shifts of hundreds of metres, so 20-40 px (170-340 m) on a corner can matter to the points of those sheets;
this is not assessed here.

### Page and picture
`scripts/indochine100k/corner_yn_325.py` (draw, page, score). `draw` made 713 items: 648 flagged corners (167 shown on the finder's corner, 481 on the
live corner) plus 65 plants (6-15 px off). Smoke-tested on port 8897 with a trial draw: the state sent to the browser holds only item number, corner
name, cross position and the answer; answers save to `yn/answers.json`; undo works; a "no" without a click is refused; a trial score voids the
sitting when a plant is answered yes. Stopped again. Not started on 8822.
Start: `python3 scripts/indochine100k/corner_yn_325.py page 8822` (run from the repo root with the OCR venv python). 713 items is a long sitting;
the 80 corners over 6 px and the 481 refusals are two natural halves. Nothing in the rule says to cut it; that is Tuệ's call.

### Departures from the rule
- The held-out bar "none above 10 px" failed (Tu - Lê W NW, 12.4 px). The rule's consequence is applied: finder corners are a "look here" list.
- Seam pairs: the rule says 50 m for a shared point; four-way junctions make several pairs per point, so 844 pairs are not 844 seams.
- One crop file was half written when I restarted the parallel fetch; it was fetched again (873 fetches counted against the 1,000 cap).
- The trial (dev-only) audit and yes/no draw used during testing were deleted; they never touched the 872-corner run.
