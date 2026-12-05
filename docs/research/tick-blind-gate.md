# Tick reader: the blind gate (written before any label or read)

Written 2026-12-01, committed before the first blind label was collected and before any reader
read these crops. Nothing below changes after that commit. If it must change, write a new gate and
draw new crops.

**Question.** Can the trained tick reader read the printed grade label on its own, safely
enough to place a sheet? And is v2.1 worth its extra steps over v2?

**Why.** The 207 hand-labelled test crops are spent: several runs scored them and their errors
shaped the v2.1 fix. The v2 and v2.1 numbers on them (188 and 189 correct, 0 and 1 false accepts)
are indicative only. This gate is the clean claim.

## Crops

- `scripts/indochine100k/blind_sample.py`, seed 20261205, writes
  `work/indochine-100k/tick-labels-blind300.json`. There are 300 crops from `tick-harvest-all`
  on the 179 test sheets (the sheets that hold a hand-labelled crop), with no crop labelled
  before. One crop comes from every sheet, then a second from 121 sheets. The axes are 166
  latitude and 134 longitude. The pool is 2,649 crops. No reader output is used in the draw.
- The test sheets were never trained on or calibrated on. `train_tick_nn_v2.py` asserts this.
  `tick-nn3/tess-v2.json`, the source of the pseudo-label round, shares 0 sheets with the test
  set (checked 2026-12-01).
- **Known limit.** The crops are new ticks, but they lie on the same 179 sheets as the spent 207.
  v2.1's fix was shaped by errors on those sheets. Sheet-level style is therefore not fully
  unseen by the people who built the reader.

## Labels

- Tuệ labels every crop on `scripts/indochine100k/label_page.py` (local, port 8794).
- The page shows the crop by index, with the axis and two faint centre lines. It never sends
  the target, the file name, the sheet or any reader output to the browser.
- Answers:
  - the label beside the tick nearest the centre (e.g. `15g10` gives 15.10);
  - `15g` for a whole-grade label with no minutes;
  - *no label*, which counts as a negative: any accept on it is a false accept;
  - *label cut* or *can't read*, which are left out of the score and counted.
- Seconds per crop are logged.
- The earlier 207 labels were made in Claude sessions with the target and the reader's output
  stored beside each label. Whether the labeller saw them is not recorded. That is a limit of
  the old set, not of this one.

## Readers, frozen

The weights are untracked. The hashes pin them:

| Reader | Scorer setting | Weights | Thresholds (validation only) |
|---|---|---|---|
| v2 | `READER=nnlex2 NN_TAU=2 NN_G=-0.2` | `work/indochine-100k/tick-nn3/weights.pt` | `tick-nn3/calibration.json` (picked tau 2, g -0.2) |
| v2.1 | `READER=nnlex21 NN_TAU=1.5 NN_G=-0.2` | `work/indochine-100k/tick-nn4/weights.pt` | `tick-nn4/calibration.json` (picked tau 1.5, g -0.2) |

Full hashes:

- `tick-nn3/weights.pt`: `cf91f5f581012f06a7b0bc72a44c5570aba1033d4a400f2bfb08362d4e45c546`
- `tick-nn3/calibration.json`: `c87334952e5ddc168ed449fd7495862fc0f1afcd4f489b0f77c92b55b8ef2301`
- `tick-nn4/weights.pt`: `a7a860fc7a2b3e39d019feaeb54e7928b5029fbd4627b1856dfd076686ddc951`
- `tick-nn4/calibration.json`: `69231ba7e2ca8eabaa14a530e546b48539fcd399c280881418195449f1066b5d`

Tesseract (`tick_reader.read_all`) is also scored as the baseline. It is not part of the rule.

## Scoring, once, after all 300 are answered

Run from the main checkout, with `S=<worktree>/scripts/indochine100k`:

```
LABELS=tick-labels-blind300.json READER=nnlex2  NN_TAU=2   NN_G=-0.2 NN_WEIGHTS=work/indochine-100k/tick-nn3/weights.pt \
  PYTHONPATH=$S work/ocr/.venv-train/bin/python $S/false_accept.py work/indochine-100k/tick-harvest-all work/indochine-100k/tick-blind/reads-v2.json
LABELS=tick-labels-blind300.json READER=nnlex21 NN_TAU=1.5 NN_G=-0.2 NN_WEIGHTS=work/indochine-100k/tick-nn4/weights.pt \
  PYTHONPATH=$S work/ocr/.venv-train/bin/python $S/false_accept.py work/indochine-100k/tick-harvest-all work/indochine-100k/tick-blind/reads-v21.json
LABELS=tick-labels-blind300.json PYTHONPATH=$S work/ocr/.venv/bin/python $S/false_accept.py work/indochine-100k/tick-harvest-all work/indochine-100k/tick-blind/reads-tess.json
```

The scorer reproduces the old-set numbers with this code: Tesseract 162 correct, 12 false-accept
crops; v2 188, 0; v2.1 189, 1 (checked 2026-12-01).

**Definitions.**

- *Scored crops* = labelled crops + no-label crops. Cut and unreadable crops are left out.
- A **false-accept crop** is any one of:
  - a labelled crop where the reader accepts a value ±0.1 or ±0.2 from the label;
  - a labelled crop where the reader accepts any other value on the same axis among the labels
    in the set;
  - a labelled crop where the label differs from the tick the pipeline expects and the reader
    accepts the expected tick (the pipeline's own failure);
  - a no-label crop where the reader accepts anything.
- **Correct** means a labelled crop where the reader accepts the printed label.

## The rule

**A reader passes** when both of these hold:

1. **False accepts.** The one-sided 95% Clopper–Pearson upper bound on (false-accept crops ÷
   scored crops) is at most **2.0%**. With about 280 scored crops, this allows at most 1
   false-accept crop (0 gives about 1.1%, 1 about 1.7%, 2 about 2.2%).
2. **Coverage.** Correct ÷ labelled crops is at least **85%**. On the spent set, v2 had 91% and
   Tesseract 78%.

**v2.1 replaces v2** only if both of these hold:

- its false-accept crops are no more than v2's;
- it has at least 6 more correct crops than v2 (2% of 300).

Otherwise v2 stays, because it has fewer steps and no pseudo-label round. Both readers are
reported either way, with the paired counts (crops one reader gets right and the other does not).

**If neither passes:**

- *False accepts over the bound:* the reader cannot place sheets alone. It needs a second reader
  as a veto; Tesseract cost about 40 correct crops on the spent set.
- *Coverage under 85%:* the reader is safe but leaves too many ticks unread. Report it as a
  partial result.

Neither outcome may be fixed by re-tuning on these 300 crops.

**Also reported, outside the rule:** seconds per crop (bet 2), counts of cut, unreadable and
no-label crops, and Tesseract on the same crops.

A ledger row goes on `placement-ledger` whether the readers pass or fail.

## Result (scored once, 2026-12-01)

Labels committed in `77d63388` before any reader read the crops. Tuệ answered all 300: 264
labelled (6 whole-grade only), 36 no label, 0 cut, 0 unreadable. Seconds per crop: median 3.0,
mean 4.4, 22.1 minutes in all. Read caches: `work/indochine-100k/tick-blind/` (untracked). The
weight hashes match the table above.

**As labelled (the pre-registered result):**

| Reader | Correct of 264 | False-accept crops of 300 | 95% upper | Passes |
|---|---|---|---|---|
| v2 | 233 (88.3%) | 5 | 3.5% | **no**: false accepts |
| v2.1 | 234 (88.6%) | 6 | 3.9% | **no**: false accepts |
| Tesseract | 187 (70.8%) | 24 | 11.1% | no |
| v2 + Tesseract veto | 177 (67.0%) | 3 | 2.6% | no |

**Neither reader passes.** v2.1 does not replace v2: it has more false accepts (6 against 5) and
only 1 more correct crop.

**Paired counts** (`DUMP=` outputs of `false_accept.py`, compared by `paired_blind.py`):

- Correct reads: both readers 227, v2 only 6, v2.1 only 7.
- False accepts by both: #60, #79, #132, #186 and #295.
- False accept by v2.1 only: #107.

**Label check, done after scoring and reported apart from the result above** (Claude, by eye,
2026-12-01).

- *Labelled crops.* A typing slip that changes the value makes the label differ from the
  expected tick. All 4 crops where it differs were viewed, so every labelled crop is covered,
  whatever any reader did.
  - Two are slips: #79 shows `111g80` but was typed `118g80`, and #186 shows `112g30` but was
    typed `122g30`. In both, all three readers accepted the true value, and the scorer counted
    that as a false accept.
  - The other two are real; see sheet `329da7e0` below.
- *No-label crops.* All 36 were viewed on one contact sheet. Each shows only kilometre grid
  numbers, place names or bare frame, except two that show a grade label cut by the crop edge:
  - #60, `117G,` with no minutes visible;
  - #157, `116` at the right edge.

  Under the labelling rules both would be *cut*.
- The typed labels stay in `tick-labels-blind300.json`. The fixed copy is
  `tick-labels-blind300-adjudicated.json`, with each change recorded beside the crop. #60 and
  #157 stay *no label* in both files.

| Reader, fixed labels | Correct of 264 | False-accept crops of 300 | 95% upper | Passes |
|---|---|---|---|---|
| v2 | 235 (89.0%) | 3 | 2.6% | no: false accepts |
| v2.1 | 236 (89.4%) | 4 | 3.0% | no: false accepts |
| Tesseract | 189 (71.6%) | 22 | 10.3% | no |
| v2 + Tesseract veto | 179 (67.8%) | 1 | 1.6% | no: coverage |
| v2.1 + Tesseract veto | 181 (68.6%) | 1 | 1.6% | no: coverage |

If #60 and #157 are also left out as *cut*, v2 has 2 false-accept crops of 298 (upper bound
2.1%), which still fails. v2.1 has 3 of 298 (2.6%). **The verdict holds under every version of
the labels.**

**Why v2 fails.** All three of v2's real false accepts take the whole-grade form:

- #60: a label cut by the crop edge (`117G,`, no minutes visible) was accepted as 117 whole.
- #132: a stacked `21G` over `20'` was accepted as 21 whole.
- #295: a stacked `25G` over `20'` was accepted as 25 whole.

v2.1 adds a minute-digit error: #107, `15g30` accepted as 15.1.

The fix is to accept the whole-grade form only on stronger evidence, or not at all. Only 6 of
264 labels were whole-grade only. That change was found on these crops, so claiming it needs a
new blind set.

**The pipeline's own case** is a label that differs from the tick the pipeline expects. Two
crops are like this after the typo fixes, both on sheet `329da7e0` (Phu Diên Châu (W)). It prints
`20g10` and `20g20` where its catalogue extent (21.0–21.5 grades) expects 21.1 and 21.2. No reader
accepted the expected value. If this sheet is among the published rows, it may be placed one
grade off; that is a separate check.

*5 Dec 2026: checked. The sheet is placed correctly; its side latitudes are misprinted
(`tick-sheet-gate.md`, correction).*

**Labelling rule added during the sitting.** At crop 118 the rule was made explicit: when the
only grade label in the crop belongs to a nearby tick, type that label. The no-label check above
found no uncut label among the earlier *no label* answers.

## Added after the gate: Gemini, zero shot (2026-12-01)

This was not part of the pre-registered gate. Gemini is an outside reader that was never tuned on
these crops, so it is scored on them once, under the same scorer and definitions.

- **Setup.** `gemini_read_blind.py`, model `gemini-3.1-flash-lite`.
  - The cheapest model open to this key: `gemini-2.5-flash-lite` answers 404 for new users.
  - No thinking: 0 thinking tokens logged.
  - The audit's production prompt, unchanged. Only the crop image was sent.
- **Cost.** 300 calls, 353,148 input and 3,449 output tokens, about $0.09. Reads are in
  `work/indochine-100k/tick-blind/reads-gemini.json` and the call log beside it (untracked).

| Reader | Labels | Correct of 264 | False-accept crops of 300 | 95% upper |
|---|---|---|---|---|
| Gemini 3.1 Flash-Lite | as typed | 242 (91.7%) | 18 | 8.8% |
| Gemini 3.1 Flash-Lite | fixed | 244 (92.4%) | 16 | 8.0% |
| Gemini 3.5 Flash-Lite | as typed | 210 (79.5%) | 6 | 3.9% |
| Gemini 3.5 Flash-Lite | fixed | 212 (80.3%) | 4 | 3.0% |

**Errors on the fixed labels:**

- **11 whole grades.** Stacked labels were read as the whole grade alone, such as `18g` for
  `18G` over `60'` (#2, #40, #86, #102, #103, #129, #132, #167, #268, #295), plus the cut
  `117G,` (#60). This is the same failure as v2.
- **3 copies of the prompt's own example.** On no-label crops #142, #159 and #163, Gemini
  answered `112g00`. That is the example value written in the prompt.
- **2 others.** On no-label #80 it answered `118g50`. On #105 it answered `17g690`, accepted as
  17.7 against a printed 17.9.

**Indicative only.** These checks were chosen after seeing the errors, on a spent set, so they
claim nothing:

- Gemini with whole-grade reads ignored: 238 correct, 5 false accepts.
- v2 with Gemini as a veto: 221 correct, 3 false accepts.
- v2w with Gemini as a veto: 220 correct, 0 false accepts.
- v2w alone: 235 correct, 0 false accepts.

**Gemini 3.5 Flash-Lite** (same prompt and crops; thinking set to "low", 0 thinking tokens
used): 300 calls, 353,148 input and 4,452 output tokens, about $0.12. It reads less: 29 replies
were empty. It is wrong less often, with 4 false accepts on the fixed labels:

- #60, the cut `117G,` read as `117g`;
- #280, `25g40` read as `25g`;
- #295, `25g20` read as `25g00`;
- #67, a no-label crop read as `14g90`.

It did not copy the prompt's example.

**So what.** Gemini reads the most labels, but it is confidently wrong on 16 of 300 (about 5%),
against 3 for v2 and 22 for Tesseract. It also picks up the example from its own prompt. To use
it as a reader, it needs the same gate as v2.
