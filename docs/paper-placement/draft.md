# External evidence finds, blind tests measure: positional error in the georeferenced Indochina 1:100,000 series

Lê Quang Tuệ (Vietnam Map Archive)

## Abstract

Historical map series can now be georeferenced automatically. The result is often evaluated by the residuals at its control points. When those points take their coordinates from the map itself, the residuals cannot reveal an error in those coordinates. We test what evidence can. We georeferenced both editions of the French 1:100,000 map of Indochina (580 catalogue records) with a semi-automated workflow. Its automatic steps could abstain, and a human operator resolved the cases they declined or flagged, including most first-edition corners. We then measured positional error in blind tests on randomly sampled sheets, with acceptance criteria fixed in advance. External evidence found two types of error that residuals of this kind cannot test. The printed coordinates showed that eleven sheets were catalogued in the wrong grid cell, 37.5 to 78 km away. Relief matching against a modern elevation model showed that both editions lay about 500 m west of the ground. Survey records explain 64-72% of this offset: the survey knew that its origin longitude was wrong and retained it. With the deflection of the vertical at the origin, estimated afterwards from a gravity model, they explain 87-96%. After one correction per edition, the median sheet error was 201 m (95% interval 123-304) on the second edition. On 20 first-edition sheets, drawn from the 46 whose grade lines fit within 30 m, it was 190 m (135-260). Both tests met their criteria. The share of sheets over 600 m, however, met its limit of 20% only as a point estimate. About a quarter of the sampled sheets had too few identifiable features to score. If these counted as failures, neither edition would meet the criteria. The same correction reduced the median error of a second series, the 1:25,000 map of Tonkin, from 534 to 77 m. Its interval was wide (50-927 m), and 3 of 10 sheets remained over 600 m. Human answer time was about 0.8 minutes per sheet, excluding the writing of rules and code.

## 1 Introduction

A sheet of the 1:100,000 map of Indochina can meet its neighbours, agree with its own printed coordinates and show small residuals. It can still lie 500 m from the ground it depicts. The cause was partly known to its makers. In 1931 the survey wrote that the origin of the map should move east, but it kept the old origin (§3). A georeferencing workflow that evaluates only its own fit cannot detect this error. This paper asks what evidence can.

The question matters because historical map series are now used as data. Barthelme et al. (2025) extracted land use from the US Army 1:50,000 sheets of Vietnam and Laos (1963-73). They noted that georeferencing inaccuracies "can lead to overestimates of change", and for this reason they withheld detailed pixel-to-pixel statistics. Positional error therefore limits the changes that a map series can support.

Automated methods are evaluated in several ways (Table 1). Studies report the share of symbols read, the residuals at the control points, or the difference from official sheet outlines or manual georeferencing. Internal measures also dominate a related field. A review of 205 articles on historical aerial and satellite images found that "most studies report control-point residuals rather than independent checkpoint validation" (Liu and Yang 2026, p. 1). None of these measures tells the user of an automatically georeferenced series how often an unchecked sheet is wrong, or by how much.

Residuals cannot answer this question when the control points use the map's own coordinates. The limit is known in principle. Jongepier et al. (2016), following Blakemore and Harley (1980), distinguish planimetric accuracy, which concerns distances and angles within a map, from geodetic accuracy, which concerns its position on the earth. Residuals of this kind describe only the first. Two types of error escape them. If the survey's origin was wrong, every sheet carries the same offset, and the residuals do not change. If the catalogue assigns a sheet to the wrong grid cell, the sheet fits that cell equally well. What is missing is a measured error for the sheets that nobody checked.

This study georeferences the two editions of the Indochina 1:100,000 map. We found no published transformation between the survey network of this series and a modern datum.  Our workflow combines automatic steps that can abstain with a human operator who resolves the remaining cases. The final positions are then tested blind on randomly sampled sheets. We fixed the sampling, the scoring and the acceptance criteria before any test point was measured.

The paper makes three contributions:

1. **Printed coordinates identify the sheet and expose errors in the catalogue.** Both editions follow one printed Bonne grid. The coordinates on each sheet revealed 11 cataloguing errors of 37.5-78 km.
2. **External evidence reveals a systematic offset, and archival records explain most of it.** Relief matching against a modern elevation model measures an offset of about 17.6" of longitude, or roughly 500 m. Map features measured by hand agree. Survey records explain 64-72% of the offset and show that the survey knew its cause. The deflection of the vertical at the origin, estimated afterwards, may account for most of the rest.
3. **Blind tests measure the error that remains.** The median error is close to 200 m on both editions. The same correction also improves a second series that was not used to estimate it. This result is consistent with a common origin error.

## 2 Related work

**Automated georeferencing of map series.** Published methods follow four main routes (Table 1). The first detects control marks or graticule intersections and assigns them the coordinates that define the series (Allord et al. 2014; Burt et al. 2020). The second reads the printed coordinates. Heitzler et al. (2018) read 95.6% of coordinate symbols correctly on 20 random sheets of the Siegfried map; 2 of the 20 sheets needed no manual correction. The third identifies the sheet or its neatline and takes the corner coordinates from a sheet index (Gede et al. 2022; Meijers and Schoonman 2025). The fourth matches map content to a georeferenced source. It has used water symbols (Luft and Schiewe 2021), place names (Milleville et al. 2022), road junctions (Wu et al. 2026) and image keypoints shared with manually georeferenced maps (Vaienti et al. 2025b). Our workflow belongs to the second and third routes. Its contribution lies in how the result is evaluated.

*Table 1. Evaluation of automated georeferencing, one study per route. "Abstains": the method can decline a map. "Threshold set in advance": the acceptance threshold was fixed before the test data were seen. Supplement S7 lists all eight studies.*

| Study | Route | Reported quality | Abstains | Threshold set in advance | Independent check on random sheets |
|---|---|---|---|---|---|
| Allord et al. 2014 (USGS) | control marks | residuals within one line width | yes | yes | no |
| Heitzler et al. 2018 | printed coordinates | 95.6% of symbols read correctly | no | - | random sheets, but no ground error |
| Milleville et al. 2022 | place names | mean corner error 316 m against official outlines | no | - | no (official outlines) |
| Vaienti et al. 2025b | image keypoints | RMSE under 1% of the diagonal on 71 of 86 maps | yes (100 matches) | no (derived from the evaluation maps) | no (manual georeferencing) |
| This paper | printed coordinates and relief | median ground error per sheet, blind | yes (steps 1-3; error rates not bounded) | yes for the blind test; mixed for single steps | yes |

**Abstention and planted errors.** Two ideas from other fields shape our workflow. The first is selective prediction. A model may abstain, and the error among its accepted answers is bounded on held-out data (Geifman and El-Yaniv 2017; Angelopoulos et al. 2025). The idea suits vision-language models, whose reading errors can look plausible. Cheng et al. (2026) tested 15 such models. All of them sometimes replaced the printed text with a more expected word, even on clear images. In an earlier study we applied this principle to printed map coordinates. We found 0 wrong accepted readings in 299 blind labels, a 95% upper bound of 1.0% (Lê 2026). The second idea is the gold question, an item with a known answer. Gold questions are "a fundamental and widely used quality control mechanism in crowdsourcing" (Hettiachchi et al. 2021, §2.3). Our searches found no georeferencing study that uses them.

**Datums of historical series.** Offsets between historical and modern datums are well documented. Affek (2013) warns that omitting the datum transformation "may be a shift of several hundred meters", an error often blamed on the old map. Two remedies are common. Some studies reconstruct the original system from archival records (Timár 2023). Others adjust the parameters until the sheets fit (Gede et al. 2022). Jenny and Hurni (2011, quoted in Jongepier et al. 2016) hold that the geodetic system "can often be neglected" for old maps, because distortions within the map are usually larger. Studies of distortion within single maps accordingly concern planimetric accuracy, which a common offset does not affect (Vaienti et al. 2025a, 2025c). A systematic modern survey may be an exception. On the series studied here, the offset was larger than the median error that remained after its removal.

**Accuracy assessment.** Independent checks are an established principle. Accuracy standards require that the tested and the reference data be produced independently (Ruiz-Lendínez et al. 2019). Favretto (2012) proposed measuring the distance between a georeferenced historical map and the ground at a set of points, and storing the result as metadata. Janata and Cajthaml (2020) compared two mosaics on about 50 held-out points. Other studies use leave-one-out tests at the control points (Lieskovský et al. 2025). We found no study of a historical series that combined randomly sampled sheets, test points hidden from the georeferencing and acceptance criteria fixed before scoring. This statement rests on the searches documented in the repository (§9), and it may miss work that they did not reach.

## 3 The map series and its datum

**The two editions.** The Service Géographique de l'Indochine (SGI) published the 1:100,000 map of Indochina in two editions. CartoMundi catalogues them as series 325 (first edition, 1900-47, 220 records) and 561 (second edition, 1947-59, 360 records). Most records are half-sheets. The Institut national de l'information géographique et forestière (IGN) scanned the sheets and deposited them in Nakala under CC BY 4.0. Vietnam Map Archive (VMA) holds a copy of each scan. Before this study, the second edition was positioned as north-up rectangles from the coordinates in the catalogue. Of the first edition, 159 sheets had been georeferenced from printed grade lines, and 61 had no position.

**Printed coordinates.** Each sheet carries two coordinate systems. Grade lines give longitude and latitude in centesimal grades, with longitude counted from Paris. The corners give kilometre values on a Bonne projection with a Clarke 1880 ellipsoid (parameters in Supplement S1). The kilometre values change by 37.5 km from west to east and by 50 km from north to south, so each standard sheet occupies one grid cell. Many sheets also state how they were surveyed: by ground survey, by sketch from air photographs, or by photo mosaic.

**The survey's own account.** The sheets themselves do not describe the datum. We read the margins of three sheets for this purpose; they name the ellipsoid but no datum or origin. The survey's own history is more informative (SGI 1931, pp. 18-19, 34). It places the geodetic origin at the Mirador of Hanoi, with a longitude carried from the Haiphong observatory. This origin is distinct from the origin of the Bonne projection (Supplement S1). The history then reports that the Phu Liên observatory, whose position was fixed in 1928, shows that "la longitude du Mirador devrait subir une correction la reportant vers l'Est de 0 seconde de temps 848, soit 400 mètres environ". The survey nevertheless retained "les longitudes primitivement adoptées", so as not to move the meridians of maps already published. The correction equals 12.72" of arc, or 367-386 m across the map area.

**A second account.** The Survey of India reached a similar conclusion (Survey of India 1948, pp. 10-12, 16). It states that time signals in 1930 and 1933 showed the 1902 longitude to be 11.25" in error, yet "all triangulation in Indo-China is, however, based on the 1902 value". It adds that the French values "need increasing by 11″". A sheet based on them therefore lies west of the ground. The two sources agree on the cause, the direction and the decision to keep the error. They differ by about 1.5" (45 m) on its size.

**A second series.** The SGI also published a 1:25,000 map of Tonkin and Thanh Hóa (1903-43). Its half-sheets measure 0.10 by 0.125 grades and print grade values at their corners, without a kilometre grid. VMA holds 143 public half-sheets, none of which had been georeferenced. We found no source that states the geodetic basis of this series. It therefore offers an external test: if it shares the origin error, the same correction should improve it (§5.4).

## 4 Method

The workflow has five steps (Table 2, Figure 1). Three design rules apply to all of them. First, an automatic step either gives an answer or abstains. Abstentions and flagged results go to the operator. Second, each test has a written rule that defines the sample, the scoring and the acceptance criteria. The rule is committed to the repository before the data are collected; departures are reported in §7. Third, the tasks are divided. A large language model wrote the code and read printed values from image crops. Geometric methods computed the positions. The author measured every ground point (see Use of AI).

*Table 2. The five steps. "Test": what the output must satisfy before it is used.*

| Step | Abstains or flags when | Test | Operator |
|---|---|---|---|
| 1 Corners | no corner is found; the frame is not a parallelogram | corner error against blind measurements | marks the corners that are missing or flagged |
| 2 Grid cell | the printed cell disagrees with the catalogue or the neighbours | printed values against the expected cell | approves each correction of the catalogue |
| 3 Offset | the match does not exceed all 24 displaced matches | share of sheets accepted; agreement with other evidence | measures features for an independent check |
| 4 Correction | sheet edges do not match | edge matching before a sheet is moved | inspects the edges |
| 5 Blind test | fewer than 2 points can be found | median error, its interval, share of sheets over 600 m | measures points without seeing the error |

**Step 1: corners.** The control points derive from the four corners of the inner neatline. On the second edition, an automatic detector proposed every corner. A shape check flagged frames that were not parallelograms, and the operator marked their corners. On the first edition, three detectors were tested in turn. The third could abstain and met its criteria, but it came late. Most first-edition corners were therefore marked by hand or taken from earlier work (§5.1).

**Step 2: grid cell.** The kilometre values printed at the corners identify the grid cell. A vision-language model compared the values in image crops with the expected values. This was not an independent reading, because the model saw the expected value. We therefore tested it afterwards in a blind check of 40 random corners (§5.1). The cell must also agree with the catalogue and with the neighbouring sheets, and each standard sheet must span exactly 37.5 by 50 km. A disagreement indicates a cataloguing error or a misreading, and it goes to the operator. The inverse Bonne projection then converts the cell to geographic coordinates (Snyder 1987, pp. 138-140; PROJ contributors 2024). A thin-plate spline links these coordinates to the scan (Allmaps contributors 2026; Supplement S1).

**Storage.** The scans are never changed. They are served as IIIF images. Each placement is stored beside its image as a georeference annotation, which holds control points in image pixels and a transformation. Allmaps reads the annotation and draws the sheet. A correction of a whole edition is therefore a change to the control points, not a new set of rasters. Earlier versions remain available.

**Step 3: systematic offset.** The offset is measured by relief matching. The brown relief and blue drainage of the scan are compared with a modern elevation model (Copernicus GLO-30) over displacements of up to about 2 km. The best match is accepted only if it exceeds the best matches obtained with 24 copies of the model displaced by 6, 9 and 12 km. The offset of the edition is the median over the accepted sheets (Supplement S2). Two other lines of evidence serve as checks. The operator measured features on the sheets and on OpenStreetMap or satellite imagery. The written records of §3 were compared with a range fixed before either source was read (14-20" in the measured direction).

**Step 4: correction.** Every sheet of an edition receives the same translation. For the second edition it is 514 m east and 27 m south, from relief matching. For the first edition it is 480 m east and 26 m south, from the two feature rounds on the second edition, pooled (59 points). Both values were fixed before the blind tests that use them. More complex corrections were tested and rejected under criteria set in advance (§5.2, §6). The operator inspects the edges with neighbouring sheets before any sheet is moved. We added this rule after one correction failed at an edge (§6).

**Step 5: blind test.** Sheets are drawn at random with a recorded seed. The second-edition sample comes from the 310 sheets without an earlier ground measurement. The first-edition sample comes from the 46 sheets whose printed grade lines fit within 30 m. On each sheet, the operator selects one feature in each of three randomly chosen quarters and finds the same feature on current imagery. The page shows no outline and no error. The imagery window follows the sheet, but it is displaced by 0.8-2.0 km in a new random direction for every point. On the second edition the window followed the placement under test. On the first edition and the 1:25,000 series it followed the uncorrected placement.

**Scoring.** The error of a sheet is the median distance between the measured and the computed positions of its points. The test statistic is the median over sheets, with a bootstrap interval. A sheet with fewer than two points is unscorable and is replaced from a reserve list. We also report each verdict with the unscorable sheets counted as failures. The acceptance criteria were set after we had seen the error on earlier, non-blind points (223 m on 35 second-edition sheets).

**Checks on the operator.** The operator's answers are tested as well. Pages that ask for a yes or no contain planted errors, about one item in ten, and the browser does not receive the key. If a planted error is accepted, the answers on that page are not used as evidence. In the blind tests, some points are shown a second time to measure repeatability. The author was the only operator.

![Figure 1](figures/figure1.png)

*Figure 1. The method on one sheet, Kralanh (W) of the first edition. (1) The four neatline corners. (2) The printed kilometre values at the top-left corner: 300 km west and 350 km south of the origin. (3) The corresponding 37.5 x 50 km grid cell. The catalogue had placed the sheet 78 km east (dashed). (4) The position after the inverse projection and the correction, with neighbouring sheets in grey. Scan: Service Géographique de l'Indochine, digitised by IGN, Nakala, CC BY 4.0.*

## 5 Results

### 5.1 Printed coordinates identify the sheet and expose errors in the catalogue

**Corners.** Each detector was evaluated against blind corner measurements on sheets it had not seen. On the second edition, the first detector failed its criteria (median error 3.6 px, maximum 31.2 px). The refined detector had a median error of 1.0 px but failed on its largest error (13.5 px against a limit of 12). We therefore used it only behind the shape check, which sent 38 of 348 sheets to the operator. On the first edition, the third detector answered for 9 of 15 new sheets and abstained on the rest. Its median error was 1.6 px and its maximum 3.3 px; none of the nine answers was wrong. With so small a sample, the one-sided 95% upper bound on its wrong-answer rate is still 28%.

**Comparison with MapEdge.** We also ran MapEdge (Meijers and Schoonman 2025) with our settings on 20 second-edition sheets with blind corner measurements. Its consistency checks, two of which we reconstructed from the paper, accepted 10 of the 20 sheets. None of the 40 measured corners on those sheets was more than 12 px wrong, and the checks rejected all six corners that were. Our detector was about 1 px more accurate and answered on every sheet, but it accepted one corner 13.5 px wrong.

**Grid cells.** The grid is regular. The centres of the 291 standard second-edition sheets lie a median of 15 m from one lattice of 37.5 by 50 km cells. The first edition uses the same lattice: 188 manually measured corners lie a median of 32 m east and 30 m north of a grid line. The kilometre values at the corners of 140 first-edition sheets gave the expected cell on 139. The remaining sheet had a cataloguing error.

**Check of the model's readings.** In a blind check of 40 corners, drawn at random from the 152 sheets whose cell rests on the model's reading alone (the 140 above and 12 others), 1 disagreed with the model (95% upper bound 11%). A second look at the print showed that the model was right. The check also caught all four crops with an altered digit. Four planted errors, however, bound the rate of missed disagreements only at 53%.

**Effect of the grid.** Georeferencing on the grid also improved positions. On 24 second-edition sheets with earlier ground points, the median point error fell from 266 to 173 m. The sheets also turned as the projection predicts (slope 1.13, 95% interval 0.99-1.78).

**Cataloguing errors.** The printed coordinates revealed 11 sheets that were catalogued in the wrong cell (Table 3). Each lay one or two cells from its true position. All standard cells have the same size, so these sheets would have produced small residuals in the wrong cells. Two other first-edition records pointed to the wrong scan. The file names in the source repository show that this error came with the files. In later development work on the second edition, two further witnesses flagged misfiled sheets without the operator: the printed ticks, tested against the values that the catalogue cell predicts, and the sheet numbers in the assembly diagram printed in the margin. Together they flagged all seven second-edition sheets of Table 3. On catalogue errors planted in the other sheets, they flagged 97% of 1,308 plants. Both witnesses were tuned on these sheets and have not been tested on a new series.

*Table 3. Cataloguing errors found from the printed corner values.*

| Edition | Sheets | Displacement |
|---|---|---|
| 2nd | Kralanh W and E, Banteai Srei W and E, Khong (W), Plei Ku (E) (catalogued as Ya Li (E)) | 75 km |
| 2nd | Ban Khana (W) | 37.5 km |
| 1st | Xieng-Khouang (W), Phu-Diên (W) (west and east halves exchanged) | 37.9 km |
| 1st | Kralanh (W), Pnom Koulen (E) | 78 km |

### 5.2 Independent evidence reveals one systematic offset

**Relief matching.** This step is automatic. Of 131 hilly second-edition sheets, 127 matched the elevation model better than all 24 displaced copies. Their median offset was 471 m (95% interval 455-498), or 16.0" of longitude (15.55-16.98). These values refer to the earlier rectangular positions. After the sheets were moved to the printed grid, 125 of the 131 were accepted. The pool for the correction keeps the 119 sheets that were accepted under both placements and whose frame lies within 2.5% of 37.5 by 50 km. It gives 514 m east and 27 m south, the correction used in step 4 (Figure 2). We computed no interval for this value. The offset is not uniform everywhere. Eleven of the 119 sheets lie more than 250 m from it, all in southern Laos and the adjacent central highlands.

**Feature check.** A person can measure the same offset without the elevation model. In the first round, 41 features on 21 sheets placed the sheets 480 m west and 30 m north of the ground (16.29", 95% interval 14.95-17.15). A second round on new sheets tested the correction after it had been fixed. Its 18 points left a median offset of 43 m west and 22 m south, within the limit of 150 m set in advance. A stricter claim failed: the correction is not accurate to 50 m for every sheet, because the 90th percentile of the remaining error is about 1 km. Coastlines were planned as a third check. They met the criterion on only 1 of 3 sheets and were dropped.

**Survey records.** Both written sources give the measured direction. On the grid placement the measured offset is 17.65" (relief matching, median of the 125 accepted sheets) to 17.7" (second feature round, with a wide interval). The correction stated by the SGI, 12.72", explains 72% of it. The value of the Survey of India, 11.25", explains 64%. A remainder of 4.9-5.0" (about 150 m) is unexplained after the larger value. Both values lie below the range set in advance (14-20"). By that rule, the records explain the offset only in part.

**Deflection of the vertical.** Both corrections in the records are astronomic. They fix the astronomic longitude of the origin, which differs from its geodetic longitude by the deflection of the vertical. We estimated this term afterwards from the EGM2008 gravity model. At the Mirador, the astronomic longitude lies 4.2" west of the geodetic one. If the survey used the astronomic value as its geodetic longitude, every sheet lies a further 4.2" west. The records and this term then give 15.4-16.9", or 87-96% of the measured offset, and both sums lie inside the range set in advance. This estimate was not planned, and it rests on an assumption that no source we read confirms (§7).

**A single translation.** A three-parameter datum transformation fitted the relief data slightly better. It reduced the leave-one-out error by 9%, below the 10% required in advance. We therefore retained the single translation. The north component remains uncertain (§7).

![Figure 2](figures/figure2.png)

*Figure 2. The eastward offset from three sets of measurements on the second edition (95% intervals). Below the line: the offset fitted to the blind-test points of the 1:25,000 series (§5.4; 505 m at 20.5°N). Vertical lines: the error in the origin longitude given by the survey records, 11.25" (Survey of India 1948) and 12.72" (SGI 1931).*

### 5.3 Blind tests on random sheets

*Table 4. Blind tests of the two editions. The acceptance criteria were committed before any point was measured.*

| | 2nd edition | 1st edition |
|---|---|---|
| Version tested | as published, +514 / -27 m | on the printed grid, +480 / -26 m |
| Sampled from | 310 sheets without an earlier ground point | 46 sheets with grade lines that fit within 30 m |
| Sheets scored (points) | 27 (80) | 20 (60) |
| Median sheet error (bootstrap 95% interval) | **201 m (123-304)** | **190 m (135-260)** |
| Median sheet error (distribution-free 95% interval) | 110-316 m | 128-272 m |
| Sheets over 600 m (exact 95% interval) | 4 of 27 (4-34%) | 2 of 20 (1-32%) |
| Closer than the comparison (exact 95% interval) | 25 of 27 (76-99%); earlier position, median 586 m | 20 of 20 (83-100%); no correction, median 562 m |
| 90th percentile of points | 1,061 m | not computed |
| Acceptance criteria | median ≤ 300 m, upper limit ≤ 400 m; ≤ 20% over 600 m; ≥ 80% closer | the same; ≥ 75% closer |
| Verdict | pass | pass |
| Unscorable sheets | 8 of 35 | 8 of 28 |
| Over 600 m if unscorable sheets count as failures | 12 of 35: **would fail** | 10 of 28: **would fail** |
| Repeatability of the operator | median 56 m (20 points); 3 not repeated (§7) | median 60 m (8 points) |

**Verdicts and their uncertainty.** Both editions meet the criteria (Figures 3 and 4). A median error of about 200 m equals 2 mm at map scale, or 0.4% of the height of a sheet. The criteria judged the share of sheets over 600 m by its point estimate. The upper ends of its exact intervals (34% and 32%) exceed the limit of 20%. These samples therefore cannot exclude a failure on that criterion.

**Two robustness checks.** Two of the scored second-edition sheets had cataloguing errors of about 75 km. Without them, 23 of 25 sheets are closer than before, and the verdict is unchanged. Ten of the 27 scored second-edition sheets had also contributed to the relief pool behind the correction. The other 17 give a median of 187 m (108-480), with 3 over 600 m. The upper end of this interval exceeds the limit of 400 m.

**Worst cases.** These checks were made after scoring. If every unscorable sheet is given an infinite error, the median rises to 266 m on the second edition (187-1,050) and to 260 m on the first (175-761). The medians stay under 300 m, but the upper ends exceed 400 m. Without Pha Bo (E), the only sheet scored on two points, the second-edition median is 200 m (117-284).

**An earlier first-edition test.** Before the grid placement, a blind test drew 20 sheets from the 155 first-edition sheets then published from their grade lines. The same correction reduced the median point error from 512 to 177 m and was closer on 18 of 20 sheets, which met its criteria. The 90th percentile did not improve (995 to 1,015 m). With its unscorable sheets counted as not closer, the result was 18 of 25, which would have failed.

**Pull toward the imagery window.** Because the imagery window follows a placement, the operator might be drawn toward it. We tested this after the fact. We regressed each point's error on the hidden displacement of its window. No test showed a pull toward the placement under test. On the second edition the estimate pointed away from it (slope -0.07, 95% interval -0.18 to 0.01). On the 1:25,000 series there was a small pull toward the uncorrected placement (0.09, 0.00 to 0.21), which works against the correction. This test cannot reach the unscorable sheets.

**Scope.** The result applies only to sheets with identifiable features. On the first edition, four of the unscorable sheets are mostly sea, and four show remote hills. Six of these eight agree with their georeferenced neighbours at the edges (median gaps 32-101 m), but this does not test their position on the ground. The large errors also follow a pattern. All four second-edition sheets over 600 m state that they had no ground survey (Supplement S5). We noticed this after scoring, so it remains a hypothesis for a new test.

![Figure 3](figures/figure3.png)

*Figure 3. Both editions after correction. Blind-test sheets are coloured by error, crosses mark unscorable sheets, and arrows run from the catalogued cell to the printed cell. Country outlines: Natural Earth.*

![Figure 4](figures/figure4.png)

*Figure 4. Blind tests: the median error of each sheet before and after correction (log scale) for the two editions and the 1:25,000 series. Orange: the error increased. The dashed line marks 600 m.*

### 5.4 The same correction on a second series

An error in the survey's origin should affect every series computed from that origin. The 1:25,000 map may be such a series. It has a different scale and sheet format, and it was not used to estimate the offset. We drew 10 of its 143 public half-sheets at random (seed 20261208). Each was georeferenced from its four printed corners (version A) and again with the first-edition correction of 480 m east and 26 m south (version B). The rule, committed before the draw, required B to be closer than A on at least 8 of 10 sheets, with a median error under B of at most 150 m.

The corners needed the operator, because both automatic detectors failed on these frames. An AI agent therefore proposed each corner, and the author accepted or corrected it. Of 64 corners, 19 were corrected, in 4.5 minutes. Five planted corner errors were rejected, but one planted value error was accepted (§7, Supplement S6).

*Table 5. Blind test on the 1:25,000 series (one operator; single sheets in Figure 4, right).*

| | |
|---|---|
| Sheets scored (points) | 10 (30); one sheet unscorable and replaced (§7) |
| Median sheet error, printed coordinates only (A) | 534 m |
| Median sheet error with the correction (B) | **77 m** (bootstrap 95% interval 61-712; distribution-free 50-927) |
| B closer than A (exact 95% interval) | **10 of 10** (69-100%) |
| Sheets over 600 m under B (no criterion was set) | 3 of 10 (712, 927 and 1,216 m; exact 95% interval 7-65%) |
| Offset fitted to these points | 505 m east, 16 m south (no interval); predicted 480 m east, 26 m south |
| Repeatability of the operator | median 53 m (8 points); two repeats 1.8 and 4.5 km from the first measurement |
| Verdict | pass |

The series meets both criteria, but this rule was weaker than those of the 1:100,000 tests. It set no limit on the upper end of the interval. Moreover, B is A moved by 480 m, so B is closer than A whenever a sheet's error has an eastward component above about 240 m. The offset fitted to the points differs from the predicted offset by about 25 m. The interval is wide because three sheets contain one or two points with errors of 0.7-3 km in inconsistent directions. We examined these points after scoring. They are probably wrong matches on flat delta land, as the two distant repeats also suggest.

### 5.5 Automation and human time

Automation differed between the editions. On the second edition, the operator did not touch the corners of 310 of 348 sheets, and the offset came from an automatic match. The operator marked the corners of 38 flagged sheets, approved each catalogue correction and inspected the sheet edges (Figure 5). On the first edition, most corners were marked by hand. The grid cell of 217 of its 220 records came from the sheet's own printed coordinates.

Table 6 summarises the operator's time on both editions. The record covers 52 sessions and 3,716 answers, or about 7.8 hours. This equals 0.8 minutes for each of the 567 georeferenced sheets. Checking positions took more time than correcting them. A yes or no took a median of 1-2 s, a typed value about 2 s, and a blind ground point 9 s. Each blind test took less than an hour of answer time: 51 minutes for the second edition, 36 for the first and 24 for the 1:25,000 series.

*Table 6. Answer time of one operator on both editions, 1-9 December 2026. Pauses count for at most 120 s.*

| Task | Minutes |
|---|---|
| Correcting: corners and points that position sheets | 142 |
| Checking positions: blind tests, features, sheet edges | 193 |
| Checking the automatic readers and detectors | 132 |
| Total | 468 |

These figures are estimates and probably too low. Page timers recorded only 193 of the 468 minutes; the rest was inferred from the gaps between answers. The corner measurements of 51 first-edition sheets have no time record. The total excludes the writing of rules and code, the supervision of the AI assistant, the interpretation of results and the cost of computation. It includes the tests of the coordinate reader in Lê (2026), which did not contribute to the positions.

**What the operator's time bought.** We repeated the second edition without the operator. All 348 sheets took the automatic corners, with the same cells and the same offset. The cells kept the catalogue corrections, which the coordinate reader had found without the operator. On the 27 blind sheets, the median error was unchanged at 201 m (123-304), and 4 sheets remained over 600 m. Across all sheets, 14 of 348 moved by more than 50 m between the two versions, by a median of 142 m. Three moved by 0.8-1.2 km. All three are scans of unusual size on which the detector took the wrong line. None of the 14 was in the blind sample; about one would be expected in a sample of 27. On the first edition, the detector placed 9 of the 20 blind sheets. On those 9, the median error was 142 m with its corners and 146 m with the operator's. The operator's time therefore bought coverage and the repair of rare large errors, not a lower typical error.

![Figure 5](figures/figure5.png)

*Figure 5. The second edition (348 sheets) in the five steps. Top: automatic processing. Bottom: the operator's tasks. Dashed arrows mark abstentions, flagged results and decisions.*

## 6 Discussion

**Can a placed map check itself?** It can check its fit to its own grid. It cannot check its position on the earth. Sheets of both editions fit their printed grid with or without the correction. In our workflow this holds by construction. A thin-plate spline through points derived from the corners leaves no residual, so no residual threshold could have rejected either version. The same is true of any fit whose control points take their coordinates from the map. Neighbouring sheets have a similar limit. They reveal errors that differ between sheets, as Heitzler et al. (2018, Fig. 11) illustrate, but a common offset moves both sides of an edge together. A later experiment on the second edition shows this. Aligning each corner with its printed mark reduced the median gap between sheets from 7.0 to 2.5 m. The median point error on the ground stayed at 209 m (§7).

**Evidence from outside the fit.** The errors in this study were found with external evidence: printed coordinates against the catalogue, relief against a modern elevation model, and measured points on current imagery. Methods that match map content to modern data use such evidence from the start. They still need a separate test, because the matches that position a map cannot also validate it.

**Abstention requires validation.** A method that can abstain is preferable to one that always answers, but only if its threshold is tested on new data. Vaienti et al. (2025b) introduced a clear criterion of this kind: at least 100 matched keypoints. They derived it from their 86 evaluation maps and then applied it to 113 new maps, of which it accepted 86. The error of those accepted maps was not reported. A threshold can also be tested on a sample with known answers. On our corners, the checks of MapEdge declined half of the sheets but accepted no wrong corner, while our detector answered on all of them and accepted one (§5.1). The later checks that route sheets to the operator were tested in the same way: on planted catalogue errors and, for the frame checks, on two series not used to set them (§7).

**Our steps are poorly bounded.** The upper bounds on the wrong answers of our own steps are wide: 28% for the first-edition corner detector and 11% for the reading of kilometre values (§5.1). For this reason we rely on the blind test of the final positions rather than on the single steps.

**Testing a correction differs from fitting it.** Gede et al. (2022) adjusted datum parameters "to minimize the misplacement" of the Hungarian series. This is a sound repair, but the same fit cannot then serve as its test. We estimated the offset from one source of evidence, compared it with others, fixed it and tested it on new sheets. The result on the 1:25,000 series is consistent with a common origin error, but it does not establish one. Both series also share the assumed longitude of Paris and the treatment of Clarke 1880 coordinates as WGS 84. Other SGI series computed from Hanoi may carry the same offset, and the same test can check them.

**Use of the corrected maps.** A typical error of 200 m permits comparison at the scale of large fields, villages and districts. It does not permit pixel-based change detection. The distribution also has a long tail: on the second edition, 10% of the points have errors above 1,061 m. For a user who opens one sheet, the sheet errors give a simple bound. A new second-edition sheet has an error below 1,380 m with a probability of 89%, and a new first-edition sheet one below 311 m with a probability of 86%. The corrected positions are meant for research. They are not a basis for boundary questions, for which the original sheets and the treaties govern. Comparison with other studies is limited, because each reports a different quantity (Table 1). Janata and Cajthaml (2020) found median errors of about 250 m on held-out points, but for a much older survey without a geodetic basis.

**A correction that failed.** Nine checks failed or were withdrawn (Supplement S8). One of them shows why sheet edges must be inspected. After the common correction, some sheets in southern Laos remained 1.0-1.4 km from the ground. We gave each its own offset from relief matching. The new positions passed two tests on ground points, one of them on new points. They failed at the sheet edges. Between Haute-Sé Kong (W) and Lao-Bao (W), rivers that had met within 12-105 m were now separated by 1.26-1.35 km (Figure 6). Points inside a sheet did not reveal this. We withdrew all individual offsets and added the inspection of edges to step 4. An automatic score for edge matching failed its own test, so this inspection remains manual.

![Figure 6](figures/figure6.png)

*Figure 6. The withdrawn correction (schematic): the edge between Haute-Sé Kong (W) and Lao-Bao (W) with the common offset, and with an individual offset that moves the lower sheet 1.26-1.35 km east and 540 m south.*

**Implications for archives.** Four practices may be useful for other series, whatever method positions the sheets. Automatic steps should be able to abstain. Acceptance criteria should be written before the results are seen. Pages for human checks should contain planted errors. A random sample should be tested blind against the ground. The result should then be published with the map, so that a user can see how a sheet was georeferenced, how many sheets were tested and with what error. The annotation that places each sheet could carry this record. Our own archive does not yet show it. We have tested these practices only on maps of one survey, and their value elsewhere remains to be shown.

**Sample size.** Samples of 20 to 30 sheets bound the median well. They bound the share of bad sheets poorly. At the share we observed (about 15% over 600 m), the upper end of the exact interval falls below 20% only with about 240 sheets, most of the 310 eligible sheets. A criterion on that share should therefore be set on its point estimate, as ours was, or at a looser limit, and its uncertainty reported.

**More than one operator.** All answers in this study are the author's. The work consists of short questions, each with an image crop and a record of the answer, so it could be shared. Two operators could answer separately, and a third could resolve their disagreements. Planted errors would then be scored for each person, and the person who corrects a sheet should not also test it. The same pages could support the next task, the segmentation of blocks, roads and fields, where automatic outlines also need to be accepted, rejected or corrected. We have not tested any of this with other participants. Trachet et al. (2026) show that volunteers can georeference one large map together. Whether they would return for hundreds of repetitive sheets is an open question. A first test could be small: a second operator repeats one blind test.

## 7 Limitations

**One operator.** The author made every measurement and had seen the sheets during georeferencing. We measured repeatability on all three series. On the second edition, a rule fixed in advance drew 20 points, one per sheet, and the author measured them again at least four days later without seeing the first measurement. The median distance between the two measurements was 56 m, which met its limit of 60 m. Three points did not repeat: two lay 653 and 882 m apart, and one feature could not be found again. This exceeded the limit of two, so the test failed. Three of the four sheets over 600 m repeated within 110 m, so their errors are not measurement noise. With the repeats in place of the first measurements, the median sheet error stayed at 201 m and the number of sheets over 600 m rose from 4 to 5 of 27, still under 20%. Over all repeats held, 7 of 44 points lay more than 500 m from the first measurement (16%, 95% interval 7-30%). A sheet with three or four points absorbs such a mismatch in its median, but the point errors in the tail include them. The three points that did not repeat were all poorly defined: a point in open water, the tip of a pale patch with no road nearby, and a river crossing whose road has probably moved. Where the same road junction or bridge was chosen twice, the measurements agreed closely. Future tests should therefore accept only well-defined features, such as road junctions and bridges. The feature check and the blind tests also share the operator and the imagery, so they are not fully independent of each other. This matters most for the first edition, whose correction came from the feature check. A second operator could show how much of the 200 m is measurement error.

**Unscorable sheets.** About a quarter of the sampled sheets could not be scored, and they are not missing at random. The imagery window opens near a computed position. A sheet with a very large error is therefore harder to score and may be counted as unscorable. The reported medians hold only for sheets with identifiable features. Remote sheets need another test, for example relief matching alone.

**Departures from the rules.** Four departures occurred. (1) The second-edition test stopped at 27 scored sheets. The rule required three more reserve sheets, but their images had not been prepared. The decision was recorded before any error was computed, and 27 exceeds the required minimum of 25. (2) On the 1:25,000 series, the rule allowed replacement only for an unreadable corner. Viet Tri (W) had one usable point and was replaced by Nam Dinh (W). If Viet Tri counts as not closer, the result is 10 of 11. (3) The 1:25,000 corner page was used although its single planted value error was accepted. The values came from a separate transcription, not from that page. (4) The author began the first-edition test without explicitly confirming its criteria. None of these departures changes a verdict.

**Uneven automation.** Most first-edition corners were marked by hand, and the detector that met its criteria abstained on 6 of 15 sheets. On the second edition, the refined detector failed its criteria. The checks that guard it were tested later, after the blind tests. On the 16 sheets of the 1:25,000 test, every frame from the latest automatic detector had a missing corner or one more than 12 px (about 50 m) off, and the checks flagged all 16. On 38 sheets of a US Army 1:50,000 series with published corner coordinates, every automatic frame was correct, and the checks flagged none (95% upper bound 7.6%). Small errors pass more often. In planted tests, a corner moved by 30 px (about 250 m on the second edition) was flagged in 69% of cases, and one moved by 15 px in 8%. The blind test covers the resulting positions but gives no error rate for the detector. The first-edition sample also came from only 46 of 219 sheets. The earlier test covered the 155 sheets placed from grade lines, but under the previous placement.

**Cause of the offset.** The survey records leave 4.9-5.0" of the east offset unexplained. The deflection of the vertical at the origin may account for 4.2" of it (§5.2), which would leave 0.7-2.3" (about 20-70 m). This estimate has three limits. It was made after the result was known. It uses a global gravity model with a resolution of about 9 km. It assumes that the survey did not correct its origin for the deflection, which no source we read states either way. The same model puts the astronomic latitude 2.4" (about 75 m) north of the geodetic one, but the measured north offset is smaller (about 27 m). Other possible causes of the remainder are the assumed longitude of Paris and measurement bias.

**The spatial pattern.** An origin error predicts an east offset that does not change across the series. We tested this with a rule fixed in advance (Supplement S6), and the test failed. On all 125 accepted sheets, the east offset trends with distance from Hanoi (0.43" per 100 km, 95% interval 0.03-1.02) and with latitude, and the sheets appear rotated by 27" (about 140 m at 1,000 km). These trends come from the 13 sheets more than 250 m from the median, in southern Laos and along the Annamite border. Without them, the east offset of the remaining 112 sheets is constant at 17.5". Two other terms still fail on these 112 sheets: the north offset increases with distance (0.40" per 100 km), and a radial scale term reaches -81 m at 1,067 km. An origin error alone therefore does not account for the pattern.

**One candidate for the north trend.** After seeing the north trend, we modelled one possible cause: our method reads Clarke 1880 coordinates as WGS 84. With a datum fixed at the Mirador, this substitution gives 0.32" per 100 km in the north (0.30-0.34 for an origin height of -30 to +30 m), close to the measured trend. Its size depends on how the substitution is modelled, so it remains a candidate, not an explanation.

**Frame geometry.** The printed frames are not exact parallelograms, although the published frames are. On the second edition, the printed corner lies a median of 12 m from the published one. On the first edition, a later review moved 153 corners on 73 of 218 sheets, some of which had been placed on the wrong line of the frame. We rebuilt both editions from the printed corners after the blind tests. The gaps between sheets became smaller, but the ground error did not clearly change (Supplement S6). These rebuilt versions are not published, and the figures in this paper do not refer to them.

**Reference data.** Current imagery and OpenStreetMap are treated as correct, so their errors are part of our figures. The north component of the offset is also unresolved: our estimates range from 27 m south to 43 m north. The Survey of India also reports that the 1902 latitude of the Thanh Hoa base was about 13" (410 m) in error and was redone in 1924. Our north offsets are small, so the sheets do not carry an error of that size. Neither source states which longitude the SGI used after 1931.

**Known large errors.** The sheets drawn from air photographs in southern Laos have internal errors of 0.5-1.7 km. Kompong Som (W) is about 1 km from the ground. The common offset does not describe these sheets. Warnings have been drafted for the website but are not yet published.

## 8 Conclusion

A map georeferenced from its printed coordinates cannot check its own position on the earth. Both editions of the Indochina 1:100,000 map agreed with their printed grid and lay about 500 m west of the ground. The survey had recorded about two-thirds of this error and kept it, and the deflection of the vertical at its origin may account for most of the rest. Eleven sheets would have fitted grid cells that were not theirs. Independent evidence revealed both errors. Printed coordinates corrected the catalogue, and a modern elevation model measured the offset. Blind tests on random sheets then measured the remaining error: about 200 m at the median on both editions. This figure has limits. The tail is long, the first-edition sample came from its best-fitting sheets, and about a quarter of the sample could not be scored. Each test took less than an hour of one person's answer time. For a series of several hundred sheets, this is a small cost for a published estimate of error.

## 9 Data and code

- Positions: 337 second-edition sheets and 219 of 220 first-edition records are public on maparchive.vn. Another 11 georeferenced second-edition sheets and 12 sheets of irregular size are held as drafts. The annotation of each sheet (a IIIF georeference annotation) is available at `/api/maps/<id>/annotation`.
- Code, rules and records: https://github.com/lqtue/vietnam-map-archive/tree/3cb0d704 (branch `tick-publish`, commit 3cb0d704). A DOI-versioned archive will follow. Scripts are in `scripts/indochine100k/` and `scripts/indochine25k/`. Rules and results are in `docs/research/` (files listed in Supplement S6).
- Numbers: `docs/paper-placement/claim-ledger.md` lists the source of every number, with the command that reproduces it where one exists. Literature searches: `docs/paper-placement/lit-search/`.
- Scans: IGN, Nakala, CC BY 4.0. Only Figure 1 reproduces part of a scan.

## Use of AI

- **Assistance.** Claude (Anthropic; Claude Code, Claude Opus 5.5, December 2026) wrote the georeferencing, page and
  scoring code, ran the experiments, read the corner kilometre values and margin notes from image crops, ran the literature
  searches and drafted this text. The author set the research questions, approved the rules (one set of criteria by
  implication, §7) and approved every change to the public website.
- **Ground measurements.** The author measured every point in the blind tests, the feature rounds and the edge checks,
  on pages that showed no outline and no error. Values read by a model were inputs to the georeferencing. They were
  checked against the grid and were never used as test data.
- **Record.** The commit history preserves the order of rules, measurements and scores. Each commit names the assisting model.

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
- Jenny, B., Hurni, L. (2011).  Studying cartographic heritage: analysis and visualization of geometric distortions.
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
- Trachet, J., Craenhals, D. R., Walder, A., Claeys Boùùaert, M., Debrulle, R. (2026). Mapathon 1571: building
  community cartography through collective georeferencing. Ghent University Academic Bibliography.
  https://biblio.ugent.be/publication/01M84D5MN4SY9296BMFT8D04BY
- Vaienti, B., di Lenardo, I., Kaplan, F. (2025a). Exploring cartographic genealogies through deformation analysis: case
  studies on ancient maps and synthetic data. *Cartography and Geographic Information Science* 52(5): 557-577 (online 2024).
  https://doi.org/10.1080/15230406.2024.2424891
- Vaienti, B., di Lenardo, I., Kaplan, F. (2025b). Georeferencing historical maps using local feature matching and
  Delaunay consistency. *Cartography and Geographic Information Science*, 1-23 (online 2025).
  https://doi.org/10.1080/15230406.2025.2566789
- Vaienti, B., di Lenardo, I., Kaplan, F. (2025c). Segmentation and clustering of local planimetric distortion patterns in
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
