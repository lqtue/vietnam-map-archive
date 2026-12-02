# Tick reader: blind gate 2 (written before any label or read)

Written 2026-12-01 and committed before the first label was collected and before any reader read
these crops. Nothing below changes after that commit.

**Question.** Does v2w, which is v2 without the whole-grade form, pass the same rule that v2
failed in gate 1 (`tick-blind-gate.md`)?

**Why.** Gate 1 failed on false accepts. v2 had 5 of 300 as typed, and 3 after two typing slips
were fixed. All three real errors accepted a bare whole grade (`21g`) where the label carries
minutes on a second line or the minutes are cut off. v2w counts an expected value only in its
full form (`21g00`). A bare whole-grade reading stays among the rivals, so it now counts against
the value instead of for it.

## How v2w was made (validation sheets only)

- Same weights as v2 (`tick-nn3`), same chains, same scoring (`READER=nnlex2`). New: `NN_NOWHOLE=1`
  (`tick_score_v2.pairs(whole=False)`).
- Thresholds were picked by `calibrate_nn_v2.py` on the 353 validation crops (19 sheets) and 333
  label-erased units. The setting was `NOWHOLE=1 MAX_UPPER=0.01`: among grid points whose 95%
  upper bound is at most 1%, the most coverage wins. This is stricter than v2's rule (observed
  rate at most 1%), because the test allows about 1 false accept in 300.
  - Picked: tau 1.5, g -2.
  - Validation coverage 75.4%, with 2 false accepts in 686 units (upper bound 0.91%).
  - For comparison, v2 on the same validation crops: 76.5% coverage, 6 false accepts (1.72%).
- Run once on the spent sets, as an indicative check and not tuned on:
  - Gate-1 crops with fixed labels: 235 of 264 correct, 0 false accepts of 300.
  - Old 207 crops: 176 of 207 correct, 0 of 229.

## Crops

- `scripts/indochine100k/blind_sample.py <tick-harvest-all> 2`, seed 20261206, writes
  `work/indochine-100k/tick-labels-blind300-2.json`.
- 300 crops: one from each of the 179 test sheets, then a second from 121 sheets. The axes are
  166 latitude and 134 longitude.
- The pool is 2,349 crops: the 2,649 of gate 1 minus its 300. No crop appears in any earlier
  label file.
- No reader output is used in the draw.
- **Known limit:** the crops lie on the same 179 sheets as both spent sets.

## Labels

- Tuệ labels every crop on `label_page.py <tick-harvest-all> 8794 2`. It is the same blind page:
  no target, sheet or reader output is shown.
- The rules are given in full from the start:
  - The label beside the tick nearest the centre.
  - If the only grade label belongs to a nearby tick, that label.
  - `15g` for a whole-grade label with no minutes.
  - `n` if there is no grade label (kilometre numbers and place names count as none).
  - `c` if the label is cut by the crop edge.
  - `u` if you can't read it.
- **Label check before any read.** After all 300 are answered and committed, and before any
  reader runs, Claude views every crop whose typed label differs from the expected tick, and every
  no-label crop.
  - Clear typing slips are fixed, and a no-label crop that shows a grade label cut by the edge is
    marked cut.
  - Each change is recorded beside the crop in `tick-labels-blind300-2-checked.json`, which is
    committed before any read.
  - **The checked file is the primary result.** The typed file is scored too and reported.
  - This check uses no reader output, so it cannot favour a reader.

## Readers, frozen

| Reader | Scorer setting | Weights and thresholds |
|---|---|---|
| **v2w (the claim)** | `READER=nnlex2 NN_NOWHOLE=1 NN_TAU=1.5 NN_G=-2` | `tick-nn3/weights.pt` sha256 `cf91f5f581012f06a7b0bc72a44c5570aba1033d4a400f2bfb08362d4e45c546`; `tick-nn3w/calibration.json` sha256 `6fa82417f3153e9ee8b853b89c905eef2cbd392706f70e76060f28f330227afc` |
| v2 (reference) | `READER=nnlex2 NN_TAU=2 NN_G=-0.2` | same weights; `tick-nn3/calibration.json` |
| Tesseract (baseline) | default | `tick_reader.read_all` |

## Scoring, once

Score with the same scorer and definitions as gate 1:

- `LABELS=tick-labels-blind300-2-checked.json`, crops dir `work/indochine-100k/tick-harvest-all`;
- read caches in `work/indochine-100k/tick-blind-2/`;
- `DUMP=` per-crop outputs, and `paired_blind.py` for v2w against v2.

## The rule (unchanged from gate 1)

**v2w passes** when both hold, on the checked labels:

1. The one-sided 95% Clopper–Pearson upper bound on false-accept crops ÷ scored crops is at most
   **2.0%**. With about 300 scored crops, that is at most 1.
2. Correct ÷ labelled crops is at least **85%**.

If v2w passes, it is the reader for placing sheets from their printed ticks, alone, with no
veto.

If v2w fails, report which part failed. Do not tune on these crops. The next step is chosen from
the errors and claimed only on a new set.

A ledger row goes on `placement-ledger` whether v2w passes or fails.

## Addendum, 2026-12-01: Gemini readers (committed with 0 of 300 crops answered and no reader run)

Two Gemini readers are added to gate 2, scored once after the label check under the same rule.
Each passes or fails on its own.

- **Models:** `gemini-3.1-flash-lite` (no thinking) and `gemini-3.5-flash-lite` (thinking level
  "low"). These are the two cheapest models open to this key. `gemini-3.8-flash`, the audit's
  default, is not tested.
- **Prompt:** the audit's production prompt, **unchanged** (`gemini_read_blind.py`: `SYSTEM`,
  `USER`). On gate 1, 3.1 Flash-Lite copied the prompt's example value `112g00` on three no-label
  crops. The prompt is kept as it is, so gate 2 measures that behaviour again on new crops rather
  than a fix made after seeing it.
- **Input:** the crop alone, as it is, with no upscaling (production upscaled ×2).
- **Parser:** strict (`GEMINI_STRICT=1`). A reply with more than two minute digits, such as
  `17g690`, counts as no read. This fixes a fault in our own parser found on gate 1. There, the
  loose parser turned `17g690` into 17.69 and counted it as 17.7, a false accept. With the strict
  parser, gate 1's 3.1 Flash-Lite count is 15, not 16. The official gate-1 number stays 16.
- **Commands:**

  ```
  GEMINI_STRICT=1 GEMINI_MODEL=gemini-3.1-flash-lite work/ocr/.venv/bin/python $S/gemini_read_blind.py tick-labels-blind300-2-checked.json work/indochine-100k/tick-harvest-all work/indochine-100k/tick-blind-2/reads-gemini31.json
  GEMINI_STRICT=1 GEMINI_MODEL=gemini-3.5-flash-lite work/ocr/.venv/bin/python $S/gemini_read_blind.py tick-labels-blind300-2-checked.json work/indochine-100k/tick-harvest-all work/indochine-100k/tick-blind-2/reads-gemini35.json
  ```

  Then run `false_accept.py` with `LABELS=tick-labels-blind300-2-checked.json` on each cache.
- **Cost:** about US$0.10 + $0.12, judging by gate 1. It is paid only with Tuệ's yes at scoring
  time.

## Result (scored once, 2026-12-01)

**Labels.** Tuệ answered all 300 (`234e8ebe`): 265 labelled, of which 18 were typed as a bare grade (by eye, 6 print a bare grade and 12 print `,00′`; see `tick-whole-guard.md`, Recount);
33 no label; 2 cut. Median 2.2 s per crop, 18.4 minutes in all.

**Label check** (`0a4fbae8`, committed before any read). Claude viewed every crop where the label
differs from the expected tick, and every no-label crop:

- #6 prints `20G,40`, so the label stays. It is on sheet `329da7e0` again (Phu Diên Châu (W)),
  where the print sits one grade below the catalogue.
- All 33 no-label crops show only kilometre numbers, place names or bare frame.

No label changed. The typed and checked files give the same scores.

The weight and calibration hashes matched the table above (`cf91f5f5…`, `6fa82417…`).

| Reader | Correct of 265 | False-accept crops of 298 | 95% upper | Passes |
|---|---|---|---|---|
| **v2w (the claim)** | 230 (86.8%) | 2 | **2.1%** | **no**: false accepts, by 0.1 point |
| v2 (reference) | 232 (87.5%) | 4 | 3.0% | no |
| Tesseract | 204 (77.0%) | 8 | 4.8% | no |
| Gemini 3.1 Flash-Lite | 242 (91.3%) | 8 | 4.8% | no: false accepts |
| Gemini 3.5 Flash-Lite | 214 (80.8%) | 3 | 2.6% | no: false accepts and coverage |

**Gemini (run 2026-12-02, with Tuệ's yes, strict parser, prompt unchanged; scored once).** Both models fail.
3.1 Flash-Lite reads most (242 of 265) but 8 crops are false accepts: 5 on labelled crops where the whole
grade was accepted for a neighbour tick (23.0 for a label of 23.2, and the like), and 3 on no-label crops (#78 and #86 accepted as 118.0, #136 as
112.0). It gave the prompt's example `112g00` on 3 no-label crops (#75, #136, #278), so the leak seen on gate 1
shows again. 3.5 Flash-Lite never gave it, but reads fewer (214 of 265), and has 3 false accepts (#209, #238, #281).
Empty replies: 19 (3.1) and 24 (3.5). Cost from the call logs: $0.0935 (3.1, 353,192 in + 3,491 out tokens) plus
$0.1172 (3.5, 353,192 in + 4,489 out, no thinking tokens), $0.21 in all. Per-crop lists come from `false_accept.py`
on `tick-blind-2/reads-gemini31.json` and `reads-gemini35.json`.

**v2w fails gate 2, narrowly.** Coverage passes, at 86.8% against the 85% needed. The
false-accept bound is 2.10% against 2.0%: two wrong accepts where the rule allowed one.

**Both false accepts are digit errors on correctly printed, correctly labelled crops.** Neither
is the whole-grade failure.

- #15: stacked `24G,` over `80'`, accepted as 24.6. The model's free read was `24g60`.
- #209: `16G,60'`, accepted as 16.5. The free read was `16g50`.

**The whole-grade fix worked.** v2's two extra false accepts are gone in v2w: #47, printed 113.4,
accepted as the whole grade 113.0; #99, printed 14.5, accepted as 22.0 (not viewed). On the 18 typed as a bare grade, v2w is correct on 12: all 12 that print `,00′`, and none of the 6 that print a bare grade (by design).

**Paired, v2w against v2:**

- correct by both: 227; v2w only 3; v2 only 5;
- false accepts by both: #15 and #209; v2 only: #47 and #99.

**The pipeline's own case.** No reader accepted the expected value on the one crop whose label
differs from it (#6). Every false accept above is a neighbour or other value. That kind of error
reaches a placement only when the tick is located one or two ticks off.

**Not done, by the rule.** Nothing is tuned on these crops. The next step is chosen from these
errors and claimed only on new crops.
