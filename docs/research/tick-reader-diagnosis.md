# Trained tick reader: diagnosis and a proposed v2

2026-12-01. Indochine 1:100k printed-tick edge read. Results so far are in `placement-ledger.md`. The checks are in `scripts/indochine100k/diagnose_nn.py` and `diagnose_nn_mask.py` on `audit-main` (`2d0a5ea6`). Run them from the main checkout with the venv `work/ocr/.venv-train`. They do not fetch anything or train anything.

## What the checks found

**1. The masker often leaves the label in place.**

`tick_nn.masked()` whitens the three candidate chains. When the real label is not among them, it stays intact, and the crop is still labelled "no label". This happens, for example, when the `ᴳ` superscript and the comma split `117ᴳ,20'` out of its chain. All 5 of the 5 masked validation crops accepted at the strictest grid point (tau 0.995, floor −3) still show the label clearly, for example `23ᴳ,10'`, `117ᴳ,20'` and `112ᴳ,60'`. Three of the five come from one sheet, `452e84c2`, and two are the same tick from two harvests.

On the 2,898 non-test crops that have a chain, model 1 reads the target on 137 masked crops. This count is not a bound: model 1 trained on these crops and these targets. In a seeded random 20 of the 137 (`diagnose_nn_sample.py`), 16 still show the label. The other 4 show no label, and the model wrote the target anyway, onto lines or a blank.

This changes two earlier conclusions:
- **The floor rerun's "no valid threshold".** That result partly measured the masker, not the reader.
- **The abstain retrain.** It trained on copies of the real label marked as "no label".

**2. Chain 0 is not the label on about 7% of training crops.**

On 197 of 2,898 crops, model 1 reads the target from another candidate chain, not from chain 0. In a seeded random 20 of the 197, 16 are confirmed: chain 0 is hatching or contour texture and the label is another chain. On the other 4, the target was "read" from a grid number (`570` as `24g70`), from texture or from place lettering, and the real label is not a chain at all.

In training, the target text is fixed to chain 0, so on these crops the model learns the target from texture. The real label can then become an "other chain" with an empty label. This does not contradict the test breakdown (only 3 of 29 wrong reads had the answer on another chain): at read time every candidate chain is scored and the best one is kept. Only training uses chain 0 alone. The all-tick harvest crops also use the wider production window, which holds more map texture.

One caution for both counts: model 1 writes a well-formed label on nearly every chain (`16g70`, `20g80`, `13g10` on map texture). Part of that is memory of these same wrongly labelled training crops, so it is not clean evidence of a format prior.

**3. The retrain was chosen for abstaining, not for reading.**

`evaluate()` picks the best epoch on exact match over all validation examples, and about half of them have empty targets. Scored on label crops only (332 validation crops):

| Model | Label crops read exactly | Masked crops left empty |
|---|---|---|
| Model 1 | 62% (207 of 332) | 49% |
| Model 2 (abstain retrain) | 45% (148 of 332) | 98% |

Model 2 reads worse (148 against 176 top-1 right on the test crops). Two causes are possible, and they are not separated:
- **Checkpoint selection.** The epoch was picked on the mixed metric.
- **The training mix.** Half the targets are blank, which can depress reading at every epoch.

Only the best epoch was saved, so this cannot be tested after the fact. The masker's label-intact "no label" examples are about 2% of the 5,465 training examples, too few on their own to explain the drop.

**4. Not the cause: test values unseen in training.**

Every test value's whole grade appears in training, and all but one test value does too. Model 1's 30 wrong top-1 reads are all on values that were seen. So the misreads are digit errors, not missing classes.

**5. Not supported: "label fragments as negatives".**

Six "other chain just below the label" negatives were viewed: the first six found, not a random draw. All six are contours, paths or map lettering, not minute digits.

**Still open: #85.** On the test set, model 1 read the grid number `340` as `115g40`. The model outputs a well-formed label where none is printed. This fits the implicit language model that LSTM OCR models learn (Sabir, Rawls & Natarajan, ICDAR 2017, arXiv 1805.09441: up to about 5 characters of context, and a 2.4% CER gap against random-character test sets). Here almost every non-empty training target has the same shape, `NNNgNN`. This is a hypothesis, not a measured result.

## Proposed v2 (same CRNN, cleaner data, a different way to abstain)

**0. Find the label by where it sits.**

`candidates()` ranks chains by how close their length is to the usual length, and keeps the top 3. In the wide windows, hatching and contour chains crowd out the label. Rank instead by:
- distance from the tick, on the side where the label is printed;
- glyph height, which is uniform for printed labels;
- the `ᴳ` superscript.

This is a reject-or-pick rule in Heitzler's sense: it chooses among regions read from the image and fills nothing in. Check it with the same seeded samples.

**1. Clean labels with Tesseract agreement.**

Keep a training crop only when Tesseract (`tick_reader`, 162/20/25 on test) reads the target. Train on the chain Tesseract read from, not on chain 0. This drops crops with no label, wrong regions and most form errors. It also takes the whole-grade versus full form from what is printed, not from `looks_whole_only`.

Cost: fewer crops, and a bias towards labels Tesseract can already read. Item 3 below is the remedy.

The lit file's Heitzler 2018 per-symbol labels were hand-made. This step labels by agreement between the target and a second reader.

**2. Transcribe, don't blank.**

Drop the "label erased → empty" and "other chain → empty" examples. Instead, train the model to write what is printed, digits included. Then `340` should come out as `340`. The lexicon scorer rejects it because the best free path is far more likely than any legal label: Strauß et al. 2016, "rejected immediately" when the image does not fit the expression (arXiv p. 18).

The accept rule becomes the one the lit file already proposed:
- LLR = log p(expected) − max log p(legal alternative), with the neighbour ticks named explicitly;
- plus a guard on log p(expected) − log p(free best path).

Keep a small share of truly empty crops, under 10%, taken from places with no print.

**3. Synthetic strings built from real glyphs.**

Cut digit, `ᴳ`, comma and `'` glyphs from training-sheet crops that Tesseract verified. Recompose them into:
- random legal labels with whole grades the sheets never show;
- illegal digit strings (2 to 4 digits, like grid numbers), labelled with their digits.

Mix them with the real crops. This breaks the `NNNgNN` prior behind #85 and gives the model far more digit variety than 150 sheets do.

Precedent:
- Jaderberg et al. 2014 trained only on synthetic text.
- Martínek et al. 2019, as cited in Chung & Wang 2026 (arXiv 2609.11495, §2), composited real glyph images into generated lines before fine-tuning on real data.
- In Chung & Wang, synthetic-only training reached at most 87.92%, against 95.09–96.28% for configurations that add real images, so real crops stay in the mix.

Rule: use glyphs from training sheets only.

**4. Pick the checkpoint on label-only validation accuracy.**

Report abstain accuracy as its own line, and do not let it choose the epoch.

**5. Optional: cross-fold models that vote.**

Train 5 models on sheet folds and accept only when they agree with high confidence. Reul et al. 2017 (arXiv 1711.09670) report up to 50% fewer errors on early printed books from cross-fold training plus confidence voting. Chung & Wang 2026 reach 98.27% by voting. This costs about 5× the CPU training time and no money.

**6. Unchanged.** The locator and the gate's false-accept test stay as they are. Structure only rejects. Tesseract stays the baseline.

## Evaluation: the 207 test crops are spent

The smoke run, the full run and the retrain were each scored on the 207 crops, and #85 was looked at by eye. A v2 tuned with that knowledge cannot claim a pass on the same crops.

A new claim needs new labels. Take about 300 crops from `tick-harvest-all/` on the 179 held-out sheets. These are ticks that were never labelled or scored, and no model trained on these sheets. Label them blind, and fix the gate in the ledger before any run. The first gate's counts carry over as the bar, with Tesseract re-scored on the new crops.

Not checked:
- The Martínek 2019 papers themselves; they are only seen through Chung & Wang's citation.
- The body of Sabir 2017 beyond its abstract and introduction.
- Lund & Ringger's multi-engine work; only search abstracts were seen.
