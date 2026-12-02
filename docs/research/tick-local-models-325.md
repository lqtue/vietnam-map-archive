# Local models on series-325 label crops (exploratory)

**Question → Answer → So what.** Can free local models read the printed edge-tick labels on series-325 crops where v3 reads about 62%? **Answer:** yes for a pair of v3 + PP-OCRv5 box detection (136 of 200 correct, 0 false accepts on 217 crops, against v3's 123 of 200). PP-OCRv5's own recogniser reads 1 of 200. Qwen3-VL-4B (free read) reads 158 of 200 but with 26 false-accept crops, so it fails the 0-false-accept condition. **So what:** Bet 2 (measured gates) gets a candidate reader for series 325 that adds box detection to v3. It needs a fresh blind gate (these labels were seen before, and the crops were used for the v3 gates), so it is not a claim. Qwen as a free reader is not usable as it stands. The teacher-forced check was not run (see Method).

## Method

**Crop set.** The 200 labelled crops in `tick-whole-guard.md` (stage-1 latitude 84, lon-v2 116), plus 17 no-label crops, 217 in all. `cut` rows are left out. Source: `tick-labels-325-stage1-checked.json` (latitude rows) and `tick-labels-325-lon-v2-claude.json`. Crops: `work/indochine-100k/tick-325-blind/crops/` and `tick-325-lon-v2/crops/` in the main checkout. The label files are not edited.

**Scoring** (`scripts/indochine100k/local_models_325.py`). For each crop, a universe U = {target ±0.1, ±0.2, target} ∪ {every label on the same axis in the set} ∪ {label}. A method gives the set A of values it accepts. Correct = label ∈ A. False accept = any value in A other than the label, or any value at all on a no-label crop. Bound = one-sided 95% Clopper–Pearson on the false-accept crop rate (`beta.ppf(0.95, k+1, n−k)`). Six labelled crops are off-target (label differs from the expected tick by at least 0.015); they are counted in the table and listed in `local-models-325/v3-baseline.json`.

**Baseline check.** v3 is rebuilt from the cached `reads-v3.json` with the frozen settings (`READER=nnlex3 NN_NOWHOLE=1 NN_TAU=3 NN_G=-1 NN_WIN=1.0`). It gives 123/200 correct, which matches the saved whole-guard outputs (latitude 37 + longitude 86). It has 0 false accepts on this scorer.

**Test 1: PP-OCRv5 det, then v3.** PP-OCRv5 mobile detector on each crop. Each box is cropped with 4 px padding (clamped) and saved. v3 is run on each box with the same frozen settings, and the box's accepted values are added to the full-crop set. The recogniser (PP-OCRv5 mobile rec) is run on each box; its text is parsed with the strict parser (digits, `G`/`g`/`ᴳ`, optional `,NN`). A crop accepts a value only if the box texts parse to exactly one value.

**Test 2: Qwen3-VL-4B-Instruct 4-bit.** Model `mlx-community/Qwen3-VL-4B-Instruct-4bit` under mlx-vlm, prompt "What grade label is printed next to the tick? Answer like 114G,80.", greedy, 12 new tokens. The teacher-forced check (log-prob of each candidate `NNG,MM` given the crop and a blank grey image, margin m, gain g) was tried first (`local_models_325_qwen.py`). It took about 100 s per crop on the 8 GB M1 (10 forward passes, each re-encoding the image), so it was dropped under the 45-minute rule. **No m or g was fitted** (`local_models_325_qwen_fit.py` was written, but it was never run on a completed calibration set, so its output is not used). The fallback free read is `local_models_325_qwen_free.py`: 100 calibration crops from series 561 (the first 100 by `i`, to check the strict parse), then 217 series-325 crops.

## Table (series 325, 217 crops; 200 labelled)

| Row | Correct /200 | False-accept crops /217 | 95% UB | Notes |
|---|---|---|---|---|
| v3 full crop (baseline, frozen) | 123 | 0 | 1.37% | matches `tick-whole-guard.md` flag-off (123/200) |
| **PP-OCRv5 det + v3 (box OR full crop)** | **136** | **0** | **1.37%** | +13 over v3; v3's own full-crop accepts are kept |
| PP-OCRv5 det + v3, boxes only | 120 | 0 | 1.37% | what the boxes add alone |
| PP-OCRv5 rec (free read, boxes, strict parse) | 1 | 4 | 4.17% | the 4 false accepts are misreads (18.4 read as 3.0, 17.4 as 17.0, 19.6 as 19.0, 11.6 as 1.0) |
| PP-OCRv5 rec, full crop (secondary) | 0 | 0 | 1.37% | no text on the full crop |
| Qwen3-VL-4B free read (strict parse) | 158 | 26 | 16.2% | 16 labelled and 10 no-label crops; 33 of 217 replies do not parse |
| Qwen3-VL-4B teacher-forced (m, g) | not run | | | dropped: about 100 s per crop |
| PaddleOCR-VL 0.9B | not run | | | skipped (time) |
| Gemini (series 325) | no figure | | | none for this set in the docs |

Verdict by the task's rule (win = more correct than v3 with 0 false accepts): **PP-OCRv5 det + v3 is a win on this set** (exploratory). **Qwen free read is a kill** as a free reader (more correct, but 26 false-accept crops). **PP-OCRv5 rec alone is a kill.**

## Failures and things to know

- **Qwen copies the prompt's example.** The free read returns `114G,80` (the example in the prompt) on 10 of the 17 no-label crops, and 114.8 is the most common output overall. Its accepts on labelled crops also include far values (e.g. 135.0 for a 15.0 label, 245.0 for 24.0). Its 158 correct is partly this default answer agreeing with some labels. Treat its count as unreliable.
- **Qwen calibration on series 561.** On the 100 gate-1 crops, 56 are correct and 7 are wrong or parsed on a no-label crop, so the free read already fails on the calibration set, before series 325 is scored.
- **Off-target labels.** Six labelled crops print a value other than the expected tick (e.g. 112.0 for 112.4). Under this scorer, a model that reads the printed value counts as correct; no reader currently scores them.
- **v3 with the window rule.** `NN_WIN=1.0` blocks values more than 1 grade from the expected tick. This blocks the earlier v3 false accept (#120, 115.6 on 113.6) that `tick-whole-guard.md` reports on an unwindowed run. On this set v3 has 0 false accepts with the window.
- **Exploratory.** These labels were seen before, and the crops were used for the v3 gates and the whole-guard tuning. A coverage claim needs a fresh blind gate (`tick-325b`), which this test does not touch.
- **Memory.** Qwen 4-bit and PaddleOCR ran one at a time; nothing else was loaded. No crash.

## Versions and models

- Python 3.13.11 (`/opt/homebrew/bin/python3.13`), venv `work/ocr/.venv-local-vlm`
- paddlepaddle 3.3.1, paddleocr 3.7.0, paddlex 3.7.2 (PP-OCRv5_mobile_det and PP-OCRv5_mobile_rec, from the PaddleX official source)
- mlx 0.32.5, mlx-vlm 0.8.2, transformers 5.25.0, scipy 1.18.1, numpy 2.3.5
- Qwen3-VL-4B-Instruct 4-bit: `mlx-community/Qwen3-VL-4B-Instruct-4bit` (about 1.9 GB, Hugging Face cache)
- v3 reader: `.venv-train` torch, `tick-nn3/weights.pt` (unchanged)

## Disk

About 1.9 GB for the Qwen weights, about 21 MB for PaddleX models (`~/.paddlex`), about 1.7 GB for the `.venv-local-vlm` packages. Total about 3.6 GB, under the 8 GB cap.

## Commands

From `work/indochine-100k` in the main checkout, with `PYTHONPATH=/Users/airm1/Work/Projects/vma-indochine/scripts/indochine100k`:

```
work/ocr/.venv-train/bin/python scripts/indochine100k/local_models_325_v3.py
work/ocr/.venv-local-vlm/bin/python scripts/indochine100k/local_models_325_paddle.py
work/ocr/.venv-train/bin/python scripts/indochine100k/local_models_325_v3_boxes.py
.venv-train/bin/python scripts/indochine100k/local_models_325_test1.py
work/ocr/.venv-local-vlm/bin/python scripts/indochine100k/local_models_325_qwen_free.py calib
work/ocr/.venv-local-vlm/bin/python scripts/indochine100k/local_models_325_qwen_free.py s325
work/ocr/.venv-local-vlm/bin/python scripts/indochine100k/local_models_325_qwen_score.py
```

Raw outputs (untracked, in the main checkout): `work/indochine-100k/local-models-325/` (`v3-baseline.json`, `paddle-det-rec.json`, `paddle-v3-boxes.json`, `test1-rows.json`, `qwen-free-325.json`, `qwen-free-calib.json`, `test2-rows.json`). The teacher-forced partial output `qwen-calib-raw.json` (one crop) is not used.

Commit `audit-main`, not pushed.
