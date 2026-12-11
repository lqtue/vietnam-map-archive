# Peer Review Report

## Manuscript Information
- **Title**: External evidence finds, blind tests measure: positional error in the georeferenced Indochina 1:100,000 series
- **Manuscript ID**: draft 9.2 (`docs/paper-placement/draft.md`, commit 33bc4a4e, branch `tick-publish`)
- **Review Date**: 2026-12-12
- **Review Round**: Round 4

---

## Reviewer Information

### Reviewer Role
Peer Reviewer 1 (Methodology)

### Reviewer Identity
Spatial statistician and geodetic surveyor: positional accuracy testing, sampling from finite map series, small-sample intervals, missing data, preregistration, independence of reference data.

### Review Focus
Do the blind tests and their acceptance criteria support the verdicts? Are intervals, bounds and unscorable sheets handled correctly? Are post-hoc analyses labelled, and was what the paper calls "fixed in advance" really fixed before the data? New in this round: the no-operator rerun (§5.5) and the automation tests (§5.1, §7).

---

## Overall Assessment

### Recommendation
- [x] **Major Revision**: no new data collection is strictly needed, but §5.5, the description of the automation tests and the use of "in advance" need rework, and one numerical claim in §6 is wrong. A re-review should check the new wording.

### Confidence Score
4: core expertise in sampling, intervals and accuracy testing; adjacent expertise in classical datum definition.

### Summary Assessment
The paper georeferences two editions of the SGI 1:100,000 map, finds a common ~500 m west offset and eleven misfiled sheets with external evidence, and measures the remaining error with blind tests on random sheets. The core tests are sound and honestly reported. I checked the commit history: the second-edition rule was committed at 23:27 on 5 Dec, the marks fixed at 23:42 and the points frozen at 00:56; the first-edition rule at 19:17 on 6 Dec and the result at 19:59. These are true prospective tests. The paper also reports unscorable sheets as failures, worst-case medians, exact intervals and distribution-free intervals. I reproduced every headline number I tried (below). The weaknesses are in the new material and in labelling. The no-operator comparison in §5.5 could not have shown a difference: its own rule predicted the result before the run, and with 12 changed sheets among 310 the sample held none with probability 0.33. The automation tests are described as fresh, but the 7-of-7 catch was tuned to happen, the 1:25,000 harm status was known from §5.4, and one frame check takes its scale from the test sheets. "Committed before the data" is used for rules written seconds before computing on data that already existed. The failed repeatability test is not marked as failed in Table 4. The §6 sample-size figure ignores the finite population and is about 1.7 times too large. None of this overturns the two main verdicts. It does change what §5.5, §5.1 and §6 may claim.

---

## Strengths

### S1: The main blind tests are prospective, and the commit history proves it
The rule, the marks, the stop decision and the scored points of the second-edition test sit in separate commits in the right order (acbb4e5f 23:27, 21dcf3dd 23:42, 86aed503 00:56, 318447d2 00:57). The first-edition rule (5d97139a) precedes its result by 42 minutes, which matches the 36 minutes of answer time in §5.5. This is the paper's strongest asset.
**Evidence Anchor**: `text: §1 "We fixed the sampling, the scoring and the acceptance criteria before any test point was measured."`

### S2: Unscorable sheets are reported, not hidden
Table 4 gives the verdict with unscorable sheets counted as failures, and §5.3 adds worst-case medians with infinite errors. §7 states that the missing sheets are not missing at random and why (the imagery window opens near the computed position). Few accuracy studies do this.
**Evidence Anchor**: `text: Table 4 "Over 600 m if unscorable sheets count as failures"`

### S3: Intervals of the right kind for small samples
Exact Clopper-Pearson intervals for counts and distribution-free order-statistic intervals for the median sit next to the bootstrap. §5.3 states that the 600 m criterion holds only as a point estimate.
**Evidence Anchor**: `text: §5.3 "These samples therefore cannot exclude a failure on that criterion."`

### S4: Post-hoc work is labelled as such
The deflection estimate, the Clarke-as-WGS 84 model, the lineage grouping and the "no ground survey" pattern are each marked as made afterwards or as hypotheses.
**Evidence Anchor**: `text: §5.2 "This estimate was not planned, and it rests on an assumption that no source we read confirms (§7)."`

### S5: A test for operator pull toward the imagery window
Regressing each point's error on the hidden window displacement is a neat check of a real threat, and the interval on the second edition (-0.18 to 0.01) rules out a material pull.
**Evidence Anchor**: `text: §5.3 "We regressed each point's error on the hidden displacement of its window."`

---

## Weaknesses

### W1: The no-operator blind comparison in §5.5 could not have found a difference
**Problem**: Version B differs from A only on the 14 sheets whose corners the operator changed by more than 50 m. The rule for this comparison says, before the run, that the blind measure "can only see sheets where A and B differ (expected: Pha Bo (E) only)" (`docs/research/automatic-rerun-561.md`). So "unchanged at 201 m" was known in advance and carries no evidence. I checked the draw: none of the 14 moved sheets is among the 30 drawn sheets. Two of the 14 (Savannakhet, Svay-Rieng (E)) were not even eligible, because they had earlier ground points. With 12 eligible moved sheets among 310, the chance that 27 scored sheets hold none is 0.33 (hypergeometric), and 0.23 for all 35 tried. For the three ~1 km sheets, the chance that none was drawn is 0.70. "About one would be expected" is right as arithmetic (14/348 × 27 = 1.09; 12/310 × 27 = 1.05), but the reader needs the probability of zero to see that the blind test has no power here. The final sentence then says the operator bought "the repair of rare large errors". The same rule says measure 2 "does not say which version is right". The paper gives a cause (the detector took the wrong line) but no ground measurement on those sheets.
**Evidence Anchor**: `text: §5.5 "None of the 14 was in the blind sample; about one would be expected in a sample of 27."`
**Why it matters**: §5.5 is the paper's answer to "what did the human buy?". As written, a deterministic non-result is presented as a measurement. A median over 27 sheets cannot move when 4% of sheets change.
**Suggestion**: Make measure 2 the result: an automatic run differs by more than 50 m on 14 of 348 sheets (exact 95% interval 2.2-6.7%) and by about 1 km on 3 (0.2-2.5%). Report the blind-sample overlap with its probability of zero (0.33), and say the blind test cannot separate A from B. To support "repair", measure 3 blind points on each of the 14 sheets. At 9 s per point that is about 6 minutes of answer time, and it would turn the claim into a measurement.
**Severity**: Major
**Confidence**: 5, core expertise: sampling and test power

### W2: The first-edition rerun mixes two changes and a selected subset
**Problem**: In `automatic-rerun-325.md`, B changes both the corners (detector) and the offset (+514/-27, against the operator's +480/-26). It is also a first-order fit through exactly 3 corners on each of the 9 sheets it places. The paper writes "142 m with its corners and 146 m with the operator's", which credits the whole difference to the corners. The rule's own split shows A 146, B-shift 155, B 142 on those 9. The 9 sheets are where the finder answered, so they are the easier sheets, and the rule notes the finder "may have been tuned on some of them". No interval is given for n = 9, and a 4 m difference is far inside any plausible interval.
**Evidence Anchor**: `text: §5.5 "On those 9, the median error was 142 m with its corners and 146 m with the operator's."`
**Why it matters**: The sentence reads as evidence that automatic corners match human corners. The design cannot support that claim at this sample size and with this confound.
**Suggestion**: Report the three-way split (A 146, A-corners + automatic offset 155, B 142) and a paired interval on the 9. State the selection and the possible tuning in the main text. Phrase the result as "no detectable difference on 9 selected sheets", and make coverage (9 of 20) the main finding.
**Severity**: Major
**Confidence**: 5, core expertise: experimental design

### W3: "Committed before the data" also covers rules written seconds before computing on existing data
**Problem**: For the blind tests, the rules came before data collection (S1). Many other rules were committed seconds to a minute before their result, on data that already existed and had in part been looked at: origin pattern (rule f4a19440 21:45:36, result 21:46:46), the review analyses (22:31:40 → 22:33:16; 22:52:42 → 22:53:09), flagger run 6 (22:52:11 → 22:52:27), the fresh 1:25k test (22:58:14 → 22:58:31) and the L7014 test (22:59:07 → 22:59:26). A commit order like this cannot show that the statistic was not previewed. For the origin-pattern test, the authors already knew that the far sheets cluster in southern Laos (§5.2) when they wrote the rule. Supplement S3 is headed "committed before the data" for relief matching and the three-parameter datum, where the relief offsets predate the rule. Two further points belong here. The second-edition marks were chosen after seeing 223 m on 35 non-blind sheets (§4 says so). The first-edition test reused those marks after the second-edition blind result was known.
**Evidence Anchor**: `text: Supplement S3 "Rule file in `docs/research/` (committed before the data)"`
**Why it matters**: Readers will give "preregistered" the weight of a prospective design. Here two kinds of evidence share one label, and that blurs the paper's main point about tests that could have failed.
**Suggestion**: Use two labels throughout. "Prospective" means the rule was committed before the data were collected (the blind tests, the repeat test, the km-read check, the 1:25k test). "Pre-specified analysis of existing data" means the rule was committed before computing, but the data existed. Apply them to Table 2, S3, §5.2 (three-parameter datum, records range) and §7 (origin pattern, frame checks). In the abstract, say that the marks were set after a non-blind result of 223 m.
**Severity**: Major
**Confidence**: 5, core expertise: preregistration practice

### W4: The automation tests are weaker than "tested on two series not used to set them" suggests
**Problem**: (a) The two misfiling witnesses "flagged all seven" second-edition misfiled sheets. But run 6 lowered the S12 minimum from 3 to 2 ticks for the sole purpose of catching Kralanh (E) (`PLAN-100k.md`, "overfit by construction"). The 7 of 7 holds by construction. (b) The 97% on 1,308 planted misfiles moves the catalogue cell but not the tick crops. The plan file says this gives S12 "a cleaner case than a real misfile". The plants are also four per sheet, so the binomial miss bound of 3.6% overstates the precision. (c) On the 1:25,000 series, §5.4 had already shown that every automatic frame was bad, so the harm status was known before the "fresh" test. Ten of the 16 catches are S3, "a corner missing": the detector abstained, and no check was needed. Only 6 catches are informative. Six of six gives a one-sided lower bound on sensitivity of 61%, not the impression "all 16" gives. (d) S11b takes its scale k as "the median over the 16 sheets" on the 1:25,000 test and "median over the 38" on L7014. The threshold is calibrated on the test sheets themselves. (e) Neither fresh series has both good and bad frames. Sensitivity was measured on one maker's series and false flags on another's.
**Evidence Anchor**: `text: §6 "on planted catalogue errors and, for the frame checks, on two series not used to set them (§7)"`
**Why it matters**: §6 uses these tests to answer its own call for validated abstention ("Abstention requires validation"). As described, they validate less than the text claims. §5.1 hedges with "tuned on these sheets", but it does not say the threshold was tuned to the last sheet.
**Suggestion**: In §5.1, write "a threshold lowered to catch the last of the seven". Give the plants' limit (crops not moved) and use a cluster-aware bound (by sheet). In §7, report 6 informative catches with a 61% lower bound, and say that k was estimated on the test sheets. Soften the §6 sentence to "first checks on two fresh series, each giving only one of sensitivity or false-flag rate".
**Severity**: Major
**Confidence**: 4, core expertise: validation design; adjacent to the specific detectors

### W5: The failed repeatability test is under-reported, and its effect on the tail is not sized
**Problem**: The second-edition repeat test failed its rule (3 non-repeats against a limit of 2, §7). Table 4 says only "median 56 m (20 points); 3 not repeated (§7)", and the abstract is silent. Over all repeats, 7 of 44 points lay more than 500 m apart (I get 6.6-30.1%). If 16% of points are mismatches, then with 3 points per sheet the chance that two or more are bad, and so the sheet median is driven by mismatches, is about 7%. That is roughly 2 of 27 sheets, half of the observed 4 over 600 m. The paper answers that three of the four bad sheets "repeated within 110 m, so their errors are not measurement noise". A consistent repeat shows repeatability, not correct identification: the same wrong feature can be chosen twice. The blind-test notes for Kratié (E) and Srépok (W) say "points of one sheet disagree by 1-2 km or more ... or wrong matches".
**Evidence Anchor**: `text: §7 "Three of the four sheets over 600 m repeated within 110 m, so their errors are not measurement noise."`
**Why it matters**: The share over 600 m is the criterion that is already borderline. Operator mismatch and map error are confounded in exactly that tail.
**Suggestion**: Write "fail" in the Table 4 repeatability row and mention it in one clause of the abstract. Replace "not measurement noise" with "repeatable; whether the same feature was matched correctly is not tested". Add the ~7% sheet-level figure, or simulate it from the 44 repeats.
**Severity**: Major
**Confidence**: 5, core expertise: measurement error in accuracy tests

### W6: The §6 sample-size figure ignores the finite population
**Problem**: §6 says the exact upper bound for a 15% share drops below 20% "only with about 240 sheets, most of the 310 eligible sheets". That is the binomial (infinite-population) answer; I reproduce n = 242. Sampling without replacement from 310 sheets calls for the hypergeometric bound. It falls to 20% at about n = 135-140 (my scan: n = 135, k = 20 → 20.0%; n = 150, k = 22 → 19.4%). At n = 242 it is 17.1%. The paper's conclusion that the share is poorly bounded at n = 27 still holds (hypergeometric upper end 32.9% against 33.7%), but the cost of a decisive test is overstated by about 1.7 times. A related point: the §6 prediction that "A new second-edition sheet has an error below 1,380 m with a probability of 89%" (25/28, which I confirm: 1,380 m is the 25th of 27 order statistics) is conditional on the sheet being scorable. With 8 of 35 unscorable, the unconditional figure is lower.
**Evidence Anchor**: `text: §6 "the upper end of the exact interval falls below 20% only with about 240 sheets, most of the 310 eligible sheets"`
**Why it matters**: This sentence guides how others plan such tests. A finite-population bound would make a decisive test look affordable, at about 140 sheets or 20 minutes of answer time.
**Suggestion**: Use the hypergeometric bound and say about 140 sheets. Add "among sheets with identifiable features" to the prediction sentence.
**Severity**: Major
**Confidence**: 5, core expertise: finite-population sampling

### W7: One- and two-sided bounds are mixed without saying so
**Problem**: The 28% (0 of 9), 11% (1 of 40), 53% (0 of 4) and 7.6% (0 of 38) figures are one-sided 95% bounds. The Table 4 and 5 intervals are two-sided. The two-sided 95% upper end for 0 of 38 is 9.3%.
**Evidence Anchor**: `text: §7 "the checks flagged none (95% upper bound 7.6%)"`
**Why it matters**: Readers who compare bounds across sections will be misled.
**Suggestion**: Write "one-sided" at each bound, or add one sentence in S3.
**Severity**: Minor
**Confidence**: 5, core expertise

### W8: The "closer than the comparison" criterion is near-certain for all three tests, not only the 1:25,000
**Problem**: §5.4 notes that B beats A whenever the east error exceeds about 240 m. The same logic applies to both 1:100,000 tests, where the uncorrected medians are 586 m and 562 m against a ~500 m correction. The criterion mostly confirms that a sheet carries the common offset.
**Evidence Anchor**: `text: §5.4 "B is closer than A whenever a sheet's error has an eastward component above about 240 m"`
**Why it matters**: It is one of three pass parts and adds little independent evidence.
**Suggestion**: Say this once for all three tests, and treat the median and tail criteria as the informative ones.
**Severity**: Minor
**Confidence**: 4, core expertise

### W9: The pool-overlap check is read as a leakage problem; it is a sample-size effect
**Problem**: On the 17 sheets outside the relief pool, the upper end is 480 m. A single offset that is a median over 119 sheets is hardly changed by 10 overlapping sheets. The wider interval comes from n = 17, not from leakage.
**Evidence Anchor**: `text: §5.3 "The upper end of this interval exceeds the limit of 400 m."`
**Suggestion**: Add one sentence that says so. Otherwise readers will take it as a sign of optimistic bias.
**Severity**: Minor
**Confidence**: 4, core expertise

### W10: Shares "explained" by the records carry no uncertainty
**Problem**: 64-72% divides the records by a point estimate (17.65"). The primary relief median has no interval in the paper, and the second feature round has "a wide interval". The 87-96% range has the same problem.
**Evidence Anchor**: `text: §5.2 "The correction stated by the SGI, 12.72", explains 72% of it."`
**Suggestion**: Bootstrap the 125-sheet median (the code already does this for 131 sheets) and carry the interval into the shares.
**Severity**: Minor
**Confidence**: 5, core expertise

### W11: The relief null test has a per-sheet false-accept rate that is not stated
**Problem**: If 24 nulls are exchangeable with the real match, a sheet with no true signal still passes with probability about 1/25. Over 131 sheets, up to about 5 spurious accepts could enter. The median is robust to this, but the rate should be stated. Whether the displaced nulls are exchangeable (same search window, comparable relief) is also not argued.
**Evidence Anchor**: `text: §4 "The best match is accepted only if it exceeds the best matches obtained with 24 copies of the model displaced by 6, 9 and 12 km."`
**Suggestion**: One sentence giving the 1/25 rate and why the median absorbs it.
**Severity**: Minor
**Confidence**: 4, core expertise

### W12: Small details of scoring and reporting
**Problem**: (a) The fitted 1:25,000 offset (505/-16 m) is compared with the prediction (480/-26) without an interval. With 3 of 10 sheets having km-scale point errors, its precision is unknown. (b) Pha Bo (E) is scored on 2 points, so its "median" is a mean that one wrong match drives. The robustness check covers this, but the rule's 2-point minimum deserves a sentence. (c) The replacement from the reserve makes each sample random over scorable sheets only. The abstract's headline medians should say "among scorable sheets".
**Evidence Anchor**: `text: Table 5 "Offset fitted to these points | 505 m east, 16 m south (no interval)"`
**Suggestion**: Bootstrap the fitted offset. Add "scorable" in the abstract.
**Severity**: Minor
**Confidence**: 4, core expertise

---

## Numbers I recomputed

| Claim | Paper | Mine | Source used |
|---|---|---|---|
| 2nd-edition median sheet error | 201 m | 201 m (n = 27) | `work/indochine-100k/blind-561/score.txt` |
| Bootstrap 95% interval | 123-304 | 123-304 (10,000 resamples) | same |
| Distribution-free interval | 110-316 | 110-316 (order stats 8 and 20, coverage 98.1%) | same |
| Over 600 m; closer | 4 of 27; 25 of 27 | 4; 25 | same |
| 1st-edition median and interval | 190 (135-260) | 190.5 (135-260); 2 over 600; 20 of 20 closer | `grid-test-325/score.json` |
| Exact intervals 4/27, 2/20, 25/27, 20/20, 10/10, 3/10, 7/44 | as Table 4, 5, §7 | 4.2-33.7, 1.2-31.7, 75.7-99.1, 83.2-100, 69.2-100, 6.7-65.2, 6.6-30.1 | scipy beta |
| One-sided bounds 0/9, 1/40, 0/4, 0/38 | 28%, 11%, 53%, 7.6% | 28.3%, 11.3%, 52.7%, 7.6% (two-sided 0/38: 9.3%) | scipy beta |
| Planted misfiles | 97%, miss bound 3.6% | 97.2%, 3.6% (assumes independent plants) | arithmetic |
| Expected moved sheets in blind sample | about one | 1.09 (14/348 × 27); 1.05 (12 eligible/310 × 27); P(0) = 0.33 | `automatic-rerun-561.json`, `blind-561/draw.json` |
| New-sheet bound | 1,380 m at 89% | 25th of 27 = 1,380 m; 25/28 = 89.3%; 1st ed. 18th of 20 = 311 m | score files |
| Shares explained | 64-72%; 87-96% | 63.6-72.1%; 87.3-95.9% | 11.25, 12.72, +4.2 over 17.65-17.7 |
| Deflection in longitude | 4.2" | η / cos φ = 3.9 / cos 21.03° = 4.18" | arithmetic |
| Sample size for 20% bound | about 240 | 242 binomial; about 135-140 hypergeometric (N = 310) | scipy |

No number I checked was wrong as arithmetic. The §6 sample-size figure uses the wrong model (W6).

---

## Severity summary

- **CRITICAL**: none. Both main verdicts hold as stated, with the caveats the paper already gives.
- **MAJOR**: W1 (§5.5 blind comparison has no power; "repair" not measured), W2 (first-edition rerun confounded and selected), W3 ("in advance" covers two kinds of evidence; marks set after a 223 m non-blind result), W4 (automation tests weaker than §6 claims), W5 (failed repeat test not marked; tail confounded with mismatches), W6 (finite-population sample size).
- **MINOR**: W7 (one- vs two-sided bounds), W8 ("closer" criterion near-certain everywhere), W9 (pool overlap is sample size, not leakage), W10 (shares lack intervals), W11 (relief null false-accept rate), W12 (fitted 1:25k offset, 2-point sheets, "scorable" in abstract).
