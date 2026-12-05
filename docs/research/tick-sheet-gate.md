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

## Result (2026-12-02, scored once: `sheet_gate.py`, `work/indochine-100k/tick-v3-all/sheet-gate.json`)

- **p0:** 9 shifted accepts in 30,720 (test value units × 20 shifts); upper 95% bound 0.051%. Worst shift −1.0 (5 hits).
- **Independence check fails.** Of the 9 test value units with a shifted accept on either copy, 5 have it on both copies. Shifted accepts cluster by sheet. So the NFA bound is not trusted; only the model-free bound is claimed.
- **Coverage:** at this p0 the rule needs 2 confirmed values per axis, the same as today's rule. It places the same 261 sheets (148 test, 113 train_val). No coverage gain.
- **Stop test, as written: failed.** One test sheet has a shifted axis confirmed: Phu Diên Châu (W), latitude, δ = −1.0, on all 10 crops. Model-free bound: 1 of 179, upper 2.6%.
- **Why, checked by eye after scoring.** The crop the pipeline cut for 21.1 prints `20ᴳ,10'`. v3 never accepts the expected 21.x on this sheet and accepts 20.x on every crop. The sheet's placement is one grade off; the reader read the print correctly. The gate's premise ("the crop cut for t shows t") is false on this sheet, so the shifted placement is the right one. Two more sheets show the same thing: Ban Khana (W, train_val), longitude −0.4 on all 7 crops (`111ᴳ,10'` where 111.5 was expected: a half-sheet swap, as on series 325; the rule confirms this shifted axis), and Kralanh (W, test; corrected 2026-12-02, earlier called train_val), longitude −0.8 on one crop only (`112ᴳ,20'` where 113.0 was expected; the same −0.8 as series-325 sheet 159 of the same name; one value, so the rule does not confirm it). Listed by `claim_rows_r.py shift561`. None of the three is placed by today's rule, since v3 refuses their expected values.
- **One real double accept:** An Khê (E), crop R 15.5 prints `15ᴳ,50'`; v3 accepts both 15.5 and 16.5. Alone it confirms nothing, since the rule needs two values.
- We do not re-score with the three sheets removed; that would be tuning after the fact. A fresh check must first fix each sheet's true placement independently (by eye on the scan, or from neighbours) and then count.

**So what.** The sheet rule gives no coverage gain on series 561, and its premise breaks on sheets whose catalogue placement is wrong. But the shift search finds those sheets and the size of their error: three in series 561 (−1.0 lat, −0.4 lon, −0.8 lon) and the four on series 325. That is a catalogue audit for free, and a way to place those sheets right.

## Correction, 5 Dec 2026 (the result above stands as written)

"The sheet's placement is one grade off" is wrong for Phu Diên Châu (W). The sheet is correctly placed and its side
latitudes are misprinted: sheet number 88 W, northern neighbour Thanh Hóa Ouest (margin read by Claude), and relief 0.113 at the
catalogue's cell against 0.013 one grade south (`grid-faults-561.json`; `terrain-coast-561.md`). The premise still
fails on this sheet, because the crop does not show the expected value, so the stop test stays failed and the bound
stays 1 of 179. The shift search finds a disagreement between print and catalogue, not which one is wrong. Of the three
series-561 finds, Ban Khana (W) is misfiled, and so is Kralanh (W) (printed ticks, northern neighbour and sheet
number; relief only weakly).

The search also misses faults: of seven series-561 sheets since found to be filed 37.5-77 km wrong
(`terrain-coast-561.md`), it flagged two. On the other five (Khong W, Kralanh E, Banteai Srei W and E, "Ya Li E" =
Plei Ku E) none of the 17 longitude crops holds a label (viewed by Claude). No expected longitude was accepted on any
of the seven.
