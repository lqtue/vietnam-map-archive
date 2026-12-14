# Automatic georeferencing of the Indochina 1:100,000 topographic map series (1900-1959) and an assessment of its positional accuracy

Lê Quang Tuệ (Vietnam Map Archive)

## Abstract

We georeferenced both editions of the French 1:100,000 map of Indochina (1900-59), 580 catalogue records, with a pipeline of local models and one person who answers what the models decline. A georeferenced series judged by its own fit cannot show a sheet filed in the wrong grid cell, or a whole series shifted by a wrong survey origin. We therefore test the result against evidence the fit does not use: printed values against the catalogue, the other edition, relief against a modern elevation model, and blind ground points on random sheets, with pass marks fixed before scoring. On the second edition (360 records) the pipeline places 311 sheets with no person; on the first (218) it places 165 by machine and 23 from typed values. Both counts come from development runs. We found 17 catalogue errors, one sheet whose labels contradict its frame, and an offset of about 500 m that survey records from 1931 explain in part. In two fresh blind tests of the pipeline's own placements, the median sheet error was 173 m on 30 sheets placed from their print, and 190 m on 35 first-edition sheets placed from typed values or by the other edition; 2 of 30 and 3 of 32 scored sheets were over 600 m off, and nothing marked them. A later check against today's rivers, which needs no click, answered on 417 of 556 public sheets and flagged six as more than 600 m off. It caught only 1 of 13 known bad test sheets, but in a blind test of five flagged sheets, four were over 600 m off. A looser rule on the same nine patches, tested on 15 further sheets, warned of 10 of which 7 were over 600 m off. We report the tests that failed and the rules we changed after a result.

## 1 Introduction

Map series are now read as data. Barthelme et al. (2025) extracted land use from the US Army 1:50,000 sheets of Vietnam and Laos, and withheld pixel-level change statistics because georeferencing errors "can lead to overestimates of change". Positional error limits what a series can show, so users need to know it.

Machines can now georeference whole series, but their positions are rarely tested against the ground on a random sample. Studies report the share of symbols read, the residuals at the control points, or the distance to official sheet outlines or to manual georeferencing (Table 1). A review of 205 studies of historical aerial and satellite images found the same: "most studies report control-point residuals rather than independent checkpoint validation" (Liu and Yang 2026, p. 1).

A fit cannot show two kinds of error. When the control points take their coordinates from the map, a wrong survey origin moves every sheet by the same amount, and the residuals do not change. A sheet filed in the wrong grid cell fits that cell as well as its own. In the terms of Blakemore and Harley (1980), used by Jongepier et al. (2016), the origin error is geodetic: it concerns where the map sits in a global frame, while residuals describe planimetric accuracy, the internal geometry of the drawing. A misfiled sheet is neither; it is an error of the index.

We georeferenced the two editions of the Indochina 1:100,000 and ask how far the result can be trusted. The stages we use are standard (§2). Some studies measure position against outlines or manual georeferencing (Table 1), but we found none that draws a random blind sample of a series and fixes pass marks first (§2). We do that on a whole series, and show what a fit misses. What we add is validation against evidence the fit does not use. It has three parts. Each step either answers or abstains, and an abstention sends the sheet to a person. Each rule that lets a sheet through is tested with errors we plant on purpose, so the rate at which it accepts a wrong answer can be counted. The final positions are tested blind on random sheets against the ground, with the sample, scoring and pass marks fixed before any point is measured. We apply this to both editions of the Indochina 1:100,000, which share one printed grid but differ in style.

We built the pipeline and we validate it, so the validation must not depend on our judgement. Three things guard against that. The rules of each test, including its pass marks, were committed to the repository before its scores were computed, and for the blind tests before any point was measured; tests on data we already held are marked as development. The reference data are outside our control: the sheets' own print, the other edition, a modern elevation model and current imagery. And the person's answers are checked with items of known value hidden among the real ones. These guards do not replace a second team; we say where they fall short (§12).

The paper makes four contributions:

1. **Georeferenced positions for both editions.** On the second edition the pipeline places 311 of 360 records with no person; on the first, 165 of 218 by machine and 23 from typed values. Each run records how every sheet was placed (§4, §6, §7).
2. **Their validation.** Planted errors test each accept rule; typed sets carry fillers; blind ground tests on random sheets have rules fixed in advance; and component results are labelled as a test or as development (§5-§7).
3. **What the validation found.** Seventeen catalogue errors, one sheet whose labels contradict its frame, and an offset of about 500 m that the survey recorded and kept (§8).
4. **What did not work.** Fifteen witnesses, readers and corrections that failed their tests or added nothing, among them a frozen first-edition worker that did not transfer to the second edition (§10).

## 2 Related work

**Automated georeferencing of map series.** Published methods follow four main routes (Table 1). The first detects control marks, frame corners or graticule intersections and gives them the coordinates that define the series (Allord et al. 2014; Uhl et al. 2018; Burt et al. 2020); detectors for map corners and graticule intersections have been trained or engineered for this step (Dong et al. 2018, 2019; Basarić et al. 2022). The second reads the printed coordinates. Heitzler et al. (2018) read 95.6% of coordinate symbols correctly on 20 random sheets of the Siegfried map; 2 of the 20 sheets needed no manual correction. The third finds the sheet or its neatline and takes the corner coordinates from a sheet index (Gede and Varga 2021; Gede et al. 2022; Meijers and Schoonman 2025). The fourth matches map content to a georeferenced source: water matched to OpenStreetMap (Luft and Schiewe 2021a, 2021b), place names (Weinman 2017; Milleville et al. 2022), road junctions (Wu et al. 2026) or image keypoints shared with maps already placed (Vaienti et al. 2025). Others align present-day roads, water lines and railways to maps already georeferenced (Duan et al. 2020), or correlate the heights drawn on old colonial maps with a modern elevation model to find datum shifts (Gonçalves and Morgado 2008). Our pipeline uses the second and third routes, and the fourth as a witness only. Our relief match and river check follow the last two ideas; here they audit a placement, may abstain, and are tested with displaced copies or planted shifts. Two benchmarks evaluate parts of this work. The ICDAR 2021 MapSeg competition scored the detection of the map frame and of graticule intersections on Paris atlases, with an F0.5 score that favours precision because "it takes several good detections to correct a wrong one in the final registration" (Chazalon et al. 2021, p. 12). The DARPA/USGS challenge of 2022 asked teams to place maps of unknown location; the pipelines reached a median RMSE of 1.1 km (Goldman et al. 2025). Neither scores the ground error of accepted maps against a blind sample or bounds an abstention rule.

*Table 1. How automated georeferencing is evaluated, one study per route. "Abstains": the method can decline a map. "Threshold set in advance": fixed before the test data were seen. Supplement S7 lists all eight studies.*

| Study | Route | Reported quality | Abstains | Threshold set in advance | Independent check on random sheets |
|---|---|---|---|---|---|
| Allord et al. 2014 (USGS) | control marks | residuals within one line width | yes | yes | no |
| Heitzler et al. 2018 | printed coordinates | 95.6% of symbols read correctly | no | - | random sheets, but no ground error |
| Milleville et al. 2022 | place names | mean corner error 316 m against official outlines | no | - | no (official outlines) |
| Meijers and Schoonman 2025 (MapEdge) | sheet frame and index | corners within a few pixels of manual corners; its checks decline doubtful sheets | yes | yes | no |
| Vaienti et al. 2025 | image keypoints | RMSE under 1% of the diagonal on 71 of 86 maps | yes (100 matches) | no (derived from the evaluation maps) | no (manual georeferencing) |
| This paper | printed coordinates, sheet index, relief and a second edition as witnesses | planted errors accepted; median ground error per sheet, blind | yes (every step) | yes for the tests; not for development steps | for the published placements; for the pipeline's output on those earlier points and two fresh tests |

**Abstention and planted errors.** Two ideas from other fields shape the design. The first is selective prediction: a model may abstain, and the error among its accepted answers is bounded on held-out data (Geifman and El-Yaniv 2017; Angelopoulos et al. 2025). It suits vision-language models, whose misreadings can look plausible; Cheng et al. (2026) found that all 15 models they tested sometimes replaced printed text with a more expected word. In an earlier study we bounded a reader of printed map coordinates at 0 wrong accepts in 299 blind labels, a 95% upper bound of 1.0% (Lê 2026). The second idea is the gold question, an item with a known answer, "a fundamental and widely used quality control mechanism in crowdsourcing" (Hettiachchi et al. 2021, §2.3). Our measure is narrower than theirs. Selective prediction bounds the error among accepted answers in use; a planted error measures only how often a rule takes a wrong answer of a kind we foresaw and planted. The first follows from the second only if real errors look like the plants and their rate is known. Work on extracting information from historical maps has long paired algorithms with human interaction (Budig 2018), but our searches found no georeferencing study that uses either idea to bound its accept rules.

**Datums of historical series.** Offsets between historical and modern datums are well known. Affek (2013) warns that omitting the datum transformation "may be a shift of several hundred meters". Some studies rebuild the original system from archival records (Timár 2023); others adjust parameters until the sheets fit (Gede et al. 2022). Jenny and Hurni (2011, quoted in Jongepier et al. 2016) hold that the geodetic system "can often be neglected" for old maps, because distortions within a map are larger. On the series studied here, the offset was larger than the median error left after removing it.

**Accuracy assessment.** Accuracy standards require that tested and reference data be produced independently (Ruiz-Lendínez et al. 2019). In historical cartography, georeferencing accuracy is usually expressed as RMSE at the control points (Kaim et al. 2014), which measures the fit rather than the position. Favretto (2012) proposed measuring the distance between a georeferenced historical map and the ground at a set of points and storing it as metadata. Janata and Cajthaml (2020) compared two mosaics on about 50 held-out points; Lieskovský et al. (2025) used leave-one-out tests at the control points. We found no study of a historical series that combined random sheets, test points hidden from the georeferencing and pass marks fixed before scoring. The MapSeg and DARPA benchmarks score against reference data on held-out maps, but neither draws random sheets of one series or fixes pass marks for an abstention rule. This rests on the searches documented in the repository (§13) and may miss work they did not reach.

## 3 The two editions

**Editions and catalogue.** The Service Géographique de l'Indochine (SGI) published the 1:100,000 map of Indochina in two editions. CartoMundi catalogues them as series 325 (first edition, 1900-47, 220 records) and 561 (second edition, 1947-59, 360 records). Most records are half-sheets, west (W) or east (E). IGN scanned the sheets and deposited them in Nakala under CC BY 4.0; Vietnam Map Archive (VMA) serves a copy of each as a IIIF image. Before this study the second edition was placed as north-up rectangles from the catalogue, and 159 first-edition sheets had been placed from their printed grade lines. The author later marked corners by hand on both editions. On the first, the kilometre values of 152 sheets were read by Claude, an AI model, which saw the value expected for each sheet and answered agree or disagree; in a later blind check the author found 1 wrong accept in 40 (95% upper bound 11%). We call the result the published placement. Comparisons with it on the first edition, such as equal frames and the harm test, therefore rest partly on model reads.

**One grid, two styles.** Both editions print kilometre values at their corners on one Bonne projection with a Clarke 1880 ellipsoid (Supplement S1). A standard half-sheet fills one cell of 37.5 by 50 km. The centres of the 291 standard second-edition sheets lie a median of 15 m from one lattice of such cells, and 188 first-edition corners measured by hand lie a median of 32 m east and 30 m north of a line of the same lattice. The styles differ. The second edition prints kilometre ticks along its frame and its values without a unit ("112970"); the first prints "K" values only at the corners, often only half of them on a half-sheet, and graded longitude labels. Some sheets near Battambang and Borikhane count from a false origin (700 km east, 1,000 km north) and turn their labels. Twenty-three first-edition sheets have odd frames that fill no standard cell: 21 whole sheets on the coast and borders, and the two halves of Phan-Thiet.

**The survey's own account of its origin.** The SGI placed its geodetic origin at the Mirador of Hanoi, with a longitude carried from the Haiphong observatory. Its 1931 history reports that the Phu Liên observatory showed that "la longitude du Mirador devrait subir une correction la reportant vers l'Est de 0 seconde de temps 848, soit 400 mètres environ", yet the survey kept "les longitudes primitivement adoptées" (SGI 1931, pp. 18-19, 34). The Survey of India (1948, pp. 10-12, 16) reports an error of 11.25" in the 1902 longitude, also kept. Both put the sheets west of the ground. They differ by about 1.5" (45 m), and the British report probably drew on French sources.

## 4 The pipeline

Every series runs through one fixed order of stages (Figure 1): find the corners, measure the frame, read the cell, place the sheet, apply the edition's correction, write warnings. A series profile switches stages on or off and names its cell rule; the order does not change. Each stage has a check, and a sheet that fails a check goes to a person with the reason. Table 2 lists the stages and their checks.

*Table 2. Stages, checks and what each edition uses.*

| Stage | What it does | Check (a failure sends the sheet to a person) | 2nd edition | 1st edition |
|---|---|---|---|---|
| Catalogue size | compares the scan with the size the catalogue records | draft or odd size | on | off |
| Corners | finds the four corners of the inner neatline | fewer than two corners found | refined detector (geometric) | corner detector v2 (a small neural network) |
| Frame | sets the frame in kilometres: the confirmed cell, the catalogue record, or typed values; then checks it against the corners | opposite sides differ; shape differs from the record; scale differs from the edition | on | on |
| Cell | decides the grid cell | the print or a witness contradicts the catalogue; the cell cannot be confirmed (1st) | catalogue cell unless contradicted by printed ticks, the sheet number in the margin, or the assembly diagram | the cell must be confirmed by the printed corner values, or by the second-edition sheet on the same ground (the twin) |
| Typing | a person types printed values the reader declined | typed values contradict the catalogue or frame; fillers of known value missed | off | on |
| Place | inverse Bonne projection (Snyder 1987; PROJ contributors 2024), then a thin-plate spline from pixels to ground (Allmaps contributors 2026) | - | on | on |
| Correction | one translation | - | 514 m E, 27 m S | 514 m E, 27 m S (the published placement uses 480 m E, 26 m S) |
| Warnings | sheet edges and relief | flags only, never stops a sheet | on | off |

**Cell rules differ because the witnesses differ.** The second edition prints ticks along its frame. A tick reader (Lê 2026) can test the catalogue's cell on every sheet, and the sheet number in the margin and the assembly diagram add two more witnesses, so the catalogue's cell is trusted unless one of them contradicts it. The first edition has no such witness on most sheets. Its cell must therefore be confirmed, either by the corner values (read by a local OCR model and rules) or by the twin. A sheet whose values the reader declines goes to a typing page.

**Where the frame comes from.** A sheet's frame in kilometres comes from its own evidence: the confirmed cell on the lattice, the catalogue record's size for long sheets, or values the person typed. On the second edition, 19 sheets had frames from lists made during the earlier hand work; 15 keep them because the catalogue record gives the same frame within 0.5 km, and 4 go to a person. On the first edition, every placed frame equals the published one; this shows the run reaches the same frames on its own, but not that it would catch a wrong published frame.

**The twin.** 173 of the 218 first-edition sheets cover the same cell as a second-edition sheet. The twin check places the first-edition scan at 1/16 resolution in its catalogue cell and in each of the 8 neighbouring cells, and compares its lines and blue ink with the placed second-edition mosaic. The cell confirms only if it beats every neighbour. It does not use the catalogue or the sheet's own print, but it is not fully independent of them: both editions were catalogued by one holder, and Kralanh (E) is misfiled the same way in both. The twin's position also depends on our placement of the second edition.

**Storage.** The scans are never changed. Each placement is a georeference annotation beside the IIIF image, holding control points in image pixels and a transformation, which Allmaps reads. Correcting a whole edition is a change of control points, not a new set of rasters.

**Division of labour.** A large language model wrote the code. Local models read the scans: a small CRNN for ticks, an OCR model for corner values and margins, a small U-Net for first-edition corners. No remote model takes part in the packaged runs. The author answered every question put to a person. Each run records its inputs, stage versions and outputs, and a `verify` command reruns both editions and compares them byte for byte with the reference runs.

![Figure 1](figures/figure5.png)

*Figure 1. The second edition in the pipeline's stages. Top: automatic stages. Bottom: the person's tasks. Dashed arrows mark abstentions, flags and decisions. The first edition's flow, with its typing page and twin check, is described in Supplement S11.*

## 5 Measurement design

**Planted errors test each accept rule.** A rule that lets a sheet through is run on copies of real sheets with a known wrong answer: each cell moved to each of its 8 neighbours, the W and E halves exchanged, a corner moved by 15-50 px. We report the count of planted errors accepted. This is not the error rate among accepted sheets, for three reasons. Plants on one sheet share its print and scan, so we give bounds per sheet, not per plant (Table 7). Plants cover only the faults we foresaw: 9 of the 16 cell errors we found were 75-78 km moves, two cells or more, which the plants did not include. And where several versions of a rule were tried on the same plants, the kept version's zero is chosen after the fact. A first-edition cell rule that accepts any planted wrong cell is not used. The second-edition router was held to a weaker bar, fixed before its planted test: at least 90% of planted misfiles caught. It caught 97.2% and let 36 of 1,308 through, on 11 sheets (Table 7); it trusts the catalogue cell unless something contradicts it. Its plants move the catalogue cell but not the image crops, so a real misfile may be harder to catch.

**Typed sets carry fillers.** On pages where a person types values, about one item in ten is a filler whose value the reader already fixed. The browser does not receive the key. A set counts only if every filler is typed correctly. Fillers are items the reader could read, so they are easier than the items it declined; 18 of 18 right bounds the person's miss rate on such items at 15%, and says nothing direct about hard ones. Yes-or-no pages carry planted wrong items in the same way. Table 7 reports what the person caught.

**Blind ground tests.** Sheets are drawn at random with a recorded seed. On each, the person picks a feature in each of three random quarters and finds it on current imagery; the page shows no outline and no error, and the imagery window is displaced by 0.8-2.0 km in a new random direction for each point. A sheet's error is the median distance between the measured and the computed positions of its points; the statistic is the median over sheets, with a bootstrap interval. Some points are shown again to measure how well the person repeats.

**Rules before data.** Each test has a written rule (sample, scoring, pass marks) committed to the repository before its data are collected or, for a test on data we already held, before any score is computed; the latter is development. Amendments after a result are allowed only as recorded amendments, and the number they produce is labelled development, not test.

**No cut-off on its own sheets.** A threshold may not be chosen on the sheets it is scored on. Thresholds are set by cross-validation or on a split, frozen, and then run once on held-out sheets.

**Test or development.** We label every number T (a test whose rule preceded its data) or D (development: the sheets had been seen, or the rule changed after a result). On the second edition, most component numbers are T, but the router and the packaged run are D. On the first edition, every sheet had been used to build or tune something before the final runs, so component numbers are mostly D. The T numbers on the first edition are the twin check on the typed sheets, the transfer test, the harm test as registered and the blind tests.

## 6 Results: second edition

*Table 3. Second edition (360 records). T: test with the rule fixed before the data. D: development.*

| Component | Result | Grade |
|---|---|---|
| Corners, refined detector | 1 of 77 blind-measured corners more than 12 px off (median 1.0 px; failed its bar by one corner) | T |
| Corners, MapEdge (Meijers and Schoonman 2025), our settings | accepted 10 of 20 sheets, no corner more than 12 px off | T |
| Tick reader (Lê 2026) | 0 wrong accepts in 299 blind labels (bound 1.0%) | T |
| Sheet number from the assembly diagram | 26 right, 14 abstained, 0 wrong on 40 test sheets | T |
| Router: all checks together | in sample 21 of 21 flagged sheets caught, 4.0% false flags; nested cross-validation, held out: 19 of 21 (95% interval 70-99%), 3.7% false flags | D |
| Router on planted faults | misfiled cells 97.2% caught; corner slips of 50 px 99.9%, of 30 px 69% | D |
| Packaged run | 311 placed with no person; 37 to a person (corner check 1, frame checks 21, cell checks 15); 12 drafts refused | D |
| Operator's corners against automatic corners | 14 of 348 sheets move more than 50 m (median 142 m) | D (a computed difference, no pass mark) |
| Blind ground test of the published placement | median 201 m (95% interval 123-304); 4 of 27 sheets over 600 m | T |

**Corners.** The refined detector was 1 px closer than MapEdge on 20 blind-measured sheets and answered on all 20, but it accepted one corner 13.5 px off. MapEdge's own checks declined half the sheets and accepted no wrong corner. We use the refined detector behind the frame checks, which catch large slips (99.9% at 50 px) but only 69% of 30 px slips.

**Router.** The router is scored on 21 sheets: the 7 misfiled ones, which are wrong, and 14 whose automatic placement lies more than 50 m from the operator's. For the 14 we know only that machine and operator disagree, not which is right, so the score measures agreement with the operator, and an error the two share is invisible to it. The checks were developed on these sheets, so the in-sample result (all 21 caught, 4.0% false flags) is optimistic. Nested cross-validation, which chose each cut-off without the sheets it was scored on, caught 19 of 21 on held-out folds, with 3.7% false flags; the two missed were Kralanh (E) and Pa-Kha (W). The router's cut-offs are now frozen; a fresh series is needed for a test. In the blind sample below, 4 of 27 sheets were 1.0-2.1 km off on the ground and the router flagged none of them (Pha Bo (E), Srépok (W), Kratié (E), Chamnop (W), drawn from air-photo sketches or mosaics); it cannot see an error that the machine and the operator share. One of the two points on Pha Bo (E) was later found to be a wrong match; the registered score is unchanged.

**Without the operator.** On the second edition the person did not touch the corners of 310 sheets. Replacing the person's corners on the other 38 with automatic ones moves 14 sheets by more than 50 m. None of these 14 was in the blind sample, so the blind test cannot say whether the operator's corrections improved positions on the ground.

**Blind ground test.** The published placement, with the correction, was tested on 27 random sheets of the 310 without an earlier ground point (80 points). This tests the operator's placement, not the pipeline. The pipeline's own output is scored separately below. Ten of the 27 sheets were also in the relief pool that set the correction; on the other 17 the median was 187 m. The median sheet error was 201 m (bootstrap interval 123-304), and 25 of 27 sheets were closer than before the correction (median 586 m). The test met its pass marks, but the upper end of the two-sided exact 95% interval on the share of sheets over 600 m (34%) exceeds its 20% limit, and 8 of 35 drawn sheets could not be scored (§12).

**The pipeline's placements on the same points.** After the tests, we scored what the current run places against the blind points already measured (development: the points and the published scores had been seen). The run places 25 of the 27 sheets and sends the two misfiled ones to a person; on all 311 sheets it places, it lies within 10 m of the published placement, sampled at five points a sheet. This agreement is largely built in: on 310 sheets the published corners are the automatic ones, and the router's checks were developed to send out the sheets that differ. Median sheet error 199 m (110-304); 4 of 25 sheets over 600 m, and 12 of 33 if the sheets the person could not score count as over. The four sheets over 600 m are placed with no warning.

## 7 Results: first edition

*Table 4. First edition (218 sheets in the run). T: test. D: development.*

| Component | Result | Grade |
|---|---|---|
| Corner detector v2 (U-Net, trained on 100 sheets) | as registered, 26 of 382 test corners wrong: fail; after the person's blind clicks settled the disputed corners, 7 of 382 corners on 6 of 98 sheets (bound 11.7% per sheet) | D |
| Corner-value reader v11 | 0 planted wrong cells accepted on 196 sheets (bound 1.5% per sheet), including every W/E exchange; confirms 157 of 196 standard sheets; chosen from about ten versions tried on the same plants; two sheets left out of the plant check after an earlier version failed there | D |
| Twin check, typed sheets | 15 of 18 typed cells confirmed, 0 contradicted, 0 of 97 planted cells confirmed | T |
| Twin check in the cell rule | 0 of 1,568 planted cells placed after the rule was applied as written (a first count placed 13); 4 sheets confirmed that the reader could not read | D |
| Typing pages | 38 sheets fixed by typed values; fillers 18 of 18; the rule was amended after the result | D |
| Twin score floor (lets the twin speak with neighbours missing) | 11 of 16 typed cells confirmed, 0 of 1,142 planted cells (only 172 could have been) | D |
| Packaged run | 165 placed with no person (150 by the print, 15 by the twin), 23 from typed values, 30 to a person; every placed frame equals the published one | D |
| Blind harm test, automatic against operator | 0 of 30 sheets harmed (bound 9.5%); 0 of the 10 where the two differ by more than 50 m (bound 26%); median 146.5 m against 140.1 m with the same correction | T (matched rescore D) |
| Blind test of the 35 typed and twin-placed sheets | median 190 m (140-277) on 32 sheets; 3 over 600 m; pass | T |
| Blind test of 30 sheets drawn from those placed from the print alone | median 173 m (145-227); 2 over 600 m; pass | T |
| Frozen worker on the second edition | corners: 19 of 108 answers more than 12 px off: fail; cells: 0 of 720 planted cells accepted, but 11 of 73 sheets fixed | T |
| Blind ground test of the earlier grade-line placement | median 190 m (135-260) on 20 random sheets drawn from the 46 whose grade lines fit best | T |

**Corners.** The detector v2 is a small U-Net trained on the operator's corners of 100 development sheets. On 98 test sheets it answered on 97.4% of corners, but 26 of 382 answers were more than 12 px from the operator's corner, which failed the registered bar. The person then clicked the 26 disputed corners blind, and on 19 of them the clicks sided with the detector. Under that amendment, 7 of 382 were wrong (bound 3.4%). About 5% of the operator's first-edition corners turned out to be 100-270 m off. We report the detector as development work, because the bar was met only after the amendment.

**Cells.** The reader v11 reads the "K" values at all four corners with a local OCR model. On a half-sheet, the across value must come from the sheet's own print, because only it tells W from E; the up value may come from the other half if that half reads cleanly. Across all versions of the reader, we planted every neighbouring cell on every sheet and every W/E exchange; v11 accepted none. Two later versions that gained coverage failed this check by a single planted cell and were dropped (§10).

**Typing.** For 50 sheets the reader declined. A person typed their printed values on two pages with fillers (10 of 10 and 8 of 8 right). This fixed 20 standard sheets and confirmed the frames of 21 odd ones, 18 of which pass the frame checks; 38 sheets in all, of which the twin later confirmed 15, so that they no longer depend on the typed values. The first page's rule was amended after its result: three sheets print false-origin values with turned labels, which the rule had not foreseen, and one typed value was a slip that a second look corrected. At that point only 2 of the 23 sheets still placed from typed values had a blind ground point; they were tested later (below).

**The twin as a witness.** The twin check was registered on the 150 automatic sheets, split in halves to set its cut-off. As registered it failed: the rule let the cut-off fall below zero, so planted cells that lost to the true cell still counted as confirmed. With the cut-off at zero (confirm only when the cell beats every neighbour), a fresh test on the typed sheets, which no tuning had touched, passed (Table 4). Only 18 of the 38 typed sheets had a usable twin. Added to the first edition's cell rule, the twin took 4 sheets off the typing page. It first stayed silent unless all 8 neighbouring cells had a second-edition sheet. A score floor, set from the highest wrong-cell score on development sheets, lets it confirm with 5 neighbours, and takes 11 more sheets off the page; the 16 sheets it was judged on had been seen, so this is development.

**Blind harm test.** Thirty sheets were drawn at random from the 129 that the automatic run (version 0.7) placed and that no earlier test had used; the person measured three ground points on each (89 points, plus 8 repeats). The test can only judge corners: the cell is confirmed by the reader, and the run's frame equals the operator's. On 20 of the 30 sheets the two placements lie within 50 m of each other, so harm was nearly impossible there. On the 10 that differ by more, the automatic placement was closer to the ground on 7 and none was harmed (bound 26%). A sheet counted as harmed if the automatic placement was more than 50 m worse than the operator's, or in the wrong cell. None was harmed. With both placements on the same correction, the medians were 146.5 m (automatic) and 140.1 m (operator), a paired median difference of -5.9 m. The registered score had put the automatic placement on the 514 m correction and the operator's on 480 m, which made the automatic one look better (130.5 m); we report the matched figure and grade it D, because it was computed after the registered one. The test has a known weakness: the detector learned from the operator's corners, and 17 of the 30 sheets were in its training or validation split. On the 13 sheets it never saw, the medians were equal (135.9 m) and none was harmed, but 13 sheets bound the harm rate only at 21%.

**The current run on all the blind points.** Scored on the harm-test points and on those of the grade-line test (46 sheets, 135 points), the current run's machine placements have a median sheet error of 153 m (124-251), with 3 sheets over 600 m, or 11 of 54 counting the sheets the person could not score. This is development work, and the grade-line sample covers only the sheets whose grade lines fit best. With unscorable sheets counted as over 600 m, 11 of 54 (20.4%) misses the 20% mark. Of the sheets placed from a typed value or by the twin, 35 of 38 had no blind point; they were tested next.

**Blind test of the typed and twin-placed sheets.** All 35 were tested, with marks set before the clicks: median sheet error at most 300 m, upper end of its interval at most 400 m, at most 20% of sheets over 600 m, and at least 25 sheets scored. The person could score 32 (90 points). The median sheet error was 190 m (140-277) and 3 sheets were over 600 m, or 6 of 35 counting those left unscored, so the test passed. The exact 95% interval for the share over 600 m is 2-25%, which reaches past the mark. By how they were placed, the medians were 219 m for a cell decided by the twin (14 sheets), 137 m for a typed cell (4) and 204 m for a typed frame (14). On each of the three sheets over 600 m, some pairs of points differ by more than 1 km, so a shift of the whole sheet does not explain them; the test cannot tell inaccurate drawing from a wrong match. One of four repeated points lay 565 m from its first click, the most the rule allows before voiding a sitting. The person had seen 14 of the 35 sheets during earlier hand placement.

**Blind test of the sheets placed from the print alone.** 368 sheets placed with no typed value and no twin had not been shown in any blind test. We drew 30, from each survey group in proportion to its size, with the same marks and with the test's power worked out before the draw. All 30 were scored (89 points). The median sheet error was 173 m (145-227) and 2 sheets were over 600 m (exact 95% interval 1-22%), so the test passed; the upper end of that interval again reaches past the mark. The first edition's 8 sheets gave 157 m and none over, the second edition's 22 gave 187 m and 2 over. The two were Poste Deshayes (E), 2.5 km off and drawn from air photos without a ground survey, and Gia Ray (E), 1.3 km off. On each the points differ by more than 1 km, so a shift of the whole sheet does not explain them. The run raised no warning on either. Five repeated points lay 61-232 m from their first click.

**Run and public positions.** The tests of the run do not test the public site, and equal frames are not equal positions. The public first-edition placement keeps the older correction (480 m east) and the operator's corners: 86 of its sheets differ from the run by more than 50 m (up to 326 m), and the run does not place 31. Public second-edition sheets that the run places lie within 20 m of it; it does not place 29. Scored afterwards on the same points, the public placements gave a median of 168 m on the typed and twin sample, against the run's 190 m (development).

**Transfer.** To get a held-out test without new clicks, we froze the first-edition worker and ran it on the second edition, scored against the second edition's blind corner clicks and known cells. It did not transfer (Table 4). The corner detector had learned the first edition's corner shape and often took another line. The reader stayed safe, accepting no planted wrong cell and no misfiled sheet, but it fixed only 11 of 73 sheets, because the second edition prints its values without a "K". The method transfers; the trained parts do not. The first edition's tuned numbers therefore remain development evidence until a new series is run with frozen settings.

## 8 What the checks found

**Catalogue errors.** The checks that confirm a cell also find cells that are wrong. Sixteen records are catalogued 37.5-78 km from their true cell, and one more has a wrong title (Table 5). Two of the sixteen, an exchanged pair, are scan files swapped at deposit rather than catalogue entries. Each would have fitted its wrong cell with no residual, because all standard cells have the same size.

*Table 5. Cataloguing errors, by kind and evidence. Print: printed corner values or ticks; Look: the person read the value blind; Twin: the second-edition sheet on the same ground.*

| Edition | Records | Kind | Displacement | Evidence |
|---|---|---|---|---|
| 2nd | Kralanh (W) and (E), Banteai Srei (W) and (E), Khong (W) | wrong cell | 75 km | print (corner values and ticks) |
| 2nd | Plei Ku (E), catalogued as Ya Li (E) | wrong cell and title | 75 km | print |
| 2nd | Ban Khana (W) | wrong cell | 37.5 km | print |
| 2nd | one of two records titled Phnom Penh (W) | wrong title, right cell: it is Prey Veng (W) | 0 | cell between Phnom Penh (E) and Prey Veng (E); margin title; twin |
| 1st | Phu-Diên, Vang-Vieng, Xieng-Khouang / Xieng-Thouang | W and E halves exchanged (3 pairs) | 37.5-37.9 km | print (corner values and grade labels); twin for Vang-Vieng (E), Xieng-Khouang (W) and Xieng-Thouang (E); file names show two exchanges came with the scans |
| 1st | Kralanh (E), Kralanh (W) | wrong cell | 75-78 km | print; look (Kralanh (W)); Kralanh (E) is misfiled in both editions |
| 1st | Pnom Koulen (E) | wrong cell | 75 km | look |

**A sheet that contradicts itself.** The west corners of Thakhek (first edition) print 112.5 km and the east corners 75 km, a width of 37.5 km. The frame on the paper measures 6,370 by 6,060 px, which at one scale is 52.5 by 50 km, and the published frame (west edge at 127.5 km) fits the paper. Two readings fit: the west labels are a misprint, or they mark the standard cell line on a sheet widened westward. Either way, the labels cannot place the sheet, and only a check of the print against its own frame finds this.

**One offset for the whole series.** Relief matching compares the brown relief and blue drainage of each scan with the Copernicus GLO-30 elevation model over displacements of up to about 2 km, and accepts the best match only if it beats 24 displaced copies of the model. On 131 hilly second-edition sheets, 125 matched under the grid placement that the pool uses (T). The pool behind the correction (119 sheets) gives 514 m east and 27 m south; sheets lie that far west and north of the ground. A person measured the same offset on 41 features without the elevation model (480 m east, 26 m south as a correction), and a second round on new sheets, after the correction was fixed, left 43 m (T). The survey records of §3 explain 64-72% of the offset (11.25" and 12.72" of 17.65"); about 150 m remains unexplained. The deflection of the vertical at Phu Liên, computed afterwards from EGM2008, would overshoot, so it does not settle the remainder (Supplement S6).

**One translation for all.** We apply 514 m east, 27 m south to both editions. The first edition's own blind fit gave 509 m east and the person's features 480 m; the published first edition still uses 480 m. A separate datum transformation (three parameters) was tried and not adopted: it cut the leave-one-out miss only from 67 to 61 m (9%), under the 10% bar we had set. Treating Clarke 1880 coordinates as WGS 84 could explain the north trend of the offset but not the 150 m east remainder (Supplement S6).

**The same correction on a third map.** On the 1:25,000 map of Tonkin, which played no part in estimating the offset, an offset fitted to 30 blind points on 10 random sheets was 505 m east, between the 480 m and 514 m corrections (T). This is consistent with a shared origin error, but the two series also share the network and our treatment of Clarke 1880 coordinates as WGS 84, so it does not prove one.

**Today's rivers as a screen for gross errors.** The blind tests measure samples, a sheet that is far off carries no warning, and the person's own matches can be wrong: one match on Pha Bo (E) paired two places about 4 km apart on the same river (found after the tests; no score was changed). We therefore added, after the pipeline runs, a check that needs no click. Matching a map's water to OpenStreetMap is known (Luft and Schiewe 2021b); we use it to audit a placement. It slides a sheet's blue water lines over today's water lines in nine windows, up to 2 km, and answers only when at least two windows answer and two thirds of them agree within 300 m. It gives one shift for the whole sheet; otherwise it says that it cannot tell. Its own tests and its sweep are development (D): the sheets had been clicked, and the agreement rule and new pass marks came after a first result. Only the blind test of its flags, below, is a test (T). Its settings were chosen on 33 sheets. A first test on 34 others passed its marks, but one mark was too weak (assuming no shift would nearly have met it), so we set new marks and ran 80 further sheets. It answered on 53. With the water moved 1,000 m it recovered the move on 51 of 53, which shows that it follows its reference, not that it finds a real error. With the water moved by half a sheet it passed none of 80, and it flagged none of 36 sheets that the blind points put within 300 m. It is weak on the sheets that matter most: of 13 test sheets the blind points put over 600 m, it flagged 1, passed 5 and could not tell on 7. A pass therefore says little.

We then ran it on all 556 public sheets, and it answered on 417. On the first edition 162 read within 300 m and 2 at 300-600 m; on the second, 243 within 300 m, 4 at 300-600 m and 6 over 600 m. It flagged Poste Deshayes (W) (2.1 km), Cheom Ksan (E) (1.6 km), Bô Kheo (W) (1.3 km), Attopeu (E) (1.1 km), Chong Kal (E) (0.8 km) and Bô Kheo (E) (0.7 km). All six are printed as compiled from air photos with no ground survey, and their printed corners sit on the neat line. In overlays inspected by the AI assistant (not a blind test), today's rivers miss the drawn rivers on five sheets and fit them after the shift; on Bô Kheo (W) the shift fits one river and breaks another. When the sweep was run, only Chong Kal (E) had blind points (610 m). We then tested the other five, with the rule committed before the draw: the same reader clicked them blind, under numbers and mixed with seven control sheets that the check had passed within 300 m. Four of the five were over 600 m (Poste Deshayes (W) 2.1 km, Cheom Ksan (E) 1.5 km, Attopeu (E) 1.0 km, Bô Kheo (W) 0.7 km), and Bô Kheo (E) was just under, at 579 m. Taken as the middle of the three points, the click offset agreed with the river shift within 200 m on every one of the five but Bô Kheo (W), which the check had marked as uneven. The middle hides a spread: on Attopeu (E) and Bô Kheo (E) all three points are off the same way and on Cheom Ksan (E) two are, but on Poste Deshayes (W) and Bô Kheo (W) they point in different directions, so no single shift would correct those two. One control, Muong Khoua (W), came out at 1.4 km, but its three points miss by 17 m, 1.4 km and 2.6 km, so we cannot say whether the sheet or the clicks are at fault. The test met its marks (T). The reader knew which sheets had been flagged, and an offset of 2 km is visible while clicking. We then clicked, under a second rule committed first, the four neighbours of Attopeu (E) and Bô Kheo (E) that no test had shown, all sheets on which the check cannot tell. All four were over 600 m: Ban Keng Say (E) 1.2 km, Attopeu (W) 1.2 km, Bô Kham (W) 0.8 km and Srépok (E) 3.4 km (T). A close river join at a shared edge did not show that a neighbour shared the error or was free of it: Srépok (E) joined Bô Kheo (E) within 75 m. A flag therefore marks one sheet in a wrong area, not the extent of the area. A sheet that is wrong by different amounts in different parts makes the windows disagree, so the check says that it cannot tell. We therefore tried a second rule on the same windows: warn when at least two answer and half or more say over 600 m. It was picked from five rules on sheets already clicked, so we tested it on 15 sheets never clicked, with the rule and marks committed first. Of 10 warned sheets 7 were over 600 m, and of 5 not warned 1 was (T; the exact 95% interval for 7 of 10 is 35-93%). Three of the six warned sheets that have a ground survey were over 600 m, so a survey does not clear a sheet. Moving the six would also raise the median river mismatch on their edges from 488 to 1,211 m (11 edges, noisy local matches). We did not move any sheet. In a simulation, moving every sheet by its answer brought the median blind-point error from 173 to 151 m, less than the 30 m gain we required, and missed the edge mark by one edge of 731. Moving only the 12 sheets over 300 m improved the 3 of them that then had blind points (558 to 177 m) but made rivers at their edges join worse (345 to 441 m).

## 9 The person's time and accuracy

*Table 6. Answer time of one person on both editions, 1-13 December 2026 (the blind tests of 14 and 15 December are not in it), in minutes. Item time comes from the page's own timer where there is one, otherwise from the gap to the previous answer; pauses count for at most 120 s. Rows may not add to the totals because of rounding.*

| Task | 2nd edition | 1st edition | Both |
|---|---|---|---|
| Operating: corners, points and typed values that place sheets | 106 | 50 | 156 |
| Evaluation: blind tests, features, sheet edges, repeats | 118 | 139 | 257 |
| Development: checking readers and detectors | 69 | 78 | 146 |
| Total | 292 | 268 | 560 |
| Operating minutes per sheet the pipeline places (311; 188) | 0.34 | 0.27 | 0.31 |

Running the pipeline cost the person about 2.6 hours, most of it before the machine took over the corners; evaluating it cost at least 4.3 hours and developing it 2.4 hours. A typed value took a median of 2.2 s, a yes or no 1.4-2.0 s, and a blind ground point 11 s. Typing the values of 38 first-edition sheets took 14 minutes. Each blind test took under an hour; the first-edition harm test took about 55 minutes for 97 points.

These figures are estimates. Page timers covered only part of the work; 334 of the 560 minutes were inferred from gaps between answers, and two corner-click pages (46 clicks) recorded no time. The window starts on 1 December; earlier hand work, including the corners the detector learned from, is not counted. The totals also leave out the writing of rules and code, the supervision of the AI assistant and computation.

*Table 7. What the person caught, and sheet-level bounds for the machine. Bounds are exact one-sided 95% upper bounds.*

| Who | Page or rule | Planted or filler items | Missed | Bound |
|---|---|---|---|---|
| Person | typed values, both typing pages and the blind value check (1st edition) | 22 | 0 | 12.7% |
| Person | yes or no on corners (1st edition, 2nd edition) | 27 | 0 | |
| Person | yes or no on printed tick labels (1st edition) | 36 | 5 | 26% |
| Person | yes or no on the 1:25,000 (corner value, survey key) | 3 | 3 | |
| Machine | 2nd-edition router, sheets with a planted misfiled cell accepted | 327 sheets (1,308 plants) | 11 | 5.5% |
| Machine | corner detector v2, sheets with a wrong corner | 98 sheets | 6 | 11.7% |
| Machine | reader v11, sheets with any planted cell accepted | 196 sheets | 0 | 1.5% |
| Machine | twin in the cell rule, sheets with any planted cell placed | about 196 sheets (1,568 plants) | 0 | 1.5% |

The person caught every planted item on typed pages and on corner pages, but on yes-or-no pages about printed values missed 8 of 39 plants. Saying yes to a run of correct values invites a yes to a wrong one. We therefore use typed answers, not yes or no, for values; no result in this paper rests on a yes-or-no page about values: the first-edition tick labels belonged to a reader we closed, and the 1:25,000 survey key is not used as evidence.

## 10 What did not work

*Table 8. Witnesses, readers and corrections that failed their tests or were withdrawn.*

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
| Roads as a second signal for the river check | agreed with the rivers on 19 of 25 sheets, 20 needed: not used | few roads on remote sheets; answered 32 of 114 |
| A sharper river check (five variants) | 7% more repeatable on held sheets, 25% needed: not adopted | the gain on the tuning sheets did not hold |
| Rivers as a second opinion on each blind point | caught 212 of 214 planted 1.5 km errors, but doubted 11% of points on good sheets, 5% allowed | a small window holds too little water |
| Moving sheets to fit today's rivers (simulation) | gain on blind points too small, or edges worse: no sheet moved | one shift per sheet cannot keep shared edges joined |
| Individual offsets for southern Laos | passed two ground tests, then separated rivers at a sheet edge by 1.26-1.35 km: withdrawn | an offset that fits points can tear edges |

Several failed because a single planted error got through; others failed on false flags, agreement, repeatability or ground error, and one offset passed two point tests before a sheet edge showed it was wrong.

## 11 Discussion

**A fit cannot test a placement.** Both editions fit their printed grid with or without the correction; a thin-plate spline through points taken from the corners leaves no residual by construction. Neighbouring sheets reveal errors that differ between sheets, but a common offset moves both sides of an edge together. Aligning each corner with its printed mark cut the median gap between second-edition sheets from 7.0 to 2.5 m and left the median ground error per point at 209 m (Supplement S6). The spline argument is partly circular, since its points come from the frame; the edge result is the evidence. The errors in this study were found with evidence from outside the fit: printed values against the catalogue, the other edition, relief against a modern elevation model, and ground points on current imagery.

**Abstention needs a measured accept rate.** A method that abstains is better than one that always answers only if its accept rule is tested on new data. Vaienti et al. (2025) set a clear rule, at least 100 matched keypoints, from their 86 evaluation maps and applied it to 113 new ones, but did not report the error of the maps it accepted. Planted errors give such a rate cheaply, from the sheets in hand. They also stop a witness that is right most of the time from being used where one wrong accept costs a sheet 75 km.

**What a person is for.** On the second edition, the person's corner work changed 14 sheets by more than 50 m, and the blind test could not tell whether it helped. On the first edition, the automatic placement matched the operator's on blind points, and the person's time moved from marking corners to typing the values the reader declined and to checking. The pipeline does not remove the person; it gives the person a short list and a reason for each sheet, and measures what the person does.

**One corpus, several styles.** The two editions share a grid, so a placed sheet of one is a witness for the other. The twin first found 4 sheets the first edition's reader could not read (15 with the score floor) and agreed with the print, not the catalogue, on three of the exchanged halves. But a single cell rule for both editions was not free: it would gain 4 first-edition sheets and lose 12 second-edition ones, which pass today only because nothing contradicts them (Supplement S12). What decides how a sheet is processed is its style, not its catalogue series.

**Comparison with other work.** Before the correction, the median sheet errors were 586 m (second edition) and 562 m (first, on the 46 sheets whose grade lines fit best). After it they were about 200 m. These are medians over blind random sheets with identifiable features, not RMSE at control points or against official outlines, so they cannot be set beside Milleville et al. (2022) or the DARPA challenge directly.

**Use of the corrected maps.** A typical error of 200 m permits comparison at the scale of villages and districts, not pixel-level change detection. The tail is long: on the second edition, 10% of points are over 1,061 m off. In the two fresh tests, 7 of 30 and 9 of 32 sheets were over 300 m off, 2 and 3 over 600 m, and 2 and 2 over 1 km, with no warning on the sheet. The positions are meant for research, not for boundary questions.

**Implications for archives.** Four practices may help other series, whatever method places the sheets: steps that can abstain, accept rules bounded with planted errors, rules written before results, and a blind test of a random sample against the ground. The result should travel with the map, so that a user can see how a sheet was placed and with what tested error. The annotation that places each sheet could carry this record: the stage that placed it, the source of its frame, whether a person typed a value, and the tested error of its group. VMA does not yet show it, and the runs reported here are not yet published. The catalogue errors in Table 5 are written up for the holder but not yet sent. The maps are colonial documents: their names and borders are the survey's, not today's, and a user should read them as such. Ground points measured on commercial imagery may carry reuse limits; we release them as coordinates, not as image extracts.

## 12 Limitations

**First-edition evidence is mostly development.** Every first-edition sheet had been used to build or tune a part before the final runs, several rules were amended after their results, and the corner detector learned from the operator's corners. The blind harm test had its rule fixed before the data, but 17 of its 30 sheets were in the detector's training or validation split, and it sampled an earlier run. The first-edition run computes its frames on its own, but they all equal the operator's, so this edition has no case in which the machine corrects a wrong published frame. The 35 sheets placed from a typed value or by the twin have since had a blind test, and the sheets placed from the print have one on a sample (§7). A test of the frozen pipeline on a new series, and a blind draw on sheets the detector never saw, are needed before the first-edition results can be cited as tested.

**Router numbers are in-sample or cross-validated.** The second-edition checks were developed on the same 21 harm sheets they are scored on. Cross-validation reduces but does not remove the optimism. The frozen router has not yet met a fresh series.

**One person.** The author built the pipeline, marked the corners the detector learned from, broke the ties in its amended test, and answered every question. A second person, or a delayed second entry of a sample of hard items, would test this. A repeat of 20 second-edition points, measured again four days later, agreed to a median of 56 m, but 3 points did not repeat, more than the limit of 2, so that test failed. Over all repeats, 7 of 44 points lay more than 500 m apart; all were poorly defined features. Future tests should accept only clear features such as road junctions and bridges.

**Unscorable sheets.** About a quarter of the sheets drawn for the blind ground tests could not be scored, mostly sea or remote hills. A sheet with a very large error is also harder to score. If every unscorable sheet failed, the share of second-edition sheets over 600 m would be 12 of 35, and the test would fail. The medians hold only for sheets with identifiable features.

**Cause of the offset.** About 150 m of the east offset is unexplained by the records. The east offset also trends with distance from Hanoi, and the pattern is driven by 13 sheets in southern Laos and along the Annamite border; on the other 112 it is constant, but a north trend and a scale term remain (Supplement S6). The unadjusted survey network may explain them.

**Reference data.** Current imagery and OpenStreetMap are treated as correct, so their errors are part of our figures. Rivers move, and canals and reservoirs have appeared since the surveys; the river check reads these as error or cannot tell.

**Survey control and compilation.** We do not reconstruct each sheet's survey control or sources. Some sheets may not rest on the Hanoi origin, and one offset is assumed for flat and early sheets.

**The source note is read unreliably.** The survey groups used in this paper's draws and exploratory tables come from a machine reading of the note each sheet prints. It garbles the French word for a regular survey, and some notes record a ground survey without it: of 108 sheets about to be warned as having no ground survey, 10 had one and 2 more had a rough one, which we found by reading all 108 notes by eye before publishing the warnings. Draws stratified on those groups remain random within each group, but group comparisons made from the machine reading are approximate.

**What the fresh tests of the pipeline's output do not show.** They cover a random sample of the sheets placed from the print alone and the first-edition sheets placed from a typed value or by the twin, all measured by one person who had seen earlier results. The exact upper bounds for the share of sheets over 600 m lie above the 20% mark, the survey groups are too small to compare, and the run itself marks none of the sheets that are far off. The river check (§8) flags some sheets afterwards, but it cannot tell on a quarter of all sheets, and on 13 test sheets known to be far off it flagged 1, passed 5 and could not tell on 7. The blind test of its flags (§8) shows that a flag is usually right, not how many far sheets pass. The looser patch rule warns of more of them, on a test of 15 sheets. A test of whether the source note printed in the margin picks them out was stopped part way, before any score, because its sample was too small to detect the effect; it has no verdict.

## 13 Conclusion

We georeferenced both editions of the Indochina 1:100,000 and validated the result against evidence outside the fit. On the second edition the pipeline places 311 of 360 records with no person; on the first, 165 of 218 by machine and 23 from typed values, though most first-edition evidence is development work and the trained parts did not transfer between editions. The validation found what the fit could not: 17 catalogue errors, one sheet that contradicts its labels, and an offset of about 500 m that the survey recorded in 1931 and kept. After one correction, fresh blind tests of the current run's placements measured a median error of 173 m and 190 m. Running the pipeline cost the person under three hours of answers; validating it cost more. Because we validated our own work, the rules were fixed before the data and the references lie outside our control, but a second person, and a check that reaches the sheets today's rivers cannot, are the next steps. A first screen against today's water lines, which needs no click, flags six public sheets; in a blind test of five of them, four were over 600 m off.

## Data and code

- Positions: 337 second-edition sheets and 219 first-edition records are public on maparchive.vn; the packaged runs reported here (`runs/indochine-100k/2026-12-14-ref-2nd`, `2026-12-14-frame-own-1st`) are not yet published. The annotation of each sheet is at `/api/maps/<id>/annotation`.
- Code, rules and records: https://github.com/lqtue/vietnam-map-archive (branch `tick-publish`). The pipeline is in `work/placement/vma_place/` (one runner, one profile per series; `vma-place verify --all` reruns both editions). Rules and results are in `docs/research/`; the design is `work/placement/ARCHITECTURE.md`. A DOI-versioned archive will follow, with the result files the repository does not track.
- Numbers: `docs/paper-placement/claim-ledger.md` lists the source of every number, with the command that reproduces it.
- Scans: IGN, Nakala, CC BY 4.0.

## Use of AI

- **Assistance.** Claude (Anthropic; Claude Code, Claude Opus 5.5 and Sonnet 5.5, December 2026) wrote the pipeline, page and scoring code, ran the experiments, trained the local models, read values from image crops (including the kilometre values on which 152 published first-edition placements stand, §3), inspected the river-check overlays (§8), ran the literature searches and drafted this text. The packaged runs use only local models. The author set the questions, approved the rules and every amendment, and approved every change to the public website.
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
- Basarić, M., Jakovljević, G., Sekulović, D. (2022). Georeferencer X: tool for automatic georeferencing of the topographic
  maps. *Abstracts of the ICA* 5: 138. https://doi.org/10.5194/ica-abs-5-138-2022
- Barthelme, P., Darbyshire, E., Spracklen, D. V., Watmough, G. R. (2025). Large-scale historical land use mapping in
  Vietnam and Laos using military topographic maps. *Environmental Research Letters* 20: 124014.
  https://doi.org/10.1088/1748-9326/ae1bbe
- Blakemore, M. J., Harley, J. B. (1980). Concepts in the history of cartography: a review and perspective.
  *Cartographica* 17(4), Monograph 26, vi + 120 pp.
- Budig, B. (2018). *Extracting Spatial Information from Historical Maps: Algorithms and Interaction*. Würzburg University
  Press. https://doi.org/10.25972/wup-978-3-95826-093-1
- Burt, J. E., White, J., Allord, G. J., Then, K. M., Zhu, A.-X. (2020). Automated and semi-automated map
  georeferencing. *Cartography and Geographic Information Science* 47(1): 46-66 (online 2019).
  https://doi.org/10.1080/15230406.2019.1604161
- Chazalon, J., Carlinet, E., Chen, Y., Perret, J., Duménieu, B., Mallet, C., Géraud, T., et al. (2021). ICDAR 2021 competition on
  historical map segmentation. In *Document Analysis and Recognition, ICDAR 2021*. arXiv:2105.13265
- Cheng, Y., Wu, Y., Chang, Y. (2026). When VLMs trust context: evaluating scene text recognition under misleading
  context. arXiv:2609.34781 .
- Dong, L., Zheng, F., Chang, H., Yan, Q. (2018). Corner points localization in electronic topographic maps with deep neural
  networks. *Earth Science Informatics* 11(1): 47-57. https://doi.org/10.1007/s12145-017-0317-3
- Dong, L., Yan, Q., Zheng, F. (2019). Robust graticule intersection localization for rotated topographic maps. *Machine Vision
  and Applications* 30(4): 737-747. https://doi.org/10.1007/s00138-019-01025-9
- Duan, W., Chiang, Y.-Y., Leyk, S., Uhl, J. H., Knoblock, C. A. (2020). Automatic alignment of contemporary vector data and
  georeferenced historical maps using reinforcement learning. *International Journal of Geographical Information Science*
  34(4): 824-849. https://doi.org/10.1080/13658816.2019.1698742
- Favretto, A. (2012). Georeferencing historical cartography: a quality-control method. *Cartographica* 47(3): 161-167.
  https://doi.org/10.3138/carto.47.3.1147
- Gede, M., Varga, L. (2021). Automatic georeferencing of topographic map sheets using OpenCV and Tesseract. *Proceedings of the
  ICA* 4: 38. https://doi.org/10.5194/ica-proc-4-38-2021
- Gede, M., Kerkovits, K., Varga, L. (2022). Automatic georeferencing of the 1951-53 topographic map series of Hungary.
  *e-Perimetron* 17(4): 192-202. http://www.e-perimetron.org/Vol_17_4/Gede_et_al.pdf
- Geifman, Y., El-Yaniv, R. (2017). Selective classification for deep neural networks. *Advances in Neural
  Information Processing Systems* 30. arXiv:1705.08500
- Goldman, M. A., Lederer, G. W., Rosera, J. M., Graham, G. E., Mishra, A., Yepremyan, A. (2025). Extracting data from maps:
  lessons learned from the artificial intelligence for critical mineral assessment competition. *Applied Computing and
  Geosciences* 27: 100274. https://doi.org/10.1016/j.acags.2025.100274
- Gonçalves, J. A., Morgado, A. M. (2008). Use of the SRTM DEM as a geo-referencing tool by elevation matching. *International
  Archives of the Photogrammetry, Remote Sensing and Spatial Information Sciences* XXXVII(B2), 879-884.
  https://www.isprs.org/proceedings/XXXVII/congress/2_pdf/7_WG-II-7/17.pdf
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
- Kaim, D., Kozak, J., Ostafin, K., Dobosz, M., Ostapowicz, K., Kolecka, N., Gimmi, U. (2014). Uncertainty in historical land-use
  reconstructions with topographic maps. *Quaestiones Geographicae* 33(3): 55-63. https://doi.org/10.2478/quageo-2014-0029
- Lê, Q. T. (2026). Count the wrong accepts: a blind test of printed-graticule readers for map-series
  georeferencing. Unpublished manuscript. https://github.com/lqtue/vietnam-map-archive/blob/main/docs/paper-ticks/draft.md
- Lieskovský, T., Kotleba, T., Šperka, J., Ďuračiová, R. (2025). Airborne lidar refines georeferencing
  Austro-Hungarian maps from the First and Second Military Surveys. *ISPRS IJGI* 14: 274.
  https://doi.org/10.3390/ijgi14070274
- Liu, W., Yang, D. (2026). Century-scale Earth observation: systematic review of georeferencing methods for historical
  aerial and satellite imagery. *Remote Sensing* 18(7): 1052. https://doi.org/10.3390/rs18071052
- Luft, J., Schiewe, J. (2021a). Automatic content-based georeferencing of historical topographic maps. *Transactions in
  GIS* 25(6): 2888-2906. https://doi.org/10.1111/tgis.12794
- Luft, J., Schiewe, J. (2021b). Content-based image retrieval for map georeferencing. *Proceedings of the ICA* 4: 69.
  https://doi.org/10.5194/ica-proc-4-69-2021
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
- Uhl, J. H., Leyk, S., Chiang, Y.-Y., Duan, W., Knoblock, C. A. (2018). Map archive mining: visual-analytical approaches to
  explore large historical map collections. *ISPRS IJGI* 7(4): 148. https://doi.org/10.3390/ijgi7040148
- Vaienti, B., di Lenardo, I., Kaplan, F. (2025). Georeferencing historical maps using local feature matching and
  Delaunay consistency. *Cartography and Geographic Information Science*, 1-23 (online 2025).
  https://doi.org/10.1080/15230406.2025.2566789
- Weinman, J. (2017). Geographic and style models for historical map alignment and toponym recognition. In *Proc. 14th ICDAR*,
  pp. 957-964.
- Wu, Y., Yang, Y., Deng, C., Maxwell, A. E. (2026). 'Give me a point and I will place the map': automated
  georeferencing historical maps using spatially explicit AI. *International Journal of Geographical Information
  Science*, 1-35. https://doi.org/10.1080/13658816.2026.2717326; code and data https://doi.org/10.17605/osf.io/9y2bx

### Data sources

- CartoMundi (2026). Indochine 1:100 000, series 325 and 561. https://www.cartomundi.fr
- Esri (2026). World Imagery basemap. Used as viewed November-December 2026.
- European Space Agency (2021). Copernicus DEM GLO-30. https://doi.org/10.5270/ESA-c5d3d65
- IGN (n.d.). Scans of the SGI 1:100,000 sheets, Nakala, CC BY 4.0; one DOI per sheet, listed in each VMA record.
- OpenStreetMap contributors (2026). ODbL 1.0. https://www.openstreetmap.org. Extracts from Geofabrik (https://download.geofabrik.de): Vietnam, fetched 26 November 2026; Laos and Cambodia, 14 December 2026.
