# Round 5, Reviewer 1: Methodology (spatial statistics and geodetic survey)

Manuscript: `draft.md` (draft 9.4). Read with `supplement.md`, `claim-ledger.md`, `docs/research/{harm-test,type-cells,type-odd,km-reader-local,corner-finder2}-325.md`. Recomputed read-only from `work/indochine-100k/harm-test-325/{score,points,draw}.json`, `corner-audit-325/split-v2.json` and the run profiles. Scripts are in the reviewer's scratch space; nothing in the repository was changed.

## 1. Summary of design

Both editions of the SGI 1:100,000 series are placed on the printed Bonne grid: corners from detectors or an operator, cells from printed kilometre values, then one translation per edition. Relief matching against GLO-30 measures that translation, and hand-measured features and two archival sources check it. The remaining error is measured on random sheets with blind ground points, under criteria committed before measurement. The scores are a median sheet error with bootstrap and distribution-free intervals, the share over 600 m with exact intervals, and paired before/after comparisons. Draft 9.4 adds a blind paired "harm" test of an automatic first-edition placement against the operator's published placement, typed-value placement of 38 more sheets, 16 catalogue errors and one misprint.

## 2. Strengths

- **Order is recorded.** The rule commits come before the draws, and I checked one: rule 7351ef67, then the draw 72a3e426 on the routing whose sha256 prefix is `0255fd7459b4`. That file's mtime (12:38) is earlier than the draw (13:27).
- **Uncertainty is reported honestly in the main tables.** Table 4 gives two interval types, exact intervals on proportions, verdicts with unscorable sheets counted as failures, and worst-case medians (§5.3 "Worst cases"). I recomputed the Clopper-Pearson intervals: 4/27 → 4.2-33.7%, 2/20 → 1.2-31.7%, 25/27 → 75.7-99.1%, 20/20 → 83.2-100%, 10/10 → 69.2-100%, 3/10 → 6.7-65.2%, 7/44 → 6.6-30.1%. All match.
- **One-sided bounds are correct.** 0/30 → 9.5%, 7/382 → 3.4%, 0/9 → 28.3%, 1/40 → 11.3% (§5.1, §5.5).
- **Failures stay in.** The repeat test that failed (§7), the spatial-pattern model that failed (§7), the withdrawn per-sheet offsets (§6) and the observation that the 600 m share passes only as a point estimate (§5.3) are all reported.
- **The harm test is paired.** The same clicks score both placements, so feature-matching noise largely cancels in the difference. This is the right design for comparing two placements.
- **The external series check (§5.4) is framed with restraint.** "Consistent with ... does not establish it" is the correct inference.

## 3. Issues

### CRITICAL

**C1. The harm test compares two corrections as well as two sets of corners (§5.5, "the median error was 130.5 m against 140 m").**
- **What is wrong.** `harm_test_325.py score` places the automatic version with `shift_m` = 514 E / −27 N (the second-edition correction). The live comparison keeps `compare_shift_m` = 480 E / −26 N, the published first-edition correction (§4 Step 4). The two placements therefore differ by 34 m of eastward shift as well as by their corners. The paper says neither that the automatic version uses the second-edition shift nor that the two differ.
- **Evidence.** I rescored the same 87 points with both versions on 480/−26:
  - The difference of medians changes from −9.9 m (auto better) to **+6.4 m** (auto worse): 146.5 m against 140.1 m.
  - The paired median sheet difference is −5.9 m (bootstrap 95% −8.5 to −3.0).
  - The largest auto-minus-live difference is 44 m, against 30 m as scored.
  - Verdict: still 0 harmed, still a pass. The headline "130.5 vs 140" and the reading that the automatic version is better come from the extra 34 m, not from the corners.
  - The median residual of the live first edition on these points (modern minus placed) is +36 m E and +62 m N. A larger eastward shift helps for that reason alone.
- **Fix.** Rescore with the same shift on both sides as the primary result, and report the as-registered comparison second. Report the paired median difference with its interval, not two separate medians. State which correction the automatic version uses. Explain why the first edition takes the second-edition correction when §4 fixes 480/−26 for it.

### MAJOR

**M1. The scope of "the operator's corner work did not improve positions" is wider than the test (§5.5).**
- The sampling frame is the 150 sheets that the automatic run accepted, minus 21 used in earlier tests: N = 129 (`draw.json`).
- The claim is made "on this edition". The 68 sheets the pipeline declined are exactly where corner work is likely to matter, and they are outside the frame.
- With a 50 m harm threshold, the test can only detect gross corner faults. The observed differences lie within ±30 m (±44 m at matched shift).
- **Fix.** Write: "on the 129 automatically accepted sheets not used in earlier tests, the automatic corners were no worse than the operator's (paired difference X m, 95% interval ...; 0 of 30 sheets harmed, bound 9.5%)."
- **Optional.** Report the hypergeometric bound for the finite frame: 0 of 30 from 129 gives at most 10 harmed sheets, 7.8%.

**M2. The detector's training labels are the live corners, and 14 of the 30 harm sheets are in its training set.**
- `split-v2.json` holds 14 train, 3 val and 13 test sheets among the 30 scored harm sheets. The model learned live corners on the training sheets, so agreement with live is inflated there by construction. The paper does not disclose this.
- **Evidence.** At matched shift, the paired median difference is −8.3 m on training sheets and −4.3 m on test sheets, with a largest difference of 22 m on each. The overlap does not change the verdict, but it has to be stated.
- **Fix.** Disclose the overlap and report the 13 test-split sheets separately. In a future harm test, exclude training sheets from the frame.

**M3. Development evidence is presented as validation (§5.5, "a local reader of the corner values that accepted none of the deliberately wrong cells planted on every sheet").**
- That plant check (`km-plant11-325.json`) is graded "A (development)" in the claim ledger, and reader v11 was built after v8, v10 and v13b each failed a plant check by one cell.
- "Test: 7 of 382 corners wrong" for detector v2 is the result after a rule amendment made following the validation result. Scored against live as first registered, it is 26 of 382 (6.8%): a FAIL against a 2% bar. Disputed corners were then settled by the operator's blind clicks. A filler that would make it 8 of 382 (2.09%, also a fail) is "reported, not rescored" (`corner-finder2-325.md` l. 84).
- The fresh test of reader v3 passed only after a third look.
- **Fix.** Label each figure as development or test. For detector v2, write "26 of 382 as registered; 7 after adjudication by blind clicks under an amendment made after the validation result; 8 if the disputed filler counts". The blind harm test is the validation for the 150 sheets. Say that this test, not the plants, is the evidence.

**M4. The 38 typed sheets are not covered by any blind ground test, and their rule was amended after the result (§5.5, "18 of 18 typed correctly").**
- The 18 of 18 counts fillers only, not the sample.
- After scoring the typed cells (`type-cells-325.md`, amendment):
  - a false-origin conversion rule was added, which turned 3 "contradictions" into fixes;
  - a sheet was added to the profile's false-origin list;
  - one of the operator's typed values (Viêt-Trì (W), 540) was replaced by the model's look.
- In the odd-frame typing, the "independent check" checks a frame that itself came from the model's earlier reads.
- The harm-test record says it "does not cover the sheets typed by a person". The paper's "188 of 218 sheets are placed" does not carry that caveat.
- **Fix.** State that the typed sheets are untested on the ground, report the post-result amendment and the value replaced by the model, and give the typed sheets their own blind test or call them development.

**M5. The 16 catalogue errors mix a person's looks with machine reads, and the counts disagree (§5.1, Table 3).**
- The claim ledger grades only Kralanh (W), Pnom Koulen (E) and Kralanh (E) as confirmed by the operator's blind look. The exchanged halves and Vang-Vieng are grade B: reader plus grade labels, with no person. The grade-label evidence is reader v7, which was dropped after failing its amended plant check.
- §5.1 says the 140-sheet check found 1 error and "the other three first-edition errors in Table 3 lay outside these 140 sheets". Table 3 lists nine first-edition records, so eight lie outside the 140.
- "Five of the first-edition errors were found only later" needs a reconciliation with Table 3.
- **Fix.** Add a column to Table 3 for the evidence (person's look, machine read, grade labels) and correct the counts. Give the abstract the confirmed count (e.g. "16, of which N confirmed by a person"), or have a person look at the remaining six before submission.

**M6. The Thakhek misprint overclaims ("The labels are therefore wrong, and the published frame ... is right").**
- The scale argument is sound as far as it goes. 6,374/121.5 = 52.5 km and 6,060/121.5 = 49.9 km. A 37.5 km reading would need roughly 40% anisotropy, which paper stretch cannot produce.
- But 121.5 px/km is the batch value, and the published frame came from the model's earlier reads, so "right" is not independently checked.
- The project's own record offers a second reading: the labels may mark the standard cell line inside an extended frame. Ya Li, Bô-Kham and Qui-Nhon are odd frames with off-lattice labels of this kind.
- **Fix.** Write "the west labels disagree with the frame's measured width; either a misprint or a label of the standard cell line inside a widened frame". Check whether a line is drawn at 112.5 km inside the frame, and keep this case out of the abstract's headline or qualify it there.

**M7. The 600 m share and unscorable sheets limit the headline claim (§5.3, abstract).**
- The registered criterion on the share over 600 m was judged on a point estimate. Its upper exact bounds are 34% and 32%, and the criterion fails when unscorable sheets count as failures: 12 of 35 (19-52%) and 10 of 28 (19-56%).
- The paper discloses all of this, but "Both tests met their criteria" still leads the abstract.
- Unscorability is informative: the imagery window follows the placement.
- **Fix.** Lead with the median result. Present the share-over-600 m result as "not established", and give a sensitivity analysis that imputes unscorable sheets at the share observed among scorable ones.

### MINOR

1. §5.5 and the abstract give "89 points" for the harm test. The 30 scored sheets carry 87. The other 2 points belong to Phat-Diêm (E) and Dong-Hoi (E), which had one point each and were replaced from the reserve.
2. §5.5 says that none of the 14 moved sheets was drawn, "a chance of about one in three". The ledger computes this with 12 eligible sheets and 27 draws (P = 0.33). Counting the 35 sheets actually drawn gives P = 0.23 for 12 eligible and 0.18 for 14.
3. The harm-test page changed mid-sitting: a feature-kind question was added after 5 points. The change does not affect the verdict, but §7 "Departures" should list it.
4. The harm scorer computes e_live by piecewise-linear interpolation (`LinearNDInterpolator`, two triangles), while Allmaps uses a thin-plate spline. The comparison is therefore not exactly with the published transform. Bound the difference, which should be a few metres on near-parallelograms.
5. §6 makes statements such as "below 1,380 m with a probability of 89%". These are order-statistic expectations (k/(n+1)), not confidence statements. Say so, and say that they hold only for scorable sheets.
6. The second-edition 90th percentile is computed over points, which mixes within-sheet and between-sheet variance. Also give the 90th percentile of sheet errors.
7. Run naming: the rule says "v0.7" but the scored routing is directory `stage-1st-v11`. Map version names to directories in the supplement.
8. The Step 4 north component (−26 m) has the opposite sign to the median residual in the harm sample (+62 m N, modern minus placed). §7 "Reference data" should note this.

## 4. The 9.4 additions

- **Sampling frame and exclusion of earlier-test sheets.** The frame is the 129 sheets that run v0.7 accepted, minus the 21 earlier-test sheets. The draw is reproducible (seed `325:harm-test`, routing sha checked). Excluding the earlier-test sheets is correct for independence, but it removes the best-fitting sheets (from the 46), so the frame differs from the edition. The frame is conditional on automatic acceptance, which is the right frame for a gate. It does not support claims about the edition as a whole (M1).
- **Harm measured against the operator's placement.** Measuring harm against the operator's placement suits a do-no-harm gate, and blind ground points avoid treating live as truth. Two confounds remain: the correction differs between the two sides (C1), and the training labels are live corners (M2). Even with them fixed, the test is relative: it cannot show that either placement is good. Only the absolute medians (about 130-146 m) speak to that.
- **95% bound.** The 9.5% bound is binomial and conservative. The finite-population bound is 7.8%. Both bound gross harm (>50 m) only, so report the paired difference with an interval alongside.
- **Three points per sheet.** With paired scoring, three points are enough for the difference; sheet medians of three points are coarse for absolute error. The per-point data contain single points 1.5-2.7 km off (Phu-Tinh-Gia (W), Phnom-Penh (E), Phnom-Deck (W)). Sheet medians absorb these, which is the intent, but report how many points exceeded 1 km.
- **Repeats.** All 8 repeats agreed within 12-90 m. The test is adequate as a sitting check, but 8 repeats cannot bound the mismatch rate (0 of 8 gives an upper bound of 31%).
- **"The operator's corner work did not improve positions".** This holds for the 129-sheet frame and only after the shift is matched. There the automatic corners are about 6 m better at the paired median (95% −8.5 to −3.0), a difference too small to matter at 200 m-class error. The claim needs the scope of M1 and the rescore of C1.
- **The 16 catalogue errors.** Three rest on a person's blind look. The rest rest on machine reads, in part on a grade-label reader that failed its plant check (M5). The count inconsistency must be fixed.
- **The Thakhek inference.** The scale argument rules out a 37.5 km frame. It does not decide between a misprint and a label of the cell line, and "published frame right" is not independently checked (M6).
- **Development evidence labelled as validation.** Yes, in three places: the plant checks of reader v11, the corner-detector test that passed only after amendment, and the typed placement (M3, M4). The harm test itself is genuine validation for its frame.

## 5. Recommendation

**Major revision.** The core blind tests of the two editions remain sound and honestly reported. The 9.4 additions carry one critical fault: the harm test's headline compares different corrections, and its verdict survives that only on my rescore. The additions also overstate scope, mislabel development evidence as tests, and leave a count inconsistency and an unconfirmed majority in the catalogue-error claim. All of these can be fixed with existing data and a rescore. None needs new measurement except, optionally, a person's look at the six exchanged-half sheets and at Thakhek.
