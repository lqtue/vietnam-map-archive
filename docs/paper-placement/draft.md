# Where the sheets sit: placing two editions of a colonial map series, and the checks that could have shown us wrong

*Draft 1, 2026-12-07. Not for posting. Every number has a row in `claim-ledger.md`; the record behind the text is
`record.md`. Items marked **[CHECK]** wait on a source read in full; **[PENDING]** waits on a run or a decision.*

Lê Quang Tuệ (Vietnam Map Archive)

## Abstract

Libraries place the sheets of a map series from the corners in their catalogue. Those corners carry the datum of
their day and the catalogue's filing slips, and a placement built on them passes its own checks. We placed both
editions of the Service Géographique de l'Indochine 1:100,000 map (360 catalogue rows of the 1947-59 edition, 220 of
the 1900-47 edition) from what each sheet prints, and judged the result only with witnesses that share none of its
error.

Both editions are cut on one printed Bonne grid of 37.5 x 50 km cells, with the kilometres written at the frame
corners. Placed on that grid, both sit about 480-514 m west of the ground. Three witnesses agree on that shift
without sharing an input: points clicked on today's map (16.3" of longitude), a fit to modern heights over 127 sheets
(16.0"), and a 1947 survey report. The report says the 1902 longitude of the Hanoi origin was 11.25" in error, found
in 1930-33 and never put into the sheets: about two-thirds of the shift. The rest, about 150-190 m, has no source.

Blind ground tests, with pass marks written before any point was clicked, gave a median sheet miss of 201 m (95%
interval 123-304) on 27 sheets of the later edition and 190 m (135-260) on 20 of the earlier. Both pass. Both left
about a quarter of the drawn sheets for lack of findable features, and both would fail if those sheets counted as
bad. The prints exposed 11 sheets filed 37.5-78 km from where they belong, and two catalogue records tied to the
wrong scan. 579 of the 580 rows are now placed; one has no scan. We report seven checks that failed, and one fix that
passed two point tests and then tore the sheets apart at their edges.

## 1 Introduction

A map series is a grid of sheets. To use one as data, each sheet must be placed: tied to the ground so that its
features land where they are. Libraries and archives usually do this from the catalogue: each sheet's record holds
its corner coordinates, and a script turns them into a warp. The method is fast and needs no one to look at the map.

It has two silent faults. First, the corner values are those the map makers used, in their datum and with their
errors. If the survey's origin was off, every sheet is off by the same amount, and no comparison between sheets can
show it. Second, the catalogue can file a sheet under the wrong number. A misfiled sheet lands tens of kilometres away,
and its corners still pass every format check. In both cases the placement agrees with itself and is wrong. This is
the problem of a check that shares the error, which an earlier paper studied on one series (Lê 2026a).

This paper asks a plain question: where do the sheets of a map series really sit, and which check could have shown
us wrong? We answer it for the two editions of the Indochina 1:100,000 map, 580 catalogue rows. We make two claims.

- **Read the print.** Each sheet prints enough to place itself: a kilometre grid and its corner values. Placing from
  the print, not the catalogue, removes the filing faults and fixes the frame's shape.
- **Ask a witness that does not share the error.** The print cannot see a datum fault, because the print carries it.
  Only an outside witness can: today's map, today's heights, or a written source on the survey. We use all three, and
  score the final placement on blind points under rules written first.

The contribution is the method and its measured result, including what failed. Section 7 lists seven checks that
failed and one fix that we withdrew. We report them because a placement claim is worth only as much as the checks
that could have broken it.

## 2 Related work

**[PENDING: literature search with a log, as for the tick preprint. The paragraphs below name only papers already
read for the two earlier preprints.]**

*Placing series sheets.* Series georeferencing either looks up corners or reads them from the sheet. Heitzler et al.
(2018) improved the georeferencing of the Siegfried map by reading its printed symbols. Gede and Varga (2021) read
sheet numbers with Tesseract and looked up the corners. Milleville et al. (2022) place topographic rasters
automatically. Meijers and Schoonman (2024) georeference historical map series from the sheet edge. Vaienti et al.
(2025) place historical maps by local feature matching. Our tick-reading preprint (Lê 2026b) measured how often a
machine reader of printed coordinates accepts a wrong value.

*Checking a placement.* Favretto (2012) proposes a quality-control method for georeferenced historical maps.
Most published accuracy figures are residuals at the control points used for the fit. Such a figure cannot detect
an error that the control points share. **[CHECK: survey the accuracy-testing literature (independent check points,
blind draws) before claiming a gap.]**

*The datum.* The French Indochina triangulation and its origin are described in the Survey of India's technical
report for 1947 (Survey of India 1947). **[CHECK: other sources on the Indochina datum and its later
re-adjustments.]**

## 3 Material

**The two editions.** The Service Géographique de l'Indochine (SGI) published the 1:100,000 map of Indochina in two
editions. The first (1900-47) and the second (1947-59) are held in CartoMundi as series 325 and 561, with 220 and 360
catalogue rows. Most rows are half-sheets (west or east); some are whole sheets or odd sizes. The scans were made by
IGN and deposited in Nakala under CC BY 4.0. Vietnam Map Archive (VMA) holds a copy of each scan and its catalogue
record.

**What a sheet prints.** Each frame prints its grade lines (Paris centesimal grades) and, at the corners, kilometre
values on a Bonne projection (Clarke 1880, central meridian 115 grades east of Paris, standard parallel at about
17.1°N). The kilometre values are steps of 37.5 and 50 km: one sheet, one cell. Many sheets also print their sources
in the margin: ground survey, air-photo sketch, or photo mosaic.

**The placements before this work.** The second edition was placed from the catalogue's grades, with each frame drawn
as a north-up box. Of the first edition, 159 sheets were placed from their printed grade lines, and 61 were not
placed (faint lines, sea, notched frames).

## 4 Method

**4.1 Frames.** A frame corner is the corner of the thin inner frame line. On the second edition a corner finder
proposed corners; it was measured twice on fresh sheets (§6.1), refined, and then corrected by hand on 38 sheets
(151 of 152 corners clicked). On the first edition three corner finders were built and tested on fresh sheets; the
third, which may decline to answer, passed (§6.1). Its answers were checked by eye; every other frame was clicked.

**4.2 The printed cell.** On the second edition, 291 standard-size sheets sit on one lattice of 37.5 x 50 km cells
(centre within 15 m median). The first edition turned out to be cut on the same cells: 188 clicked corners sit a median
32 m east and 30 m north of a grid line. Each sheet's cell was then read from the kilometre values printed at its
corners, from crops, on 140 sheets; the cell agreed with the expected one on 139, and the one that did not was a
filing fault. Odd frames (wider or taller than one cell) are placed by the kilometres printed at their own corners.

**4.3 From cell to ground.** The four frame corners are fitted to the cell's corners, then taken through the inverse
Bonne projection to latitude and longitude. Each placement is written as a thin-plate spline through a 5 x 5 grid of
points, with the printed frame as its mask. A rectangle on the Bonne grid is turned and sheared on the ground; we
tested that the hand points show the predicted turn (§6.2) before relying on it.

**4.4 One shift.** All sheets of an edition take one shift, fixed before the blind test: +514 m east, -27 m north for
the second edition (from the height fit, §5); +480 m east, -26 m north for the first (from the clicks of the OSM check,
§5, tested on the first edition in §6.3). No hand point used in a test enters the placement.

**4.5 Joins.** Before any sheet moved, its edges were shown beside its placed neighbours and looked at by eye. This
check was added after a fix failed at the edges (§7).


![Figure 1](figures/fig1.png)

*Figure 1. The method on one sheet, Kralanh (W) of the first edition. (1) The four frame corners. (2) The top-left corner prints its place on the grid: 300 km west and 350 km south of the origin. (3) That is one 37.5 x 50 km cell; the catalogue had placed the sheet 78 km east (dashed). (4) On the ground after the inverse projection and the one shift, with the catalogue's box dashed; neighbouring sheets in grey, the scan drawn north-up for display. Below: what the catalogue route carries, what sets the shift, and what judges the result. Scan: Service Géographique de l'Indochine, digitised by IGN, Nakala, CC BY 4.0.*

**4.6 Rules.** Every test below has a rule file in the repository, committed before the data it judges: what is
drawn, what is clicked, how it is scored, and the pass marks. Where a rule was written after a result, we say so.
One reader (the author) made every click.

## 5 Where the shift comes from

**OSM witness.** In the first round, 41 points on 21 sheets with a click (features found on the sheet and on OpenStreetMap, rule
first) gave a shared shift of 480 m west and 30 m north. A second round on 50 fresh sheets tested the frozen
correction: 18 clicked points left medians of -43 m east and -22 m north, inside the pre-set ±150 m. The shift is
confirmed. "Good to 50 m" was also tested and failed: the 90th percentile after correction is about 1 km, which the
witness's own errors (wrong junction, moved roads) cannot be told apart from.

**Height witness.** Each hilly sheet's drawn relief was matched against a modern elevation model (Copernicus GLO-30).
127 of 131 sheets beat all 24 null fits. Their pooled east shift is 471 m (455-498), 16.0" of longitude (15.55-16.98);
the OSM rounds gave 16.29" (14.95-17.15) and 17.66". The two witnesses share no input. Coast lines, the third witness
tried, failed their rule (1 of 3 sheets).

**Written source.** The Survey of India's technical report for 1947 describes the French triangulation (Part III,
ch. II §4, pp. 11-14) **[CHECK: page image]**. Its origin is the Hanoi Belvedere, with a longitude fixed in 1902 from
a chain of telegraph and rapid triangulation. Wireless time signals in 1930 and 1933 showed that longitude was 11.25"
in error; "all triangulation in Indo-China is, however, based on the 1902 value", so the map meridians stayed where
they were. 11.25" is 325-341 m across the map's latitudes, about two-thirds of the measured shift, in the measured
direction. The rest, about 5-6" (150-190 m), has no source. Candidates (none tested): the deflection of the vertical
at the origin, the Paris-Greenwich value used, our click bias, or the witnesses.


![Figure 3](figures/fig3.png)

*Figure 3. The east shift from three witnesses that share no input (95% intervals), against the part with a written source: the 1902 origin longitude, 11.25" in error (Survey of India 1947). About 5-6" (150-190 m) has no source.*

**One shift, not one per sheet.** No sheet names its datum, so a single shift for the series is an assumption. The
height fit's spread of sheet shifts about their median falls from 103 m (old placement) to 66 m (grid placement). A
three-parameter datum fitted to the heights lowers the leave-one-out miss by 9%, under the 10% bar set first, so the
flat shift is kept. The north value is not settled: -27 m (heights), -26 m (OSM), +43 m (fitted on the first
edition's points, not used).

## 6 Results

### 6.1 Frames
| Finder | Edition | Result | Bar | Verdict |
|---|---|---|---|---|
| Stored finder, 78 corners | 2nd | median 3.6 px (31 m), p90 8.0 px, max 31.2 px | p90 6, max 12 | fail |
| Refined finder, 77 fresh corners | 2nd | median 1.0 px, p90 2.2 px, max 13.5 px | p90 6, max 12 | fail (max only) |
| v1 | 1st | median 8.1 px | 8 | fail |
| v2 | 1st | median 2.0 px; p90 999 px (whole sheets missed); 17 of 22 | p90 30, 90% | fail |
| v3 (may decline) | 1st | 9 of 15 answered; median 1.6 px, worst 3.3 px; no wrong answer | 50%, 8 px | pass |

Click noise on repeated corners was 0.9 px median. On the 2nd edition a pixel is about 8.5 m. The second edition's frames were finished by
hand; v3 answered on the first edition with an eye check on every answer.

### 6.2 The grid placement against the old one (2nd edition)
| Test, rule first | Result | Verdict |
|---|---|---|
| The predicted Bonne turn shows in the hand points (24 sheets) | slope 1.13 (0.99-1.78); 22 of 24 turn the predicted way | pass |
| Grid placement against the live box, shift left one sheet out (72 points, 24 sheets) | median miss 266 -> 173 m; closer on 22 of 24 | pass |
| Heights under the grid (119 sheets) | spread of sheet shifts 103 -> 66 m; over 250 m: 20 -> 11 | pass |

On 126 hand points over 35 sheets the published placement misses by a median 223 m, against 654 m before. On the 29
sheets that were on the site, the median fell from 565 to 210 m, and all 29 moved closer. These points were seen
before the frame rules were last amended, so these figures are **not blind**.

### 6.3 Blind ground tests
Each test drew sheets at random from those with no earlier click, opened today's imagery at a hidden random offset of
0.8-2.0 km, and scored once. A sheet's miss is the median over its points (3 a sheet, in 3 random quarters). A sheet
where fewer than 2 points could be found was left and replaced from a reserve.

| | 2nd edition | 1st edition |
|---|---|---|
| Placement tested | published, +514 / -27 | grid placement, +480 / -26 |
| Scored sheets (points) | 27 (80) | 20 (60) |
| Median sheet miss (95% interval) | **201 m (123-304)** | **190 m (135-260)** |
| Sheets over 600 m | 4 of 27 | 2 of 20 |
| Closer than the comparison | 25 of 27 (old placement, median 586 m) | 20 of 20 (unshifted, median 562 m) |
| Pass marks | median ≤ 300 m, upper ≤ 400 m; ≤ 20% over 600 m; ≥ 80% closer | the same; ≥ 75% closer |
| Verdict | pass | pass |
| Sheets left | 8 of 35 tried | 8 of 28 tried |
| Over 600 m if the left count as bad | 12 of 35: **would fail** | 10 of 28: **would fail** |
| Reader repeat | not measured | median 60 m (8 points) |


![Figure 4](figures/fig4.png)

*Figure 4. Blind tests: each sheet's median miss before and after (log scale). Two second-edition sheets were filed about 75 km off before. Red: further after. The 600 m line is the 'bad sheet' mark. Left sheets (8 per edition) are not shown; counted as bad, both tests fail that mark.*

![Figure 2](figures/fig2.png)

*Figure 2. Both editions as placed, with the blind-test sheets coloured by miss, the left sheets (x) and the filing faults (arrow from the catalogue's cell to the printed one). Sheet outlines are drawn as boxes. Country outlines: Natural Earth.*

**The left sheets.** On the first edition the eight left sheets are four mostly sea and four remote hill sheets.
A separate check, rule first, asked whether six of them join their placed neighbours: where a river, road or coast
crosses the shared edge, the reader clicked its two ends. All six join, with median gaps of 32-101 m; the two open-sea
sheets give no reading. That is a check against neighbours, not the ground. So the blind figures hold for sheets with
findable features. The remote sheets are the ones most likely to be worse.

**The four far-off sheets (2nd edition), looked at after the score.** All four print that they have no ground survey:
two are air-photo sketches, two photo mosaics. Grouped by that margin note, the 11 ground-survey sheets have a median
miss of 217 m and none over 321 m; the three mosaics have a median of 1,380 m. The grouping was made after seeing the
misses, so it is a lead for a fresh test, not a result.

**An earlier check of the shift on the first edition** (rule first, on its old grade-line placement): the shift made
18 of 20 sheets closer and cut the median from 512 to 177 m. The 90th percentile did not improve (995 vs 1,015 m). Its
own fitted shift was +465, +43 m; the fixed +480, -26 was used, so that the pass stays blind.

### 6.4 Faults found in the catalogue
Reading the kilometres printed at each corner exposed sheets filed under the wrong cell:

| Edition | Sheets | Off by |
|---|---|---|
| 2nd | Kralanh W and E, Banteai Srei W and E, Khong (W), Plei Ku (E) (filed as Ya Li (E)) | 75 km |
| 2nd | Ban Khana (W) | 37.5 km |
| 1st | Xieng-Khouang (W), Phu-Diên (W) (west and east halves swapped) | 37.9 km |
| 1st | Kralanh (W), Pnom Koulen (E) | 78 km |

Two first-edition records pointed at the wrong scan: "Cap St. Jacques (E)" held sheet 22 W, and "Ke-Bang (W)" held a
second copy of Ke-Bang (E). The deposit's own file names (`22W_24.jpg`, `114W_12.jpg`) show the error came with the
files. The first record was renamed and placed; the second was archived. The tick reader of Lê (2026b) had flagged
three of the first-edition faults by refusing to read; the print confirmed them.

### 6.5 What is live
Both editions are placed on maparchive.vn: all 360 second-edition rows (348 by the method above, 12 odd sizes as hidden
drafts) and 219 of 220 first-edition rows. On the first edition, 159 sheets moved (centre median 477 m, of which the
shift is most; 50 m without it) and 59 were placed for the first time. Every write was read back against its file.

## 7 What failed

| Check | Edition | Result |
|---|---|---|
| Edge finder, two rounds | 2nd | fail (round 2 on one corner of 77) |
| Printed coordinate ticks as a second placement | 2nd | fail: 86 of 112 sheet pairs agree, bar 80% |
| Coast as a witness | 2nd | 1 of 3: killed |
| Terrain peak-clarity rule | 2nd | 0 of 3 by the letter (the rule was badly scaled; kept as written) |
| Own height shift per sheet, south Laos | 2nd | passed two point tests, then tore the joins: withdrawn |
| Bend Kompong Som (W) to its points | 2nd | fail |
| Corner finders v1 and v2 | 1st | fail |
| Ron (W) by grade crossings | 1st | fail: our page asked for a line that lies outside the frame |

**The withdrawn fix.** The south Laos sheets of the second edition sit 1.0-1.4 km off after the shared shift. Each was
given its own shift from the heights, and that passed two point tests, one on fresh points. The reader then looked at
an edge. Haute-Sé Kong (W) joins the ground-surveyed Lao-Bao (W): on the scans two river crossings and a path carry
straight across. With the shared shift the sheets meet within 12-105 m; with its own shift, the lower sheet lands
1.26-1.35 km east of the join. The error varies inside the sheet, and a point test inside a sheet cannot see that. We
withdrew every own shift. Since then no sheet has moved without a look at its joins.


![Figure 5](figures/fig5.png)

*Figure 5. The withdrawn fix, as a schematic. With the shared shift, a river carries across the join of Haute-Sé Kong (W) and the ground-surveyed Lao-Bao (W) within 12-105 m. With the sheet's own height shift, which had passed two point tests inside the sheet, the lower sheet lands 1.26-1.35 km east and 540 m south.*

**Ron (W).** Its grade fit failed. We first called the drawing uneven; the cause was our click page, which asked for
crossings with the 115.4 g meridian, a line outside this frame. Ron (W) was then placed from its neighbour's cell, by
a rule written after the failure. We say so here.

## 8 Discussion

**The print beats the catalogue.** Every filing fault was found by reading the sheet, and so was the grid that made
the placement simple. The catalogue's corners were the start, not the answer.

**A witness decides, not the method.** The print cannot see the 1902 origin error, because the print carries it.
Three witnesses that share no input put the shift at about 16" of longitude. A written source explains two-thirds.
None of the method's internal checks (frame fits, joins, print reads) could have shown it.

**Tests that cannot fail are not tests.** The withdrawn fix shows how a check can pass and say nothing: it scored
points where the fix was built to be right. A join is a check that can fail; so is a blind point drawn at random.

**Left sheets are the soft spot.** Both blind tests lost a quarter of their sheets to sea and remote hills. Counting
them as bad fails both. The honest claim is about sheets where a reader can find a feature.

## 9 Limits

- **One reader** made every click, and saw the sheets while building the placement. Repeatability was measured only on
  the first edition (60 m median in the blind test; 86 m in the earlier check, with two repeats 3-7 km apart, cause
  not checked). A second reader is the largest open gap.
- **The witness is not checked.** Today's imagery and OSM are taken as truth; their own errors are inside the misses.
- **North is open** (-27, -26, +43 m).
- **Known bad ground.** South Laos air-photo sheets sit 0.5-1.7 km off inside; Kompong Som (W) about 1 km, up to 4 km
  on its south-east coast. Warning notes are drafted, not yet shown on the site.
- **One row has no scan** (Ke-Bang (W)); a 1949 print exists in another collection (CC BY-NC-SA) and is not used.
- **Rows are not ground.** Some second-edition cells hold a whole sheet and two halves of different printings.
- **L7014.** The 1:50,000 series studied in Lê (2026a) has no absolute check yet; this paper does not cover it.

## 10 Data and code

- Placements: live on maparchive.vn, each sheet's annotation at `/api/maps/<id>/annotation`.
- Scripts: `scripts/indochine100k/` of the VMA repository. Rules and results: `docs/research/osm-check-561.md`,
  `terrain-coast-561.md`, `edge-finder-561.md`, `blind-test-561.md`, `first-edition-325.md`, `place-61-325.md`,
  `grid-test-325.md`, `new12-561.md`.
- Every number: `docs/paper-placement/claim-ledger.md`, with the command that reruns it.
- Scans: IGN, deposited in Nakala, CC BY 4.0. Figures 1-5 are made by `scripts/indochine100k/figs_placement.py`; only Figure 1 shows scan pixels (one CC BY 4.0 sheet, credited in its caption).

## Use of AI

*As in Lê (2026b): tools named, uses stated, the author responsible. **[CHECK]** wording against the venue.*

- **Assistance.** Claude (Anthropic; Claude Code, model Opus, December 2026) wrote the placement, test-page and
  scoring code, ran the experiments, read the corner kilometre values and margin source notes from crops, and drafted
  this text. The author set the questions, approved every pass rule before it was committed, and approved every write
  to the live site.
- **No AI in the ground truth.** Every point in the blind tests, the OSM rounds and the join checks was clicked by the
  author on pages that showed no placement outline and no miss. Claude's reads of printed values are placement
  inputs, never test labels; the source-type grouping in §6.3 rests on Claude's reads and is marked exploratory.
- **Record.** The commit history keeps the order of rule, clicks and scores; each commit names the assisting model.

## References

- Favretto, A. (2012). Georeferencing historical cartography: a quality-control method. *Cartographica* 47(3):
  161-167. https://doi.org/10.3138/carto.47.3.1147
- Gede, M., Varga, L. (2021). Automatic georeferencing of topographic map sheets using OpenCV and Tesseract.
  *Proc. ICA* 4:38. https://doi.org/10.5194/ica-proc-4-38-2021
- Heitzler, M., Gkonos, C., Tsorlini, A., Hurni, L. (2018). A modular process to improve the georeferencing of the
  Siegfried map. *e-Perimetron* 13(2): 85-100.
- Lê, Q. T. (2026a). Blind by construction: verifying a georeferenced map series when the check shares the error.
  Preprint.
- Lê, Q. T. (2026b). Count the wrong accepts: a blind test of printed-graticule readers for map-series
  georeferencing. Preprint.
- Meijers, M., Schoonman, J. (2024). Mapping the edge: a novel approach to georeferencing historical map series. ICA
  Commission on Cartographic Heritage into the Digital, 18th conference, Bologna, pp. 268-280.
- Milleville, K., Verstockt, S., Van de Weghe, N. (2022). Automatic georeferencing of topographic raster maps.
  *IJGI* 11:387. https://doi.org/10.3390/ijgi11070387
- Survey of India (1947). *Technical Report 1947, Part III: Geodetic Work*, ch. II §4, "French Indo-China
  Triangulation", pp. 11-14. **[CHECK: full title, publisher line and page image]**
- Vaienti, B., di Lenardo, I., Kaplan, F. (2025). Georeferencing historical maps using local feature matching and
  Delaunay consistency. *Cartography and Geographic Information Science*.
  https://doi.org/10.1080/15230406.2025.2566789
- **[PENDING: Copernicus GLO-30 and OpenStreetMap data citations; CartoMundi and Nakala collection citations.]**
