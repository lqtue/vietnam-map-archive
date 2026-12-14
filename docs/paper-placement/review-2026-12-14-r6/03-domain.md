# Round 6, seat R2: domain review (map-series processing, colonial survey)

Manuscript: draft 10, "Georeferencing a map series by machine, and measuring the result: two editions of the Indochina 1:100,000". Read: `draft.md`, `supplement.md` (S1, S7-S12), parts of `claim-ledger.md`, `lit-search/screen.md`, and the literature notes `icdar-map-field-2026-12-11.md`, `map-components-types-2026-12-09.md`, `automated-georef-landscape-2026-12-08.md`. I did not read the earlier review folders.

## 1 Summary

The paper describes a staged pipeline for both editions of the SGI 1:100,000 of Indochina. It finds the neatline corners, confirms the grid cell from printed values or from witnesses, places each sheet through the inverse Bonne projection, and applies one translation per edition. The paper's real subject is how such a pipeline should be measured. Every accept rule is bounded with planted errors, typed pages carry fillers, rules are committed before data, and blind ground tests use random sheets. The side findings are real and useful to anyone who holds these scans: 16 catalogue errors, one self-contradicting sheet, and a series offset of about 500 m, partly explained by the SGI's own 1931 account.

From a map-processing point of view, the pipeline stages are standard. Neatline corners plus an index is MapEdge and Gede et al. Reading printed coordinates is Heitzler et al. A thin-plate spline in Allmaps is common practice. What is new for the field is the evaluation discipline, plus the fact that this is a colonial, non-European series. The related-work section leaves out the two public benchmarks a map-processing reader will look for first: ICDAR 2021 MapSeg (graticule and map-area tasks) and the DARPA/USGS 2022 georeferencing challenge. One conceptual citation (planimetric vs geodetic accuracy) is mapped the wrong way round. The datum treatment is sound in spirit but leaves the obvious reviewer question, the datum transformation, to the supplement and the ledger. None of this is fatal. The framing should lead with the measurement design, and the novelty claims should be narrowed against the benchmarks it omits.

## 2 Strengths

- **The evaluation is what the field lacks.** None of the studies the authors cite, and none I know, bounds wrong accepts per stage with planted faults or pre-registers a blind ground test on random sheets. MapSeg weights precision (F0.5) but counts hits at a pixel threshold. DARPA/USGS reports RMSE. USGS HTMC gates on residuals. This is a real contribution to evaluation practice.
- **The geodetic finding is well sourced and carefully worded.** The SGI 1931 quotation ("0 seconde de temps 848, soit 400 mètres environ"; 0.848 s of time = 12.72") is converted correctly. The two sources are kept apart, the overlap between them is admitted, and the residual ~150 m is left unexplained instead of being forced. The authors also dropped the post hoc deflection argument when it overshot. That is good practice.
- **The authors report their own failures in full.** §10 and S8 list failed witnesses and withdrawn corrections. The southern-Laos edge tear is a lesson others need.
- **The catalogue errors show why a fit cannot test placement.** A misfiled sheet in a regular grid fits its wrong cell with zero residual. Map librarians will cite this point.
- **Storage design.** Keeping the scans untouched and placing them by annotation (IIIF + Allmaps) is current best practice, and it makes the per-edition correction cheap.
- **The transfer test (§7) is honest.** It shows that the trained parts were tied to the first edition's style.

## 3 Weaknesses

**W1. MAJOR: ICDAR MapSeg 2021 and the DARPA/USGS 2022 challenge are missing (§2, Table 1, §11).**
MapSeg (Chazalon et al. 2021) is the only public benchmark for two of this pipeline's stages. Task 2 is the map content area (inside the neatline). Task 3 is graticule intersections, scored as area under F0.5 over 0-50 px, about 20 m on its sheets. Its organisers chose F0.5 because "it takes several good detections to correct a wrong one in the final registration". That is the closest precedent in the field for weighting wrong accepts, and the paper should credit it, not imply the idea is absent. The winning entry (UWB, 92.5%) used no learning, only Hough lines with spacing rules. That bears directly on the choice in §6/§7 between a geometric detector (2nd edition) and a U-Net (1st edition), and on the U-Net's failure to transfer. The organisers called Tasks 2-3 "almost solved". This paper's numbers (1 of 77 corners over 12 px; the U-Net failing on the 1:25k and on the other edition) show what that claim is worth outside one uniform Paris atlas. That is a useful finding to state.

The DARPA/USGS AI for Critical Mineral Assessment Competition (2022) had a georeferencing challenge on 1,000+ maps. Goldman et al. (2025) report a median RMSE of 1.1 km for automatic pipelines. It is the largest public scoring of automatic georeferencing against ground truth in metres. Without it, the claim "We found no study... that combined random sheets, test points hidden... and pass marks fixed before scoring" (§2) reads as wider than it is.
*Fix:* add a short paragraph, "Benchmarks", to §2 covering MapSeg Tasks 2-3 and DARPA/USGS 2022, and add both to S7. Reword the novelty claims to say what those benchmarks do not do: they score detections or RMSE against a reference, but not wrong accepts per stage, abstention, or blind random sheets of a single series. In §11, discuss the gap between "almost solved" on one uniform atlas and the transfer failure here.

**W2. MAJOR: The planimetric/geodetic citation is mapped the wrong way (§1, third paragraph).**
The text names two errors: a wrong survey origin, then a sheet in the wrong cell. It then says Jongepier et al., after Blakemore and Harley, "call the first kind of accuracy planimetric and the second geodetic; residuals of this kind describe only the first." In Blakemore and Harley's usage, planimetric accuracy is the internal, relative placement of features, and geodetic accuracy is position against the true graticule or datum. A wrong origin is a geodetic error. Read as written, the sentence calls it planimetric. A misfiled sheet is neither: it is a cataloguing or indexing error. A cartographic historian will stop here.
*Fix:* "Blakemore and Harley (1980) separate planimetric accuracy (the relative placement of features) from geodetic accuracy (position against the earth). Control-point residuals measure the first. A wrong origin is a geodetic error, and a misfiled sheet is an indexing error; neither shows in the residuals." Check this against the Jongepier text, and read Jenny and Hurni (2011) directly rather than "quoted in Jongepier" (§2, Datums).

**W3. MAJOR: The contribution is framed as a pipeline when the novelty is the measurement (title, abstract, §1 contribution 1).**
For a map-series reader, contribution 1 is incremental. Neatline corners plus a sheet index (Gede 2022; Meijers and Schoonman 2025), printed coordinates (Heitzler 2018), and a cell confirmed from printed values are known routes. The second edition reaches 314 of 359 sheets mainly by trusting the catalogue unless something contradicts it. That is sensible, but it is not a new method. The new parts are contributions 2 and 3: planted-error bounds, fillers, pre-registered blind tests, and the catalogue and origin findings those checks produced.
*Fix:* put contribution 2 first, and consider a title that names the measurement ("...and bounding its wrong accepts"). In §2, say plainly that the stages follow existing routes and that the paper adds the evaluation layer around them.

**W4. MAJOR: The datum treatment needs one main-text paragraph (§3, §8, S1).**
S1 states that "the Clarke 1880 graticule of the time is read as if it were WGS 84", and then one translation per edition is fitted. A datum specialist will ask two things at once. Why not use a standard three-parameter (Molodensky) or seven-parameter transformation? And how much of the 500 m comes from the ellipsoid change and not the origin? The ledger shows you tested a three-parameter datum: leave-one-out miss fell from 67 to 61 m (9%) against a 10% bar, so the flat shift was kept. The supplement also models the Clarke-as-WGS 84 effect on the north trend (0.32" vs 0.39"/100 km). Both answers exist but sit outside the main text, and §8's 1:25k paragraph mentions the issue only as a caveat.
*Fix:* add three sentences to §8. (a) The sheets print no datum, only Bonne and Clarke (three margins checked). (b) A three-parameter transformation was tested and did not beat the translation by the pre-set margin. (c) Treating Clarke 1880 coordinates as WGS 84 predicts the north trend but not the east remainder. For context, also say that the later networks covering the same ground, Indian 1954/1960 (the AMS L7014 that Barthelme et al. used) and Hanoi 1972, are different datums. Readers who overlay these sheets on L7014 will otherwise assume a common datum. Cite the EPSG registry entries and NIMA TR8350.2 only after checking them (the ledger marks them [CHECK]).

**W5. MAJOR: Table 1 and S7 disagree, and MapEdge is missing from both (§2).**
The "This paper" row in S7 reads "printed coordinates and relief... yes (steps 1-3)... yes for the blind test; mixed for single steps". That is left over from draft 9; the main Table 1 now reads differently. S7 cites "Vaienti et al. 2025b" and the reference list cites "Vaienti et al. 2025". MapEdge is used in §6 and §10 and named as route three in §2, but it appears in neither table. Its own checks abstain (they declined half the sheets in your test), so its "Abstains" cell would be "yes".
*Fix:* rebuild S7 from Table 1 and add rows for MapEdge, Gede et al., Luft and Schiewe, and DARPA/USGS (Goldman 2025). Use one Vaienti key.

**W6. MAJOR: Readers will compare the 200 m figure with other studies without its context (abstract, §11, Table 1).**
Readers will set "median about 200 m" beside Milleville's 316 m mean corner error and DARPA's 1.1 km RMSE. These are different statistics: mean vs median, corners vs ground points, RMSE vs per-sheet median. Your 200 m also comes after a correction estimated on the same series.
*Fix:* in §11, give both numbers, before correction (586 m median on the 2nd edition, 512 m on the earlier 1st-edition test) and after. State that the metrics are not comparable, and name the difference (per-sheet median of three blind points vs corner error vs RMSE). One sentence will do.

**W7. MINOR: The "fit cannot test a placement" argument is partly circular (§11, first paragraph).**
"A thin-plate spline through points taken from the corners leaves no residual by construction" is true here only because the control points are a synthetic grid built from four corners. In most of the field, residuals come from many measured points and do carry information about local distortion. The real point is the one in §1: residuals are blind to common shifts and to misfiling.
*Fix:* drop the "by construction" sentence, or explain that it applies to grid-derived control points only. Briefly say why a TPS is used through 9 or 25 points interpolated bilinearly from four corners when a projective or bilinear transform in the projected plane would give nearly the same mapping. Presumably the reason is that Allmaps does not use a polynomial order above 1 as written. Say so.

**W8. MINOR: The Liu and Yang (2026) review is used out of scope (§1).** It reviews aerial and satellite imagery, not maps. Say "a review of historical aerial and satellite imagery found the same", as the text nearly does, and do not let it carry the claim for maps alone. Uhl et al. (2018), who compute per-sheet RMSE for the USGS archive from its own control points, are the map-side evidence for the same point.

**W9. MINOR: Reference details to check.**
- Meijers and Schoonman are cited as *e-Perimetron* 20(1) 2025. The notes record the ICA DACH Bologna 2024 proceedings (pp. 275-280), and the screen file says to use one. Confirm that the journal version exists.
- Wu et al. 2026 is described as matching "road junctions" in §2, and S7 says "error at the matched control points". One note marks it as abstract only, another as read in full. Confirm against the PDF.
- Cheng et al. (2026), arXiv:2609.34781: confirm the identifier.
- Survey of India (1948), *Technical Report 1947, Part III*: confirm the title, and drop "the British report probably drew on French sources" unless a source supports it.
- Angelopoulos et al., *AoAS* 19(2) 2025: confirm the volume and pages.

**W10. MINOR: The colonial-survey content is proportionate but could be tighter.** §3 "The survey's own account" and §8 "One offset" fit the reframed paper. The 1:25,000 paragraph is useful, but it introduces a third series that the abstract does not mention. Either name it in the abstract as an out-of-sample check or move it to the supplement. The phrase "Some sheets near Battambang and Borikhane count from a false origin (700 km east, 1,000 km north)" is unclear: 700/1,000 km are the series' own false easting and northing (S1). If these sheets count from a *different* origin, give its values.

**W11. MINOR: Field terms.** "Witness", "harm sheet", "twin" and "filler" are clear once defined, but map-processing readers would recognise "independent check", "gold item" and "same-cell sheet of the other edition". Define each term on first use in one line and keep the definitions in one place (§5).

## 4 Missing references

Confident they exist (details from the project's notes, which record reading them; check the page numbers):
- Chazalon, J., Carlinet, E., Chen, Y., Perret, J., Duménieu, B., Mallet, C., Géraud, T., et al. (2021). ICDAR 2021 Competition on Historical Map Segmentation. ICDAR 2021, LNCS 12824. doi:10.1007/978-3-030-86337-1_46 (arXiv 2105.13265).
- Goldman et al. (2025). On the DARPA/USGS critical-minerals map challenges. *Applied Computing and Geosciences* 27:100274, doi:10.1016/j.acags.2025.100274. The notes record only the abstract; confirm the author list and title.
- Uhl, J. H., Leyk, S., Chiang, Y.-Y., Duan, W., Knoblock, C. A. (2018). Map archive mining: visual-analytical approaches to explore large historical map collections. *ISPRS IJGI* 7(4):148.
- Weinman, J. (2017). Geographic and style models for historical map alignment and toponym recognition. ICDAR 2017 (Best Paper). Georeferencing as a means, never scored on the ground; a good contrast.
- Gede, M., Varga, L. (2021). *ICA Proceedings* 4:38, doi:10.5194/ica-proc-4-38-2021. The corner-detection step behind Gede et al. 2022.
- Chiang, Y.-Y., Duan, W., Leyk, S., Uhl, J. H., Knoblock, C. A. (2020). *Using Historical Maps in Scientific Studies*. SpringerBriefs in Geography. The standard overview.
- Hosseini, K., Wilson, D. C. S., Beelen, K., McDonough, K. (2022). MapReader. A large-series processing precedent (Ordnance Survey).

Probably relevant, uncertain (not read in full by the authors; read before citing):
- Tyagi and Dubey, "Automated georeferencing of topographic maps via OCR and in-context multimodal LLM reasoning", CVIP 2025, CCIS (Springer), doi:10.1007/978-3-032-08511-5_8. Printed in a 2025 proceedings volume, possibly dated 2026. It reads printed map text to georeference topographic maps, which is the same route as yours. The abstract was not reached, so describe it only after reading it.
- Lenc, Prantl, Martínek, Král (2021). Border detection for seamless connection of historical cadastral maps. ICDAR Workshops, with a public border dataset. Relevant to corner and neatline detection.
- Iftikhar and Khan (2023). Background grid extraction from historical hand-drawn cadastral maps. *IJDAR*. A self-score for grids without ground truth, a near neighbour to abstention. The project has a search snippet only.
- Arriaga-Varela and Takahashi (2019). *ICA Abstracts* 1:15. Buys precision by refusing; abstract only.
- Shensky et al. (2024), Texas GIS Forum slides (grey literature). 13,830 Sanborn sheets, 81.7% refused, self-check by residuals. A clear example of yield vs abstention.
- NIMA TR8350.2 (2000) and the EPSG entries for Indian 1954/1960 and Hanoi 1972, for W4.

## 5 Recommendation signal

**Minor revision from the domain side; major on framing if the editor weighs novelty.** The measurement design and the geodetic findings are a real contribution, and the colonial-survey content is accurate in the parts I could check (the conversion of 0.848 s of time, the Bonne parameters with clrk80ign, the 64-72% share). The revision should add MapSeg and DARPA/USGS to §2 and narrow the novelty claims against them (W1), fix the planimetric/geodetic sentence (W2), lead with the measurement and not the pipeline (W3), bring the datum-transformation test into the main text (W4), and bring S7 into line with Table 1 (W5).
