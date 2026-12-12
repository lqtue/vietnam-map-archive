# Packaging the automatic chain for the two 1:100k editions (plan, 11 Dec 2026)

Tuệ, 11 Dec: package the automation and make sure it works on the two 1:100k series first. Contract: `DESIGN.md`;
components and bars: `COMPONENTS.md`.

## What "automatic" means today, and what is still hand-made
The 2nd-edition placement that matched the published one (`automatic-rerun-561.md`) is automatic in its corners and
its shift, but its **cells and frame sizes** rest on lists written by hand in `grid_trial_561.py`: `MOVED` (7 misfiled
sheets), `SCAN_SIZE` (15 odd scans), `CORNER_ERROR` (9), `PRINTED_X` (9), and one sheet by name. The readings behind them
came from the print, but a person and a model decided each entry. The 1st edition needs a person for 55% of its corners
and a paid model for its printed kilometres.

## The design for the package
A sheet is placed from **its corners and the values printed at them**; the catalogue is only checked, never trusted.
1. **Corners** (`corners`): the frozen finder for the frame type; a corner may be declined.
2. **Cell by hypothesis test** (`cell`): candidate cells = the catalogue cell and every cell within two steps. For each
   candidate, the local reader (v3, which scores an *expected* label against all legal alternatives) is asked whether
   the printed ticks agree. Accept the one candidate the ticks support; decline if none or more than one. A candidate
   other than the catalogue's is a catalogue fault, flagged and applied by the rule, not by hand.
3. **Frame extent** (`extent`): odd-size frames from the printed values at both ends of each side, not from a list.
4. **Shift** (`shift`): relief match, pooled per edition, with its acceptance test.
5. **Annotation** (`annotate`): 9 points, thin-plate spline, as published.
6. **Gates and record**: each stage writes its outputs, its declines and its gate verdict into the run record;
   `verify` reruns every number.

## How we know it works (fixed now)
- 2nd edition: the package, run from cached inputs, must (a) place at least the 334 sheets the automatic rerun placed
  within 50 m of the published position, (b) find all 7 misfiled 2nd-edition sheets by itself, (c) handle the 31 listed
  odd sheets without the lists, or decline them, and (d) give the same blind score (201 m) within 5 m.
- 1st edition: report coverage (sheets placed with no person) and the blind score on the sheets it places; the target
  is coverage, since accuracy already matches the person's where the finder answers.
- Every decline is listed with its reason; nothing goes live.

## Steps
1. Cell by hypothesis test on the 2nd edition, from the stored reads where they exist: compare with the hand lists on
   all 348 sheets (agree / decline / disagree). This is the step that replaces the hand lists.
2. Frame extent from printed values; same comparison.
3. Wire corners, cell, extent, shift, annotate into `vma_place` stages with a run record; check (a)-(d).
4. 1st edition: same stages with its finder and a local km/grade reader; report coverage; then the 2-corner fallback.

## Amendment (Tuệ, 11 Dec): odd sheets stay with a person; the machine must flag them
"Human still needed to work on odd maps. What automation needs is to correctly flag these maps without compromising
automated capability and correctness." So the package does not try to place odd sheets. It places the standard ones and
**flags** the rest for a person. The central component is the flagger. Written before any flag is computed.

**Signals** (all automatic, from cached outputs): frame size off the standard 37.5 x 50 km by more than 2.5%; frame not
a clean four-sided shape; corner finder declines a corner; printed ticks support a cell other than the catalogue's, or
no cell; tick edges disagree with the corners; relief match rejects or is missing. A sheet is flagged if any signal fires.

**Labels, 2nd edition ("needed a person")**: the union of the hand lists in `grid_trial_561.py` (MOVED, SCAN_SIZE,
CORNER_ERROR, PRINTED_X, Qui Nhon (E)) and the 14 sheets whose hand corners moved the placement by more than 50 m
(`automatic-rerun-561.md`). These labels were made on the same sheets the signals were tuned on, so the 2nd edition is
the **development** set.

**Bars** (each reported with its count and exact 95% bound):
1. **Catches**: every labelled sheet is flagged (0 missed).
2. **Capability**: at most 10% of unlabelled sheets are flagged.
3. **Correctness**: every unflagged sheet lies within 50 m of its published (person-checked) placement.

**Test**: freeze the flagger, then run it once on the 1st edition, where "needed a person" = sheets whose corners a
person fixed in `corner-audit-325`, sheets the finder declined, and misfiled sheets. Same three bars. A miss on bar 1 is
the worst outcome: a wrong sheet published without a person seeing it.

### Amendment 2 (11 Dec, before any flag is computed): signals that leak the person's work are dropped
- **Tick reader accepts** (`tick-v3-all`): the expected tick values were taken from the live placement, which already
  carries the person's fixes (e.g. moved cells), so they cannot flag a misfiled sheet. Dropped from this run.
- **Tick edges** (`tick-edges-561.json`): measured against the stored, person-checked corners. Dropped.
- **Relief**: fitted on 131 hilly sheets only; "missing" cannot be a flag (217 flat sheets would all be flagged). Used:
  relief fitted and (not accepted, or own shift more than 250 m from the pooled +514 / -27 m).
- So this run has **no misfiling signal**. A machine misfiling check (printed values vs catalogue, cell hypothesis test)
  is a separate component; until it exists, bar 1 is expected to miss misfiled sheets that look standard, and this is
  reported, not hidden.
- Signals used: S1 frame width or height (refined corners) off the median by > 2.5%; S2 skew |NW+SE-NE-SW| > 12 px;
  S3 any corner declined by the finder; S5 relief as above.

## Result, flagger run 1 (2nd edition, development; run once after 9b444e4f): FAILS all three bars
| Bar | Result | Verdict |
|---|---|---|
| 1 catches | 35 of 42 labelled sheets flagged; missed 7 (bound 29%): 6 misfiled sheets (no misfiling signal, as amendment 2 expected) and Cam Pha ouest (W) | FAIL |
| 2 capability | 45 of 305 unlabelled sheets flagged (14.8%, bound 18.5%) | FAIL (bar 10%) |
| 3 correctness | 268 unflagged; 1 over 50 m from the published placement: Cam Pha ouest (W), 81 m | FAIL |
Signals fired: frame size 45, skew 33, corner declined 1, relief 19. Output `work/indochine-100k/flag-561.json`.

What the "false" flags are (read after scoring, not used to change this verdict):
- **Relief (14)**: Attopeu, Dak Sut, Kon Plong, Haute Sé Kong, Diên Biên Phu and others: these are the far sheets
  (250 m to 1.9 km) of the paper. The person's lists do not hold them because nobody fixed them, but they are wrong,
  so a person should see them. They are false only against the labels.
- **Skew (21)**: mostly sheets in `corner-shape-561.json` "to_click" (Lao-Kay, Bi-Nhi, Luc-An-Chau ...), which a person
  clicked and found within 50 m. Skew at 12 px is too strict as a flag on its own.
- **Frame size (15)**: long or short frames (Phan Thiet, Thanh Hoa (E), Quang Ngai ...) that the automatic rule
  "side from the stored record" already places within 50 m.
Next (development, may tune): add the machine misfiling check; split flags into "person must place" and "placed,
but a witness disagrees"; then a fresh test on the 1st edition with the flagger frozen.

### Amendment 3 (11 Dec, development; Tuệ's look at run 1): the sheet's own km grid checks the frame
Tuệ found Cam Pha ouest (W) NE and SE on the outer border line, not the frame (+2.0% wide, under the 2.5% S1 limit).
New signal **S6 grid ruler**: in each corner window, find the printed km grid lines inside the map, measure their
spacing (px per km, per axis, per sheet), and express the frame in km: flag if the width is not 37.5 km or the height
not 50 km within 0.2 km. Where the grid spacing cannot be measured, S6 gives no verdict. S1 (2.5%) and S2 (skew) are
dropped as flags. Relief (S5) becomes a warning ("placed, a witness disagrees"), not a flag. Correctness bar 3 stays
at 50 m; the run also reports how many unflagged sheets lie 50-100 m away. Catalogue: never used to place; a
mismatch with the print is a report to the holder.

### S6 grid ruler, first try (11 Dec, development)
Catches Cam Pha ouest (W): its own km grid (117 px per km) makes the frame 38.47 km wide, not 37.5. But only 3-4 of
348 sheets give a measurement: a look at 16 random corner windows shows most 2nd-edition plates print **no km grid
inside the map** near the corners, only grade ticks and crosses (every 0.1 grade, about 10 km) and, on some plates,
km values at the corners. The 600 px corner windows are too small for a 10 km ruler. A ruler for these sheets needs
the border ticks along whole edges (`tick_edges_561.py` method, which read 167 of 348 sheets) or new edge strips.
`scripts/placement/grid_ruler_561.py`; output `grid-ruler-561.json`. Flagger not rerun yet.

### Margin witness: printed sheet number -> cell (rule, 11 Dec, written before any number is read)
Tuệ's idea: the margin prints the sheet number ("Carte de l'Indochine F^lle N° 159 W"), the assembly diagram, the
edition and the lineage. Test whether the printed number alone finds the misfiled sheets.
- **Read**: local PP-OCRv5 on the top-right margin (no paid model). Parse `N° <digits>[b] [W|E]`. A sheet whose number
  cannot be parsed gives no verdict (reported as coverage).
- **Scheme**: learned from the sheets *not* among the 7 moved ones: number + half -> cell (x_left, y_bottom). Each
  sheet is checked leave-one-out: its cell is predicted from the other sheets with the same number (W = E - 37.5 km)
  or, if none, from a row/column model fitted on the rest.
- **Verdict per sheet**: "agrees" (predicted cell = catalogue cell), "disagrees" (flag; candidate cell reported), or
  "no verdict".
- **Bars**: (1) all 7 moved sheets disagree and the predicted cell equals the printed-corner cell; (2) false alarms
  (disagree on a sheet whose catalogue cell is right) <= 2% of the read sheets, with exact bound; (3) report coverage.
- Development run: the 7 are known. Not a test of the reader's error rate on new series.
Note (11 Dec): the number parser was loosened on the first 20 margins (OCR look-alikes: I/1, O/0, `?`, `:`, `•`, `=`
for °), which include the 7 moved sheets. So read coverage on those 7 is not a fair test; the cell verdicts are.
Scout cards (`scout_card_561.py`) read the whole margin: number, half, bis, edition, lineage (survey kind, scale,
years, update year, missions), projection note, triage category. Fields are drafts until a blind sample is checked.

## Result, margin witness run 1 (11 Dec; 347 margins, 3,313 tile-host requests; scored once): FAILS both bars
- Read: number parsed on 329 of 347 (18 not parsed); verdict on 321.
- Bar 1 (all 7 moved sheets found, right cell): **3 of 7** (Khong (W), Ban Khana (W), Ya Li (E): flagged, predicted cell =
  printed-corner cell). Kralanh (W), (E) "agree" with the wrong catalogue cell; Banteai Srei (W), (E) (159b) no verdict.
- Bar 2 (false alarms <= 2%): **19 of 316 (6.0%, bound 8.7%)**.
Causes, read after scoring: (a) OCR drops a leading digit (Bô Kham and Battambang (W) read "9", Pailin (W) and Prek
Preas (W) "1", Ha-Lang (W) "10"); (b) the half is often not parsed (Cam Ranh, Ban Don, Nam Dinh (E) read with no W/E,
then paired with their own other half); (c) the "75 km per number" row model is wrong in places (Kralanh, Savannakhet,
Keng Kabao, Kas Moul). The printed number is the right witness; this reader and this scheme are not yet good enough.
Fixes to try (development): read the number twice (title line and the hatched centre box of the diagram) and accept only
when both agree; take the half from the "Ouest"/"Est" line under the title; replace the row model by the printed
neighbour numbers in the diagram (a lookup, no extrapolation).

### Margin witness run 2 (development; defined before running)
- Own number: the title-line read and the centre box of the diagram must agree; otherwise no verdict.
- Half: the "Ouest" / "Est" word under the title; no such word = whole sheet (half None).
- Cell: each diagram box is one half-sheet column (37.5 km) and one row (50 km). Every box whose number (and, where
  read, half) matches a trusted sheet votes for this sheet's cell = that sheet's cell minus the box offset. Accept the
  most common vote if at least 2 boxes give it and they are at least 2/3 of all votes; otherwise no verdict.
- Same bars as run 1. Still development (the 7 are known; the reader was tuned on 20 margins that include them).

## Result, margin witness run 2 (development, 11 Dec)
- Run 2 as defined (`margin_cell2_561.py`, diagram read from the 2400 px margins): verdict on 44 of 347 only;
  **0 false alarms of 43** (bound 6.7%); of the 7 moved sheets, Khong (W) found with the right cell, 6 no verdict.
  Cause: the diagram's digits are ~8 px tall in the 2400 px margins; enlarging does not recover them.
- Full-resolution diagram crops (`diagram_fetch_561.py`, 77 tile-host requests for 20 sheets) are clearly legible by eye.
  Local PaddleOCR on them: whole-crop reading runs digits together across box borders; box-by-box reading
  (`diagram_cells_561.py`) reads most neighbour boxes but drops digits ("15" for 151), misses the hatched centre box,
  rarely reads W/E, and finds no 3x3 grid on 3 of 20 (whole-sheet diagrams have merged boxes).
- So the general OCR model is the limit, not the witness. Next options: a small constrained reader for the diagram
  (vocabulary = the series' sheet numbers, as the tick reader), or neighbour consistency as a check on the title read.

### Diagram reader (rule, 11 Dec, before training; Tuệ: "ok" to option 1)
- **Data**: full-resolution diagram crops of all sheets (tile host). Boxes cut by the ruled-line finder.
- **Test set, fixed now**: 40 sheets drawn at random (seed 1211) from those with a full-resolution diagram, held out
  of all training. Answer key: Claude reads each box of those 40 diagrams by eye (number, b, W/E, or empty) before the
  reader is trained, and the key is committed before the reader is scored. Not blind to the series, blind to the reader.
- **Training labels** (no person): for every other sheet, the box at offset (dc, dr) should show the sheet whose
  catalogue cell lies 37.5*dc km east and 50*dr km south of this one; its label is that sheet's title-line number and
  its Ouest/Est half. Moved sheets use their printed-corner cell. Noisy by design; boxes whose expected sheet is
  missing or unread are left out.
- **Reader**: small local CNN/CRNN; output restricted to the series' sheet numbers (+ b) and W/E/none; abstains below
  a confidence set on a validation split of the training sheets.
- **Bars on the 40 test sheets**: (1) wrong accepted box reads <= 2% (exact 95% bound reported); (2) at least 80% of
  boxes read; (3) centre box: right or abstained on every sheet. Scored once.

### Diagram reader, amendment (11 Dec, after the key was committed, before any reader ran on the test 40)
Reading the key showed that a regular diagram is set by four numbers: own number n, half h, and the row steps a (up)
and b (down): middle row (n-1)E nW nE for a W sheet, nW nE (n+1)W for an E sheet; the rows above and below repeat the
pattern with n-a and n+b. First reader to score, **no training**: OCR each found box (local PaddleOCR), then fit
(n, h, a, b) over n from any read, h in {W, E}, a and b in 5..14, maximising boxes whose read number equals the
expected one; boxes whose read is a dropped-digit form of the expected number count as neither. Accept the fit if at
least 4 boxes agree, at most 1 box contradicts, and no other fit scores as high; then label every regular box (one cell
wide) from the fit; abstain on boxes that are not one cell wide and on every box when the fit is not accepted.
Scored once on the 40 against the key with the bars above. The trained reader is built only if this fails.
Development change before scoring (20 tuning sheets only): the title-line number and the Ouest/Est word each add one
vote; a fit needs at least 5 votes (with 4, two of the 20 fitted wrongly: Mu Gia (E), Banteai Srei (E) "159b").
With 5: 8 of 20 fitted, all right.

## Result, diagram reader on the 40 test sheets (scored once, 11 Dec): bar 3 passes, bars 1 and 2 fail
- Own box (number + half): **right on 26 of 40, abstained on 14, wrong on 0** (bar 3 pass).
- All boxes: 200 accepted of 345 non-empty key boxes (**coverage 58%**, bar 80%: FAIL); **2 wrong** (bound 3.1%, bar 2%:
  FAIL), both on Muong Song Khone (W): whole-sheet boxes 116 and 121 labelled "116E", "121E" (number right, half wrong:
  the fit assumes every one-cell box is a half sheet).
- On all 347 (development use of the fitted numbers): 205 fitted. Using "same printed number -> same cell" found Ya Li (E)
  (right cell) but gave 9 false alarms, e.g. Pailin (E) and Sông Cau (W) both fitted "174": **the numbers are not unique
  without the "b"**. The western (Cambodia) column is numbered with a "b" (150b, 158b, 159b in the Kralanh and Banteai
  Srei diagrams); the reader drops the "b", so a Cambodian "158b" and An Khê "158" collide. The sheet key must be number
  + b + half, and the reader must read the "b".

### Diagram reader step 1: the "b" and whole sheets (development, 11 Dec)
The 40-sheet test is spent; this is development. A fresh test set is drawn only after the reader is frozen.
- **Half letter:** a nearest-class-mean classifier on the bottom-line glyph (20x20 px + aspect), trained on 1,276 boxes
  whose half the structure fit gives (40 test sheets left out). On the eye-read key of the 40: 88% per box; with
  margin >= 4, 187 of 258 answered, 2 wrong. Per sheet the half is a vote over the boxes.
- **Whole sheet:** a box whose glyphs sit on one line (no half letter) is a whole sheet.
- **b:** the title line reads "b" on 9 sheets, all western Cambodia (150b, 151b E, 158b E, 159b W/E, 166b, 167b W/E,
  174b). In the diagram the "b" is a small raised letter after the number, and it marks a whole column; it is voted
  per column (diagram_glyphs.py).
- Sheet key from here on: number + b + half (or whole).

## Result, misfiling check dev run 3 (11 Dec; development, `margin_cell3_561.py`)
- Keys (number + b + half) for 205 sheets; verdict on 183.
- Moved sheets with a key: Khong (W), Kralanh (W), Ya Li (E): **all 3 flagged, each with the right cell**.
- False alarms: 1 of 180, Tourane (W): the box finder took the wrong box as its own (rows one off), so the fit read
  137 W for 132 W. **Rule added after seeing it:** abstain when the title number and the diagram's own number disagree.
  Applied to the same output it drops Tourane (W) and Prek Preas (W) (title misread "1"): **0 false alarms of 178**.
  This rule was fitted on this run, so it needs a fresh test.
- Still missing: 4 of the 7 moved sheets get no key (Ban Khana (W), Kralanh (E), Banteai Srei (W) and (E)): the fit
  abstains on them (few readable boxes, bis numbering). Coverage, not correctness, is now the gap.

## Result, misfiling check dev run 4 (11 Dec; development): coverage fixes in the b area
Changes: (1) the fit knows b pairs (a row runs n W, n E, nb W, nb E, n+1 W), so the neighbour of a b sheet can carry the
same number; "b" columns also exist in the north (40b next to Mon-Cay); (2) empty boxes are never labelled (a box needs a
digit-like read); (3) merged boxes whose read holds two numbers are cut into unit cells and read again (34 boxes).
- Keys for 213 sheets (205 before); verdict on 176 (title-agreement rule now applied).
- **Moved sheets found in the right cell: 4 of 7** (Khong (W), Kralanh (W), Ya Li (E), Banteai Srei (W)).
  Banteai Srei (E) has a key but only one neighbour vote (pointing to its right cell), so no verdict.
  Kralanh (E) (left column found as one tall box) and Ban Khana (W) (bold typeface the OCR misreads) get no key.
- **False alarms: 0 of 172.**

### Flagger run 2 (rule, 11 Dec, written before running; development on the 2nd edition)
Stop signals (any one sends the sheet to a person):
- **S3** corner finder declined a corner (as run 1).
- **S6** frame size from the sheet's own km grid off by more than 0.2 km (only where measured; amendment 3).
- **S7** catalogue mismatch: the misfiling check (`margin_cell3_561.py`, run 4 output) gives a verdict and it differs
  from the catalogue cell.
- **S8** scan cut: a refined corner lies within 40 px of the image edge (image sizes from publish-561-sizes.json).
- **S9** whole sheet from the margin: the diagram's own box holds one line only (no half letter), and the title line
  gives a number but no half.
Warning, not a stop: **S5** relief disagrees (as run 1). Dropped: S1 frame size by px, S2 skew (amendment 3).
Labels and bars as run 1: catch every labelled sheet; false flags <= 10% of unlabelled sheets; no unflagged sheet more
than 50 m from its published position (also report 50-100 m). Bars and labels are unchanged; the signals were built
while looking at these sheets, so this is development, not a test.

## Result, flagger run 2 (11 Dec, run once; development): bar 2 passes, bars 1 and 3 FAIL
- Flagged 6 of 348. **False flags 0 of 305** (bound 1.0%): bar 2 pass.
- **Caught 6 of 42 labelled sheets** (S7 catalogue 4, S3 1, S6 1): bar 1 FAIL.
- **13 unflagged sheets lie over 50 m from the published placement** (59 m to 1,179 m): bar 3 FAIL. They are corner
  errors (Ha-Lang (W), Lang Son (E), Sam-Neua (E), Svay-Rieng (E), Phu Diên Châu (E), Savannakhet), small or skewed
  scans (Kompong-Cham (W) 1,179 m, Phsar Oudong (E) 954 m, (W) 817 m) and Paksane (W), Pa-Kha (E)/(W), Thanh-Ba (W).
- Why: run 1 caught these through S1/S2 (frame size and skew in pixels), dropped in amendment 3 for their false flags.
  Their replacement, the km ruler, measures almost no sheet. **S8 scan cut** fired on none: the SCAN_SIZE sheets are
  not cut, they are scans at another resolution (e.g. Tang Phloch (E) 2,986 x 4,405 px). **S9 whole sheet** fired on
  none: the title gives no half on Keng Kabao, Savannakhet, Tourakom (W), but the hatching in the own box defeats the
  one-line test.
- Label note: 21 of the 42 labels are sheets a person listed whose automatic placement is within 50 m of the published
  one (e.g. most SCAN_SIZE sheets). Missing them costs nothing on the ground; bar 3 is the bar that measures harm.

### Amendment 5 (11 Dec, Tuệ's "ok"; written after run 2, so the frozen 1st-edition test is the real check)
Bar 1 is redefined by harm: **catch every sheet whose automatic placement would be wrong** = the 7 misfiled sheets plus
the sheets whose automatic placement lies more than 50 m from the published one (14 on the 2nd edition; 21 in all).
The hand lists (SCAN_SIZE, PRINTED_X, CORNER_ERROR, ON_FRAME) are reported, no longer a bar. Bars 2 (false flags <= 10%
of the other sheets) and 3 (no unflagged sheet over 50 m) stay. Next signal: frame size from the border ticks.

### Step 3, frame-size signals (11 Dec, development; nothing frozen)
- **Border-tick ruler** (`scripts/placement/tick_ruler_561.py`, automatic corners only): on clean plates it finds the
  0.1-grade ticks (Cheo Reo (E), Plei Ku (W): 3-4 ticks, spacing about 1,150 px, width/spacing 3.84-3.88), but it finds
  none on the half-resolution scans (ticks under 1 px wide) or on Cam Pha, and the spacing varies by about 0.5% along an
  edge. Not usable as a 0.5% frame test yet. 6 sheets fetched, about 12 new tile requests (the rest cached).
- **Frame shape** (height / width from the automatic corners; scan resolution cancels): over 1% off catches 7 of the 21
  harm sheets (Phu Diên Châu (E), Savannakhet, Svay-Rieng (E), Ha-Lang (W), Sam-Neua (E), Cam Pha ouest (W),
  Kompong-Cham (W)) and flags 25 others, mostly long or whole sheets that the automatic rule already places right.
- The remaining harm sheets have a normal frame shape: Phsar Oudong (E) 954 m, (W) 817 m, Paksane (W) 357 m, Lang Son
  (E), Thanh-Ba (W), Pa-Kha (E)/(W). Same cell as published; only the automatic corners differ from the hand corners, by
  a consistent shift. A frame-size test cannot see them; they need a check of where each corner sits.

### Second corner finder as a flag (rule, 11 Dec, before running; Tuệ's "ok")
MapEdge (the benchmark setup, our settings, `settings-561.json`) runs on the 7 harm sheets with a normal frame shape
(Phsar Oudong (E)/(W), Paksane (W), Lang Son (E), Thanh-Ba (W), Pa-Kha (E)/(W)) and 20 normal sheets drawn with seed
1112 from the sheets with no label (`work/placement/mapedge-flag-sample.json`). Signal: where MapEdge returns four
corners and its own checks pass, flag the sheet if any MapEdge corner lies more than 12 px (scaled by scan width / 4,400)
from our automatic corner. Where MapEdge declines or its checks fail, no verdict (reported separately).
Pass: at least 5 of the 7 flagged, at most 2 of the 20 flagged. Kill: fewer than 4 of 7, or more than 4 of 20.

### MapEdge as a second corner finder: result (11 Dec, scored once by the rule in d99855ef)
- **KILL.** Shifted sheets flagged: **0 of 7** (kill bar: fewer than 4). MapEdge returned no corners on all 7 (no errors; it declined).
- Normal sheets: 9 of 20 got corners; 3 passed MapEdge's checks (Poste Deshayes (W), Bô Kham (E), Ban Phone (W)); all three agree with our corners within 4.1 px, so **0 of 20 flagged**. The 6 with failed checks give no verdict (Tri Binh (W) SE/SW 191 px, Pak-Seng (W) SW 590 px, Són-La (E) NW 130 px were all caught by MapEdge's own checks).
- Reading: MapEdge declines exactly where our finder is wrong, so it cannot disagree there. Its decline is itself a weak signal (7 of 7 shifted declined, but so did 11 of 20 normal), too unspecific to flag on.
- fail_size assumes 300 dpi full sheets; no scored sheet depended on it.
- Machine time: about 75 min, no cost; images via fetch_crop (R2 first).

### The 7 "shifted" sheets looked at (11 Dec, development)
- Not whole-frame shifts: on 6 of 7, one to three corners sit on a wrong line (published minus automatic: Phsar Oudong (E)/(W) about 52 px on 2-3 corners; Paksane (W) 57 px on SW; Pa-Kha (E)/(W) 14-18 px on NE; Thanh-Ba (W) 17 px on SW). Lang Son (E): three corners about 175 px off together.
- New signal S10, opposite sides: max of |top-bottom|, |left-right|, |diag1-diag2| over their mean, from automatic corners only (no fetch). Across 348 sheets: median 0.14%, p90 0.27%.
- Looked at with the labels in view, so the cut is development: at > 0.45%, 11 sheets flag, 8 of them harm sheets (Phsar Oudong (E)/(W), Paksane (W), Pa-Kha (E)/(W), Kompong-Cham (W), Ha-Lang (W), Kralanh (W)), 3 not (Bi-Nhi (W), Thât Khê (E), Ban Mé Thuot (E)). Misses Lang Son (E) (0.35%, three corners slipped together) and Thanh-Ba (W) (0.27%).

### Flagger run 3 (rule, 11 Dec, written before running; development, 2nd edition)
- Signals that stop a sheet: run-2 set (S3 declined, S6 grid ruler, S7 catalogue mismatch, S8 scan cut, S9 whole sheet)
  plus **S10 opposite sides** (max of |top-bottom|, |left-right|, |diag1-diag2| over their mean > 0.45%) and **S11 frame
  shape** (height/width of the automatic corners more than 1% from the median of all 348). Both from automatic corners only.
- Bars (amendment 5): bar 1 = every harm sheet flagged (7 misfiled + sheets whose automatic placement is > 50 m from the
  published one); bar 2 = false flags <= 10% of the other sheets; bar 3 = no unflagged sheet > 50 m off.
- The S10 cut and S11 were chosen with the labels in view, so a pass here is not evidence; the frozen 1st-edition run is.
- Scored once; hand-list catches reported, not a bar.

### Flagger run 3: result (scored once, 11 Dec; development)
- 44 of 347 sheets flagged. **Bar 1 FAIL: 16 of 21 harm sheets caught.** Missed: 3 misfiled (Ban Khana (W), Banteai Srei (E),
  Kralanh (E)) and 2 corner faults (Lang Son (E) 189 m, Thanh-Ba (W) 113 m).
- **Bar 2 pass: 28 false flags of 326 (8.6%, bound 11.6%)**; 25 of the 28 from S11 frame shape (mostly long or whole
  sheets the automatic rule places right), 3 from S10.
- **Bar 3 FAIL**: Lang Son (E) and Thanh-Ba (W) unflagged and over 50 m. The 3 missed misfiled sheets would be published
  37.5-75 km off.
- Catches by signal: S10 7, S11 7 (5 alone), S7 4, S6 1 (overlaps). Hand lists caught 26 of 42 (reported only).

### Working rule (Tuệ, 11 Dec): run without asking unless a stop applies
Stops: money; anything leaving the machine; fetch > ~2,000 requests or > 1 GB; needs Tuệ's eyes or clicks; changing a bar
after results; deleting. Everything else in the plan's order goes ahead, rule-before-data, with a short note at milestones.

### S12 printed ticks vs catalogue (rule, 11 Dec, before computing; development)
The tick reader (v3, tick-v3-all) tests each printed 0.1-grade tick against the value the catalogue cell predicts. On a
misfiled sheet the shifted axis should fail. **S12 fires when one axis has >= 3 tested ticks and 0 accepted while the
other axis has >= 1 accepted** (so wholly unreadable sheets do not fire). Caveat: I saw that Khong (W) longitude is 0 of 4
before writing this. Added to run-3 signals as flagger run 4; same bars.

### Flagger run 4 (run 3 + S12): result (scored once, 11 Dec; development)
- **Bar 1: 20 of 21 harm sheets caught (FAIL by one: Kralanh (E), misfiled).** S12 fires on 15 sheets, 8 of them harm:
  Ban Khana (W), Banteai Srei (E)/(W), Khong (W), Kralanh (W), Svay-Rieng (E), and the two corner faults Lang Son (E) and
  Thanh-Ba (W) (their ticks no longer line up).
- **Bar 3 pass**: no unflagged sheet over 50 m.
- **Bar 2 FAIL by a hair: 35 false flags of 326 (10.7%, bound 14%)**; 24 from S11 frame shape alone, 7 new from S12.
- Tried: using the diagram's own-box size as the expected frame shape. Dropped: whole sheets (Tourakom, Keng Kabao) measure
  1x1 there, so it cannot tell long sheets apart. S11 has no clean cut (harm 3-19%, false 1-50%).

### Frozen test: planted faults (rule, 11 Dec, written before computing)
Scoping: the 1st edition cannot host this flagger (its finder never returns 4 corners, so S10/S11 cannot run; its tick
reader was closed for coverage). The 12 draft 2nd-edition sheets are all odd and lack margins and ticks. So the flagger
is **frozen as run 4 (`flag4_561.py`, commit 75068fbb)** and tested on planted faults in the 326 sheets that are not harm
sheets. Every signal stays as run 4; nothing is tuned after this line.
- **P1 misfiled by one cell**, four plants per sheet: catalogue moved one column east, one west (longitude shift = 37.5 km
  in grades at the sheet's latitude, rounded to 0.1), one row north, one south (0.5 grade). Caught if any run-4 signal
  fires on the sheet: its existing signals, S7 (fires whenever the sheet has a diagram verdict, since the predicted cell no
  longer equals the moved catalogue), or S12 computed offline from the cached v3 entries at the shifted targets
  (`accept_v2`, as `sheet_gate.py`). **Bar: at least 90% of plants caught; report the one-sided 95% bound on misses.**
- **P2 corner slip**: one corner moved outward along its diagonal by 15, 30 and 50 px (each corner in turn); caught by S10
  or S11 on the moved corners, or an existing signal. S12 cannot be recomputed for slips (crops would move), so this
  understates the flagger. **Bar at 50 px: at least 90% caught.** 15 and 30 px reported only.
- False flags are not re-measured here (unchanged from run 4: 10.7%).

### Frozen test: planted faults, result (run once, 11 Dec, after rule commit bad79c91)
- 327 non-harm sheets (one more than 326 in run 4: a duplicate sheet name counted once there).
- **P1 misfiled by one cell: 1,248 of 1,308 plants caught (95.4%; miss bound 5.7%). PASS.** By signal: S12 1,180, S7 660,
  existing flags 140. Misses fall on 20 sheets (no readable ticks on the moved axis and no diagram verdict).
- **P2 corner slip: 50 px 100% (PASS); 30 px 72%; 15 px 14%.** S12 is not counted for slips, so these understate the flagger.
- Limits: plants move the catalogue cell but not the tick crops, so S12 sees a cleaner case than a real misfile (where crops
  also sit elsewhere). Slips are outward along the diagonal only. False flags stay at run 4's 10.7% (bar 2 fails).

### S11b frame shape vs the catalogue's recorded size (rule, 11 Dec, before computing; development)
S11 compares each frame's height/width with the median sheet, so long and whole sheets fire although the automatic rule
places them right. S11b compares the measured height/width (automatic corners, px) with the catalogue record's own
height/width in km (`frame_km` of the trial row), scaled by the median px-per-km ratio of standard sheets; fires above 1%.
A disagreement only flags; the catalogue still never places. Flagger run 5 = run 4 with S11b in place of S11. Same bars.
The frozen planted-fault result stays tied to run 4.
Run 5 is then put through the same planted-fault test (same rule, same plants; `plant_test5_561.py`), written before running.

### Flagger run 5: result (scored once, 11 Dec; development) and its planted-fault test
- **Run 5 (S11b in place of S11): 20 of 21 harm caught (only Kralanh (E) missed), bar 3 pass, false flags 13 of 326
  (4.0%, bound 6.3%), bar 2 PASS.** Fails bar 1 by Kralanh (E) alone. S11b fires on 10 sheets.
- **Planted faults on run 5:** misfiles 1,240 of 1,308 caught (94.8%, miss bound 6.3%), PASS; corner slips 50 px 99.9%
  (PASS), 30 px 69%, 15 px 8%. Slightly fewer catches than run 4, because fewer sheets carry false flags.

### Flagger run 6 (11 Dec; development, tuned to one sheet: disclosed)
Kralanh (E) fails both of its 2 tested longitude ticks, below S12's minimum of 3. Measured before adopting: minimum 3 ->
20 of 21 harm, 13 false; **minimum 2 -> 21 of 21, 13 false**; minimum 1 -> 21, 15. Run 6 = run 5 with S12 minimum 2. This
was chosen to catch the one remaining sheet, so it is overfit by construction; only a fresh series can test it. Run 6 then
faces the same planted-fault test (`plant_test6_561.py`).
**Run 6 result:** 21 of 21 harm caught (bar 1 pass), 13 of 326 false flags (4.0%, bound 6.3%; bar 2 pass), none unflagged
over 50 m (bar 3 pass). All three bars pass on the development set. Planted faults: misfiles 1,272 of 1,308 (97.2%, miss
bound 3.6%); corner slips 50 px 99.9%, 30 px 69%, 15 px 8%. Remaining blind spots: 36 planted misfiles on sheets with no
readable ticks and no diagram verdict; corner slips under about 30 px.

### Fresh check on the 12 draft sheets (11 Dec): trivial pass, little evidence
All 12 are refused before corners are found: the automatic stage rejects their catalogue span ("abnormal span", e.g.
0.516 x 0.503 grades). So the frozen flagger routes 12 of 12 to a person by S3 alone, without fetching anything. This
shows the chain does not silently place an odd catalogue entry; it says nothing about S7-S12. A real fresh test needs a
series the signals were not tuned on.

### Fresh test on the 1:25k Tonkin series (rule, 11 Dec, written before computing)
Scope: only the corner checks port. The 1:25k has no diagram reads (S7) and no tick reader (S12); its catalogue cell is
not used (each sheet is placed from its printed corner values). Material: the 16 sheets of the 8 Dec blind test, with
automatic corner proposals (`corner-proposals-v3.json`, window offsets in `corner-windows.json`) and corners checked by
Tuệ (`frames-checked.json`, the truth), and printed values (grades) per sheet.
- **Harm sheet:** any automatic corner missing or more than 12 px (about 50 m at 4.25 m/px) from the checked corner.
- **Signals, frozen from run 6, no 1:25k tuning:** S3 (a corner missing), S10 opposite sides > 0.45%, S11b measured
  height/width vs the printed values' height/width in km (scale k = median over the 16 sheets) > 1%.
- **Bars as before:** every harm sheet flagged; false flags <= 10% of the others (with so few sheets, report counts);
  no unflagged sheet with a corner > 12 px off. One run; script `scripts/placement/flag25k.py`.

### Fresh 1:25k test: result (run once, 11 Dec)
(Code fix after the first run crashed, before any result: sheets with an unread printed value get no S11b verdict.)
- **Every one of the 16 sheets is a harm sheet**: the automatic finder missed a corner on 10 and was more than 12 px off
  on the other 6 (13.5 to 299 px). **All 16 flagged** (S3 on 10; S10 and S11b together on 6, including the small single-
  corner faults Hoai Duc Phu (E) 13.5 px and Phu Tu Son (E) 14 px, at 0.66% and 0.61% opposite sides).
- **No false-flag measure possible**: there is no correctly placed sheet. S11b's scale k came from bad sheets only.
- Reading: on a fresh series the flagger did not let a bad automatic frame through, but the test cannot show whether it
  would also leave good sheets alone. The 1:25k corner finder is the weak part there, not the flagger.

### Fresh false-flag test on L7014 (rule, 11 Dec, written before computing)
The 38 fresh L7014 sheets with a valid GeoPDF answer key (benchmark v0, D1), whole-edge finder corners
(`finder-edge.json`). Harm = a corner missing or more than 50 m from the answer key (the benchmark's bar). Signals frozen
from run 6: S3, S10 > 0.45%, S11b with the recorded size = the nominal 15' x 15' quad (height/width = 1/cos(latitude);
latitude from the key's centre, which only sets the cosine), k = median over the 38. Report false flags among the
non-harm sheets with an exact 95% bound, and catches if any harm exists. Different maker (US Army), so this tests the
corner checks only. One run; `scripts/placement/flag_l7014.py`.

### Fresh L7014 false-flag test: result (run once, 11 Dec)
(Fix before the first run: latitude taken from the key's XMP corners, as the rule says "key's centre".)
- 38 sheets, **0 harm** (every corner within 50 m), **0 false flags (exact 95% bound 7.6%)**. Largest opposite-sides
  value 0.29% (cut 0.45%); largest shape deviation 0.48% (cut 1%).
- With the 1:25k result: on two fresh series the frozen corner checks flagged every bad frame (16 of 16) and no good
  frame (0 of 38). Small samples, corner checks only; the misfiling checks (S7, S12) have no fresh test yet.

### First edition as a fresh test of the misfiling checks: not possible (11 Dec, 16 tile requests)
Two 1st-edition top margins looked at (My-Tho (W), Kralanh (W)): **no 3x3 assembly diagram**, only a sources box ("a/b"
survey parts) and the title; the frame corner prints its km values (e.g. "300 K", "550 K") and grade values. So S7 does
not port, and S12's tick reader was closed for this edition. The 1st edition's own witness is the printed corner values,
which already found and moved its misfiled sheets (place-61-325.md; blind gate km-read-blind-325.md). A fresh test of
S7/S12 as built needs another series that prints the same diagram and ticks, e.g. other 2nd-edition-style French series.

### Tuning without overfitting (rule, 12 Dec, written before computing; Tuệ: "fine tune and not overfitting")
Why: run 6's cut-offs (S10 0.45%, S11b 1%, S12 min 2 ticks) were picked while looking at all 2nd-edition sheets, so
21 of 21 and 4.0% are in-sample. This measures how optimistic that is, and sets the procedure for all later tuning.
- **Procedure (nested cross-validation).** 5 folds over the 2nd-edition sheets, stratified so the 21 harm sheets spread
  evenly; repeated with 20 seeds (20261212 + i). In each training part, pick the cut-offs from a fixed grid by a fixed
  rule; score them once on the held-out fold. The S11b scale k is also computed from the training part only.
- **Grid:** S10 cut 0.30-0.80% in steps of 0.05; S11b cut 0.50, 0.75, 1.00, 1.25, 1.50, 2.00%; S12 minimum 1, 2, 3.
- **Selection rule:** most harm sheets caught on the training part, subject to false flags <= 5% there; ties go to fewer
  false flags, then to larger cut-offs (fewer flags).
- **Report:** pooled held-out catch rate of harm sheets and false-flag rate, with intervals over seeds and exact bounds,
  next to the in-sample 21/21 and 4.0%; how often each cut-off was chosen.
- **What it cannot fix:** which signals exist, and the diagram reader (S7), were designed on these sheets. CV corrects
  for threshold tuning only. The fresh-series test stays the real check.
- **Standing rule for later tuning:** no cut-off is chosen on the sheets it is scored on. Tune by CV or on a split;
  freeze; then one scored run on held-out or fresh data.
- **Kill / meaning:** if the held-out catch rate falls below 18 of 21 equivalent (86%) or held-out false flags exceed 10%,
  run 6's numbers are reported as overfit and the cut-offs are replaced by the most often chosen CV values.

### Tuning without overfitting: result (scored once, 12 Dec; `scripts/placement/flag_cv_561.py` -> `flag-cv-561.json`)
- In-sample run 6 reproduced: 21 of 21 harm, 13 false flags (of 327 sheets by id).
- **Held out (5-fold, 20 seeds): 19 of 21 harm caught (range 18-19; 90%), false flags 12 of 327 (3.7%, upper 5.9%).**
  Verdict by the rule: run 6 holds (catch >= 86%, false <= 10%), but its 21 of 21 is optimistic by about 2 sheets.
- Missed when held out: **Kralanh (E) 20 of 20** (misfiled 75 km; caught in-sample only by S12 min 2, chosen to catch it),
  **Pa-Kha (W) 20 of 20** (115 m; opposite sides 0.46%, just over the 0.45% cut set while looking at it), Pa-Kha (E)
  7 of 20 (87 m). Exactly the two cut-offs picked by eye: CV confirms they were fitted to those sheets.
- Chosen cut-offs: S10 0.45% (most often), S12 min 2 (62+11+7 of 100) or 3; **S11b at 2.0%, the top of the grid, in
  every fold**: the shape check is wanted only for gross frame errors; the 1% cut was looser than needed.
- Next by the standing rule: freeze the CV choice (S10 0.45%, S11b 2.0%, S12 min 2) as run 7; no more tuning on
  2nd-edition labels; the misfile gap (Kralanh (E)-type: a misfile with only 2 readable ticks) needs a new witness,
  tested on plants or a fresh series, not a lower cut.

### S13 name witness (rule, 12 Dec, written before fetching the gazetteer or computing)
Idea: the catalogue's sheet title names a place. If no place of that name lies in or near the catalogue cell, the cell
is suspect. Independent of ticks (S12) and diagram (S7); the catalogue never places a sheet, it is only checked.
- **Gazetteer:** GeoNames country dumps VN, LA, KH, TH (download.geonames.org/export/dump, CC BY 4.0; local copy only).
- **Match:** title without "(W)/(E)", brackets and accents, lower case, spaces/hyphens/apostrophes removed; equal to a
  GeoNames name, asciiname or alternate name normalised the same way. No fuzzy matching.
- **Verdict:** no match anywhere -> abstain. A match within the catalogue cell grown by 5 km -> agree. Matches only
  outside -> **flag**.
- **Tests, each scored once:**
  1. 2nd edition (development data, but this signal was not tuned on it): catch of the 7 misfiled sheets; false flags
     among the others; coverage.
  2. **1st edition, fresh** (catalogue cells = CartoMundi boxes in `grid-325/halves.geojson`; misfiled = the 4 of
     Table 3): catch of the 4; false flags among the rest.
  3. Planted: each 2nd-edition sheet's catalogue cell moved +-1 column and +-1 row; share flagged.
- **Bars (fresh 1st-edition test):** pass if it flags >= 3 of the 4 misfiled sheets that get a verdict, and false flags
  <= 5% of sheets with a verdict. Kill if false flags > 10% or it flags none of the 4.
- Nothing is tuned after scoring. If it passes, it joins the flagger as S13 in run 8 (frozen), for misfiles like
  Kralanh (E) that S12 and S7 miss.

### S13 name witness: result (scored once, 12 Dec; `scripts/placement/s13_names.py` -> `s13-names.json`): **KILL**
- 2nd edition (dev): misfiled flagged 6 of 6 with a verdict (Ya Li (E) no match), incl. Kralanh (E); but false flags
  115 of 316 (36%).
- **1st edition (fresh): misfiled flagged 1 of 3 with a verdict (Kralanh (W)); Phu-Diên (W) and Xieng-Khouang (W)
  "agree" (W/E halves exchanged: the name lies in the neighbouring half, within the grown cell); false flags 73 of 182
  (40%, upper 46%). Kill bar (> 10%) hit.**
- Planted moves: 79% of plants with a verdict flagged.
- Why (read after scoring, not acted on): a title names a place that is often in the other half of the sheet (Hanoi (E),
  Hai Phong (E)), at the edge, or a common name with no entry near the sheet; GeoNames coordinates for French-era
  names are rough. A whole-sheet version would need a new fresh test set; both editions are now used. Not pursued.
- Kralanh (E)-type misfiles therefore stay a known gap of the flagger (held-out catch 19 of 21).

### Packaged run, 2nd edition (12 Dec; `vma-place run-561` + gate `route-561`): **pass**
- `vma-place run-561 runs/indochine-100k/2026-12-12-route561` runs the flag stage (frozen run 7) and the place stage
  (automatic chain) from cached inputs, writes `routing.json` and a run record with input hashes.
- Gate route-561: **314 sheets placed, 33 routed to a person** (347 names; one name is shared by two ids); placed
  sheets all within 50 m of the published position (a); all 7 misfiled routed (b); no placed blind sheet changed by
  more than 5 m (d); `vma-place verify` reproduces it (e).
- In-sample: this checks the packaging. The routing's honest accuracy is the held-out CV figure (19 of 21).
- Not yet in the package: the corner finder and tick reader run live (they are read from cache), the 1st edition, and
  any writer to the site.
