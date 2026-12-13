# Georeferencing a map series by machine, and measuring the result: two editions of the Indochina 1:100,000

Lê Quang Tuệ (Vietnam Map Archive)

## Abstract

Historical map series can now be georeferenced by machine, but the result is usually judged by its own fit. A fit cannot show a sheet filed in the wrong grid cell, or a whole series shifted by a wrong survey origin. We built a pipeline for both editions of the French 1:100,000 map of Indochina in which every step can abstain, every rule that accepts a sheet is tested with planted errors, and the output is tested blind on the ground with rules fixed before the data. On the second edition (359 catalogue records), the pipeline places 314 sheets with no person and routes 33 to one, plus 12 drafts it refuses. Its router, scored on held-out sheets, caught 19 of the 21 sheets that would otherwise have been placed wrongly, with 3.7% false flags. On the first edition (218 sheets), it places 154 sheets with no person; a person types printed values for 34 more, and 30 go to a person. In a blind harm test on 30 random automatic sheets, none was more than 50 m worse than the operator's placement (95% upper bound 9.5%). Most first-edition evidence, however, is development work: every sheet had been seen before, and the corner detector learned from the operator's corners. A frozen first-edition worker did not transfer to the second edition. The checks also found what fit residuals cannot: 16 sheets catalogued 37.5-78 km from their cell, one sheet that contradicts its own labels, and an offset of about 500 m that survey records from 1931 explain in part. After one correction per edition, blind tests on random sheets measured a median error of about 200 m on both editions. The person's time came to about 9 hours for 567 sheets.

## 1 Introduction

Map series are now read as data. Barthelme et al. (2025) extracted land use from the US Army 1:50,000 sheets of Vietnam and Laos, and withheld pixel-level change statistics because georeferencing errors "can lead to overestimates of change". Positional error limits what a series can show, so users need to know it.

Machines can now georeference whole series, but they are judged mostly by their own fit. Studies report the share of symbols read, the residuals at the control points, or the distance to official sheet outlines or to manual georeferencing (Table 1). A review of 205 studies of historical aerial and satellite images found the same: "most studies report control-point residuals rather than independent checkpoint validation" (Liu and Yang 2026, p. 1).

A fit cannot show two kinds of error. When the control points take their coordinates from the map, a wrong survey origin moves every sheet by the same amount, and the residuals do not change. A sheet filed in the wrong grid cell fits that cell as well as its own. Jongepier et al. (2016), after Blakemore and Harley (1980), call the first kind of accuracy planimetric and the second geodetic; residuals of this kind describe only the first.

We ask how to measure a machine that georeferences a series. Our answer has three parts. Each step either answers or abstains, and an abstention sends the sheet to a person. Each rule that lets a sheet through is tested with errors we plant on purpose, so the rate at which it accepts a wrong answer can be counted. The final positions are tested blind on random sheets against the ground, with the sample, scoring and pass marks fixed before any point is measured. We apply this to both editions of the Indochina 1:100,000, which share one printed grid but differ in style.

The paper makes four contributions:

1. **A pipeline that places most sheets of two editions with no person, and says which sheets it could not place.** On the second edition it places 314 of 359 records and routes 45; on the first, 154 of 218 by machine and 34 more from typed values (§6, §7).
2. **A measurement design for such a pipeline.** Planted errors bound each accept rule; typed sets carry fillers of known value; blind ground tests have rules fixed in advance; and every number is labelled as a test or as development (§5).
3. **What the checks found.** Sixteen cataloguing errors of 37.5-78 km, one sheet whose labels disagree with its own frame, and an offset of about 500 m that the survey recorded and kept (§8).
4. **What did not work.** Eleven witnesses, readers and corrections failed their tests or added nothing, among them a frozen first-edition worker that did not transfer to the second edition (§10).

## 2 Related work

**Automated georeferencing of map series.** Published methods follow four main routes (Table 1). The first detects control marks or graticule intersections and gives them the coordinates that define the series (Allord et al. 2014; Burt et al. 2020). The second reads the printed coordinates. Heitzler et al. (2018) read 95.6% of coordinate symbols correctly on 20 random sheets of the Siegfried map; 2 of the 20 sheets needed no manual correction. The third finds the sheet or its neatline and takes the corner coordinates from a sheet index (Gede et al. 2022; Meijers and Schoonman 2025). The fourth matches map content to a georeferenced source: water symbols (Luft and Schiewe 2021), place names (Milleville et al. 2022), road junctions (Wu et al. 2026) or image keypoints shared with maps already placed (Vaienti et al. 2025). Our pipeline uses the second and third routes, and the fourth as a witness only.

*Table 1. How automated georeferencing is evaluated, one study per route. "Abstains": the method can decline a map. "Threshold set in advance": fixed before the test data were seen. Supplement S7 lists all eight studies.*

| Study | Route | Reported quality | Abstains | Threshold set in advance | Independent check on random sheets |
|---|---|---|---|---|---|
| Allord et al. 2014 (USGS) | control marks | residuals within one line width | yes | yes | no |
| Heitzler et al. 2018 | printed coordinates | 95.6% of symbols read correctly | no | - | random sheets, but no ground error |
| Milleville et al. 2022 | place names | mean corner error 316 m against official outlines | no | - | no (official outlines) |
| Vaienti et al. 2025 | image keypoints | RMSE under 1% of the diagonal on 71 of 86 maps | yes (100 matches) | no (derived from the evaluation maps) | no (manual georeferencing) |
| This paper | printed coordinates, sheet index, relief and a second edition as witnesses | wrong accepts on planted errors; median ground error per sheet, blind | yes (every step) | yes for the tests; not for development steps | yes |

**Abstention and planted errors.** Two ideas from other fields shape the design. The first is selective prediction: a model may abstain, and the error among its accepted answers is bounded on held-out data (Geifman and El-Yaniv 2017; Angelopoulos et al. 2025). It suits vision-language models, whose misreadings can look plausible; Cheng et al. (2026) found that all 15 models they tested sometimes replaced printed text with a more expected word. In an earlier study we bounded a reader of printed map coordinates at 0 wrong accepts in 299 blind labels, a 95% upper bound of 1.0% (Lê 2026). The second idea is the gold question, an item with a known answer, "a fundamental and widely used quality control mechanism in crowdsourcing" (Hettiachchi et al. 2021, §2.3). Our searches found no georeferencing study that uses either idea to bound its accept rules.

**Datums of historical series.** Offsets between historical and modern datums are well known. Affek (2013) warns that omitting the datum transformation "may be a shift of several hundred meters". Some studies rebuild the original system from archival records (Timár 2023); others adjust parameters until the sheets fit (Gede et al. 2022). Jenny and Hurni (2011, quoted in Jongepier et al. 2016) hold that the geodetic system "can often be neglected" for old maps, because distortions within a map are larger. On the series studied here, the offset was larger than the median error left after removing it.

**Accuracy assessment.** Accuracy standards require that tested and reference data be produced independently (Ruiz-Lendínez et al. 2019). Favretto (2012) proposed measuring the distance between a georeferenced historical map and the ground at a set of points and storing it as metadata. Janata and Cajthaml (2020) compared two mosaics on about 50 held-out points; Lieskovský et al. (2025) used leave-one-out tests at the control points. We found no study of a historical series that combined random sheets, test points hidden from the georeferencing and pass marks fixed before scoring. This rests on the searches documented in the repository (§13) and may miss work they did not reach.

## 3 The two editions

**Editions and catalogue.** The Service Géographique de l'Indochine (SGI) published the 1:100,000 map of Indochina in two editions. CartoMundi catalogues them as series 325 (first edition, 1900-47, 220 records) and 561 (second edition, 1947-59, 360 records). Most records are half-sheets, west (W) or east (E). IGN scanned the sheets and deposited them in Nakala under CC BY 4.0; Vietnam Map Archive (VMA) serves a copy of each as a IIIF image. Before this study the second edition was placed as north-up rectangles from the catalogue, and 159 first-edition sheets had been placed from their printed grade lines.

**One grid, two styles.** Both editions print kilometre values at their corners on one Bonne projection with a Clarke 1880 ellipsoid (Supplement S1). A standard half-sheet fills one cell of 37.5 by 50 km. The centres of the 291 standard second-edition sheets lie a median of 15 m from one lattice of such cells, and 188 first-edition corners measured by hand lie a median of 32 m east and 30 m north of a line of the same lattice. The styles differ. The second edition prints kilometre ticks along its frame and its values without a unit ("112970"); the first prints "K" values only at the corners, often only half of them on a half-sheet, and graded longitude labels. Some sheets near Battambang and Borikhane count from a false origin (700 km east, 1,000 km north) and turn their labels. About 23 first-edition sheets have odd frames that fill no standard cell.

**The survey's own account of its origin.** The SGI placed its geodetic origin at the Mirador of Hanoi, with a longitude carried from the Haiphong observatory. Its 1931 history reports that the Phu Liên observatory showed that "la longitude du Mirador devrait subir une correction la reportant vers l'Est de 0 seconde de temps 848, soit 400 mètres environ", yet the survey kept "les longitudes primitivement adoptées" (SGI 1931, pp. 18-19, 34). The Survey of India (1948, pp. 10-12, 16) reports an error of 11.25" in the 1902 longitude, also kept. Both put the sheets west of the ground. They differ by about 1.5" (45 m), and the British report probably drew on French sources.

## 4 The pipeline

Every series runs through one fixed order of stages (Figure 1): find the corners, measure the frame, read the cell, place the sheet, apply the edition's correction, write warnings. A series profile switches stages on or off and names its cell rule; the order does not change. Each stage has a check, and a sheet that fails a check goes to a person with the reason. Table 2 lists the stages and their checks.

*Table 2. Stages, checks and what each edition uses.*

| Stage | What it does | Check (a failure sends the sheet to a person) | 2nd edition | 1st edition |
|---|---|---|---|---|
| Catalogue size | compares the scan with the size the catalogue records | draft or odd size | on | off |
| Corners | finds the four corners of the inner neatline | fewer than two corners found | refined detector (geometric) | corner detector v2 (a small neural network) |
| Frame | measures the frame from the corners | opposite sides differ; shape differs from the record; scale differs from the edition | on | on |
| Cell | decides the grid cell | the print or a witness contradicts the catalogue; the cell cannot be confirmed (1st) | catalogue cell unless contradicted by printed ticks, the sheet number in the margin, or the assembly diagram | the cell must be confirmed by the printed corner values, or by the second-edition sheet on the same ground (the twin) |
| Typing | a person types printed values the reader declined | typed values contradict the catalogue or frame; fillers of known value missed | off | on |
| Place | inverse Bonne projection (Snyder 1987; PROJ contributors 2024), then a thin-plate spline from pixels to ground (Allmaps contributors 2026) | - | on | on |
| Correction | one translation per edition | - | 514 m E, 27 m S | 480 m E, 26 m S |
| Warnings | sheet edges and relief | flags only, never stops a sheet | on | off |

**Cell rules differ because the witnesses differ.** The second edition prints ticks along its frame. A tick reader (Lê 2026) can test the catalogue's cell on every sheet, and the sheet number in the margin and the assembly diagram add two more witnesses, so the catalogue's cell is trusted unless one of them contradicts it. The first edition has no such witness on most sheets. Its cell must therefore be confirmed, either by the corner values (read by a local OCR model and rules) or by the twin. A sheet whose values the reader declines goes to a typing page.

**The twin.** 173 of the 218 first-edition sheets cover the same cell as a second-edition sheet. The twin check places the first-edition scan at 1/16 resolution in its catalogue cell and in each of the 8 neighbouring cells, and compares its lines and blue ink with the placed second-edition mosaic. The cell confirms only if it beats every neighbour. It is a witness independent of both the catalogue and the sheet's own print.

**Storage.** The scans are never changed. Each placement is a georeference annotation beside the IIIF image, holding control points in image pixels and a transformation, which Allmaps reads. Correcting a whole edition is a change of control points, not a new set of rasters.

**Division of labour.** A large language model wrote the code. Local models read the scans: a small CRNN for ticks, an OCR model for corner values and margins, a small U-Net for first-edition corners. No remote model takes part in the packaged runs. The author answered every question put to a person. Each run records its inputs, stage versions and outputs, and a `verify` command reruns both editions and compares them byte for byte with the reference runs.

![Figure 1](figures/figure5.png)

*Figure 1. The second edition in the pipeline's stages. Top: automatic stages. Bottom: the person's tasks. Dashed arrows mark abstentions, flags and decisions. The first-edition chart, with its typing page and twin check, is in Supplement S11.*

## 5 Measurement design

**Planted errors bound each accept rule.** A rule that lets a sheet through is run on copies of real sheets with a known wrong answer: each cell moved to each of its 8 neighbours, the W and E halves exchanged, a corner moved by 15-50 px. The count of planted errors accepted, with an exact one-sided 95% upper bound, is the rule's wrong-accept rate. A rule that accepts any planted wrong cell is not used.

**Typed sets carry fillers.** On pages where a person types values, about one item in ten is a filler whose value the reader already fixed. The browser does not receive the key. A set counts only if every filler is typed correctly. Yes-or-no pages carry planted wrong items in the same way.

**Blind ground tests.** Sheets are drawn at random with a recorded seed. On each, the person picks a feature in each of three random quarters and finds it on current imagery; the page shows no outline and no error, and the imagery window is displaced by 0.8-2.0 km in a new random direction for each point. A sheet's error is the median distance between the measured and the computed positions of its points; the statistic is the median over sheets, with a bootstrap interval. Some points are shown again to measure how well the person repeats.

**Rules before data.** Each test has a written rule (sample, scoring, pass marks) committed to the repository before its data are collected. Amendments after a result are allowed only as recorded amendments, and the number they produce is labelled development, not test.

**No cut-off on its own sheets.** A threshold may not be chosen on the sheets it is scored on. Thresholds are set by cross-validation or on a split, frozen, and then run once on held-out sheets.

**Test or development.** We label every number T (a test whose rule preceded its data) or D (development: the sheets had been seen, or the rule changed after a result). On the second edition, most numbers are T. On the first edition, every sheet had been used to build or tune something before the final runs, so most numbers are D; one is T.

## 6 Results: second edition

*Table 3. Second edition (359 records). T: test with the rule fixed before the data. D: development.*

| Component | Result | Grade |
|---|---|---|
| Corners, refined detector | 1 of 77 blind-measured corners more than 12 px off (median 1.0 px; failed its bar by one corner) | T |
| Corners, MapEdge (Meijers and Schoonman 2025), our settings | accepted 10 of 20 sheets, no corner more than 12 px off | T |
| Tick reader (Lê 2026) | 0 wrong accepts in 299 blind labels (bound 1.0%) | T |
| Sheet number from the assembly diagram | 26 right, 14 abstained, 0 wrong on 40 test sheets | T |
| Router: all checks together | in sample 21 of 21 harm sheets caught, 4.0% false flags; nested cross-validation, held out: 19 of 21 caught, 3.7% false flags | D |
| Router on planted faults | misfiled cells 97.2% caught; corner slips of 50 px 99.9%, of 30 px 69% | D |
| Packaged run | 314 placed with no person; 33 to a person (corner check 1, frame checks 17, cell checks 15); 12 drafts refused | D |
| Operator's corners against automatic corners | 14 of 348 sheets move more than 50 m (median 142 m) | T |
| Blind ground test of the published placement | median 201 m (95% interval 123-304); 4 of 27 sheets over 600 m | T |

**Corners.** The refined detector was 1 px closer than MapEdge on 20 blind-measured sheets and answered on all 20, but it accepted one corner 13.5 px off. MapEdge's own checks declined half the sheets and accepted no wrong corner. We use the refined detector behind the frame checks, which catch large slips (99.9% at 50 px) but only 69% of 30 px slips.

**Router.** A harm sheet is one the pipeline would place wrongly without a person: the 7 misfiled sheets, and 14 sheets whose automatic placement lies more than 50 m from the published one. The checks were developed on these sheets, so the in-sample result (all 21 caught, 4.0% false flags) is optimistic. Nested cross-validation, which chose each cut-off without the sheets it was scored on, caught 19 of 21 on held-out folds, with 3.7% false flags; the two missed were Kralanh (E) and Pa-Kha (W). The router's cut-offs are now frozen; a fresh series is needed for a test.

**Without the operator.** On the second edition the person did not touch the corners of 310 sheets. Replacing the person's corners on the other 38 with automatic ones moves 14 sheets by more than 50 m. None of these 14 was in the blind sample, so the blind test cannot say whether the operator's corrections improved positions on the ground.

**Blind ground test.** The published placement, with the correction, was tested on 27 random sheets of the 310 without an earlier ground point (80 points). The median sheet error was 201 m (bootstrap interval 123-304), and 25 of 27 sheets were closer than before the correction (median 586 m). The test met its pass marks, but the upper end of the exact interval on the share of sheets over 600 m (34%) exceeds its 20% limit, and 8 of 35 drawn sheets could not be scored (§12).

## 7 Results: first edition

*Table 4. First edition (218 sheets in the run). T: test. D: development.*

| Component | Result | Grade |
|---|---|---|
| Corner detector v2 (U-Net, trained on 100 sheets) | as registered, 26 of 382 test corners wrong: fail; after the person's blind clicks settled the disputed corners, 7 of 382 (bound 3.4%) | D |
| Corner-value reader v11 | 0 planted wrong cells accepted, including every W/E exchange; confirms 157 of 196 standard sheets | D |
| Twin check, typed sheets | 15 of 18 typed cells confirmed, 0 contradicted, 0 of 97 planted cells confirmed | T |
| Twin check in the cell rule | 0 of 1,568 planted cells placed; 4 sheets confirmed that the reader could not read | D |
| Typing pages | 38 sheets fixed by typed values; fillers 18 of 18; the rule was amended after the result | D |
| Run v0.11 | 154 placed with no person (150 by the print, 4 by the twin), 34 from typed values, 30 to a person | D |
| Blind harm test, automatic against operator | 0 of 30 sheets harmed (bound 9.5%); median 146.5 m against 140.1 m | T |
| Frozen worker on the second edition | corners: 19 of 108 answers more than 12 px off: fail; cells: 0 of 720 planted cells accepted, but 11 of 73 sheets fixed | T |
| Blind ground test of the published placement | median 190 m (135-260) on 20 of the 46 best-fitting sheets | T |

**Corners.** The detector v2 is a small U-Net trained on the operator's corners of 100 development sheets. On 98 test sheets it answered on 97.4% of corners, but 26 of 382 answers were more than 12 px from the operator's corner, which failed the registered bar. The person then clicked the 26 disputed corners blind, and on 19 of them the clicks sided with the detector. Under that amendment, 7 of 382 were wrong (bound 3.4%). About 5% of the operator's first-edition corners turned out to be 100-270 m off. We report the detector as development work, because the bar was met only after the amendment.

**Cells.** The reader v11 reads the "K" values at all four corners with a local OCR model. On a half-sheet, the across value must come from the sheet's own print, because only it tells W from E; the up value may come from the other half if that half reads cleanly. Across all versions of the reader, we planted every neighbouring cell on every sheet and every W/E exchange; v11 accepted none. Two later versions that gained coverage failed this check by a single planted cell and were dropped (§10).

**Typing.** For 50 sheets the reader declined. A person typed their printed values on two pages with fillers (10 of 10 and 8 of 8 right). This fixed 20 standard sheets and confirmed the frames of 21 odd ones. The first page's rule was amended after its result: three sheets print false-origin values with turned labels, which the rule had not foreseen, and one typed value was a slip that a second look corrected. Typed sheets have had no blind ground test of their own; the twin check is their only independent witness so far.

**The twin as a witness.** The twin check was registered on the 150 automatic sheets, split in halves to set its cut-off. As registered it failed: the rule let the cut-off fall below zero, so planted cells that lost to the true cell still counted as confirmed. With the cut-off at zero (confirm only when the cell beats every neighbour), a fresh test on the typed sheets, which no tuning had touched, passed (Table 4). Only 18 of the 38 typed sheets had a usable twin. Added to the first edition's cell rule, the twin takes 4 sheets off the typing page.

**Blind harm test.** Thirty sheets were drawn at random from the 129 that the automatic run placed and that no earlier test had used; the person measured three ground points on each (89 points). A sheet counted as harmed if the automatic placement was more than 50 m worse than the operator's, or in the wrong cell. None was harmed. With both placements on the same correction, the medians were 146.5 m (automatic) and 140.1 m (operator), a paired median difference of -5.9 m. The registered score had put the automatic placement on the second edition's correction (514 m east), which made it look better (130.5 m); we report the matched figure. The test has a known weakness: the detector learned from the operator's corners, and 17 of the 30 sheets were in its training or validation split. On the 13 sheets it never saw, the medians were equal (135.9 m) and none was harmed, but 13 sheets bound the harm rate only at 21%.

**Transfer.** To get a held-out test without new clicks, we froze the first-edition worker and ran it on the second edition, scored against the second edition's blind corner clicks and known cells. It did not transfer (Table 4). The corner detector had learned the first edition's corner shape and often took another line. The reader stayed safe, accepting no planted wrong cell and no misfiled sheet, but it fixed only 11 of 73 sheets, because the second edition prints its values without a "K". The method transfers; the trained parts do not. The first edition's tuned numbers therefore remain development evidence until a new series is run with frozen settings.

## 8 What the checks found

**Catalogue errors.** The checks that confirm a cell also find cells that are wrong. Sixteen records are catalogued 37.5-78 km from their true cell (Table 5). Each would have fitted its wrong cell with no residual, because all standard cells have the same size.

*Table 5. Cataloguing errors, by kind and evidence. Print: printed corner values or ticks; Look: the person read the value blind; Twin: the second-edition sheet on the same ground.*

| Edition | Records | Kind | Displacement | Evidence |
|---|---|---|---|---|
| 2nd | Kralanh (W) and (E), Banteai Srei (W) and (E), Khong (W) | wrong cell | 75 km | print (corner values and ticks) |
| 2nd | Plei Ku (E), catalogued as Ya Li (E) | wrong cell and title | 75 km | print |
| 2nd | Ban Khana (W) | wrong cell | 37.5 km | print |
| 1st | Phu-Diên, Vang-Vieng, Xieng-Khouang / Xieng-Thouang | W and E halves exchanged (3 pairs) | 37.5-37.9 km | print (corner values and grade labels); twin for Vang-Vieng (E), Xieng-Khouang (W) and Xieng-Thouang (E); file names show two exchanges came with the scans |
| 1st | Kralanh (E), Kralanh (W) | wrong cell | 75-78 km | print; look (Kralanh (W)); Kralanh (E) is misfiled in both editions |
| 1st | Pnom Koulen (E) | wrong cell | 75 km | look |

**A sheet that contradicts itself.** The west corners of Thakhek (first edition) print 112.5 km and the east corners 75 km, a width of 37.5 km. The frame on the paper measures 6,370 by 6,060 px, which at one scale is 52.5 by 50 km, and the published frame (west edge at 127.5 km) fits the paper. Two readings fit: the west labels are a misprint, or they mark the standard cell line on a sheet widened westward. Either way, the labels cannot place the sheet, and only a check of the print against its own frame finds this.

**One offset for the whole series.** Relief matching compares the brown relief and blue drainage of each scan with the Copernicus GLO-30 elevation model over displacements of up to about 2 km, and accepts the best match only if it beats 24 displaced copies of the model. On 131 hilly second-edition sheets, 127 matched (T). The pool behind the correction (119 sheets) gives 514 m east and 27 m south. A person measured the same offset on 41 features without the elevation model (480 m west, 30 m north), and a second round on new sheets, after the correction was fixed, left 43 m (T). The survey records of §3 explain 64-72% of the offset (11.25" and 12.72" of 17.65"); about 150 m remains unexplained. The deflection of the vertical at Phu Liên, estimated afterwards from EGM2008, would overshoot, so it does not settle the remainder (Supplement S2, S6).

**The same correction on a third map.** On the 1:25,000 map of Tonkin, which played no part in estimating the offset, an offset fitted to 30 blind points on 10 random sheets was 505 m east, against the 480 m correction (T). This is consistent with a shared origin error, but the two series also share the network and our treatment of Clarke 1880 coordinates as WGS 84, so it does not prove one.

## 9 The person's time

*Table 6. Answer time of one person on both editions, 1-13 December 2026. Item time comes from the page's own timer where there is one, otherwise from the gap to the previous answer; pauses count for at most 120 s.*

| Task | 2nd edition | 1st edition | Both |
|---|---|---|---|
| Fixing: corners, points and typed values that place sheets | 106 | 50 | 156 |
| Checking placements: blind tests, features, sheet edges, repeats | 118 | 139 | 257 |
| Checking readers and detectors | 69 | 78 | 146 |
| Total (minutes) | 292 | 268 | 560 |
| Per sheet placed (348; 219) | 0.84 | 1.22 | 0.99 |

About 9.3 hours of answers covered 567 sheets, 4,304 items in 64 sittings. Checking took more time than fixing. A typed value took a median of 2.2 s, a yes or no 1.4-2.0 s, and a blind ground point 11 s. Typing the values of 38 first-edition sheets took 14 minutes. Each blind test took under an hour; the first-edition harm test took about 55 minutes for 97 points.

These figures are estimates. Page timers covered only part of the work; 334 of the 560 minutes were inferred from gaps between answers, and two corner-click pages (46 clicks) recorded no time. The totals leave out the writing of rules and code, the supervision of the AI assistant and computation.

## 10 What did not work

*Table 7. Witnesses, readers and corrections that failed their tests or were withdrawn.*

| Idea | Result | Why |
|---|---|---|
| Relief as a cell witness (1st edition) | 1 of 658 planted cells accepted on held-out sheets: fail | the match is weak at 1/16 scan size |
| Sheet name as a witness (1st edition, fresh) | 40% false flags: killed | names are spelled and changed differently between editions |
| MapEdge as a second corner finder (2nd edition) | flagged 0 of 7 shifted sheets: killed | it declined exactly where our detector was wrong, so it could not disagree there |
| Latitude labels to settle the sign near the origin (1st edition) | passed, but placed no new sheet | the corners print no latitude |
| Tight second OCR read for a missed "K" (1st edition) | passed, but lost sheets; the version that gained 14 sheets accepted a planted Borikhane (E) cell | written after seeing the first result |
| Bottom corners and "K" look-alikes (1st edition) | each failed by one planted cell | print-supported cells near misfiled sheets |
| Frozen first-edition worker on the second edition | corners failed; cells safe but fixed 15% | different corner shape; values without "K" |
| Corner detector v2 on the 1:25,000 | 40 of 64 corners answered, median 118 px off | it marks the thick outer border, not the inner neatline |
| Twin check as registered | planted cells "confirmed" | the cut-off could fall below zero (§7) |
| Join check (sheet edges) | failed its own test | |
| Individual offsets for southern Laos | passed two ground tests, then separated rivers at a sheet edge by 1.26-1.35 km: withdrawn | an offset that fits points can tear edges |

Most failures share a cause: a witness can be informative on development sheets and still let one planted error through, and one is enough to fail. The planted-error test caught each of these before the witness was used.

## 11 Discussion

**A fit cannot test a placement.** Both editions fit their printed grid with or without the correction; a thin-plate spline through points taken from the corners leaves no residual by construction. Neighbouring sheets reveal errors that differ between sheets, but a common offset moves both sides of an edge together. Aligning each corner with its printed mark cut the median gap between second-edition sheets from 7.0 to 2.5 m and left the median ground error at 209 m (Supplement S6). The errors in this study were found with evidence from outside the fit: printed values against the catalogue, the other edition, relief against a modern elevation model, and ground points on current imagery.

**Abstention needs a measured accept rate.** A method that abstains is better than one that always answers only if its accept rule is tested on new data. Vaienti et al. (2025) set a clear rule, at least 100 matched keypoints, from their 86 evaluation maps and applied it to 113 new ones, but did not report the error of the maps it accepted. Planted errors give such a rate cheaply, from the sheets in hand. They also stop a witness that is right most of the time from being used where one wrong accept costs a sheet 75 km.

**What a person is for.** On the second edition, the person's corner work changed 14 sheets by more than 50 m, and the blind test could not tell whether it helped. On the first edition, the automatic placement matched the operator's on blind points, and the person's time moved from marking corners to typing the values the reader declined and to checking. The pipeline does not remove the person; it gives the person a short list and a reason for each sheet, and measures what the person does.

**One corpus, several styles.** The two editions share a grid, so a placed sheet of one is a witness for the other. The twin found 4 sheets the first edition's reader could not read and agreed with the print, not the catalogue, on three of the exchanged halves. But a single cell rule for both editions was not free: it would gain 4 first-edition sheets and lose 12 second-edition ones, which pass today only because nothing contradicts them (Supplement S12). What decides how a sheet is processed is its style, not its catalogue series.

**Use of the corrected maps.** A typical error of 200 m permits comparison at the scale of fields, villages and districts, not pixel-level change detection. The tail is long: on the second edition, 10% of points are over 1,061 m off. The positions are meant for research, not for boundary questions.

**Implications for archives.** Four practices may help other series, whatever method places the sheets: steps that can abstain, accept rules bounded with planted errors, rules written before results, and a blind test of a random sample against the ground. The result should travel with the map, so that a user can see how a sheet was placed and with what tested error. The annotation that places each sheet could carry this record; VMA does not yet show it.

## 12 Limitations

**First-edition evidence is mostly development.** Every first-edition sheet had been used to build or tune a part before the final runs, several rules were amended after their results, and the corner detector learned from the operator's corners. The blind harm test is the one first-edition test with its rule fixed before the data, and 17 of its 30 sheets were in the detector's training or validation split. The 34 typed sheets have no blind ground test. A test of the frozen pipeline on a new series, and a blind draw on sheets the detector never saw, are needed before the first-edition results can be cited as tested.

**Router numbers are in-sample or cross-validated.** The second-edition checks were developed on the same 21 harm sheets they are scored on. Cross-validation reduces but does not remove the optimism. The frozen router has not yet met a fresh series.

**One person.** The author answered every question and had seen the sheets during development. A repeat of 20 second-edition points, measured again four days later, agreed to a median of 56 m, but 3 points did not repeat, more than the limit of 2, so that test failed. Over all repeats, 7 of 44 points lay more than 500 m apart; all were poorly defined features. Future tests should accept only clear features such as road junctions and bridges.

**Unscorable sheets.** About a quarter of the sheets drawn for the blind ground tests could not be scored, mostly sea or remote hills. A sheet with a very large error is also harder to score. If every unscorable sheet failed, the share of second-edition sheets over 600 m would be 12 of 35, and the test would fail. The medians hold only for sheets with identifiable features.

**Cause of the offset.** About 150 m of the east offset is unexplained by the records. The east offset also trends with distance from Hanoi, and the pattern is driven by 13 sheets in southern Laos and along the Annamite border; on the other 112 it is constant, but a north trend and a scale term remain (Supplement S6). The unadjusted survey network may explain them.

**Reference data.** Current imagery and OpenStreetMap are treated as correct, so their errors are part of our figures.

## 13 Conclusion

A machine can place most sheets of a colonial map series, but its own fit cannot say which sheets are wrong. We measured a pipeline for the two editions of the Indochina 1:100,000 from outside the fit: planted errors bound each accept rule, typed values carry fillers, and random sheets are tested blind on the ground. On the second edition the pipeline places 314 of 359 records with no person, and its router caught 19 of 21 problem sheets on held-out folds. On the first edition it places 154 of 218 by machine and 34 more from typed values, and a blind harm test found no automatic sheet worse than the operator's; but most first-edition evidence is development work, and a frozen first-edition worker did not transfer to the second edition. The same checks found 16 cataloguing errors, one sheet that contradicts its labels, and an offset of about 500 m that the survey recorded in 1931 and kept. After one correction per edition, the median ground error is about 200 m. One person spent about nine hours on 567 sheets, most of it checking. The next test is a new series run with every setting frozen.

## Data and code

- Positions: 337 second-edition sheets and 219 first-edition records are public on maparchive.vn; the automatic runs reported here are not yet published. The annotation of each sheet is at `/api/maps/<id>/annotation`.
- Code, rules and records: https://github.com/lqtue/vietnam-map-archive (branch `tick-publish`). The pipeline is in `work/placement/vma_place/` (one runner, one profile per series; `vma-place verify --all` reruns both editions). Rules and results are in `docs/research/`; the design is `work/placement/ARCHITECTURE.md`. A DOI-versioned archive will follow, with the result files the repository does not track.
- Numbers: `docs/paper-placement/claim-ledger.md` lists the source of every number, with the command that reproduces it.
- Scans: IGN, Nakala, CC BY 4.0.

## Use of AI

- **Assistance.** Claude (Anthropic; Claude Code, Claude Opus 5.5 and Sonnet 5.5, December 2026) wrote the pipeline, page and scoring code, ran the experiments, trained the local models, read values from image crops during development, ran the literature searches and drafted this text. The packaged runs use only local models. The author set the questions, approved the rules and every amendment, and approved every change to the public website.
- **Answers.** The author answered every question put to a person: ground points, typed values, corner clicks and yes-or-no pages, on pages that showed no outline, no error and no key.
- **Record.** The commit history preserves the order of rules, measurements and scores.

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
- Burt, J. E., White, J., Allord, G. J., Then, K. M., Zhu, A.-X. (2020). Automated and semi-automated map
  georeferencing. *Cartography and Geographic Information Science* 47(1): 46-66 (online 2019).
  https://doi.org/10.1080/15230406.2019.1604161
- Cheng, Y., Wu, Y., Chang, Y. (2026). When VLMs trust context: evaluating scene text recognition under misleading
  context. arXiv:2609.34781 .
- Favretto, A. (2012). Georeferencing historical cartography: a quality-control method. *Cartographica* 47(3): 161-167.
  https://doi.org/10.3138/carto.47.3.1147
- Gede, M., Kerkovits, K., Varga, L. (2022). Automatic georeferencing of the 1951-53 topographic map series of Hungary.
  *e-Perimetron* 17(4): 192-202. http://www.e-perimetron.org/Vol_17_4/Gede_et_al.pdf
- Geifman, Y., El-Yaniv, R. (2017). Selective classification for deep neural networks. *Advances in Neural
  Information Processing Systems* 30. arXiv:1705.08500
- Heitzler, M., Gkonos, C., Tsorlini, A., Hurni, L. (2018). A modular process to improve the georeferencing of the
  Siegfried map. *e-Perimetron* 13(2): 85-100. http://www.e-perimetron.org/Vol_13_2/Heitzler_et_al.pdf
- Hettiachchi, D., Schaekermann, M., McKinney, T., Lease, M. (2021). The challenge of variable effort crowdsourcing
  and how visible gold can help. *Proc. ACM Hum.-Comput. Interact.* 5(CSCW2): 1-26. https://doi.org/10.1145/3476073
- Janata, T., Cajthaml, J. (2020). Georeferencing of multi-sheet maps based on least squares with constraints: First
  Military Mapping Survey maps in the area of Czechia. *Applied Sciences* 11(1): 299. https://doi.org/10.3390/app11010299
- Jenny, B., Hurni, L. (2011). Studying cartographic heritage: analysis and visualization of geometric distortions.
  *Computers & Graphics* 35(2): 402-411. https://doi.org/10.1016/j.cag.2011.01.005
- Jongepier, I., Soens, T., Temmerman, S., Missiaen, T. (2016). Assessing the planimetric accuracy of historical maps
  (sixteenth to nineteenth centuries). *The Cartographic Journal* 53(2): 114-132.
  https://doi.org/10.1179/1743277414Y.0000000095
- Lê, Q. T. (2026). Count the wrong accepts: a blind test of printed-graticule readers for map-series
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
- SGI [Service Géographique de l'Indochine] (1931). *Service géographique de l'Indochine: son organisation, ses méthodes, ses
  travaux*. Hanoi. Gallica ark:/12148/bpt6k9744970m (pp. 18-19, 34).
- Snyder, J. P. (1987). *Map Projections: A Working Manual*. USGS Professional Paper 1395.
  https://doi.org/10.3133/pp1395
- Survey of India (1948). *Technical Report 1947, Part III: Geodetic Work*. Dehra Dun: Geodetic Branch, Survey of India.
  pp. 10-12, 16.
- Timár, G. (2023). Possible projection of the First Military Survey of the Habsburg Empire in Lower Austria and
  Hungary. *ISPRS IJGI* 12(6): 220. https://doi.org/10.3390/ijgi12060220
- Vaienti, B., di Lenardo, I., Kaplan, F. (2025). Georeferencing historical maps using local feature matching and
  Delaunay consistency. *Cartography and Geographic Information Science*, 1-23 (online 2025).
  https://doi.org/10.1080/15230406.2025.2566789
- Wu, Y., Yang, Y., Deng, C., Maxwell, A. E. (2026). 'Give me a point and I will place the map': automated
  georeferencing historical maps using spatially explicit AI. *International Journal of Geographical Information
  Science*, 1-35. https://doi.org/10.1080/13658816.2026.2717326; code and data https://doi.org/10.17605/osf.io/9y2bx

### Data sources

- CartoMundi (2026). Indochine 1:100 000, series 325 and 561. https://www.cartomundi.fr
- Esri (2026). World Imagery basemap. Used as viewed November-December 2026.
- European Space Agency (2021). Copernicus DEM GLO-30. https://doi.org/10.5270/ESA-c5d3d65
- IGN (n.d.). Scans of the SGI 1:100,000 sheets, Nakala, CC BY 4.0; one DOI per sheet, listed in each VMA record.
- OpenStreetMap contributors (2026). ODbL 1.0. https://www.openstreetmap.org
