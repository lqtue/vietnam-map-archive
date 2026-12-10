# Can a placed map check itself? AI-assisted georeferencing of the Indochina 1:100,000 series, with blind human checks

Lê Quang Tuệ (Vietnam Map Archive)

## Abstract

Archives can now place old maps on today's ground by machine, sheet after sheet. The result is often judged by how well each map
fits the points that placed it. Where those points take their coordinates from the map itself, such a check cannot see an error in the
coordinates: every sheet can fit, and every sheet can be wrong. We placed both
editions of the French 1:100,000 map of Indochina (580 catalogue rows) with steps that may decline to answer, and sent a person what
the steps declined or flagged; on the first edition, that was most corners. We then tested the result blind, on sheets drawn at
random, under pass marks written first. Two kinds of error had passed unseen. Eleven sheets were filed under the wrong place, 37.5 to
78 km off; the coordinates printed on them gave them away. And nearly all sheets sat about 500 m west of the ground. Records explain 64-80%
of that shift: the survey knew its origin longitude was wrong and kept it. After one correction per edition, the median error on
random sheets is 201 m (95% interval 123-304) on the second edition and 190 m (135-260) on the first. A quarter of the sheets drawn
had too little to click; if they counted as bad, both tests would fail. The same correction passed a blind test on a second series, the
1:25,000 of Tonkin (median 534 to 77 m). The answers took about 0.8 minutes of one person's time per sheet, an estimate, and more of
it went on checking than on fixing.

## 1 Introduction

A sheet of the 1:100,000 map of Indochina can be placed so that its corners meet its neighbours', its printed coordinates read true,
and its error report shows almost nothing, and still lie 500 metres from the ground it shows. The surveyors knew of most of it. In 1931 their own
service wrote that the origin of the map should move east, and kept the old one (§3). A machine that places these sheets and checks
its own fit would not find this. This paper asks what would.

The answer matters because old topographic series record a whole country's land at one date, and they are now read at scale.
Barthelme et al. (2025) extracted land use from the US Army 1:50,000 sheets of Vietnam and Laos (1963-73) and held back their
pixel-to-pixel change statistics because georeferencing error "can lead to overestimates of change". Placement error
sets what change can be claimed.

Software now places series of hundreds of sheets (§2), and the newest methods can decline to answer: Vaienti et al. (2025a)
accept a map only with at least 100 matched points. The checks have not moved with the methods. Papers report how much was read,
the misfit left at the points that made the placement (the residual), or the share of test maps under a threshold. The habit is wider than
maps: in a review of 205 articles on placing historical aerial and satellite images, "most studies report control-point residuals rather
than independent checkpoint validation" (Liu and Yang 2026, p. 1). Automated map studies are mixed, and some do test against official
outlines or placements made by hand (Table 1). A user needs
another number: how often a placement no person checked is wrong, on sheets drawn at random.

Two kinds of error escape the usual checks. Following Blakemore and Harley (1980), Jongepier et al. (2016) separate a
map's planimetric accuracy (shapes and distances within it) from its geodetic accuracy (where it sits on the earth). A
residual measures the first. When a sheet is placed by its own printed coordinates, the fit has the same numbers on both sides. If the
survey's origin was wrong, every sheet carries the same error and the residuals do not move; if the catalogue files a sheet under the wrong number, the sheet fits its wrong cell perfectly. Either way the
placement agrees with itself and is wrong. Datum shifts of hundreds of metres are known in historical series (Affek 2013; Gede et al. 2022), but corrections are
judged on the points that made them.

This paper places the two editions of the Indochina 1:100,000 map, a series with no published datum (the tie between a map's
coordinates and the earth), with a pipeline whose automatic steps may refuse; a person handles the refusals and flags, on pages
with planted errors. The final
placement is tested on randomly drawn sheets under a rule committed first. That audit is the guarantee we measure; wrong
accepts of single steps are counted only where a test measured them (§5.1, §7). The paper makes three claims:

1. **The print places the sheet and catches the catalogue.** Both editions are cut on one printed Bonne grid; each
   sheet's printed cell exposed 11 filing faults of 37.5-78 km.
2. **A check that shares no input with the placement finds a shared error.** A fit to modern heights, accepted only
   against displaced fits, measures a shift of about 16" of longitude (480-514 m); two other checks agree, and period
   records account for 64-80% of it.
3. **The placement holds on random sheets, under rules set first.** Blind tests give median errors near 200 m on both
   editions and pass, with stated limits (§7); the shift transfers blind to a second series.

## 2 Related work

**Automated series georeferencing.** Four routes are in use (Table 1). Control marks or graticule intersections are
found and tied to the coordinates the series defines (Allord et al. 2014; Burt et al. 2019). Printed coordinates are read:
Heitzler et al. (2018) trained a per-symbol classifier on the Siegfried map and read 95.6% of symbols on 20 random sheets,
but every sheet went to a person, and 2 of 20 needed no fix. Sheet numbers or neatlines are found and the corners looked
up in an index (Gede et al. 2022; Meijers and Schoonman 2025). Content is matched to modern data: symbols (Luft and
Schiewe 2021), place names through a geocoder (Milleville et al. 2022), keypoints propagated from maps placed by hand
(Vaienti et al. 2025a, the design closest to ours: it needs no printed coordinates and declines weak matches), or road junctions named by vision-language models (Wu et al. 2026; error at the matched points,
read from their code release, not the paper). Where people place maps, as in Allmaps mapathons, the check is a look at
the overlay and later edits (Trachet et al. 2026).

*Table 1. How automated placements are judged. "Abstains": can decline a map. "Fresh": threshold set before the test
data. "Independent random check": random sheets, check points not used by the method. One work per route; all eight are in
Supplement S7.*

| Work | Route | Reported quality | Abstains | Fresh threshold | Independent random check |
|---|---|---|---|---|---|
| Allord et al. 2014 (USGS) | control marks | residual under one line width | yes (fails gate) | yes | no |
| Heitzler et al. 2018 | read coordinates | 95.6% of symbols; person checks every sheet | no | - | no |
| Milleville et al. 2022 | place names | 316 m mean at corners vs official outlines | no | - | no (outlines) |
| Vaienti et al. 2025a | keypoints | RMSE under 1% of diagonal on 71 of 86 | yes (100 points) | no (set on the test maps) | no (hand placements) |
| This paper | printed cell + heights | blind median per sheet (end to end); finder errors on blind clicks | yes (steps 1-3), not each bounded | audit yes; step gates mixed | yes (random sheets) |

**Reading machines and abstention.** Vision-language models now read more text than classic OCR, but their errors are
fluent and plausible: all 15 models tested by Cheng et al. (2026) rewrote shown text into a more plausible word on some
clear images. Machine learning answers with selective prediction: a reader may abstain, and the error among what it
accepts is bounded on held-out data (Geifman and El-Yaniv 2017; Angelopoulos et al. 2025; Gong et al. 2026 for VLM OCR).
Our tick-reader study (Lê 2026b) applied it to printed map coordinates: 0 wrong accepts in 299 blind labels, a 95% upper
bound of 1.0%. In crowdsourcing, planted items with known answers are "a fundamental and widely used quality control
mechanism" (Hettiachchi et al. 2021, §2); we found no georeferencing work that uses them.

**Datums and accuracy of historical series.** Where the native datum is unknown it is reconstructed from records
(Timár 2023) or fitted to minimise misfit (Gede et al. 2022); omitting it "may be a shift of several hundred meters"
(Affek 2013). Quality is reported as residuals (Kaim et al. 2014), leave-one-out at control points (Lieskovský et al.
2025, who take control from lidar heights) or held-out points (Janata and Cajthaml 2020). Standards ask for check points
produced independently of the tested data (Ruiz-Lendínez et al. 2019). We found no historical series whose final
placement was tested on randomly drawn sheets, with check points hidden from the placement and pass marks fixed before
scoring, and no published account of the SGI datum. Distortion inside a map is a line of its own (Jenny and Hurni 2011;
Vaienti et al. 2024, 2025b, who map it in Jerusalem maps and use it to find copies); we use none of these tools, though
the south Laos sheets (§7) are a case for them.

## 3 The map and its datum

**The two editions.** The Service Géographique de l'Indochine (SGI) published the 1:100,000 map of Indochina in two
editions, catalogued in CartoMundi as series 325 (first, 1900-47, 220 rows) and 561 (second, 1947-59, 360 rows). Most
rows are half-sheets. IGN scanned them and deposited the scans in Nakala under CC BY 4.0; Vietnam Map Archive (VMA) holds
a copy of each with its catalogue record. Before this work the second edition was placed from the catalogue's grade
values as north-up boxes; of the first edition, 159 sheets were placed from printed grade lines and 61 not at all.

**What a sheet prints.** Each frame prints grade lines (centesimal grades from Paris) and, at its corners, kilometre
values on a Bonne projection (Clarke 1880; parameters in Supplement S1) that step 37.5 km east-west and 50 km north-south:
one sheet, one cell. Many sheets also print their survey source: ground survey, air-photo sketch, or photo mosaic.

**What is known of the datum.** No sheet names its datum. Two sources of the time describe it. The SGI's own account
(SGI 1931, pp. 18-19, 34) gives the origin, the Mirador of Hanoi, with a longitude carried from the Haiphong observatory,
and a Bonne grid whose rectangles "servent de limites aux coupures". It then states that the Phu Liên observatory, fixed
in 1928, shows "la longitude du Mirador devrait subir une correction la reportant vers l'Est de 0 seconde de temps 848,
soit 400 mètres environ", and that the SGI keeps "les longitudes primitivement adoptées" so as not to move the meridians
of maps already published. That is 12.72" of arc, 367-386 m across the map. The Survey of India's Technical Report 1947
(printed 1948; Part III, pp. 10-12, 16) says time signals in 1930 and 1933 showed the 1902 longitude to be 11.25" in
error, yet "all triangulation in Indo-China is, however, based on the 1902 value", and that the French values "need
increasing by 11″": a sheet placed from them lands west of the ground. The sources agree on cause, direction and the
decision to keep the error, and differ by 1.5" (about 45 m) on its size. A 1939 SGI review adds that hurried survey work
could not "malheureusement" have "partout la même valeur" (Solichon 1939, f. 4).

**A second series.** The SGI's 1:25,000 of Tonkin and Thanh Hóa (1903-43) prints grade values at the corners of
half-sheets of 0.10 x 0.125 grades and has no kilometre grid; none of the 143 public half-sheets VMA holds had been placed. No source we found states its
geodetic basis; §5.4 tests whether it shares the origin error.

## 4 Method: a pipeline whose steps may refuse

The placement runs in five steps (Table 2, Figure 1). An automatic step answers or refuses; a refusal or a flag sends the
sheet to a person, never to a guess. Each test has a rule file in the repository, committed before the data it judges:
what is drawn, how it is scored, the pass marks. Where a rule came after a result, we say so. "AI-assisted" means that a language
model wrote the code and read printed values from crops; geometry places the sheets, and a person clicked all ground truth (Use of AI).

*Table 2. The steps. "Gate": the test a step must pass before its output is used.*

| Step | Refuses or flags when | Gate (rule set first) | Person |
|---|---|---|---|
| 1 Corners | no corner found; shape check flags the frame | per-corner error on blind clicks | clicks flagged or refused corners |
| 2 Cell | printed cell differs from catalogue or neighbours | read cell against expected cell | yes, before a filing fault is fixed |
| 3 Shift | fit does not beat all 24 displaced fits | accepted share; agreement with two independent checks | clicks features for one check |
| 4 Correct | a sheet's edges do not meet its neighbours | joins on every shared edge | looks at the joins |
| 5 Audit | fewer than 2 points: sheet left | pass marks on median, its interval, share over 600 m | clicks blind; left sheets counted both ways |

**Step 1: corners.** A sheet's control points are the four corners of its inner neatline. On the second edition a
finder proposed every corner and a shape check flagged frames that were not parallelograms, for a person to click. On the
first edition three finders were tested in turn; the third, which may decline, passed late, so most corners were clicked
or came from earlier placements (§5.1).

**Step 2: cell.** The kilometre values printed at the corners give the sheet's cell. Printed grade values convert to
degrees east of Greenwich (Supplement S1), and the kilometre grid is the Bonne projection (PROJ contributors 2024; Snyder
1987, pp. 138-140). A model (Use of AI) checked the kilometre values from crops against the expected value, so this is not a blind reading;
a blind check afterwards, set first, found 1 of 40 random corners in disagreement (exact one-sided 95% upper bound 11%;
the print shows the model was right) and caught all 4 edited crops (Supplement S6). The values are also checked by structure: a standard sheet must span exactly
one 37.5 x 50 km cell, which must agree with its catalogue record and its neighbours. A disagreement is a filing fault or
a misread, and goes to a person. The cell's grid points go through the inverse projection into a thin-plate spline
(Allmaps); a sheet on this grid turns on the ground with its distance from the central meridian, a prediction tested
before use (§5.1).

**Step 3: the shift.** The scan's brown relief and blue drainage are matched to a modern elevation model (Copernicus
GLO-30) over translations of up to about ±2 km. A sheet's fit is accepted only if it beats the same search against 24
copies of the model displaced by 6, 9 and 12 km; the edition's shift is the median over accepted sheets (Supplement S2).
It has no reader and uses no point the placement uses. Two other checks share no input with it: features clicked on the
sheet and on OpenStreetMap or imagery, and the written records of §3, judged by a window written before they were read
(14-20" in the measured direction).

**Step 4: one correction.** Every sheet of an edition takes one translation, fixed before the blind test:
(+514, -27) m on the second edition, from the heights, and (+480, -26) m on the first, from the second-edition feature
clicks; the first edition was tested for it, not assumed to share it. A per-sheet shift or a three-parameter
datum would fit better in-sample; each was tested against the flat shift with a bar set first (§5.2, §6). No sheet moves
before its edges are looked at beside its neighbours, a rule added after a correction failed at an edge (§6).

**Step 5: blind audit.** Sheets are drawn at random, with a committed seed, from those with no earlier click (second
edition: 310 of 348 sheets; first edition: 46 sheets placed by printed grade lines, §5.3). For each, the reader clicks
one feature in each of 3 randomly ordered quarters of the frame and the same feature on today's imagery, which opens
0.8-2.0 km off in a random direction so the page cannot show the placement. A sheet's error is the median distance
between its points' ground and placed positions; the test statistic is the median over sheets, with a seeded bootstrap
interval. A sheet with fewer than 2 points is left and replaced from a reserve, and every verdict is also given with the
left sheets counted as failures. Repeat points, the reader's own clicks shown again later, measure the reader. The author
made every click.

**People's pages.** Where a person answers yes or no, the page carries planted wrong items (about one in ten, never
sent to the browser); a page whose plants were accepted is not used as evidence. A separate paper will describe the program that runs
these steps; every number can be rerun (§9).

![Figure 1](figures/figure1.png)

*Figure 1. The method on one sheet, Kralanh (W) of the first edition. (1) The four neatline corners. (2) The top-left
corner prints its place: 300 km west and 350 km south of the origin. (3) That is one 37.5 x 50 km cell; the catalogue
had placed the sheet 78 km east (dashed). (4) On the ground after the inverse projection and the one shift; neighbours
in grey. Scan: Service Géographique de l'Indochine, digitised by IGN, Nakala, CC BY 4.0.*

## 5 Results

### 5.1 The print places each sheet and catches the catalogue

*Corners.* A finder is scored on blind clicks of sheets it never saw; a refusal is no answer, not an error. On the second
edition the first finder failed its bar (median 3.6 px, worst 31.2 px); the refined finder
reached a median of 1.0 px but failed the bar on its worst corner (13.5 px against 12). It was used only behind the
shape check, which sent 38 of 348 sheets to a person (151 of 152 corners clicked). On the first edition the third
finder passed: it answered 9 of 15 fresh sheets, median error 1.6 px, worst 3.3 px, and gave no wrong answer (0 of 9;
exact one-sided 95% upper bound 28%): the only step whose wrong accepts we bound.

*Cells.* The second edition's 291 standard sheets sit on one lattice of 37.5 x 50 km cells, their centres a median
15 m from it. The first edition is cut on the same cells: 188 clicked corners sit a median 32 m east and 30 m north of a
grid line (a finding, not a test). Kilometre values read at the corners of 140 first-edition sheets gave the expected
cell on 139; the other was a filing fault. Against the old placement, hand points on 24 second-edition sheets show the
turn the projection predicts (slope 1.13, 95% interval 0.99-1.78), and the median point
error fell from 266 m to 173 m.

*Filing faults.* Reading the print exposed 11 sheets filed under the wrong cell (Table 3). Each sits in the catalogue
one or two cells away at a well-formed position and would pass a control-point check there. Two more first-edition
records pointed at the wrong scan; the deposit's file names show the error came with the files.

*Table 3. Filing faults found by reading the printed corner values.*

| Edition | Sheets | Off by |
|---|---|---|
| 2nd | Kralanh W and E, Banteai Srei W and E, Khong (W), Plei Ku (E) (filed as Ya Li (E)) | 75 km |
| 2nd | Ban Khana (W) | 37.5 km |
| 1st | Xieng-Khouang (W), Phu-Diên (W) (west and east halves swapped) | 37.9 km |
| 1st | Kralanh (W), Pnom Koulen (E) | 78 km |

### 5.2 One shift, found automatically and confirmed by two checks that share no input

*Heights (automatic).* 127 of 131 hilly second-edition sheets beat all 24 displaced fits. Their pooled east shift is
471 m (95% interval 455-498), 16.0" of longitude (15.55-16.98), on the old placement. Under the grid placement 125 of
131 pass and the pool of 119 gives +514 m east, -27 m north, the shift used in step 4 (Figure 2; no interval computed).
The accepted sheets share it, not every sheet: 11 of the 119 lie over 250 m from it, all in south Laos and the central
highlands next to it.

*Map features (clicked).* 41 features on 21 sheets, rule first, put the sheets 480 m west and 30 m north of the
ground (16.29", 14.95-17.15). A second round on 50 fresh sheets tested the frozen correction: 18 points left medians
of -43 m east and -22 m north, inside the pre-set ±150 m. A stricter claim, a correction good to 50 m, failed: after
correction the 90th percentile is about 1 km. Coastlines, a planned third check, failed their own rule (1 of 3 sheets)
and were dropped.

*Written records.* Both sources give the measured direction. Measured shifts run from 16.0" (heights, old placement)
to 17.7" (second feature round: 18 points, wide interval; the 1:25,000 fit gives 17.5"). The SGI's 12.72" is 80% of the
first and 72% of the last; the Survey of India's 11.25" is 70% and 64%. That leaves 3.3-4.9" (about 95-145 m) after the
SGI value. Both fall below the pre-set window (14-20"): the shift is partly explained.

*One shift, not a datum.* A three-parameter datum fitted to the heights lowered the leave-one-out error by 9%, under
the 10% bar set first, so the flat shift was kept. The north component is not settled (§7).

![Figure 2](figures/figure2.png)

*Figure 2. The east shift from three checks that share no input (95% intervals); below the line, the shift fitted blind
on the 1:25,000 (§5.4; 505 m at 20.5°N). Against it, the origin longitude error the records give: 11.25" (Survey of India 1948) or 12.72" (SGI 1931).*

### 5.3 Blind audit on random sheets

*Table 4. Blind tests. Pass marks were committed before any point was clicked.*

| | 2nd edition | 1st edition |
|---|---|---|
| Placement tested | as published, +514 / -27 m | grid placement, +480 / -26 m |
| Drawn from | 310 sheets with no earlier ground click | 46 sheets placed by printed grade lines (fit under 30 m) |
| Scored sheets (points) | 27 (80) | 20 (60) |
| Median sheet error (95% interval) | **201 m (123-304)** | **190 m (135-260)** |
| Sheets over 600 m (exact 95% interval) | 4 of 27 (4-34%) | 2 of 20 (1-32%) |
| Closer than the comparison (exact 95% interval) | 25 of 27 (76-99%; old placement, median 586 m) | 20 of 20 (83-100%; no shift, median 562 m) |
| Points, 90th percentile | 1,061 m (80 points) | not computed |
| Pass marks | median ≤ 300 m, upper ≤ 400 m; ≤ 20% over 600 m; ≥ 80% closer | the same; ≥ 75% closer |
| Verdict | pass | pass |
| Sheets left | 8 of 35 tried | 8 of 28 tried |
| Over 600 m if the left count as bad | 12 of 35: **would fail** | 10 of 28: **would fail** |
| Reader repeat | not measured | median 60 m (8 points) |

Both editions pass (Figures 3 and 4); a median of 200 m is about 0.4% of a sheet's 50 km height; Vaienti et al.
(2025a) report errors as a share of the map's diagonal. The left sheets on the first edition are four mostly sea and four remote hill
sheets; six of them join their placed neighbours (median gaps 32-101 m; a rule-first check of neighbours, not of the
ground). The four second-edition sheets over 600 m all
print that they have no ground survey (Supplement S5, exploratory).

![Figure 3](figures/figure3.png)

*Figure 3. Both editions as placed: blind-test sheets coloured by error, left sheets (x), filing faults (arrow from the
catalogue's cell to the printed one). Country outlines: Natural Earth.*

![Figure 4](figures/figure4.png)

*Figure 4. Blind tests: each sheet's median error before and after (log scale) on the two editions and the 1:25,000
(print only, then with the 1:100,000 shift). Orange: further after. The 600 m line is the 'bad sheet' mark.*

### 5.4 The same shift, blind, on a second series

If the shift is an error of the origin, it should appear on any series computed from it. The 1:25,000 may be such a
series: different scale, frame and printing, never used to estimate the shift. A rule committed before the draw set
the test: 10 sheets drawn at random from the 143 public half-sheets (seed 20261208), each placed from its four printed
corners (A) and again with the first-edition shift of +480 / -26 m added (B). Pass: B closer than A on 8 or more of
10, and a median under B of 150 m or less.

Both automatic frame finders failed on these frames, so an AI agent proposed each corner and the author answered yes or
no, clicking where the answer was no: 64 corners, 19 clicked, 4.5 minutes (Supplement S6). Five planted wrong corner marks
were refused and one wrong value was accepted, which changes nothing here because corner values come from the sheet's
transcription, never from a yes.

*Table 5. Blind test on the 1:25,000 (one reader; per sheet in Figure 4, right).*

| | |
|---|---|
| Scored sheets (points) | 10 (30); one sheet left and replaced from the reserve (§7) |
| Median sheet error, print only (A) | 534 m |
| Median sheet error, with the shift (B) | **77 m** (95% interval 61-712) |
| B closer than A (exact 95% interval) | **10 of 10** (69-100%) |
| Sheets over 600 m under B (no pass mark was set for this) | 3 of 10 (712, 927, 1,216 m; exact 95% interval 7-65%) |
| Shift fitted on these points | +505 E, -16 N m (30 points, no interval); predicted +480, -26 |
| Reader repeat | median 53 m (8 points); two repeats 1.8 and 4.5 km from the first click |
| Verdict | pass |

The shift found blind on this series is within about 25 m of the one predicted from the other. The wide interval comes
from three sheets with one or two points 0.7-3 km off in directions that do not agree; looked at after scoring, these
are wrong matches on flat delta ground, as the two far repeats show.

### 5.5 What was automatic, and what it cost a person

On the second edition no person touched the corners of 310 of 348 sheets, the shift came from a fit with no reader,
and a person's work was the corners of 38 flagged sheets, a yes on each filing fault, and a look at the joins (Figure 5).
On the first edition, placed before a finder passed, most corners were clicked; the cell of 217 of 220 sheets came from
its own print.

Table 6 adds up the answer files of all 52 sittings on the two editions: 3,716 answers in about 7.8 hours, or 0.8 minutes for each of
the 567 placed sheets. Finding the error took longer than removing it. A yes or no took a median of 1-2 s, a typed value 2 s, and a blind
click on the ground 9 s, the dearest answer and the only one that says where a sheet truly sits.

*Table 6. One person's answer time on both editions, 1-9 December 2026. A pause counts for at most 120 s.*

| Use of the time | Minutes |
|---|---|
| Fixing: corners and points that place sheets | 142 |
| Checking the placement: blind tests, features, joins | 193 |
| Checking the machine's readers and finders | 132 |
| Total | 468 |

The total is an estimate and a floor. Pages with their own timer give 193 of the 468 minutes; the rest is read from gaps between answers.
The corner clicks of 51 first-edition sheets have no time at all, and the count leaves out writing rules and code, reading results, and the
cost of the machine. It includes the tests of the tick reader of Lê (2026b), which did not feed the placement.

![Figure 5](figures/figure5.png)

*Figure 5. The second edition (348 placed sheets) through the five steps: what the machine did (top), what went to the
person and why (bottom). A dashed arrow is a refusal, a flag or a decision; no step guesses.*

## 6 Discussion

**Can a placed map check itself?** Its fit to its own grid, yes; its place on the earth, no. Every sheet in Table 3 fits its catalogue
cell, and every sheet, before the shift, fits its printed grid, so a residual gate of the USGS kind would have passed them all.
Matching content to modern data avoids both errors, but a method that accepts a map on its own matches still needs a test from outside.
Neighbours show errors that differ between sheets, as Heitzler et al. (2018, Fig. 11) use them, and not one that all sheets share: it moves
both sides of a join alike. A later rebuild shows this on our own sheets. Setting
each second-edition corner on its printed mark cut the median gap along shared sides from 7.0 to 2.5 m, and left the median error of the
blind-test points at 209 m (§7). What found the faults came from outside the fit: the print read against the lattice, modern
heights, and a person's blind clicks. This is the planimetric-geodetic split of Jongepier et al. (2016) at series scale.

**Abstention needs a fresh threshold.** Vaienti et al. (2025a) let their method decline maps, the right design, but the threshold was set on the maps tested,
and the 86 of 113 new maps it accepted were not checked. Heitzler et al. (2018) sent every sheet to a person. Our steps sit between: each can refuse, and only
refusals go to a person; the guarantee is the audit, not the steps. Refusing costs coverage (§5.1), and for an archive no one rechecks, a finder that answers less and is not wrong is the
better trade, once its wrong accepts are measured.

**Machines as witnesses.** The height fit, which must beat displaced ground, shares no input with the placement and no reader with the feature
check, which is why it could find an error the placement could not see. Lieskovský et al. (2025) use heights as control; as a witness, they test the placement. A
vision-language model that reads a margin needs the same test before its reads replace a person's.

**Fitting the datum versus testing it.** Gede et al. (2022) chose datum parameters that reduce the misfit on the
Hungarian series, the right repair when the source is known, but then the fit cannot be its own test. We took the shift
from one check, compared it with two that share no input, fixed it, and tested it blind; the written records came last
and agree on cause, direction and 64-80% of the size. The 1:25,000 test (§5.4) shows the same shift on another scale and print
run. That fits one triangulation or a shared origin but does not isolate the cause: both
series share the Paris-Greenwich value, the reading of a Clarke 1880 graticule as WGS 84, and any datum offset at the
origin. For other SGI series computed from Hanoi it is a prediction, to be tested, if the network is one piece.

**How the figures compare.** Our ~200 m is a median per random sheet, against today's imagery. Supplement S7 lists what others
report, and Janata and Cajthaml (2020) give about 250 m on held-out points; these measure different things and we do not
rank them. On sheets with findable features, half are within about 2 mm of the ground at map scale. The tail is
heavier (90th percentile 1,061 m on the second edition, Table 4). That is enough for change at the scale
of fields and villages on a typical sheet, not in the tail, and not for pixels (Supplement S5).

**What failed.** Eight checks failed or were withdrawn (Table 7). The most useful is the per-sheet correction. After the
shared shift, south Laos sheets sit 1.0-1.4 km off; we gave each its own shift from the heights, and it passed two point
tests, one on fresh points. At the join of Haute-Sé Kong (W) and the ground-surveyed Lao-Bao (W), rivers that meet within
12-105 m under the shared shift were torn 1.26-1.35 km apart (Figure 6): a point test inside a sheet cannot fail at its
edge. We withdrew every per-sheet shift, and step 4 now looks at joins before any move. A machine score for joins failed
its own gate, so a person looks at joins.

*Table 7. Checks that failed or were withdrawn.*

| Check | Edition | Result |
|---|---|---|
| Corner finder, two rounds | 2nd | fail on the worst corner (§5.1) |
| Printed coordinate ticks as a second placement | 2nd | 86 of 112 sheet pairs agree, bar 80%: fail |
| Coastlines as a check of the shift | 2nd | 1 of 3: dropped |
| Own height shift per sheet, south Laos | 2nd | passed two point tests, broke the joins: withdrawn |
| Bend Kompong Som (W) to its points | 2nd | fail |
| Corner finders v1 and v2 | 1st | fail (v1 median 8.1 px against 8; v2 missed whole sheets) |
| Ron (W) by grade crossings | 1st | fail: our page asked for a line outside the frame |
| Machine join score | both | fail: 52 of 81 good joins unscored, 12 of 29 falsely flagged |

![Figure 6](figures/figure6.png)

*Figure 6. The withdrawn correction, schematic: the join of Haute-Sé Kong (W) and Lao-Bao (W) under the shared shift,
and under the sheet's own height shift, which moves the lower sheet 1.26-1.35 km east and 540 m south.*

**What an archive could copy.** Four habits carry over to any series, whatever places the sheets: let each step decline; write the pass
mark before looking; plant wrong items in every yes-or-no page; and keep a small random sample for a blind test against the ground. On
our sheets that test cost 1.3-1.5 minutes per sheet drawn. The result should then travel with the map. A reader who opens a sheet
should see how it was placed, when it was last tested, on how many sheets and with what error. Our archive does not show this yet.

**More than one person.** All the answers here are the author's. The work is already cut into questions that take seconds, each with
its crop, its key and its planted errors, so it could be shared: a step declines, two people answer apart, and a disagreement goes to a
third. Two rules would have to hold. Planted items must be scored for each person, and those who fix a sheet must not test it. The same
pages could serve the next step, outlining what a sheet shows, such as blocks, roads and fields, where a machine's outline also needs a
yes, a no or a correction. We have built the pages, the rules and the record of every answer; we have not tested them with anyone else, and we
do not know whether people would come back for work this repetitive. Trachet et al. (2026) gathered a crowd around one map; a series of hundreds of sheets is a
different request. The first test is small: one more reader on one blind set.

## 7 Limits

*Departures from the rules.* (1) The second-edition test stopped at 27 scored sheets of 35 tried: the rule calls for
reserves 6-8, but only five spare pictures had been fetched, so three were never shown. The stop was written before any
miss was computed, and 27 is above the floor of 25. (2) The 1:25,000 rule allowed replacement only
for an unreadable corner; Viet Tri (W), with one findable point, was replaced by Nam Dinh (W), one of the three far
sheets. Counted as not closer, it leaves 10 of 11 closer. (3) The 1:25,000 corner page was used though its one planted
wrong value was accepted (§5.4). (4) The author's acceptance of the first-edition pass marks is implied, not stated. No
departure changes a verdict as reported, but (1) leaves three sheets unseen.

*One reader.* The author made every click and saw the sheets while building the placement. Repeatability was measured
on the first edition and the 1:25,000 (Tables 4 and 5), not on the second; in an earlier test two
repeats landed 3.2 and 7.3 km away. The feature check and the blind tests share the reader and the imagery; a second reader repeating one blind test would
show how much of the 200 m is the reader's.

*Left sheets.* About a quarter of drawn sheets could not be scored, so the figures hold for sheets with findable
features; counting the rest as bad fails both tests. They are
not missing at random: the imagery view follows the placement, so a sheet with nothing to find may be badly placed. The
remote sheets need a check of their own, such as heights alone.

*Automation is uneven.* The first edition was placed mostly from clicked corners, and the finder that passed answers only
part of the time. On the second edition the refined finder failed its bar and ran behind a shape check with no gate of its
own: the audit covers its sheets, but no bound covers the finder. The model that read the kilometre values was bounded
only afterwards, at 11% (§4). Most live first-edition sheets, placed from those values, were not eligible for the blind
test.

*The cause of the shift.* The 3.3-4.9" left after the SGI value (§5.2) is unexplained (candidates: the deflection of the
vertical at the origin, the Paris-Greenwich value, our clicks). A rule-first test of the pattern an origin error predicts
passed on the 112 accepted sheets within 250 m of the median: a constant 17.5" east, with no trend with distance from
Hanoi or with latitude. With the 13 far sheets of southern Laos and the Annamite border included, the east offset trends
with distance and the test fails. Among the 112, the north offset rises with distance (found after the split): an origin error is not the whole
of the shift. Numbers: Supplement S6.

*Corners as published.* The published frames are drawn as parallelograms, and the printed frames are not quite: on the second edition the
printed corner lies a median 12 m (90th percentile 25 m) from the drawn one. On the first edition the author's later look moved 153 corners on
73 of 218 sheets, by a median of 9 px and up to 40: some had been set on the wrong line of the frame. Both editions were rebuilt from the
printed corners after the blind tests. Gaps at joins fell, and the ground error did not clearly move: on the second edition's 80 blind points 209 m
before and after; on the first, 197 to 195 m over 50 points, while one of its two sets rose from 198 to 220 m and failed its mark. The rebuilds are not
published, and every figure in this paper is for the published sheets or, on the first edition, the tested grid placement.

*The reference.* Today's imagery and OpenStreetMap are treated as true; their error is inside our figures.

*The north component* (-27, -26, +43 m) is not settled; the Survey of India also reports a 1924 latitude error at the
Thanh Hoa base (about 410 m) that we do not measure. The sources disagree by 1.5" (about 45 m) on the longitude, and
neither says which value the SGI used after 1931.

*Known bad ground.* South Laos air-photo sheets sit 0.5-1.7 km off within the sheet; Kompong Som (W) about 1 km. The
shared shift does not describe them. Warning notes are drafted, not yet on the site.

## 8 Conclusion

A placed map cannot check its own place on the earth. Both editions of the SGI 1:100,000 map fitted their own grid and sat about 500 m
west of the ground, an error the survey knew in part and kept, and 11 sheets fitted cells that were not theirs. The print caught the
filing faults; modern heights found the shift; blind clicks on random sheets measured what was left, near 200 m on both editions
and 77 m on a second series, with a quarter of sheets unscored and a heavy tail. The test took one person a minute or two per sheet
drawn. An archive that places maps by machine can afford it.

## 9 Data and code

- Placements: 337 second-edition sheets and 219 of 220 first-edition rows are public on maparchive.vn; 11 placed second-edition
  sheets and 12 of odd size are held as drafts. Each write was read back against its file; each sheet's annotation is at `/api/maps/<id>/annotation`.
- Code, rules and records: https://github.com/lqtue/vietnam-map-archive **[PENDING]** commit. Scripts in
  `scripts/indochine100k/` and `scripts/indochine25k/`; rules and results in `docs/research/` (files listed in
  Supplement S6).
- Every number: `docs/paper-placement/claim-ledger.md`, with the command that reruns it. Literature searches:
  `docs/paper-placement/lit-search/`.
- Scans: IGN, Nakala, CC BY 4.0. Only Figure 1 shows scan pixels.

## Use of AI

- **Assistance.** Claude (Anthropic; Claude Code, Claude Opus 5.5, December 2026) wrote the placement, page and
  scoring code, ran the experiments, read the corner kilometre values and margin notes from crops, ran the literature
  searches and drafted this text. The author set the questions, approved the rules (one set of pass marks by
  implication, §7) and every write to the live site.
- **No AI in the ground truth.** The author clicked every point in the blind tests, the feature rounds and the join checks,
  on pages that showed no placement and no error. Model reads of printed values are placement inputs,
  checked by the lattice, never test labels.
- **Record.** The commit history keeps the order of rule, clicks and scores; each commit names the assisting model.

## References

- Affek, A. (2013). Georeferencing of historical maps using GIS, as exemplified by the Austrian Military Surveys of
  Galicia. *Geographia Polonica* 86(4): 375-390. https://doi.org/10.7163/GPol.2013.30
- Allmaps contributors (2026). Allmaps, `@allmaps/transform` 1.0.0-beta.52 (thin-plate spline). https://allmaps.org
- Allord, G. J., Walter, J. L., Fishburn, K. A., Shea, G. A. (2014). *Specification for the U.S. Geological Survey
  Historical Topographic Map Collection*. USGS Techniques and Methods 11-B6. https://doi.org/10.3133/tm11b6
- Angelopoulos, A. N., Bates, S., Candès, E. J., Jordan, M. I., Lei, L. (2025). Learn then test: calibrating
  predictive algorithms to achieve risk control. *Annals of Applied Statistics* 19(2): 1641-1662. arXiv:2110.01052
- Barthelme, P., Darbyshire, E., Spracklen, D. V., Watmough, G. R. (2025). Large-scale historical land use mapping in
  Vietnam and Laos using military topographic maps. *Environmental Research Letters* 20: 124014.
  https://doi.org/10.1088/1748-9326/ae1bbe
- Blakemore, M. J., Harley, J. B. (1980). Concepts in the history of cartography: a review and perspective.
  *Cartographica* 17(4), Monograph 26, vi + 120 pp.
- Burt, J. E., White, J., Allord, G. J., Then, K. M., Zhu, A.-X. (2019). Automated and semi-automated map
  georeferencing. *Cartography and Geographic Information Science* 47(1): 46-66.
  https://doi.org/10.1080/15230406.2019.1604161
- Cheng, Y., Wu, Y., Chang, Y. (2026). When VLMs trust context: evaluating scene text recognition under misleading
  context. arXiv:2609.34781 (abstract read).
- Gede, M., Kerkovits, K., Varga, L. (2022). Automatic georeferencing of the 1951-53 topographic map series of Hungary.
  *e-Perimetron* 17(4): 192-202.
- Geifman, Y., El-Yaniv, R. (2017). Selective classification for deep neural networks. *Advances in Neural
  Information Processing Systems* 30.
- Gong, W., Lu, Z., Chen, M., Zuo, Y., He, X., Fan, W. (2026). Geometric risk control for vision-language model OCR.
  arXiv:2603.19790 (abstract read).
- Heitzler, M., Gkonos, C., Tsorlini, A., Hurni, L. (2018). A modular process to improve the georeferencing of the
  Siegfried map. *e-Perimetron* 13(2): 85-100.
- Hettiachchi, D., Schaekermann, M., McKinney, T., Lease, M. (2021). The challenge of variable effort crowdsourcing
  and how visible gold can help. *Proc. ACM Hum.-Comput. Interact.* 5(CSCW2): 1-26. https://doi.org/10.1145/3476073
- Janata, T., Cajthaml, J. (2020). Georeferencing of multi-sheet maps based on least squares with constraints: First
  Military Mapping Survey maps in the area of Czechia. *Applied Sciences* 11(1): 299. https://doi.org/10.3390/app11010299
- Jenny, B., Hurni, L. (2011). Studying cartographic heritage: analysis and visualization of geometric distortions.
  *Computers & Graphics* 35(2): 402-411. https://doi.org/10.1016/j.cag.2011.01.005
- Jongepier, I., Soens, T., Temmerman, S., Missiaen, T. (2016). Assessing the planimetric accuracy of historical maps
  (sixteenth to nineteenth centuries). *The Cartographic Journal* 53(2): 114-132.
  https://doi.org/10.1179/1743277414Y.0000000095
- Kaim, D., Kozak, J., Ostafin, K., Dobosz, M., Ostapowicz, K., Kolecka, N., Gimmi, U. (2014). Uncertainty in
  historical land-use reconstructions with topographic maps. *Quaestiones Geographicae* 33(3): 55-63.
  https://doi.org/10.2478/quageo-2014-0029
- Lê, Q. T. (2026b). Count the wrong accepts: a blind test of printed-graticule readers for map-series
  georeferencing. Unpublished manuscript. https://github.com/lqtue/vietnam-map-archive/blob/main/docs/paper-ticks/draft.md
- Lieskovský, T., Kotleba, T., Šperka, J., Ďuračiová, R. (2025). Airborne lidar refines georeferencing
  Austro-Hungarian maps from the First and Second Military Surveys. *ISPRS IJGI* 14: 274.
  https://doi.org/10.3390/ijgi14070274
- Liu, W., Yang, D. (2026). Century-scale Earth observation: systematic review of georeferencing methods for historical
  aerial and satellite imagery. *Remote Sensing* 18(7): 1052. https://doi.org/10.3390/rs18071052
- Luft, J., Schiewe, J. (2021). Automatic content-based georeferencing of historical topographic maps. *Transactions in
  GIS* 25(6): 2888-2906. https://doi.org/10.1111/tgis.12794
- Meijers, M., Schoonman, J. (2025). Mapping the edge: a novel approach to georeferencing historical map series.
  *e-Perimetron* 20(1): 12-24. http://www.e-perimetron.org/Vol_20_1/Meijers_et_al.pdf
- Milleville, K., Verstockt, S., Van de Weghe, N. (2022). Automatic georeferencing of topographic raster maps. *ISPRS
  IJGI* 11(7): 387. https://doi.org/10.3390/ijgi11070387
- PROJ contributors (2024). PROJ 9.5.1, `bonne` projection (via pyproj 3.7.2). https://proj.org
- Ruiz-Lendínez, J. J., Ariza-López, F. J., Ureña-Cámara, M. A. (2019). Study of NSSDA variability by means of
  automatic positional accuracy assessment methods. *ISPRS IJGI* 8(12): 552. https://doi.org/10.3390/ijgi8120552
- Service Géographique de l'Indochine (1931). *Service géographique de l'Indochine: son organisation, ses méthodes, ses
  travaux*. Hanoi. Gallica ark:/12148/bpt6k9744970m (pp. 18-19, 34).
- Snyder, J. P. (1987). *Map Projections: A Working Manual*. USGS Professional Paper 1395.
  https://doi.org/10.3133/pp1395
- Solichon (1939). Les travaux du Service géographique de l'Indochine depuis la guerre de 1914-1918. Typescript,
  Hanoi. Gallica ark:/12148/btv1b108703022 (ff. 3-4).
- Survey of India (1948). *Technical Report 1947, Part III: Geodetic Work*. Dehra Dun: Geodetic Branch, Survey of India.
  pp. 10-12, 16.
- Timár, G. (2023). Possible projection of the First Military Survey of the Habsburg Empire in Lower Austria and
  Hungary. *ISPRS IJGI* 12(6): 220. https://doi.org/10.3390/ijgi12060220
- Trachet, J., Craenhals, D. R., Walder, A., Claeys Boùùaert, M., Debrulle, R. (2026). Mapathon 1571: building
  community cartography through collective georeferencing. Ghent University Academic Bibliography.
  https://biblio.ugent.be/publication/01M84D5MN4SY9296BMFT8D04BY
- Vaienti, B., di Lenardo, I., Kaplan, F. (2024). Exploring cartographic genealogies through deformation analysis: case
  studies on ancient maps and synthetic data. *Cartography and Geographic Information Science* 52(5): 557-577.
  https://doi.org/10.1080/15230406.2024.2424891
- Vaienti, B., di Lenardo, I., Kaplan, F. (2025a). Georeferencing historical maps using local feature matching and
  Delaunay consistency. *Cartography and Geographic Information Science*, 1-23.
  https://doi.org/10.1080/15230406.2025.2566789
- Vaienti, B., di Lenardo, I., Kaplan, F. (2025b). Segmentation and clustering of local planimetric distortion patterns in
  historical maps of Jerusalem. *ISPRS International Journal of Geo-Information* 14(3): 132.
  https://doi.org/10.3390/ijgi14030132
- Wu, Y., Yang, Y., Deng, C., Maxwell, A. E. (2026). 'Give me a point and I will place the map': automated
  georeferencing historical maps using spatially explicit AI. *International Journal of Geographical Information
  Science*, 1-35. https://doi.org/10.1080/13658816.2026.2717326; code and data https://doi.org/10.17605/osf.io/9y2bx

### Data sources

- CartoMundi (2026). Indochine 1:100 000, series 325 and 561. https://www.cartomundi.fr
- Esri (2026). World Imagery basemap. Used as viewed November-December 2026.
- European Space Agency (2021). Copernicus DEM GLO-30. https://doi.org/10.5270/ESA-c5d3d65
- IGN (n.d.). Scans of the SGI 1:100,000 sheets, Nakala, CC BY 4.0; one DOI per sheet, listed in each VMA record.
- OpenStreetMap contributors (2026). ODbL 1.0. https://www.openstreetmap.org
