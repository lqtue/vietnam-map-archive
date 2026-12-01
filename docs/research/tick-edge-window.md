# Tick reader: the window rule (2026-12-02)

**Question.** Can a reject-only rule remove the series-325 wrong accept (#120, `113ᴳ,60'` read as 115.6) without losing correct reads, so a fresh gate has a fair chance?

**Answer.** Yes, on spent data. The rule: never accept a value further than 1.0 grade from the crop's catalogue-expected tick. It removes #120's wrong accept and costs one correct read, #61. That one is the misprinted label on sheet 35 E (`115ᴳ,20'` where the sheet lies near 113 grades), which we would not want to use anyway. Gates 2 and 3 and series-325 stage 1 do not change.

**So what.** Bet 2 (measured gates): the next series-325 gate can run v3 plus this rule, frozen. The rule only blocks far values. Neighbour ticks (0.1–0.2 grade off) stay possible, and they are the ones that move a sheet without any other check noticing. The gate still counts those.

## The rule

- `false_accept.py`, env `NN_WIN=1.0`. A value v is accepted for crop o only if |v − o.target| ≤ 1.0 grade and the reader accepts v. Crops without a target are unaffected.
- Why 1.0 grade: a series-325 half-sheet is 0.4 grade wide, and the largest catalogue fault seen is 0.8 (sheet 159). A real tick on the sheet is always within about 0.5 of its expected value, so 1.0 allows for one sheet of catalogue error.
- The width was chosen after seeing #120 (2.0 grades off). The fresh gate tests it.
- This is a per-crop version of the edge-consistency check in `tick-what-to-try-lit.md` (item 6). It needs no other crop on the same edge. The full edge check, with ticks rising in order along the edge, is still to do.

## Results (frozen v3, `READER=nnlex3 NN_NOWHOLE=1 NN_TAU=3 NN_G=-1`; log `work/indochine-100k/tick-edge-window-runs.log`)

| Set | No window: wrong accepts, correct | Window 1.0: wrong accepts, correct |
|---|---|---|
| Gate 3 (series 561, blind) | 0 of 299, 243 of 261 | 0 of 299, 243 of 261 |
| Gate 2 (series 561, blind; v3 was tuned on its errors) | 0 of 298, 237 of 265 | 0 of 298, 237 of 265 |
| Series 325 stage 1 (blind, old boxes) | 0 of 184, 49 of 96 | 0 of 184, 49 of 96 |
| Series 325 longitude, new boxes (Claude's labels, exploratory) | 1 of 120 (#120), 87 of 116 | 0 of 120, 86 of 116 (#61 lost) |

Stop test (set before the run): the rule must remove #120's wrong accept and cost at most 5 correct reads. It passes, at a cost of 1 read.

## Limits

- All four sets are spent, so this shows only that the rule does no harm there. It is not evidence that it helps on new crops.
- It cannot catch a misread that lands within 1.0 grade of the expected value.
