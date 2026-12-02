# Tick reading: what the literature says to try next

Date: 2026-12-01. Web-only check by a Sonnet agent; reviewed and committed.
Question: how to lift coverage on the second series (51%) without losing zero wrong accepts.
Misses: (a) stacked labels split in two chains, (b) whole-grade-only labels refused, (c) minutes-only labels, (d) crops miss the margin (frame off), (e) labels on grid lines, faint print.

## Short answer

No paper reads graticule labels the way we do. Nobody reports a wrong-accept rate for tick labels.
The useful parts are small: how others find the frame (miss d), how they use structure only to reject (misses a-c), and how to certify a threshold (all).
The text-spotting work on maps (MapText, PALETTE, LIGHT) groups words into place-name phrases. It does not touch stacked numeric labels. Do not retrain a spotter for this.

## What each source does and reports

### Read in full or in the relevant parts

**Gede & Varga 2021**, "Automatic Georeferencing of Topographic Map Sheets Using OpenCV and Tesseract", Proc. ICA 4, 38 (ICC 2021, Florence). https://ica-proc.copernicus.org/articles/4/38/2021/ (read in full; 4 pages)
- Frame: mask "blackish" pixels (R, G, B within 25% of each other, mean under 50%), probabilistic Hough, keep lines longer than a quarter of the image width, 5 degree tolerance for tilt. Leftmost and rightmost verticals and topmost horizontal give the outer corners. A small convolution kernel then refines each corner.
- The bottom frame failed: scale bars sit under it and no Hough setting separated them. Fix: once the top corners give the frame width in pixels, use the known physical frame size (10 mm frame, 372 mm inner height at 1:25,000) to predict where the bottom frame is, drop lines far below, and search there. The same prediction places the inner frame.
- Results on 1,147 sheets: corners found on all; corner error under 1% of sheet size for 89%, under 2% for 99%; about 4 s per sheet. Sheet ID by Tesseract: 261 of 1,147 no regex match, 16 (1.4%) wrong beyond rule fixes; success 75.9%.
- Relevance: miss d. The trick is to use known physical size to predict where lines should be, then search locally.

**Meijers & Schoonman 2024**, "Mapping the Edge: A Novel Approach to Georeferencing Historical Map Series", ICA Commission on Cartographic Heritage into the Digital, 18th Conference, Bologna, pp. 268-280. https://repository.tudelft.nl/file/File_c3213a1c-29ad-4cb5-a0b2-cb5f2acdcade (read through Results; the later case discussion not read)
- Neatline: low-resolution overview, count black pixels along each axis (1D histogram), threshold to peaks, rank pairs of peaks with a fuzzy score on expected width, spacing and position from per-series settings. Then high-resolution patches along each edge, again 1D histograms, fuzzy accept of line width (best 6-8 px, accept 4-10 px). Points per side go to RANSAC line fits. Intersections give corners.
- Checks that could fail: enough sampled points and inliers per side; opposite sides and both diagonals equal; side length against the known sheet size and scan dpi; spread of inlier distances (shows bent paper); a visual strip of all corners.
- A per-sheet "overwrite" of the series settings handles layout variants. Series: 65 + 308 + 184 sheets (Dutch TMK, North Korea 1:50,000, Waterstaatskaart). 15 s per sheet. They report visual agreement with the neatline corners, a few pixels off in places. No accuracy table.
- Relevance: miss d and e. It is the best template for a margin finder with built-in reject tests.

**Angelopoulos, Bates, Candes, Jordan & Lei 2022**, "Learn then Test: Calibrating Predictive Algorithms to Achieve Risk Control", arXiv 2110.01052 v5. https://arxiv.org/abs/2110.01052 (read Sections 2.2-2.3 and 3.2)
- Each threshold lambda is a null hypothesis "risk(lambda) > alpha". A p-value per lambda comes from the calibration set. For binary loss they use the exact binomial tail. Fixed-sequence testing (test from the strictest threshold down, stop at the first failure) controls family-wise error at delta with no extra penalty.
- Section 3.2 is selective classification: predict if the top score exceeds lambda, else abstain. Risk is the error among accepted items. Imagenet example: 5,000 calibration points, alpha 0.15, delta 0.1, thresholds with fewer than 25 accepted clipped.
- So yes: you may lower the threshold as far as the test allows and keep the guarantee. The guarantee is "error among accepted at most alpha, with probability 1 - delta", for new data drawn like the calibration data.
- Our consequence: zero observed errors does not certify zero. With n accepted and no errors, the binomial upper bound is about 3/n at 95% (0.99^298 = 0.05). To certify 1% you need about 300 accepted reads with no error; for 2%, about 150. Sheets are clustered, so calibrate on whole sheets, not random crops, and expect a new series to break the i.i.d. assumption.

### Read in an earlier session (see `~/Work/knowledge/lit/edge-read-lit-answers-2026-11-30.md`)

- **Heitzler, Gkonos, Tsorlini & Hurni 2018**, "A modular process to improve the georeferencing of the Siegfried map", e-Perimetron 13(2): 85-100. Per-symbol CNN reads printed coordinates: 460 of 481 symbols (95.6%) on 20 sheets; only 2 of 20 sheets needed no manual fix. Logical tests (digit count, W/E orientation) only choose or reject among candidates; they never fill. Segmentation was the hard part.
- **Strauss, Leifert, Gruning & Labahn 2016**, "Regular expressions for decoding of neural network outputs", Neural Networks (arXiv 1509.04438). https://arxiv.org/abs/1509.04438 CTC decoding under a regular expression; capturing groups give the probability of one part of the string; a very low best feasible path means reject.
- **Gede, Kerkovits & Varga 2022**, e-Perimetron 17(4): 192-202. Reads sheet ID only; not a precedent for tick values.

### Abstract only (not read in full; fetch failed or too large)

- **Li, Lin, Chiang, Weinman, Tual, Chazalon, Perret, Dumenieu & Abadie 2024**, "ICDAR 2024 Competition on Historical Map Text Detection, Recognition, and Linking". https://weinman.cs.grinnell.edu/pubs/li24icdar.pdf (host refused). Four tasks: word detection, phrase detection (word linking), end-to-end word and phrase recognition. Data: Rumsey 936 maps, French Land Registers 145 maps; 44 submissions. Linking = grouping words into place-name phrases.
- **Lin et al. 2025**, ICDAR 2025 MapText report, LNCS 16027. https://weinman.cs.grinnell.edu/~weinman/pubs/lin25icdar.pdf (host refused). Abstract: detection strong, recognition and linking still hard; Bezier line fitting and better linking pipelines helped.
- **Lin, Olson, Wu, Chiang & Weinman 2025**, "LIGHT: Multi-Modal Text Linking on Historical Maps", ICDAR 2025, arXiv 2506.22589. https://arxiv.org/abs/2506.22589 Predicts each text instance's reading-order successor from polygon geometry plus LayoutLMv3 tokens. Reports gains on MapText 2024/2025 data; no numbers in the abstract. Linking is for words in place names.
- **Lin & Chiang**, "Hyper-Local Deformable Transformers for Text Spotting on Historical Maps" (PALETTE), KDD 2024, arXiv 2506.15010. https://arxiv.org/abs/2506.15010 (HTML read in part). Spots one instance at a time from boundary points and character centres; end-to-end recall 70.27 vs 68.05 for TESTR on Grinnell-UMass-31, 69.82 vs 65.99 on Rumsey-309. Grouping into phrases is listed as future work. Reported failures: overlapping lines and linear features, very spread-out characters.
- **Milleville, Verstockt & Van de Weghe 2022**, "Automatic Georeferencing of Topographic Raster Maps", ISPRS Int. J. Geo-Inf. 11(7): 387. https://www.mdpi.com/2220-9964/11/7/387 Uses map toponyms and geocoders, not graticules: mean error 316 m (1.67%) on 16 historical maps.
- **Luft & Schiewe 2021**, "Automatic content-based georeferencing of historical topographic maps", Transactions in GIS. https://www.repos.hcu-hamburg.de/handle/hcu/578 Matches symbols to OpenStreetMap: 96% located, median error 101 m on Karte des Deutschen Reiches 1:100,000. They say graticule methods need marginal information and prior knowledge. Useful only as an independent check of sheet position, not for reading labels.
- **Geifman & El-Yaniv 2017**, "Selective Classification for Deep Neural Networks", NeurIPS. SGR threshold with a binomial bound (details in the earlier note).
- Not found: any 2023-2026 paper that reads graticule or tick labels with a stacked-label fix. A search for lexicon-constrained CTC with likelihood-ratio rejection found only parts (regex-biased CTC decoding, lexicon beam search); nothing with a reported false-accept rate.

## Ranked: what to try

Order is by value for the risk, not by effort. Each line: targets / source / hours / risk to zero wrong accepts.

1. **Frame from physical size, with reject checks.** Targets d (and some e). Gede & Varga 2021 (predict the missing frame side from known width) and Meijers & Schoonman 2024 (histogram peaks, RANSAC lines, size and diagonal checks). Compute the expected frame size in pixels from the catalogue extent and scan dpi; search lines only near that; reject the frame when sides, diagonals or size disagree. Fall back to the current frame when the checks pass neither. 8-12 h. Risk: none to the reader, since it only moves crops and the CTC margin still decides. Do not try several crop offsets and keep the best margin: that is multiple testing and raises false accepts.

2. **Certify the margin with fixed-sequence testing on whole validation sheets.** Targets all (it is the safety net that lets items 3-6 loosen anything). LTT 2022 Section 2.3.1 and 3.2. Take the margin as the score, test thresholds from strict to loose, keep the loosest one whose binomial bound on wrong accepts stays under alpha. Report coverage with the bound. 4-6 h. Risk: none; it replaces "zero seen" with a stated bound. Needs about 300 accepted reads for a 1% bound, and clean separation of validation and blind sets.

3. **Merge stacked chains by geometry, then score the pair jointly.** Targets a. Idea from the MapText linking task (Li 2024; LIGHT 2025 uses geometry plus reading order), but those papers do place names, so this is our rule: two chains whose x-ranges overlap, whose vertical gap is under about one line height, and that sit where the stack should be, form one label. Score the two-line string as one candidate against legal two-line rivals (`23G,` over `60'`). 6-10 h. Risk: low if both lines must agree with the expected pair and the same margin test applies. Check that a cut label (one line missing) never gets paired with its neighbour's line.

4. **Score minutes alone using a capture group.** Targets c. Strauss et al. 2016 (group likelihood within a regex). Score only the minutes part against legal minute values; take the grade from the nearest accepted grade on the same edge, never from the catalogue alone. Accept only when that grade read passed its own margin. 5-8 h. Risk: medium-low. Main danger is a minute read that matches a neighbour tick; keep the neighbour ticks as explicit rivals.

5. **Remove grid lines before locating chains.** Targets e. Black-mask and long-line detection as in Gede & Varga 2021 and the MapSeg 2021 line-detection entries (snippet only). Subtract near-straight lines longer than a few label heights, then find chains. Compare coverage before and after on the same crops. 4-8 h. Risk: low, but a removed stroke can turn a 1 into a different glyph; the margin test must stay on, and check wrong accepts on the blind sheets.

6. **Edge-level consistency as a reject test only, then lower the per-tick margin a little.** Targets b and e. Heitzler 2018 and Gede 2022 both use structure only to reject. Require that accepted values on one edge rise by the expected step in the expected direction and that whole-grade labels fall at the expected tick positions. Drop any read that breaks the pattern. Then re-run item 2 to see how far the margin can fall. 6-8 h. Risk: medium; it only helps if the validation set shows the consistency test catches the wrong accepts that lower margins let in.

7. **Whole-grade-only labels last.** Targets b. This is where wrong accepts came from. Only accept a bare `15G,` if (i) the crop covers the full area where a second line would sit, (ii) that area is blank, and (iii) the sheet structure says a bare grade belongs at that tick. The ink-free check can fail, so it counts as a real check. Use gate 2 plus a fresh blind set. 6-8 h. Risk: highest of the list; keep it off until items 1, 3 and 2 are in.

Not recommended: training or fine-tuning a map text spotter (PALETTE, mapKurator) for tick labels. They detect words and group place names; neither addresses numeric stacks, and our data is far smaller.

## Sources

- Gede & Varga 2021: https://ica-proc.copernicus.org/articles/4/38/2021/ (full)
- Meijers & Schoonman 2024: https://repository.tudelft.nl/file/File_c3213a1c-29ad-4cb5-a0b2-cb5f2acdcade (most of it)
- Angelopoulos et al., Learn then Test: https://arxiv.org/abs/2110.01052 (relevant sections)
- Heitzler et al. 2018; Strauss et al. 2016 (https://arxiv.org/abs/1509.04438); Gede et al. 2022: earlier note `~/Work/knowledge/lit/edge-read-lit-answers-2026-11-30.md`
- ICDAR 2024 MapText report: https://weinman.cs.grinnell.edu/pubs/li24icdar.pdf (abstract only)
- ICDAR 2025 MapText report: https://weinman.cs.grinnell.edu/~weinman/pubs/lin25icdar.pdf (abstract only); record https://infoscience.epfl.ch/handle/20.500.14299/254673
- LIGHT: https://arxiv.org/abs/2506.22589 (abstract only)
- PALETTE: https://arxiv.org/abs/2506.15010 (HTML, partly)
- Milleville et al. 2022: https://www.mdpi.com/2220-9964/11/7/387 (abstract only)
- Luft & Schiewe 2021: https://www.repos.hcu-hamburg.de/handle/hcu/578 (abstract only)
- Geifman & El-Yaniv 2017: NeurIPS (earlier note)
