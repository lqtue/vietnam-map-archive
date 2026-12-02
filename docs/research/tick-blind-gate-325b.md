# Series 325, gate B: PP-OCRv5 detector + v3 (written before any crop is fetched, labelled or read)

Committed with the unlabelled draw. Nothing below changes after this commit.

**Question.** On new series-325 crops, does the reader "PP-OCRv5 finds the text, v3 reads it" meet the gate rule? And,
whatever the verdict, what share of labels does it read safely, measured blind?

**Why a new gate.** Gate A (`tick-blind-gate-325.md`) froze v3 alone and closed at stage 1 (49 of 96 read, 0 of 184
false accepts). Its stage-2 crops are not usable for this reader: all its longitude crops were refetched with wider
boxes and labelled by Claude, and the exploratory run that suggested this reader (136 of 200 read, 0 false accepts,
`tick-local-models-325.md`) used those crops. So gate B draws new crops.

**Reader, frozen.** `scripts/indochine100k/tick_325b_gate.py` (sha256
`8e63b07d8361dca63bb9471ecbdddcf6854cfca58211f241b9ae7a2e672f0a2c`):
- PP-OCRv5 mobile text detector (`PP-OCRv5_mobile_det`, paddleocr 3.7.0, paddlepaddle 3.3.1); boxes padded 4 px.
- v3: weights `tick-nn3/weights.pt` (sha256 `cf91f5f581012f06a7b0bc72a44c5570aba1033d4a400f2bfb08362d4e45c546`),
  `tick_v3.py` `eb8f3664…`, `tick_nn.py` `0d76d0dd…`, `tick_score_v2.py` `33d6e268…` (sha256 prefixes);
  `accept_v2(…, tau 3.0, guard -1.0, whole=False)`; window rule: only values within 1.0 grade of the expected tick.
- A value is accepted when v3 accepts it on the full crop **or** on any detector box. No retraining, no threshold change.

**Crops.** `blind_sample_325b.py`, seed 20261203: 300 crops on 186 sheets (1 or 2 per sheet; 141 longitude, 159
latitude), from a pool of 1,217 crops (`tick-labels-325b-blind300.json`, sha256 `0925a74c…`). Boxes from
`label_boxes_v2` (longitude boxes reach 240 px both ways from the frame line). Left out: all 285 crops drawn for gate A
(spent), every crop of the 11 probe sheets, both halves of the catalogue-fault sheets 35, 84, 85, 88 and 159. Kept: crops
on the tick-nn5 training half; only Tesseract read those, to make training data for tick-nn5, which is not under test,
and no person labelled them. No reader output is used in the draw. Fetch: `fetch_325b.py`, `tiles.maparchive.vn` only.

**Labels.** Tuệ labels all 300 blind on `label_page.py` (no target, sheet or reader output shown), as in gate A: the
printed label beside the line nearest the centre; `n` none; `c` cut; `u` unreadable. The page's new "bare grade" box
marks a label printed with no minutes. A label check by eye (every label that differs from the expected tick, every
no-label and cut crop) is committed as `tick-labels-325b-checked.json` before any read. No reader is run before that
commit.

**Scoring, once.** `tick_325b_gate.py score`. Scored crops: labelled + no-label (cut and unreadable left out).
Correct: the printed label is accepted. False accept: any other value accepted on a labelled crop (a neighbour, the
expected tick when the print differs, anything), or any value on a no-label crop.

**The rule (unchanged, one look).** Pass when the one-sided 95% Clopper–Pearson upper bound on false-accept crops is at
most 2.0% **and** at least 85% of labelled crops are read correctly. Both parts are reported on their own, with the
coverage's 95% interval, and with the bound counting each sheet once (worst case for crops on one sheet).

**Prediction, written first.** False accepts 0 or 1 of about 270 scored crops (bound about 1.1–1.8%); coverage 60–72%,
so the gate **fails on coverage**. The finding is then the blind safe coverage of this reader on series 325. If it
fails, nothing is tuned on these crops.

## Labels and label check (committed before any read)

Typed blind by Tuệ: 246 labelled, 17 none, 37 cut; median 2.1 s per crop, 20.9 minutes (`6233e1b9`).
Check by eye (Claude), every label that differs from the expected tick and every none and cut crop
(`tick-labels-325b-checked.json`):
- 4 labels differ from the expected tick and match the print: #154 `115G,60'`, #172 `113G,40'`, #211 `18G` over
  `60'`, #240 `25G,20` against an expected 23.2 (two grades off: a catalogue fault is suspected). All stay.
- 17 none: all show map interior or kilometre numbers only. All stay.
- 37 cut: 9 grade labels cut by the crop edge; 26 minutes-only labels (`40'`, no grade printed), kept as cut as in
  gate A; 2 show no grade label at all (#69 a place name only; #170 a handwritten `109°35`), changed cut → none, which
  is stricter (any accept on them counts as a false accept).
Result: 246 labelled, 19 none, 35 cut; 265 crops to score. Minutes-only labels are 26 of 300 crops (8.7%) and are
outside the score, as in gate A.

## Result (scored once, 2026-12-02)

Detector: 482 boxes on 300 crops. v3 weights hash matched (`cf91f5f5…`). 0.12 s per crop for the v3 step.

| Reader | Correct of 246 labelled | False accepts of 265 scored | 95% upper bound | Passes |
|---|---|---|---|---|
| **PP-OCRv5 det + v3 (the claim)** | **175 (71.1%; 95% CI 65.0–76.7%)** | **1 (#258)** | **1.78%** | **no: coverage** |
| v3 on the full crop only (secondary, same reads) | 160 (65.0%) | 1 (#258) | 1.78% | no: coverage |

- **False-accept part passes** (1.78% ≤ 2.0%). Counting each sheet once (265 crops on 172 sheets), the bound is 2.73%,
  above 2%: the pass holds per crop, not under the worst-case sheet count.
- **Coverage fails** (71.1% < 85%), as predicted (60–72%).
- **#258**, the false accept: the crop prints `12G,40'` clearly (latitude). v3 on the full crop accepted 11.4 as well
  as 12.4; the detector boxes accepted nothing. A plain recognition slip (1 for 2) on clean print, within the 1-grade
  window. It comes from v3 itself, not from the detector.
- The detector adds 15 labels (160 → 175) and no false accept.
- Bare-grade labels: 39 labelled, 0 read (the reader is run with whole=False, so this form is never accepted).
- Not counted: 26 minutes-only labels (cut, as in gate A).

**So what.** Blind, on new crops: PP-OCRv5 + v3 reads 71% of series-325 labels with 1 wrong accept in 265 (bound
1.8%). Series 325 stays a coverage limit; the honest figure for the preprint moves from "about 62%" (exploratory) to
"71%, blind". Nothing is tuned on these crops.

**#240, checked by Tuệ (2026-12-02):** the print reads `25G,20` "for sure". Sheet 51 W (Ke – [Bao]): its longitude
label (#54) matches the catalogue (116.8), and the catalogue latitude 23.2–23.4 G (about 20.9–21.1° N) fits Kế Bào
island; 25.2 G would be about 22.7° N. So the sheet appears to carry a misprinted latitude label, like sheet 35 E. The
label stays 25.2; it does not change the score.

**#240 settled (2026-12-02).** A wider fetch of sheet 51 W's latitude labels (about 1 MB, tiles.maparchive.vn) shows
the same line labelled on both edges: left `25G,20` (#240), right `23G,20'`; the line above prints `40'` on both
edges. One label on the left edge is misprinted; the catalogue (23.2) is right. Evidence image kept locally
(`vma-snapshots/261202-bare-grade-check/sheet51W-lat-labels-both-edges.png`; third-party scan, not in the repo).

## After the gate: why the 71 misses (exploratory, 2026-12-02; gate B crops are now spent)

v3 rerun on each missed crop and its detector boxes, keeping the best chain (`work/indochine-100k/tick-325b/miss-diagnosis.json` in the main checkout).

**39 bare grades:**
- 36 read right as the whole grade, and refused only because whole=False;
- 2 misread;
- 1 had no text chain.

**32 others:**

| Why missed | Crops | Examples |
|---|---|---|
| Right read, just under the bar (LLR 1.5–2.2 < tau 3, or the guard at −1.0) | 5 | #92 `24g6`, #152 `113g20`, #193 `115g40`, #263 `113g60`, #9 `119g40` |
| Stacked label: only the grade line read, minutes line missed | 7 | #12, #44, #98, #198, #272 (`19g`, `14g`, …), #21, #297 |
| Part of the label read (a digit or the minutes dropped) | 4 | #71 `1g60`, #110 `17g6`, #113 `11g80`, #293 `12g6` |
| Chain on another mark (minutes only, km grid, a stray number) | 11 | #0 `184`, #51 `240`, #161 `80`, #284 `40`, #14 `20`, … |
| No text chain found | 4 | #27, #180, #189, #214 |
| Misprint refused by the window rule (right behaviour) | 1 | #240 (`25G,20` vs 23.2) |

**Bare grades with a second-line check (exploratory):**
- The check accepts the whole form only when `tick_locate.second_line_box` finds no line under the chain.
- It lets through 30 of the 36 correctly read bare grades.
- It blocks 6 of the 7 stacked grade-only reads. The seventh would be a wrong accept (grade without minutes, inside the 1-grade window).
- On these spent crops, that is 205 of 246 (83.3%) with about 2 wrong accepts: still under 85%.
- A claim needs a new pre-registered gate.
