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
