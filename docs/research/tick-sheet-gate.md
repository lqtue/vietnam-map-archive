# Sheet-level gate: place a sheet only when enough ticks agree (written 2026-12-02, before any new read)

**Question.** Can we place more series-561 sheets than today's 261 (rule: at least 2 accepted ticks per axis) with a stated bound on wrong placements, by judging the sheet rather than the crop?

**Why.** What matters is whether a sheet is placed right. A crop can only confirm a wrong placement if the reader accepts the value it is asked about while the crop shows another. Several independent ticks must all do that at once. Sources: `tick-sheet-verify-lit.md` (a-contrario NFA, Moisan and Stival; astrometry.net odds; cheque two-field agreement).

## Fixed before any read

**Reader.** Frozen v3: `tick-nn3/weights.pt` (sha256 `cf91f5f5…`), `read_lex_v3`, `accept_v2(entry, v, 3.0, -1.0, whole=False)`. No whole-grade guard, no window rule (under a shifted placement, the value asked about is the expected one, so the window does not apply).

**Data.** The 5,319 series-561 crops in `tick-harvest-all` (`attempts*.csv`). Reads are cached per crop in a new file, `tick-v3-all/entries.json` (`run_v3_entries.py`); nothing earlier is overwritten. Sheets are split as in `run_v3_all.py`: **test** = 179 sheets with a crop in a blind or dev label file, never trained or calibrated on; **train_val** = the rest, reported only and never used for a bound.

**Wrong placements, simulated exactly.** Each crop is cut at a tick the placement predicts, value t. If the placement were off by a whole number of ticks δ, the pipeline would ask about t+δ at a spot printing t. So "does v3 accept t+δ on the crop of t" is the wrong-placement case. Shift set per axis: δ ∈ {±0.1, ±0.2, …, ±1.0} grade (20 shifts; 1.0 = the window). Each axis is tested on its own, since a placement can be wrong in one axis only.

**Unit of evidence.** A distinct tick value on one axis. Top and bottom (or left and right) copies of one value count as one unit, confirmed if either copy is accepted. Both copies print the same string in the same type, so a misread can hit both.

**p0.** The rate at which v3 accepts t+δ on a test-sheet crop of t, per value unit, pooled over δ in the shift set. We use its one-sided 95% Clopper–Pearson upper bound, and also report the worst single δ. Test sheets only (the model trained on train_val crops, so their rate would be too low).

**Sheet rule (a-contrario).** For each axis, n = number of distinct values tried and k = number confirmed (as asked by the actual placement). NFA_axis = N_hyp × P[Binomial(n, p0) ≥ k], with N_hyp = 20 (the shifts). The axis is confirmed if NFA_axis ≤ ε/2, with ε = 1/348 (the series-561 sheets: under one wrong axis expected over the series). The sheet is placed if both axes are confirmed.

**Independence check, reported before the result.** On test sheets, for values with both copies cropped: how often v3's decision on one copy matches the other (accept/accept, accept/refuse), and the rate of t+δ accepts on the second copy given one on the first. If shifted accepts cluster on a sheet, the binomial is not trusted and only the model-free bound below is claimed.

## Results to report

1. **Model-free bound (lead claim).** Apply the sheet rule to every test sheet under every shift δ. Count shifted (sheet, axis) pairs that the rule confirms. Pass: 0. The bound is the Clopper–Pearson upper limit on sheets with any accepted shift: 0 of 179 gives 1.66% at 95%.
2. **The NFA bound,** stated as resting on the independence check.
3. **Coverage:** sheets placed by the rule under the true placement, test and train_val shown apart, against 261 for today's rule on the same run.
4. **Natural wrong placements, series 325.** Sheets 84, 85 and 88 (W/E catalogue boxes swapped) and 159 (box off about one sheet) are real wrong placements. On the crops we hold for them, the rule must not confirm the catalogue placement on the faulty axis. The series-325 tick step is 0.2 and its p0 is not measured, so this is a check, not a bound.

**Stop.** If any shifted test (sheet, axis) is confirmed, the rule fails as written: report it, and do not tune and re-run on the same sheets. If the independence check fails, claim only the model-free bound.

**Limits known now.** The test sheets are the same 179 that all three crop gates drew from. Shifts are whole ticks only: a placement off by a fraction of a tick would cut crops between ticks, which this does not test. Sheet placement in the series run comes from detected lines plus the catalogue, so "true placement" means the placement the pipeline already has; this gate tests whether the ticks would catch it if it were wrong.
