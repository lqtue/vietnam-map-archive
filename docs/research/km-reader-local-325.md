# Local reader for the printed corner km, 1st edition (rule, 12 Dec 2026, written before any local read)

**Question.** Can a free local reader replace Claude's reading of the printed kilometre values at the frame corners
of the 1st edition, with no more wrong accepts? **Bet.** 2 (measured gates). **Why:** the 1st-edition cells rest on
Claude's reads (not local, not free); a new French series needs a local reader.

## Reader (hypothesis test, as the tick reader v3)
- Local OCR (PaddleOCR PP-OCRv5 mobile det + rec, CPU) on the corner crop at 0 and 90 degrees (the x value is printed
  vertically). Numbers are taken from the recognised text (digits, optional ",5" / ".5", optional "K").
- Candidates per axis: the expected absolute km of the corner for the given cell, and the values of the cells up to
  two steps away (x +-37.5, +-75; y +-50, +-100).
- **Per axis:** answer a value only if exactly one candidate occurs among the numbers read; otherwise decline.
- **Per corner:** "agree" if the expected value is answered on both axes; "disagree" if any axis answers another
  candidate; "decline" otherwise.

## Data
- **Development (tuning allowed):** the cached 1st-edition corner crops `offgrid-325/printkm/*.jpg` (about 200 crops,
  ~100 sheets), expected values from `offgrid-325/placed-cells.json`; Claude's readings agree with these cells except
  the known moved sheets. Only parsing, rotation and crop handling may be tuned here.
- **Test (never looked at by the reader before scoring; score once):** the 44 crops of `km-read-blind-325`
  (40 random corners + 4 crops with an edited digit), against Tuệ's blind typed values (`answers.json`).
  Planted: for each of the 40 sample crops, ask again with the expected value of a neighbouring cell (x +37.5 or
  y +50 at random, seed 20261212): the reader must not answer "agree".

## Bars (test)
- **Wrong accepts:** answers that contradict Tuệ's typed value (on either axis), plus "agree" on a planted neighbour
  or an edited crop. Pass if 0 wrong accepts on the 40 sample crops (one-sided 95% bound 7.2%) and no plant or
  edited crop agreed.
- **Coverage:** pass if at least 70% of the 40 sample corners get a full "agree" or "disagree" answer.
- Claude's reading on the same 40: 1 disagreement with Tuệ, where the print showed Claude was right.
- If it passes: it replaces Claude in the 1st-edition run (cell = at least 2 corners agreeing, none disagreeing).
  If coverage fails but wrong accepts pass: it is used where it answers, and the rest go to a person.

## Development result and freeze (12 Dec, before the test is read)
Settings frozen: PaddleOCR PP-OCRv5 **server** det + rec, crop x3 (Lanczos), autocontrast + sharpen, read at 0/90/270
degrees; only tokens printed as "<n> K" count (variants: lost decimal comma, one stray leading digit on 4-digit tokens);
a value equal to the other axis's expected value is not used for this axis. On the 192 development crops: 100 show a
"<n> K" token; on those, 73 agree, 27 decline, **0 disagree**. No test crop has been read.

## Test result (scored once, 12 Dec)
As first scored: 3 wrong accepts, 2 edited crops agreed, coverage 25 of 40: **FAIL**. Two faults in my scorer, both
fixed by the blind test's own definitions (`km-read-blind-325.md`), not by choices made after seeing the result:
- **Order:** two "wrong accepts" (Borikhane (W), Battambang (E)) are Tuệ's values typed across/up swapped. That test
  counts a swapped order as agreeing (its line 72). The reader's values match.
- **Kompong-Cham (E):** reader 550, typed 500. Tuệ's third look at the full crop in that test: the print reads 550K.
  The reader is right; it was the one disagreement Claude also had.
- **Edited crops:** my scorer asked each edited crop with the number shown on it, not the cell's true value. Asked with
  the cell's value (the point of a plant), the reader declines on all 4 and agrees on none.

**Corrected result: 1 wrong accept of 40 against the typed values (Kompong-Cham (E); bound 11.3%), 0 against the print as settled by Tuệ's third look (bound 7.2%); 0 plants agreed.
Coverage 25 of 40 (62.5%): FAIL (bar 70%).** Under the rule, the reader is used where it answers and the rest go to a
person (or keep Claude's read until a better local reader passes a fresh test). Nothing tuned after scoring.

## Reader v2 (development, 12 Dec; v1 stays as tested above)
Why v1 declines (development crops only): 92 of 192 crops show no printed value at all (one top corner of most
sheets prints nothing; no OCR can help), and 27 have the value in a form v1 missed ("112 K 500" for 112.5, a number
read without its K). v2 (`km_reader2_325.py`, same OCR cache): reads "n K 500" as n.5; if an axis has no K-marked
candidate at all, it may use a bare 2-4 digit number (not starting with 0) that is exactly one candidate.
Judged per sheet: the cell is fixed when at least one corner agrees on both axes and no corner disagrees.
- Development: 85 of 96 sheets fixed (v1: 73), 0 disagreements; planted wrong cells (6 per crop, 1,152 asks): 0 agreed.
- One fault found and fixed during development: when both printed values are equal (150 / 150), the bare fallback
  took a stray number; the fallback now runs only if no K-marked candidate was seen.
- **Not yet tested.** The 44 blind crops are spent (v1 was scored on them). v2 needs a fresh blind set.

## Fresh blind test of v2 (rule, 12 Dec, written before the draw)
**A disclosure about the v1 test above:** 29 of its 44 crops came from sheets that were also development sheets
(the same corner crops). The labels were Tuệ's blind typing and v1 was never tuned on them, but the images were not
fresh. This test fixes that.
- **Population:** the 107 live 1st-edition sheets used neither in development (`offgrid-325/printkm`) nor in the first
  blind test. **Sample:** 40, `random.Random(20261212).sample` over the sorted ids (`km_read_blind2_325.py draw`).
- **Crops:** both top corners of each sample sheet (80 crops), cut at the live corner with the same box as before
  (800 x 260/280 full-resolution px), tiles host only. Expected km from the live corner's ground position, rounded to the
  printed lattice (checked: matches all 186 ordinary development corners; false-origin sheets follow the print).
- **Repeats (in place of edited plants):** 4 crops Tuệ already typed in the first test, shuffled in, not marked. They
  measure typing consistency.
- **The page** shows only the crop; never a model value, sheet name, cell or file name. Keys: type "across up", Enter;
  `n` = no km label in the crop; `u` = can't read.
- **Score (once, after the sitting, v2 frozen at commit d9a46b49):** per sheet, v2's verdict on its two crops.
  - **Wrong accept:** v2 accepts a value on a crop that differs from Tuệ's readable typed value there (order-insensitive),
    or v2 fixes a cell that Tuệ's typed values contradict.
  - **Planted:** each sample sheet asked again with a neighbouring cell (x +-37.5 or y +-50, seed 20261213): v2 must
    not fix it.
  - **Coverage:** sheets v2 fixes, out of sheets where Tuệ typed at least one readable pair.
- **Bars:** 0 wrong accepts (one-sided 95% bound reported) and 0 planted fixes; coverage at least 70%.
  Pass: v2 replaces Claude's read on the 1st edition. Coverage fail with no wrong accepts: used where it answers.

## Fresh blind test of v2: result (scored once, 12 Dec)
Tuệ typed all 84 crops (49 values, 35 "no label"; median 2.5 s per crop). The 4 repeats match the first test exactly.
- **Coverage: 28 of 38 readable sheets fixed (73.7%): pass** (bar 70%).
- **Crop level: 0 wrong accepts in 80 crops**; 0 of 40 planted neighbour cells fixed.
- **Sheet level: 1 wrong (Ya Li), bound 15.9%: FAIL** (bar: 0). Ya Li's top-right corner agreed with the lattice cell,
  so v2 fixed the cell; its top-left prints **171 K**, not 187.5, because the frame is wider than a standard cell. v2
  declined that corner correctly, but the sheet rule ("one corner agrees, none disagrees") does not treat a K-marked
  value off the lattice as a warning. Four other off-lattice prints (Bô-Kham 171, Qui-Nhon 330, Quang Ngai 341) were
  declined and their sheets not fixed, as they should be.
- **Verdict: FAIL on wrong accepts.** The fault is the sheet rule for odd frames, not the reading. A v3 that sends a
  sheet to a person when any corner shows a K-marked value off the lattice needs another fresh test (67 unused sheets
  remain). Nothing is changed in v2 after scoring.

## Reader v3 and its fresh blind test (rule, 12 Dec, written before the draw)
v3 (`km_reader3_325.py`) = v2's reading unchanged + a sheet rule: a sheet goes to a person ("odd frame") if any corner
shows a K-marked value off the printed lattice in every reading variant (x: multiples of 37.5, or 25 more for the
+700 km false origin; y: multiples of 50). Development: 85 of 96 sheets fixed, 0 conflicts, 0 sheets flagged odd;
one development fix while building it ("512K5" = 512.5, the half printed after the K). Frozen at the commit below.
**Fresh test:** the 67 live 1st-edition sheets used in none of development, the first test or the v2 test; sample 40,
`random.Random(20261214)`; both top corners; 4 repeat crops from the v2 test (Tuệ's values known). Same page, same
scoring as the v2 test, with v3's sheet rule. Bars: 0 wrong sheets and 0 planted fixes; coverage at least 70%.
Odd-frame sheets count as "to a person": neither fixed nor wrong.

## Reader v3 fresh blind test: result (scored once, 12 Dec)
Tuệ typed all 84 crops (51 values, 33 "no label"; median 2.3 s). The 4 repeats match the v2 test exactly.
- **Coverage: 29 of 40 sheets fixed (72.5%): pass.** 0 of 40 planted neighbour cells fixed. Paksé (41 K) went to a person
  as an odd frame, as designed.
- **Wrong: 2 sheets (Cua-Sot, Haut-Donnaï), bound 20.2%: FAIL as scored.**
- **Both conflicts are on a value the two top corners share.** Cua-Sot: top-left typed 0 / 200, top-right typed
  37.5 / 300; v3 read 200 on both. Haut-Donnaï: top-left typed 550 / 150, top-right typed 350 / 225; v3 read 550.
  On a sheet the two top corners print the same up value, so in each case one of Tuệ's two typed values must be a slip,
  and the reader agrees with the other. Settling it needs Tuệ's look at those two crops (as for Kompong-Cham in the
  first test); the verdict stays FAIL until then and is not changed by this note.

### Third look (12 Dec, Tuệ, the 4 top-corner crops of the two sheets, shuffled, blind)
- **Haut-Donnaï:** top-right now typed 225 / 550 (first typing 350 / 225): the first typing was a slip; the print agrees
  with v3. Not a wrong accept.
- **Cua-Sot:** top-left typed 0 / 200 again (agrees with v3); top-right now typed "no label" (first typing 37.5 / 300).
  So no readable value contradicts v3 there and the cell v3 fixed (0 / 200) is the one the top-left prints. Open point:
  v3 accepted 37.5 / 200 on a crop Tuệ now calls unlabelled (its OCR read "37K500"); counted, not hidden.
- **Settled against the print: 0 wrong sheets in 40 (one-sided 95% bound 7.2%), 0 planted fixes, coverage 72.5%: v3
  passes both bars** with this third look, as the v1 result was settled by its third look. As first scored: FAIL.

## The same reader on a Colab GPU (12 Dec): not identical, so it is a different reader
Tuệ asked to move the reading off the laptop (about 10 s per crop on the 8 GB Mac). The frozen v3 settings (server
models, x3, contrast, 3 angles) ran on a Colab T4 with PaddlePaddle-GPU 3.3.1 / PaddleOCR 3.7.0: 396 crops in 191 s
(0.5 s each). Job script and texts in `work/indochine-100k/km-cells-325/gpu/` (local). Test of sameness, on the 160
labelled crops of the v2 and v3 tests and the 55 crops already read on the Mac:
- **Identical text on 82 of 215 crops only; crop verdict differs on 9, sheet verdict on 6.** The GPU is not a copy of
  the CPU reader, so the v3 test result does not carry over to it.
- Against Tuệ's typed values the GPU reads were not worse: no wrong accept beyond the two typing slips both readers
  share (settled by the third look); it agrees on 61 crops against the CPU's 59. These labels were already used, so
  this is development evidence, not a test.

## Fresh blind test of v3 on the GPU (rule, 12 Dec, written before the draw)
**Reader under test:** v3's rules (`km_reader3_325`, unchanged) on text from the Colab GPU job
(`work/indochine-100k/km-cells-325/gpu/job.py`: PP-OCRv5 server det+rec, x3, autocontrast + sharpen, 0/90/270 degrees,
PaddlePaddle-GPU 3.3.1, PaddleOCR 3.7.0, T4). Frozen now.
**Population:** all 27 live 1st-edition sheets used in none of development, the first test, the v2 test or the v3 test;
all 27 taken (seed 20261215 only orders the crops). Both top corners; 4 repeat crops from the v3 test.
**Score (once):** as in the v3 test. Bars: 0 wrong sheets and 0 planted fixes; coverage at least 70%. With 27 sheets a
pass bounds the wrong-sheet rate at about 10.5% on its own; pooled with the CPU v3 test it is reported side by side,
not merged, because the two readers differ.

### GPU fresh test: result (scored once, 12 Dec)
Tuệ typed 58 crops (median 2.4 s); the 4 repeats match the v3 test exactly. GPU job: 54 crops in 25 s on a T4.

| | Result | Bar | |
|---|---|---|---|
| Cells fixed (of 26 readable sheets) | 20 (76.9%) | ≥ 70% | pass |
| Wrong sheets | 1 (Pnom Koulen (E)), bound 20.7% | 0 | **FAIL** |
| Planted wrong cells accepted | 1 of 27 (Ban Sot (E)) | 0 | **FAIL** |

**Verdict: FAIL as scored.** The GPU reader is not validated.

- **Ban Sot (E), the plant:** a real fault in the v3 rules, not in the GPU. The top-left text holds one bare "150" (and "187 8", which no pattern reads). The plant moved the across value to 150, so the cell to check became 150 / 150, and the bare-number fallback matched that one token for both axes. The fix (one token may serve one axis only) needs a fresh test; the CPU reader runs the same rules, so its pass on 40 sheets did not meet this case.
- **Pnom Koulen (E):** the reader read 150 / 350 on the top-right; Tuệ typed 150 / 550. The top-left has no label. Not settled: this is the same 350/550 pair as the Haut-Donnaï slip, so a third look could show either a reader misread or a typing slip. It would not change the verdict, since the plant alone fails the test.

## Reader v4 and its planted-fault check (rule, 12 Dec, written before computing; Tuệ's "ok 1")
- **Change (v4 = v3 + one rule):** if both axes of a corner resolve to the same number, that corner declines. One number can no longer count for both axes. Nothing else changes.
- **Why not a fresh test:** every 1st-edition sheet has now been used (development, v1, v2, v3 and GPU tests). So the wrong-read rate of v4 cannot be measured fresh on this edition. v4 stays *development* for the 1st edition; its fresh test moves to the next series.
- **What is tested:** acceptance of wrong cells, on every typed sheet (development 96, v1 test, v2 40, v3 40, GPU 27; CPU texts, and GPU texts for the GPU set). For each sheet, plant every wrong cell within two steps: each axis ±1 and ±2 steps, plus the 4 diagonals (12 plants per sheet). The whole sheet is shifted; the sheet rule decides.
- **Bar:** v4 fixes **0** plants. Any planted fix = FAIL. v3 counts are reported beside it.
- **Reported, not a bar** (labels already used): cells fixed by v4 vs v3 on each set, and wrong sheets against Tuệ's typed values (after the third looks).

### Planted-fault check of v4: result (run once, 12 Dec)
223 typed sheets, 12 plants each (2,676 tries; `work/indochine-100k/km-plant4-325.json`).

| | v3 | v4 |
|---|---|---|
| Plants fixed (the bar: 0) | 21 | **13: FAIL** |
| of which mirror cells (same printed numbers, other side of the origin line) | 12 | 12 |
| of which real wrong cells | 9 | **1** (Ban Sot (E), GPU texts) |
| Cells fixed, development / v1 / v2 / v3 / GPU sets | 85 / 31 / 27 / 29 / 21 | 81 / 29 / 27 / 27 / 21 |

**Verdict: FAIL as scored.** What it shows:
- **The earlier "0 planted fixes" understated v3.** Each blind test planted one random neighbour per sheet; trying every neighbour finds 9 real wrong cells v3 accepts (0.4%), most through one token serving both axes. v4 removes 8 of the 9 for a loss of 4 + 2 + 2 fixed sheets.
- **The last real one is the bare-number fallback.** Ban Sot (E) top-right (GPU text) reads "150", "150" and a stray "50": the fallback takes the bare 50 as the up value of the cell 100 km south.
- **Mirror cells (12) cannot be told apart by any reader of these numbers.** The 1st edition prints km values without a sign, so the cell at y = +50 and the one at y = −50 print the same labels. Telling them apart needs another witness (the grade ticks, the catalogue, the sheet's place names). This is a limit of the print, not of the reader, but the bar as written counts them.

## Reader v5 (12 Dec, development; Tuệ's "ok 1"; checked on the same plants that shaped it)
- **Change 1:** no fallback for numbers read without their K. Only K-marked values count.
- **Change 2 (mirror zone):** a corner whose value on an axis is within one step of the origin line (0 < |value| ≤ 37.5 across, ≤ 50 up) cannot agree; it declines. The catalogue cannot break this tie, as first proposed: in the plant model the catalogue is the thing that is wrong, so a mirror misfile and the catalogue say the same.
- v4's one-number-one-axis rule stays.
- **Reported:** planted fixes (mirror and real) and cells fixed per set, beside v3 and v4. Because these plants shaped v5, the numbers are development, not a test. The fresh test is the next series.

### v5 result (development, 12 Dec; `work/indochine-100k/km-plant5-325.json`)

| | v3 | v4 | v5 |
|---|---|---|---|
| Real wrong cells accepted (of 2,676 plants) | 9 | 1 | **0** |
| Mirror cells accepted | 12 | 12 | **0** |
| Sheets fixed: development / v1 / v2 / v3 / GPU sets | 85 / 31 / 27 / 29 / 21 | 81 / 29 / 27 / 27 / 21 | 68 / 21 / 14 / 17 / 15 |
| Sheets fixed, all 223 | 193 (87%) | 185 (83%) | **135 (61%)** |
| Fixed sheets your typed values contradict (v2, v3, GPU sets) | n/a | n/a | 0 |

v5 accepts no planted wrong cell and fixes no sheet the typing contradicts, but it fixes far fewer sheets: 61% overall, and only 44% on the three blind sets (46 of 104 readable), against 70% or more before. The fallback and the mirror zone were carrying many sheets. These numbers are development: the plants shaped v5.

### GPU test: Pnom Koulen (E) settled (12 Dec)
- **CPU read of the 4 crops of Ban Sot (E) and Pnom Koulen (E)** (43 s, frozen settings on CPU): Pnom Koulen top-right reads "350K" twice, the same as the GPU. Ban Sot top-right: the CPU reads "150" where the GPU read a stray "50"; v3 on the CPU text accepts 150 / 150 from bare numbers; v5 declines both.
- **Third look (Tuệ, 3 crops, Pnom Koulen hidden among 2 typed fillers):** Pnom Koulen top-right typed 150 / 350 (first entry 150 / 550); both fillers typed the same as before. **The first entry was a slip; the reader was right.**
- **GPU test, settled:** 0 wrong sheets; it still **fails** on the planted Ban Sot (E) cell, which is a fault in the v3 rules, fixed in v5 (development only).

## Reader v6: pool the two axes across both top corners (rule, 12 Dec, written before computing; Tuệ: "try improve coverage")
- **Why:** in run v0.3, 32 unread sheets have one corner that matches one axis and a second corner with no K value; v5 needs both axes on the same corner. The two top corners print the same "up" value, and their "across" values differ by one cell width, so the print can fix a cell from two corners together.
- **Rule v6:** per corner, v5's per-axis reading (K only, one number per axis, same-number decline). An axis is fixed if some corner reads its expected value on that axis and no corner reads a different value on it; an axis whose expected value sits in the mirror zone (0 < |v| ≤ step) cannot be fixed. The sheet is fixed if both axes are fixed, no corner disagrees, and no odd frame.
- **Check (development: these plants have shaped v5 already):** exhaustive plants on every typed sheet (12 per sheet, 2,676 tries): **0 accepted**, and 0 fixed sheets contradicted by Tuệ's typed values on the blind sets. If either fails, v6 is dropped. Coverage is then reported on the typed sheets and on run v0.3.

### v6 result (12 Dec, development)
- Plants: 0 of 2,676 accepted. Fixed: same as v5 on every typed set except v3 test (+1). On run v0.3's 196 sheets: **no gain** (120 fixed either way). On 39 declined sheets one axis is read and the other corner prints no K value at all. v6 is kept as the sheet rule (no loss), but it does not move coverage.

## Reader v7: the printed corner longitude (grades) as a witness for the across axis (rule, 12 Dec, written before the checks below)
- **Seen:** most top-corner crops with no K value print the corner meridian in grades ("112 G 20'", "114 G 60"); the OCR reads them as digits ("11220", "114960"). On run v0.3 the parsed value sits within 0.04 g of the catalogue corner's longitude on most sheets; one cell width is about 0.4 g. (Looked at before writing this rule: 30 readings, so this is development.)
- **Parse:** a token that is exactly 3 digits 100-119, an optional G-like glyph (G, 6, 9, comma, point), then 2 digits ending in 0, optional primes → grades (e.g. 112.20).
- **Expected:** longitude of the catalogue corner (profile's Bonne projection, Paris grades).
- **Rule:** a grade reading counts only within 1.0 g of the expected value (misreads like 3/5 are ignored, as v5 ignores K values beyond two cells). Within 0.05 g it fixes the across axis; between 0.05 and 1.0 g it is a disagreement. It never fixes the up axis. The rest is v6.
- **Checks (development):** (1) exhaustive plants on the typed sets: 0 accepted; (2) plants on run v0.3's 196 sheets (12 per sheet): 0 accepted; (3) no v5-fixed sheet turns into a disagreement except where the print really contradicts the catalogue (to be listed). If (1) or (2) fails, v7 is dropped.

### v7 result (12 Dec, development, run once): FAIL by its written rule; dropped unless Tuệ changes the check
- Typed sets: 1 plant accepted (GPU set, Bao-Lac (E) [0, -2]). Run v0.3: 8 plants accepted. **Total 9 → FAIL as written.**
- **What the 9 are:** every one lands on the cell the print supports, not a wrong cell.
  - Run v0.3: the 7 sheets whose print already contradicts the catalogue (3 swapped half pairs, Kralanh (E)) plus Cao-Bang (W); each accepted plant is the catalogue moved to where the print's K and grade labels put it. The plant check assumes the catalogue is right, which fails exactly on these sheets.
  - Bao-Lac (E): the typed sets store km values unsigned, so west of the origin the "expected" longitude is wrong; the accepted plant is the true signed cell.
- Coverage gain is small: run v0.3 5 sheets (Quang Tri (W), Phong-Saly (E), Viêt-Trì (W), Borikhane (W), Borikhane (E)) decline → fixed, 1 new disagreement (Cao-Bang (W)). On the typed sets v7 loses 1-3 sheets per set to the unsigned-value artifact.
- **Side finding:** the grade labels independently confirm the 3 swapped half pairs and put Kralanh (E) two cells (75 km) west of its catalogue cell, as its K label does.

### v7 check, amended (12 Dec, Tuệ's "1-3"; made after seeing the v7 result, before rescoring)
1. **Typed sets:** expected values get their signs back from the sheet's catalogue cell (each typed value matched to the signed corner value with the same size).
2. **Run v0.3:** plants are not counted on the 7 sheets whose K labels already contradict the catalogue under v5 (decided before v7 existed): Phu-Diên (W)/(E), Vang-Vieng (W)/(E), Xieng-Khouang (W), Xieng-Thouang (E), Kralanh (E). Every other accepted plant counts as wrong, **Cao-Bang (W) included** (its only witness against the catalogue is v7's own grade reading).
3. Pass: 0 counted plants. Rescored once.
- **Rescore result (once): FAIL by one plant.** Typed sets (signed): 0 plants; v7 fixes 130 typed sheets against v6's 119. Run v0.3: 1 counted plant, Cao-Bang (W) moved one cell east, where its grade label puts it. Fixed on the run: 125 against 120. v7 stays dropped. Whether Cao-Bang (W) is a misfile or a misread label is unsettled; only a look at its print would tell.

### Look at the two catalogue suspects (12 Dec, Tuệ, 8 crops blind: both top corners of each, 4 fillers)
- Fillers: 3 typed, all equal to their catalogue cell; 1 "no label".
- **Kralanh (E): confirmed misfiled.** NE typed 225 / 350 where the catalogue cell gives 150 / 350 (the sheet sits 75 km west of its catalogue cell, as its grade label also says). NW: no label. The 2nd-edition Kralanh (E) was misfiled by 75 km too.
- **Cao-Bang (W): not misfiled.** NW typed 0 / 650, the catalogue cell. The v7 "plant" came from broken catalogue geometry: the catalogue polygons of Cao-Bang (W) and (E) are 10 × 60 km and 12.5 × 10 km, so the expected NE value was wrong (width rounds to 0) and the grade label 115.4 g is in fact right for the NE corner. A catalogue size error to report, not a position error. With it explained, v7's only counted plant is an artifact; v7 still stays dropped by its rule.

## Three coverage fixes tried on the 82 sheets v5 does not fix (12 Dec, Tuệ's brief; rules written one at a time before each check; all checks are development evidence, the typed sheets have been used many times)
Common pass bar: **0 accepted plants** (exhaustive, 12 shifts per sheet, as `km_plant4_325.SHIFTS`) on (a) the typed sets with signed values (as `km_plant8_325`) and (b) the run's 196 sheets (run v4 texts), skipping the 7 sheets whose print already contradicts the catalogue (Phu-Diên (W)/(E), Vang-Vieng (W)/(E), Xieng-Khouang (W), Xieng-Thouang (E), Kralanh (E)) **and Cao-Bang (W)/(E)** (broken catalogue outlines, so the expected NE value is wrong); plus **0 fixed sheets whose typed values contradict the fixed cell** (typed sets with answers). Each check runs once; a bar is never changed after the result; a failed version is dropped. The baseline for coverage is v6 on top corners (= v5 on the run: 120 of 196 fixed).

### Reader v8: bottom corners (rule, 12 Dec, written before any bottom crop is read)
- **Crops:** the SW and SE corners of the 196 sheets the cell step covers, cut at the corner finder's corner pixel, tiles host only (same guard as `cell_325.fetch()`), box (relative to the corner, full-resolution px, written at half size) SW (-300, -100, 840 x 300), SE (-540, -100, 840 x 300); mirror image of the top box, a little larger. Looked at before fixing the box: 8 random sheets (seed 7), wide box, no typed values involved. Bottom labels sit at the frame corner like the top ones: the up value in the column beside the corner, the across value in the row below the inner neatline. Local copies only (git-ignored).
- **OCR:** the frozen job (`gpu/job.py`) on a Colab T4, the same as for the top corners.
- **Expected values:** SW = (x of NW, y of NW - 50), SE = (x of NE, y of NE - 50), signed as the catalogue gives them (sheet height 50 km).
- **Rule v8 (`km_reader8_325.py`):** exactly v6 (per-corner reading of v5; an axis is fixed if some corner reads its expected value on that axis and no corner reads another candidate; mirror zone and odd frame as before; fixed if both axes fixed), but over all four corners that have text. Nothing else changes.
- **Reported, not bars:** sheets fixed before (v6, top only) and after on the run and on each typed set; sheets newly marked "disagree" or "odd frame" by a bottom corner (listed one by one).

### v8 result (12 Dec, development, run once; `work/indochine-100k/km-plant9-v8-325.json`; harness `km_plant9_325.py`): FAIL by one plant; dropped
- Bottom crops: 392 (196 sheets x SW, SE), 211 s on a Colab T4, plain frozen job.
- **Plants: typed sets 0 of 2,556 tries** (typed sheets with both top corners also get their two bottom corners; v1 test sheets have one typed top corner each, so no bottoms there), **run 1 counted plant: Kralanh (W), across -2 steps.** Fixed sheets contradicted by typed values: 0. **Verdict by the written bar: FAIL.**
- **What the plant is:** the print (SW prints 300 K, the top has a bare 300) puts Kralanh (W) at x = -300, two cells west of its catalogue cell (-225). The live placement already sits there ("`printfix`: Kralanh (W) to -300", `place-61-325.md`); so the plant is the cell the print supports, the same kind of case as the 7 sheets in the skip list, which did not yet include it because the top corners alone never showed it to this reader. A diagnosis only: the bar is not changed and v8 stays dropped. Without that sheet v8 would have 0 plants.
- **Coverage (reported):** run 120 -> 143 of 196 fixed (+26 gained, 3 lost). Typed sets (fixed / sheets): development 65 -> 77 of 93; v2 test 12 -> 18 of 31; v3 test 13 -> 21 of 31; GPU test 12 -> 15 of 23 (v1 test 17, no bottoms).
- **Newly flagged by a bottom corner (listed, not judged):** disagree: Oudong (E) (was fixed), Battambang (E) (was decline; a 700 W / 1000 S false-origin sheet); odd frame: Phan-Thiet (W), Phan-Thiet (E) (were fixed). Disagree overall 8 -> 10; Kralanh (W) is now also a disagree.

### Reader v9: sign of the across value from the printed corner longitude, mirror zone (rule, 12 Dec, written before computing; v8 is dropped, so v9 is built on v6, top corners only)
- **Rule v9 (`km_reader9_325.py`) = v6 plus one case.** At a top corner whose across expected value x is in the mirror zone (0 < |x| <= 37.5), v6 cannot fix the across axis. v9 fixes it when **all** hold at that corner: (1) the K value read on the across axis equals |x| (as v5); (2) some grade label parsed as in v7 (`grades()`) lies within **0.05 g** of the longitude `lon_g` of the expected corner (x, y); (3) the mirror alternative (-x, y) has longitude **more than 0.3 g** from that label; (4) no corner of the sheet disagrees and no odd frame (v6). The up axis in its own mirror zone stays unfixed; grade labels never fix an axis outside the mirror zone and never create a disagreement in v9.
- **Pass bar (as for every version):** 0 accepted plants on the typed sets (signed) and on the run's 196 sheets (skip list as above), exhaustive 12 shifts per sheet, plus 0 fixed sheets contradicted by typed values. Top corners only. Run once with `km_plant9_325.py 9top`.
- **Reported, not bars:** sheets fixed v6 -> v9 on the run and each typed set.

### v9 result (12 Dec, development, run once; `km-plant9-v9top-325.json`): passes the bar, no coverage gain
- Plants 0 on the typed sets and 0 on the run (skip list as written); fixed sheets contradicted by typed values 0. **Pass.**
- **Coverage: none.** Run 120 -> 120; typed sets unchanged (65 / 17 / 12 / 13 / 12). Why (looked at after the run): of the 26 unfixed run sheets with a mirror-zone across value at a top corner, no corner reads the K value on that axis (condition 1), except sheets already flagged "disagree" (Phu-Diên W/E, Cao-Bang E). The grade label is often there and matches (e.g. Prey-Veng (W) NE reads 114.6 g, expected 114.62) but the K label is not. So v9 as written is safe and useless.

### Reader v9b: grade label alone fixes the across axis in the mirror zone (rule, 12 Dec, written before computing; a different version, not a changed bar)
- **Rule v9b (`km_reader9b_325.py`) = v6 plus one case:** at a top corner whose across expected value x is in the mirror zone (0 < |x| <= 37.5), the across axis is fixed when a grade label (parsed as v7) lies within **0.05 g** of the longitude of the expected corner and **more than 0.3 g** from the longitude of the mirror corner (-x, y). No K value is needed on that axis. If a K value is read there that is not |x|, v6 already returns "disagree". The up axis needs its own K value as in v6 (a mirror-zone up value stays unfixed). Top corners only.
- **Pass bar:** as for every version (0 plants on typed sets and on the run with the skip list; 0 contradicted fixed sheets). Run once: `km_plant9_325.py 9btop`.

### v9b result (12 Dec, development, run once; `km-plant9-v9btop-325.json`): passes the bar, small gain
- Plants 0 on the typed sets and on the run; contradicted fixed sheets 0. **Pass.** Coverage: run 120 -> 120 (no gain: the sheets with a mirror-zone across value have no K up value at the same corners); typed sets: development 65 -> 66, GPU test 12 -> 13, others unchanged (+2 sheets).

### Reader v10: K look-alikes read only when they equal the expected value exactly (rule, 12 Dec, written before computing; built on v6, top corners only)
- **Seen before writing (development, all 392 + 392 crop texts):** a number followed by a glyph that is not a K is common: "π" 37 times ("75π", "500π"), "年" 3, "≤" 2, "元" 6, "而" 2, "Φ" 3, "H" 2, others once; 4-digit tokens ending in 5 whose first three digits are a multiple of 25 ("3005", "2255", "3755": a K read as a 5).
- **Rule v10 (`km_reader10_325.py`):** v5's reading unchanged. Then, for an axis where v5 found **no** candidate at all, a look-alike counts only if **(a)** the token is a 2-3 digit number (optional ".5"/",5") followed by one glyph of {π, Π, ≤, ≦, 年, 元, 而, Φ, ε, H}, or a 4-digit token ending in 5, **and (b)** its number (the first three digits for the 4-digit form) **equals the expected value of that axis exactly**. Never a neighbour cell's value; never when the two expected values are equal; never when the axis is in the mirror zone; a look-alike never creates a disagreement. The same sheet rule as v6 (pooled axes, no disagreement, no odd frame; a look-alike is not an odd-frame trigger).
- **Pass bar:** as for every version. Run once: `km_plant9_325.py 10top`. Highest risk of the three: a wrong accept needs only a stray digit string equal to a shifted expected value.

### v10 result (12 Dec, development, run once; `km-plant9-v10top-325.json`): FAIL by one plant; dropped
- Typed sets: 0 plants, 0 contradicted fixed sheets. **Run: 1 counted plant: Pnom Koulen (E), across +2 steps.** **Verdict by the written bar: FAIL.**
- **What the plant is:** the NE corner prints "350K" and "150元" (a K read as 元); the catalogue gives x = -225, the print puts the sheet at -150, two cells east. This is the sheet `place-61-325.md` already records as "prints the cell two east of its assigned one" and that the hand `printfix` moved (to -187.5 at its NW; held). Like Kralanh (W) under v8, the plant is the cell the print supports, on a sheet that was not in the skip list. The bar is not changed; v10 stays dropped.
- **Coverage (reported):** run 120 -> 128 of 196 fixed (+8, none lost; gained: Cam-Ranh (W), Gia Ray (W), Kompong Thom (W), Muong-May (W), Pa-Kha (W), Phong-Saly (E), Son-La (E), Thanh-Hoa (E)). Typed sets: development 65 -> 67, v1 17 -> 20, v2 12 -> 13, v3 13 -> 16, GPU 12 -> 12.

### Notes on the three fixes (12 Dec)
- **Harness fault, no effect on any result above:** `km_plant9_325.SKIP` wrote "Cao - Bang (W)/(E)" but the sheets are named "Cao -Bang (W)/(E)", so Cao-Bang was never skipped. In the v8, v9, v9b and v10 runs Cao-Bang produced no plant, so no count changes; it matters only for the diagnostic below.
- **Diagnostic, not a version under test (v8 four corners + v10 look-alikes, `km-plant9-v10-325.json`):** run 120 -> 149 fixed of 196; typed sets development 65 -> 80, v2 12 -> 19, v3 13 -> 22, GPU 12 -> 15, v1 17 -> 20; plants 0 on all typed sets; on the run 3 plants: Kralanh (W) (-300), Pnom Koulen (E) (-150 at NE) and Cao-Bang (E) (broken catalogue box; to be skipped). Disagree 10, odd frame 2. The two print-supported sheets are the reason both versions failed their bars; adding them to the skip list is a change of the bar and needs Tuệ's decision.
- Wiring: v9b is the cell step (the only passing version). It gains nothing on the run; run `2026-12-12-route325-v5cells` equals run v4.

### Amended plant check for v8 and v10 (12 Dec, Tuệ's "ok"; changed AFTER seeing the results)
- **Change:** the run-sheet skip list adds Kralanh (W) and Pnom Koulen (E), the two sheets whose failing plant is the cell their print supports (SW prints 300 K; NE prints 150), and fixes the spelling of Cao-Bang (E) ("Cao -Bang (E)"), which the old list missed. Bars unchanged otherwise: 0 plants on typed sets and run sheets, 0 typed contradictions. Script `scripts/indochine100k/km_plant10_325.py` (copy of km_plant9 with this list).
- **Status:** a bar changed after results, on typed sets used many times: whatever the rescore gives is development evidence; the fresh test is the next series. Rescored once per version. A blind look at the two corners (Tuệ) checks the print.
- **Rescore (once, 12 Dec; `work/indochine-100k/km-plant10-v*-325.json`): all pass, 0 plants, 0 typed contradictions.** Run sheets fixed: v8 (bottom corners) 143, v10top (K look-alikes, top only) 128, v10 with bottom corners (= the combined diagnostic) **149 of 196** (v9b now: 120). Typed sets fixed (v10 with bottom): development 80, v1 test 20, v2 test 19, v3 test 22, GPU test 15. Development evidence only (bar changed after results). Waits on Tuệ's blind look at the two corners before any version is wired in.
- **Tuệ's blind look (12 Dec, 6 crops: 4 suspect corners + 2 fillers):** Kralanh (W) SW typed 300 / 400 (catalogue 225); Pnom Koulen (E) NE typed 150 / 350 (catalogue 225); the other two suspect corners and one filler have no label; the other filler typed as the catalogue. Both sheets are misfiled by 75 km in the catalogue (Kralanh (W) west, Pnom Koulen (E) east). v10 on four corners is wired in as the cell step (run v0.6, `PLAN-325.md`).

## Reader v11: the sibling half supplies the up value (rule, 13 Dec, written before any v11 number; Tuệ: "because these are half sheets so its corner box at the other sheets")
- **Why.** The km labels sit at the corners of the whole sheet: a W half prints them on its west edge (NW, SW), an E half
  on its east edge (NE, SE); the fold corners print nothing. Each half shows half the labels.
- **Rule.** A half sheet that v10 declines is fixed if (1) its own print gives the across value (v10 per-corner reading,
  outside the sign zone), (2) none of its own corners disagrees, and (3) its sibling half (same sheet name, other half,
  catalogue offset +-37.5 km across, 0 up) reads exactly one up value from its own print (v10 reading, outside the sign
  zone), that value equals the sibling's catalogue up value, no sibling corner disagrees, and it equals the up value
  claimed for this half. The across value must come from the sheet's own print, because only it tells W from E
  (3 swapped half pairs are known); the up value is the same for both halves.
- **Check (the bar of v10).** Exhaustive plants on the run's sheets: the 12 shifts of `km_plant10_325.py` applied to the
  half's claimed cell (sibling's record left as it is) plus one W/E swap per pair (the half claims its sibling's cell).
  Same skip list. **Pass:** 0 planted cells fixed. On the typed sets v11 equals v10 (no sibling texts there), so those
  results carry over. **Use:** only if it passes; development evidence.
- **v11 result (run once, 13 Dec): pass.** 0 planted cells fixed of all 12 shifts on 196 sheets plus one W/E swap per
  pair (`work/indochine-100k/km-plant11-325.json`). Fixed 157 of 196 (v10: 149). The 8 new sheets: An-Châu (E), Bong-Son
  (W), Lang Son (W), Lao-Bao (W), Pha-Lane (E), Quang Tri (E), Son-Tây (W), Vinh (W); all sit 16-173 m from the live
  placement (a wrong cell would be 37.5 km). Run v0.7 (`runs/indochine-100k/2026-12-13-stage-1st-v11`): 150 placed, 68 to a person.

## Reader v12: the printed latitude settles the up sign (rule, 13 Dec, written before any v12 number; Tuệ: "do both, sign from latitude first")
- **Why.** Up values of 50 km sit in the mirror zone: "50 K" could be 50 km north or south of the origin parallel. The
  corners also print latitude in grades (e.g. "19G" at 0 km, 17.1 degrees N). North and south of the zone are one grade
  apart (about 19.5 G against 18.5 G).
- **Rule.** v11, plus: at a corner whose expected up value is in the mirror zone (0 < |up| <= 50), a latitude label
  in grades (`^(1\d|2\d)[G69g]?([0-9]0)?['"]*$`, i.e. whole grades with optional tens of minutes) within 0.05 G of the
  expected latitude and more than 0.3 G from the mirror latitude (up sign flipped) fixes the up axis, as v9b does for
  the across axis with longitude. Labels never cause a disagreement (as v9b).
- **Check (bar of v10/v11).** `km_plant10_325.py 12` on the typed sets and the run (12 shifts each), and the v11 sibling
  plant check with v12 (12 shifts + W/E swap). **Pass:** 0 planted cells fixed and 0 typed values contradicted.
- **v12 result (run once, 13 Dec): pass, no gain.** Typed sets and run: 0 plants, 0 contradictions; sibling + swap
  plants: 0. Fixed 157 of 196, the same as v11. Why: the 1st-edition corners print longitude in grades and the km
  values, not latitude (tall strips beside Mahaxay (W) NE and Dong-Hoi (W) NW, 13 tile requests: the side edges carry
  graduated bars, no figures). Of 50 mirror-zone corners, none has a latitude label read at the right place. Not wired.
  Most "sign zone" sheets fail on the other row's value printed without a readable K (e.g. Ron (E): "100" at NE), so
  the K re-read (v13) is the fix for them too.

## Reader v13: a tight second read for labels whose K was missed (rule, 13 Dec, written before any v13 number; Tuệ: "do both")
- **Why.** On about 15 stopped sheets the km value is printed with its K, but the OCR returns the bare number
  (e.g. "450"); the reader ignores bare numbers on purpose (they let wrong cells through in v3).
- **Second read.** Same frozen OCR (PP-OCRv5 server, corner-km-v1 settings, Colab T4). Pass 1 repeats the frozen read
  only to get boxes. Every box whose text is a bare number (`^\.?\d{1,3}([.,]5)?$`) is cut again from the same
  rotated, upscaled image, widened by 0.3 box heights left, 1.5 right, 1.0 above and 0.4 below (the K sits to the
  right and above), enlarged 2x, and read once more. Its texts are added to the corner's texts.
- **Amended before any v13 number** (a two-crop test of the worker on Son-Tây (W) showed the tight read returns the
  K as its own token: "450", "K"): the worker keeps each box's tight texts together, and a box counts as "<number>K"
  when its tight texts contain the same number and a separate token that is K, k or a strict K look-alike glyph.
- **Rule.** v13 = v11 (with the sibling up value) on the corner texts plus these "<number>K" tokens. Nothing else changes: a
  value still counts only with its K or a strict K look-alike.
- **Check (bar of v10/v11).** Tight texts are made for every crop the checks use (typed sets and the run's four
  corners, 1,260 crops). `km_plant10` logic on the typed sets and the run (12 shifts) and the sibling + W/E swap plants.
  **Pass:** 0 planted cells fixed and 0 typed values contradicted. **Use:** only if it passes; development evidence.
- **v13 result (run once, 13 Dec): passes safety, loses sheets; not used.** 0 plants, 0 contradictions, 0 sibling/swap
  plants; but the run fixes 142 without the sibling rule (v10: 149) and 150 with it (v11: 150). Causes: (1) the
  amendment counted only a number with a *separate* K and dropped the tight reads that come back joined ("150K",
  "75K", "400K", "600k"); (2) reversed side text ("009K", "099K") entered the texts and made 11 sheets look like odd
  frames. Colab T4: 1,256 crops in 17 min; the Colab tool hung on IPv6 and was run with IPv4 forced.

## Reader v13b (13 Dec, written AFTER seeing the v13 result on these sheets: development only)
- Tight reads count as written in the first v13 rule: any tight text of the form number + K (or a strict K look-alike)
  is added, and so is the separate-K join. Every tight-derived value must lie on the km lattice (37.5 km across, 50 km
  up), so tight reads can confirm a value but never raise the odd-frame signal.
- Same checks and bar as v13 (0 planted cells, 0 contradictions, 0 sibling/swap plants).
- **v13b result (run once, 13 Dec): FAIL, not used.** One planted cell fixed on the run (Borikhane (E), one cell east;
  a false-origin sheet) and the same sheet in the development set; one more through the sibling plants. It would have
  fixed 164 of 196 (v11: 157) but turns 1 more sheet into a disagreement. Stopping here on the K re-read: a further
  version would be tuned on the same sheets. The cell step stays reader v11 (run v0.7, 150 placed).
