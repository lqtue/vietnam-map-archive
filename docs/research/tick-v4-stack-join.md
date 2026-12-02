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

**Results (training and validation sheets only; no test crop used).** All validation rows below use the same 353
crops on 19 sheets and 333 erased units: `calibrate_nn_v2.py` / `calibrate_v4s.py` with both harvest dirs
(`tick-harvest`, `tick-harvest-all`), as v3's own calibration did. An earlier version of this note compared v4 on a
273-crop subset (`tick-harvest-all` alone) with v3's 353-crop figure; that was not like for like and is replaced here.

| Reader (rule: no false accept on any unit) | Validation coverage | False accepts |
|---|---|---|
| v3 (tau 3, g -1; the `tau_s` = infinity row of `calibration-v4s-353.json`) | 77.05% | 0 |
| v4, one threshold (tau 6, g -1; `calibration-353.json`) | 75.35% | 0 |
| v4s: tau 3, g -1 for ordinary candidates; tau_s 6, g_s -0.5 for joined ones (`calibration-v4s-353.json`) | 78.19% | 0 (upper 0.44%) |

On the 103 confirmed crops (all v3 misses, hence not a fair sample, and the dev set for this idea): v4 accepts 29
at tau 3, 28 at tau 4, 24 at tau 6. v3 accepts none.

**Answer.** One threshold for both kinds of candidate loses 1.7 points against v3 (more candidates, more chances to
accept a wrong value, so the margin has to widen). A separate threshold for the joined candidates gains 1.1 points,
about 4 crops of 353. That gain was chosen from a 24-point grid on top of v3's own sweep, on 19 sheets, so it is
the size of the noise. Not a claim.

**Order of work (stated plainly).** `calibrate_v4s.py` carried its selection rule in its docstring, but the script
was written and first run in the same step and committed after the run. The pre-registration is therefore weaker
than for gates 1 to 3. No test crop was used.

**So what.** Do not spend a gate on v4 or v4s. If a v4s gate is ever run, freeze the rule and commit it first, draw
with a new seed, and leave out gates 1 to 3 and every crop shown on the yes/no page.

**Data.** Yes/no answers: `work/indochine-100k/tick-gemini-train/answers.json` (103 y, 4 s), untracked. Gemini 3.1
reads and the $0.19 call log sit beside it. Calibration: `work/indochine-100k/tick-nn3v4/calibration.json`.
