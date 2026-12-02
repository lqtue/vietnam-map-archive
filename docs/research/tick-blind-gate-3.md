# Tick reader: blind gate 3 (written before any label or read)

Written 2026-12-01 and committed before the first label was collected and before any reader read
these crops. Nothing below changes after that commit.

**Question.** Does v3 pass the rule that v2w missed by one false accept in gate 2?

## What v3 changes, and where each change came from

- **Ink found relative to the paper** (`tick_v3.py`). The paper tone is divided out (median over a
  121-px window), and ink depth is scaled by 2.0 before the fixed 140 cut-off. The weights are
  v2's and unchanged.
  - *Source:* gate 2's misses. About 14 of v2w's 33 misses were faint, thin type broken into
    fragments.
- **A wider margin.** The threshold rule is now no false accept at all on validation (`ZERO_FA=1`),
  giving τ 3, g −1.
  - *Source:* gate 2's two false accepts, both single misread minute digits.
- **No whole-grade form,** as in v2w.

**Settings chosen on validation only.** The 353 crops (19 sheets) and 333 erased units gave:

- window and gain, from a sweep of 11 settings: 2.0 and 121;
- coverage 77.1% with 0 false accepts in 686 (upper bound 0.44%);
- for comparison, v2w had 75.4% with 2.

The sweep was small, but it ran on validation, so it may flatter v3 there.

**Indicative only, on spent crops,** after the fix was chosen from gate 2's errors:

| Crops | Correct | False accepts |
|---|---|---|
| Gate 1 (fixed labels) | 241 of 264 | 0 of 300 |
| Gate 2 | 237 of 265 | 0 of 298 |

## Crops

- `blind_sample.py <tick-harvest-all> 3`, seed 20261207, writes
  `work/indochine-100k/tick-labels-blind300-3.json`.
- 300 crops on 178 sheets. One sheet has nothing left.
- The pool is 2,049 crops: the gate-2 pool minus its 300. There is no overlap with any earlier
  set.
- No reader output is used in the draw.
- **Known limit:** these are the same test sheets as in gates 1 and 2.

## Labels

- Tuệ labels every crop on `label_page.py <tick-harvest-all> 8794 3`. It is the same blind page,
  where a space works as g.
- The rules are the same as in gate 2.
- **Label check before any read, as in gate 2.** Claude views every crop whose label differs from
  the expected tick, and every no-label crop. Fixes are recorded in
  `tick-labels-blind300-3-checked.json`, which is committed before any read and is the primary
  file.

## Readers, frozen

| Reader | Scorer setting | Files |
|---|---|---|
| **v3 (the claim)** | `READER=nnlex3 NN_NOWHOLE=1 NN_TAU=3 NN_G=-1` | weights `tick-nn3/weights.pt` sha256 `cf91f5f581012f06a7b0bc72a44c5570aba1033d4a400f2bfb08362d4e45c546`; `tick-nn3v3/calibration.json` sha256 prefix `0a45c338458e9cf5`; `tick_v3.py` at this commit |
| v2w (reference) | `READER=nnlex2 NN_NOWHOLE=1 NN_TAU=1.5 NN_G=-2` | as in gate 2 |
| Tesseract (baseline) | default | |

No Gemini run is planned. One can be added only by an addendum committed before any read, with
Tuệ's yes for the cost.

## Scoring, once

Use `false_accept.py` with `LABELS=tick-labels-blind300-3-checked.json`, crops dir
`work/indochine-100k/tick-harvest-all`, and caches in `work/indochine-100k/tick-blind-3/`. Write
`DUMP=` files and run `paired_blind.py` for v3 against v2w.

## The rule (unchanged)

v3 passes when, on the checked labels:

- the one-sided 95% Clopper–Pearson upper bound on false-accept crops is at most **2.0%**; and
- at least **85%** of labelled crops are read correctly.

Report pass or fail, and add a ledger row either way. Do not tune on these crops.

## Result (scored once, 2026-12-01)

**Labels.** Tuệ answered all 300 (`55c80154`): 261 labelled, 38 none, 1 cut. Median 2.1 s per crop,
10.9 minutes in all.

**Label check** (`93edce64`, committed before any read). Claude viewed every crop whose label differs
from the expected tick, and every no-label and cut crop (40 in all):

- #89 and #283 were marked none but each shows a grade label cut by the crop edge. Both changed to cut.
  `false_accept.py` leaves out a cut crop only if it has a `note` ("label cut" or "unreadable"); these two
  have none, so both were scored as no-label crops (the stricter way: any accept would count as a false
  accept). Scored crops: 299 (300 less the one cut crop that has a note). v3, v2w and Tesseract accepted
  nothing on either crop (stored outputs `out-*.json`), so leaving them out gives 0 of 297, same 1.0% bound.
- #37 prints `12G,50` against the expected 12.6, so its label stays (12.5).
- The other 35 no-label crops show only kilometre numbers, place names or bare frame.

The weight and calibration hashes matched the table above (`cf91f5f5…`, `0a45c338…`).

| Reader | Correct of 261 | False-accept crops of 299 | 95% upper | Passes |
|---|---|---|---|---|
| **v3 (the claim)** | **243 (93.1%)** | **0** | **1.00%** | **yes** |
| v2w (reference) | 230 (88.1%) | 0 | 1.00% | yes |
| Tesseract | 210 (80.5%) | 11 | 6.0% | no |

**v3 passes gate 3.** Both parts of the rule hold: the false-accept bound is 1.00% against 2.0%, and
93.1% read correctly against 85%.

- **Paired, v3 against v2w:** correct by both 228; v3 only 15; v2w only 2. No false accept by either.
- **The one crop whose label differs from the expected tick (#37):** no reader accepted the expected value.
- **v2w also passes here.** It had 2 false accepts in gate 2, so its zero on these crops is partly luck.
  v3's margin is the sturdier of the two, but the two gates don't separate them by a test.

**What this does and does not show.**

- It shows v3 as frozen meets the rule on 300 new crops.
- v3's fix was chosen from gate 2's errors, so gate 3 is the first test on crops it never shaped.
- The crops lie on the same 179 test sheets as gates 1 and 2. It says nothing about other sheets or
  other series.
- One pass is one draw. The upper bound (1.00%) is the honest size of the claim, not "zero errors".
