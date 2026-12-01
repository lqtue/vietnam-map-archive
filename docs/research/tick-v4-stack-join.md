# v4 prototype: join the two lines of a stacked label (2026-12-01)

**Question.** v3 misses stacked labels (`23G,` over `60'`). Does joining the two lines into one candidate raise
coverage without raising false accepts?

**Why this and not more training.** On 103 training-pool crops where Gemini 3.1 read the expected tick and Tuệ
confirmed it (yes/no page), v3's top label was a far-off value on 71, the expected label with too little margin
on 15, and no chain on 9. Boxing the candidates (`scratchpad` picture, not committed) showed the locator splits a
stacked label into two chains and puts `second_line_box` on the wrong ink. The trainer already draws 30% of its
synthetic labels stacked (`compose`), so the gap is in finding the lines, not in the weights.

**What was built.** `tick_v4.py`: v3's enhanced crop, the v2 candidates, plus up to 4 joined pairs (chain A, chain B
just below it and lined up). Same weights (`tick-nn3/weights.pt`), same scoring. `calibrate_nn_v2.py` takes `V4=1`.

**Results (training and validation sheets only; no test crop used).**

| | v3 (tau 3, g -1) | v4 |
|---|---|---|
| The 103 confirmed crops (all v3 misses, so not a fair sample) | 0 accepted | 29 at tau 3, 28 at tau 4, 24 at tau 6 |
| Validation coverage, rule: no false accept (273 crops, 256 erased units) | 77.1% at tau 3 | 75.8% at tau 6 |
| Validation, tau 3, g -1 | 77.1%, 0 false accepts | 78.8%, 1 false accept |
| Validation, tau 6, g -1 | 73.9%, 0 | 75.8%, 0 |

**Answer.** Joining recovers about a quarter of the confirmed stacked misses, but the extra candidates give more
chances to accept a wrong value, so the zero-false-accept rule forces a wider margin (tau 6) and validation coverage
ends 1.3 points *below* v3's. That is about 3 crops of 273, within noise, so there is no gain to show.

**So what.** Do not spend a gate 4 on this version. A separate, stricter threshold for joined candidates might keep
the gain; that is a small calibration change, not run. It would need a fresh blind gate to claim.

**Data.** Yes/no answers: `work/indochine-100k/tick-gemini-train/answers.json` (103 y, 4 s), untracked. Gemini 3.1
reads and the $0.19 call log sit beside it. Calibration: `work/indochine-100k/tick-nn3v4/calibration.json`.
