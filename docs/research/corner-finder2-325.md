# 1st-edition corner finder v2: frame-band finder (rule, 12 Dec 2026, written before any v2 number)

**Ask (Tuệ, 12 Dec):** fix the corner finder for the 1st edition, the main reason sheets go to a person (97 of 218 sheets have fewer than 2 corners).

**What fails now** (`corner-audit-325`, `docs/research/corner-audit-325.md`): 391 of 872 corners answered (45%). 698 refusals say "no map edge (low contrast)". The old finder needs map ink inside the line and none outside. Near many corners the map is blank paper, so it refuses. But the frame itself is always printed: a thin inner neat line (the map edge), a graduated band of bars, and a thick outer line.

**Idea (v2):** find the frame, not the map. The thick outer line is the strongest line in every window. The map corner sits a fixed number of pixels inward of the outer corner, because the frame is printed to a fixed size and the scans share one resolution (about 8.5 m per pixel). v2 finds the outer line on each axis, and the inner neat line near the learned offset, and answers only when both agree with the frame pattern.

## Data and split (fixed now)
- Population: the 218 live 1st-edition sheets, 4 corners each, the windows already cached (`corner-audit-325/crops`, 600 px around the live corner, as the old finder). No new fetching.
- Reference: the live corners (7 Dec write). Some live corners were placed by hand and some by machine, so "error" here means distance from the live corner, not from the truth.
- Split by sheet, seed 20261216: the 23 sheets the old finder was built on (7 named + 17 clicked first, one in both) go to development; of the rest, half (by the seed) join development and half are **test**. Result: 120 development sheets, 98 test sheets (`corner-audit-325/split-v2.json`). v2 is built and tuned on development only. Test is scored once, after v2 is frozen and committed.
- The window search range follows the old finder's convention: the corner is looked for near the live corner. In the pipeline the starting guess comes from the same place, so this measures refining, not finding from nothing (disclosed, as before).

## Bars (test corners)
1. Coverage: at least **80%** of corners answered (old: 45%).
2. Wrong: an answer more than **12 px** (about 100 m) from the live corner. At most **2%** of answered corners; the one-sided 95% upper bound is reported.
3. Median distance from the live corner of the answered: at most **4 px**.
Reported, not bars: sheets with at least 2 and at least 3 corners answered; what each refusal says.
Any bar missed = FAIL as scored; no retuning on test.

## Development log (12 Dec; development sheets only, test untouched)
Prototype: `scripts/indochine100k/dev/corner_band_325_proto.py`.

| Try | Rule | Answered (480 dev corners) | Median from live | Over 12 px |
|---|---|---|---|---|
| old finder | map ink inside, none outside | 45% (all sheets) | 2.6 px | |
| 1 | fixed offset from the darkest line | not built: the darkest line sits at about 75, 145 or 190 px out, by sheet | | |
| 2 | first line inside the high-variation band | 61% | 32 px | 94% |
| 3 | line with even paper outside, band starting 61-82 px out | 3% | | |
| 4 | line with empty paper 22-62 px out, band 64-92 px out (innermost / outermost) | 39% | 18-19 px | 68-79% |

**What the profiles show.** Across development corners, the band usually starts 62-78 px outside the map edge. But the frames are not one design:
- Some sheets have two thin lines near the edge (for example 0 and +21 px out on Vang-Vieng (W)), others a line about 16 px inside the live edge, others no band near the corner at all (Phu-Gia).
- The live corner often sits on the edge of the printed line, not its centre (Phu-Gia SE: line centre 3 px out).
- So "the" frame line is not fixed by one hand rule. Each rule above picks a neighbouring line on a different subset of sheets.

**Not frozen; test not scored.** No v2 exists yet that is worth a test.

## v2 = a small corner-pointing model (rule, 12 Dec, written before training; Tuệ: "ok 1, train on colab")
- **Model:** a small U-Net that outputs a heat map of the inner map corner. Input is a 384 x 384 full-resolution colour cut from the 600 px window. Each window is flipped so the map lies to the lower right (one model for all four corners). The corner is the peak of the heat map, refined to sub-pixel by a weighted mean over 7 x 7.
- **No centre prior:** in training, each cut is placed at random, so the corner can be anywhere from 40 to 344 px in the cut. At inference the model runs on 4 cuts whose centres sit 50 px apart diagonally around the window centre, and their answers are averaged.
- **Labels:** the live corners (as in the rule above).
- **Training data:** development sheets only. They split once by sheet (seed 20261217) into 100 for training and the rest for validation. Training uses random flips of colour, contrast and blur, never a flip that changes which side the map is on.
- **Decline:** the model answers only when the 4 cut answers lie within **S** px of their mean and the mean peak height is at least **H**. S and H are chosen on the validation sheets only, as the loosest values that keep validation answers within 12 px of live with none over. Then the model, S and H are frozen and committed.
- **Test:** the 98 test sheets, scored once against the bars above. Compute: Colab T4; only crops of development sheets go up for training; test crops are read after freezing.

### Look at the disputed validation corner (rule, 12 Dec, written before Tuệ clicks; Tuệ chose option 3)
- The one validation corner over 12 px (dea7e283… NW: model 13.3 px from live) is hidden among 5 other validation corners (seed 20261218). Tuệ clicks the map corner on each, blind: no live or model mark shown. Page: `scripts/indochine100k/corner_look_v2_325.py`; key and answers in `work/indochine-100k/corner-audit-325/look-v2/` (local).
- **Fillers:** they measure Tuệ's click spread against live. If any filler click is over 6 px from live, the look is too coarse to settle anything and the label stays.
- **Disputed corner:** if the click is within 4 px of the model and over 8 px from live, the live label was wrong. The validation label becomes the click, and the decline cut-offs are chosen again by the written rule (none over 12, loosest). Any other outcome: the live label stands and the decision goes back to Tuệ (keep the rule, or change it).
- The test sheets are not touched by this look.

### Look result (12 Dec, scored once by the rule above; `look-v2/result.json`, local)
| Window | Click to live | Click to model | Model to live |
|---|---|---|---|
| filler SW | 5.2 | 1.1 | 4.2 |
| filler NW | 2.4 | 1.5 | 3.0 |
| filler SE | 0.0 | 2.0 | 2.0 |
| filler NW | 1.3 | 0.6 | 0.7 |
| filler NW | **12.4** | 2.3 | 10.4 |
| **disputed NW** | **12.0** | **1.9** | 13.3 |
- **By the written rule the label stays:** one filler click is over 6 px from live, so the look counts as too coarse. The decision goes back to Tuệ.
- **What the clicks show:** on all 6 windows Tuệ's blind click is within 2.3 px of the model; on two windows (the disputed one and a filler) it is about 12 px from live. Live corners on these sheets seem to sit on another mark (the printed arrow tip) about 12 px from the map corner. The filler case was not foreseen by the rule: it was meant to measure click spread, and instead found a second live-label error.

### Amendment (12 Dec, Tuệ's "ok 1", made after the validation result and the blind look, before any test run)
1. **Decline rule:** answer when the 4 cuts agree within 3 px (spread ≤ 3); no height cut. On validation: 80 of 80 answered, 1 over 12 px (the disputed corner), median 2.5 px. This replaces "none over 12 on validation, loosest", which gave 18 of 80.
2. **Disputed test corners:** every answered test corner over 12 px from live goes to Tuệ as a blind click, hidden among other test corners (no marks). It counts as **right** only if the click is within 4 px of the model; otherwise it counts as wrong. Bars unchanged (coverage ≥ 80%, wrong ≤ 2% with bound, median ≤ 4 px). The result is reported both as scored against live and after the clicks.
- **Frozen:** model.pt sha256 4eb1496b8ea58627… (git-ignored, kept in `model-v2/`), `scripts/indochine100k/corner_model_325.py`, scorer `scripts/indochine100k/corner_model_test_325.py`. Test sheets = the 98 not in train or val.

### Test result as scored against live (12 Dec, run once; `model-v2/test.json`)
| Bar | Result | |
|---|---|---|
| Coverage ≥ 80% | 382 of 392 corners (97.4%), 98 sheets | pass |
| Median ≤ 4 px | 2.7 px (p90 9.4) | pass |
| Wrong (> 12 px) ≤ 2% | 26 of 382 (6.8%); 3 over 50 px | **fail as scored against live** |
- By the amendment, the 26 corners go to Tuệ as blind clicks (hidden among 14 answered test corners under 12 px, seed 20261219). Final verdict after the clicks.

### Final verdict after the blind clicks (12 Dec; `look-test/result.json`, local)
- 40 windows clicked (26 disputed + 14 fillers), all answered. Fillers: click within 3.5 px of the model on 13 of 14.
- **Disputed corners: Tuệ's click is within 4 px of the model on 19 of 26** (the live corner was off by 12-33 px). On 7 the click sides with live (model wrong): Ron (W) SW 140 px, Ban Sot (E) SW 52, Mu-Gia (E) NE 51, Oudong (E) SE 25, Ban Sot (E) SE 18, Son-Tây (E) NW 14, Dong-Hoi (W) NE 13.
- **Wrong: 7 of 382 answered (1.83%), one-sided 95% upper bound 3.4%.** Coverage 97.4%, median 2.7 px.
- **Verdict by the amended rule: PASS on all three bars**, narrowly: one more wrong corner would fail.
- **Caveat, reported not rescored:** one filler (Thanh-Hoa (W) NE: model 4 px from live) has Tuệ's click 14 px from both. The rule re-judges only disputed corners; counted as wrong it would be 8 (2.09%), a fail. The bound (3.4%) is the honest headline.
- **Side finding:** about 19 of 392 test corners (and 2 of 80 validation) have live corners 12-33 px (about 100-270 m) from the map corner Tuệ clicks; the model finds the right one. Live 1st-edition placements on those sheets may carry that error.

## Why the 30 frame-checked sheets stop (run v0.3, 12 Dec, development look)
- **Scale vs edition (S14), 18 sheets:** the frames are fine. 15 sheets come from a second scan batch at about 121.5 px/km (the bulk is 117-118), and Kompong-Cham (W) is a low-resolution scan (70 px/km). S14 was meant to catch a wrong frame size, which would show as a scale off by a whole cell (tens of %), not 3%. Stopped by S14 alone: Kon-tum (W), Mu-Gia (W), Ha-Tinh (E), Oudong (E), Pak-Hin-Boun (E).
- **Shape vs record (S11b), 6 sheets:** the catalogue size disagrees with the frame: Phan-Rang (W)/(E) and Phan-Thiet (W)/(E) are taller sheets (54-58 km), and the Cao-Bang catalogue outlines are broken. Odd frames: stay with a person.
- **Opposite sides (S10), 8 sheets** (picture: model, prediction from the other three corners, live):
  - 3 have a corner the model got wrong (Ron (W) SW, Mu-Gia (E) NE, Ban Sot (E) SW); the prediction from the other three corners lands on the real corner.
  - 4 have right corners on a frame that is not a rectangle in the scan (paper stretch): Thât-Khê (E), Viêt-Trì (W), Tourane (W), Pho Bình Gia (W).
  - Quang Ngai: odd-size sheet; the model sits on the frame corner and live is 50 px off in blank paper.
- **Second pass tried** (`scripts/indochine100k/corner_second_pass_325.py`): re-centring the model on the predicted corner does not move it; searching only within 15 px of the prediction always finds a point and makes the sides agree by construction, and on Pho Bình Gia it would move a right corner 28 px onto a neighbouring line. **Not used:** S10 already sends all 3 real misses to a person, which is the right outcome.
