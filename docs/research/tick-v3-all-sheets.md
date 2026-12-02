# v3 over every harvested tick crop (2026-12-01)

**Question.** With v3 frozen (gate 3 passed), how many sheets get at least 2 accepted ticks on each axis,
the audit's condition for placing from printed ticks?

**Run.** `run_v3_all.py` on `tick-harvest-all` (5,319 crops, 348 sheets), `NN_WEIGHTS=tick-nn3/weights.pt`,
tau 3, g -1, no whole-grade form. Local and free. Output `work/indochine-100k/tick-v3-all/accepts.json`
(untracked). Counts come from that file.

| Group | Sheets | Crops accepted | Sheets with 2+ ticks on both axes |
|---|---|---|---|
| Test sheets (never trained on; the 179 of gates 1 to 3) | 179 | 2,331 of 2,887 (80.7%) | 148 (82.7%) |
| Other sheets (training and validation) | 169 | 1,755 of 2,432 (72.2%) | 113 (66.9%) |
| All | 348 | 4,086 of 5,319 | 261 (75.0%) |

For comparison, the Tesseract harvest on 2026-11-30 had 0 of 360 sheets with 2+ accepted ticks on both axes
(latitude 0 of 868). The harvest's prediction was 60%.

**Why the two groups differ.** Partly explained, partly not.

- 24 of the other sheets are not in the first harvest (191 crops, 39.3% accepted). These sheets were added later.
  They are not unseen: 41 of their crops (on 19 of the 24 sheets) were Tesseract-attributed and used in v2's
  training (`tick-nn3/tess-v2.json`, `attribute()`). Five have no trained crop; no clean unseen Indochine sheets
  exist beyond the 179 test sheets, which are the ones gates 1 to 3 reused.
- Without them the other sheets reach 75.0% of crops, against 80.7% on the test sheets. About 6 points stay
  unexplained. Latitude on the other sheets is the weakest cell (69%, against 81% on the test sheets).
- The test sheets were drawn for hand labelling, not at random from all 348. So the gate's bound holds for
  them, and **the rate on the other sheets may be worse**.

**Limits.**

- An accept means v3 accepted the pipeline's expected value, not that it matched a printed label. A sheet printed one
  grade off its catalogue (329da7e0) would score as a hit.
- These are accepted ticks, not placements. The geometry step needs sheet tiles, and it has not been run.
- The 1.00% false-accept bound (gate 3) is for test-sheet crops. It is not shown for the other sheets.
- The accepted ticks on training sheets are not independent of training.
