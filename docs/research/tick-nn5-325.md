# Retraining the reader with series-325 crops (tick-nn5, 2026-12-02)

**Question.** Does adding series-325 training crops lift v3's coverage on series 325 without new wrong accepts?

**Answer.** No. Safety holds (0 wrong accepts on every set) but coverage does not move: series-325 test-half sheets 23 → 24 of 49 (stage 1) and 45 → 43 of 55 (longitude, new boxes). Series 561 changes by −2 to +3 crops per gate.

**So what.** Recognition is not the bottleneck on series 325. Tesseract could auto-label only 253 of 785 crops, and those are the easy ones, so the hard forms (stacked, whole-grade, labels touching frame rules) gained no examples. The misses sit in finding and cutting the label chain, not in reading it. Series 325 goes into the preprint as a coverage limit; tick-nn3 stays the reader.

## Method

- Sheets: `harvest_325_train.py`, seed 20261202: 103 train, 103 test, 9 with catalogue faults excluded (`tick-325-split.json`). 786 crops fetched on the train half only (label_boxes_v2; 139 MB, tiles.maparchive.vn).
- Labels: `tick_tess_v2.py` with `TESS_HARV=tick-325-train`: 785 crops, 56 with no chain, 253 labelled by Tesseract (25 whole-grade). Merged with the 3,084 series-561 entries (`tess-v2-plus325.json`).
- Training: `train_tick_nn_v2.py`, same seed (20261201), 80 epochs, 1,919 s CPU. Best validation exact 0.976 at epoch 51. Weights `tick-nn5/weights.pt`, sha256 `23a15ba9dd9bc0cef65026d2a44bd121d28b18a4704e03cca81e5b2926e8af85`.
- Scoring: frozen v3 settings (`READER=nnlex3 NN_NOWHOLE=1 NN_TAU=3 NN_G=-1 NN_WIN=1.0`), old and new weights on the same crops. Series 325 only on test-half sheets (`tick-labels-325-stage1-testhalf.json`, `tick-labels-325-lon-v2-testhalf.json`), since some spent gate crops sit on train-half sheets. Log: `work/indochine-100k/tick-nn5-compare.log`.

| Set | tick-nn3: wrong, correct | tick-nn5: wrong, correct |
|---|---|---|
| Gate 1 | 0 of 300, 241 of 264 | 0 of 300, 244 of 264 |
| Gate 2 | 0 of 298, 237 of 265 | 0 of 298, 235 of 265 |
| Gate 3 | 0 of 299, 243 of 261 | 0 of 299, 242 of 261 |
| Series 325 stage 1, test half | 0 of 94, 23 of 49 | 0 of 94, 24 of 49 |
| Series 325 longitude, test half (Claude's labels) | 0 of 59, 45 of 55 | 0 of 59, 43 of 55 |

Limits: one seed, one run; Tesseract-only labels (no pseudo-labels from v3, which could add the forms Tesseract misses but risk teaching v3 its own errors).
