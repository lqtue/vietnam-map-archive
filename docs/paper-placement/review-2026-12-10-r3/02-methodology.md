# Review 2: Methodology

## Reviewer role and focus

Peer Reviewer 1 (Methodology): a spatial statistician with a background in geodetic surveying. I looked at the research design, the sampling frames, blinding, interval estimation, missing data, pre-registration, the independence of the reference data and the offset estimates, and whether the numbers agree across the abstract, text, tables, supplement, rule files and score outputs. I read `draft.md`, `supplement.md` and `claim-ledger.md`, and the rule and result files `blind-test-561.md`, `grid-test-325.md`, `first-edition-325.md`, `origin-pattern-561.md`, `review-analyses-2026-12-10.md`, `repeat-561.md` and parts of `osm-check-561.md`. I recomputed the order-statistic intervals and the worst-case medians from `blind-561/score.txt` and `grid-test-325/score.json`.

## Recommendation and confidence

**Major revision.** Confidence 4 of 5.

## Summary

The paper georeferences both editions of the SGI 1:100,000 Indochina series from their printed Bonne grid. It finds 11 catalogue errors and a common offset of about 500 m west. That offset is estimated by relief matching and set against two archival sources. The paper then tests the corrected positions blind on randomly drawn sheets, against criteria written in advance. The design is better than most in this field. The blind test is planned in advance, the reference data (DEM for the correction, imagery for the test) are independent on the second edition, and the paper reports departures, unscorable sheets and failed checks. The central claim, that residuals cannot show a datum or filing error, follows from the construction.

My concerns are about what the tests support, not whether they were run:

1. The origin-pattern test is reported selectively. The rule's verdict on the primary set was a kill on three models, and the sensitivity subset also failed two models. The text reports one kill and calls the subset "constant".
2. The blind test cannot detect gross errors beyond a few kilometres, because the imagery window sits near the computed position. The operator also makes gross mismatches at a high rate, which contaminates the tail criterion.
3. A completed first-edition ground test of the 155 bulk sheets is left out, although it is the only test of most published first-edition sheets.
4. The "closer than the comparison" criterion is close to automatic for any constant shift of about 500 m, on both editions, not only the 1:25,000 series.
5. Several numbers do not agree with each other or rest on private scripts.

## Strengths

- **Planned blind test with written rules and recorded departures.** See §4 Step 5, Table 4, §7 "Departures from the rules", and `blind-test-561.md`, where the stop at 27 sheets was written before any miss was computed.
- **Independent sources on the second edition.** The correction comes from Copernicus GLO-30 relief and the test from imagery points. The overlap analysis in §5.3 (10 of 27 sheets in the relief pool; the other 17 give 187 m) answers the leakage question directly.
- **Both interval types and exact binomial intervals are reported** (Table 4, Table 5). I recomputed the order-statistic intervals: 110-316 m (n = 27, ranks 8 and 20) and 128-272 m (n = 20, ranks 6 and 15). Both are correct.
- **Unscorable sheets are reported as failures as well**, and the paper says they are not missing at random (§7).
- **The pull test and the Clarke-as-WGS 84 model** were set by a rule before they were computed, and the paper labels them post hoc.

## Weaknesses

**W1. CRITICAL. The origin-pattern test is reported selectively (§7 "Cause of the offset", S6, contribution 2).**
The text says: "On all 125 accepted sheets, the east offset trends with distance … and the test fails. Without the 13 sheets … it is constant at 17.5", with no trend with distance or latitude." According to `origin-pattern-561.md`, the primary verdict killed three models: M1 east on distance, M2 east on latitude (−5.3" over the range) and M5 rotation (+27", 139 m at 1,058 km). In the 112-sheet sensitivity set, M3 north on distance was also killed, and so was the radial scale term (−81 m at 1,067 km). The rotation came out "unclear" at 46 m. The paper never mentions the scale and rotation terms. The 112-sheet subset is called "constant", yet the same rule fails it on two models. The abstract's "64-73%" uses the subset median (17.5") without saying so. Contribution 2 says, without qualification, that the Clarke reading "explains its small north trend". That trend was found after the split, and the model leaves the scale term unexplained.
*Fix:* Report all five models for both sets in a supplement table, using the rule's own labels (pass, unclear, kill). In §7, say that the pre-set verdict was a kill and that the subset also fails on north and scale. State that 17.5" is the median of a sensitivity subset (the primary median is 17.65"). Mark the north-trend explanation as exploratory in §1.

**W2. MAJOR. The blind test cannot measure the errors the paper is about (§4 Step 5, §7 "Unscorable sheets").**
The imagery window opens 0.8-2.0 km from the computed position. A sheet that is 5-75 km off, like the filing errors in Table 3, will almost always turn up as "unscorable" rather than as an error over 600 m. So the tail share is cut off by design. The paper says large errors are "harder to score" but does not bound how sensitive the test is.
*Fix:* State the largest error the test can detect, given the window, the scale and the drag behaviour; 2.1 km is the largest scored. Say clearly that the test does not detect gross misplacement, and that steps 1-2 are the only protection against it. Add the worst-case median with unscorable sheets set to infinity. I computed 266 m (2nd edition, 35 sheets) and 260 m (1st edition, 28 sheets). Both pass, which shows that only the tail criterion depends on missing data.

**W3. MAJOR. Operator gross mismatches contaminate the reference (Table 4, Table 5, §7 "One operator").**
Three repeat sets give two repeats at 3.2 and 7.3 km (first-edition ground check), none of 8 on the grid test, and two at 1.8 and 4.5 km (1:25k). That is 4 gross mismatches in 24 repeated points, about 17%. The median repeatability values (53-86 m) hide this. A sheet's error is the median of only 2-3 points, and with 2 points the median is the mean. Pha Bo (E) is scored 2,112 m from points at about 310 m and 3.9 km, and the relief fit puts its frame within about 90 m (`blind-test-561.md`). The ">600 m" counts, and the S5 "mosaic" hypothesis, may therefore be partly operator error.
*Fix:* Report the gross-mismatch rate with an exact interval. Report a sensitivity analysis that drops or down-weights 2-point sheets. Run the drawn second-edition repeat (`repeat-561.md`) before submission, since it already contains all four sheets over 600 m.

**W4. MAJOR. A completed first-edition test is missing (§5.3, §7 "Uneven automation").**
`first-edition-325.md` drew 20 of the 155 public grade-line-placed sheets, which make up most of the published first edition. It tested +480/−26 and passed: 18 of 20 closer, 512 → 177 m. It would fail when unscorable sheets count as not closer (18 of 25), its 90th percentile got worse (995 → 1,015 m), and the operator knew the direction of the shift. The draft says "most published first-edition sheets were not eligible" without mentioning this test. The 3.2 and 7.3 km repeats quoted in §7 come from this unnamed test.
*Fix:* Add it to Table 4 as a third column, with its weaker blinding and its own departures (the page was changed, and the "4 points or drop" rule was replaced). This also helps the paper, because it covers the main published population.

**W5. MAJOR. "Closer than the comparison" is close to automatic (Table 4; §5.4 notes this only for the 1:25k).**
On the first edition, the candidate is the comparison shifted by 480 m, so "closer" holds whenever a sheet's eastward error is above about 240 m. That is the same reasoning the paper applies to the 1:25k. On the second edition, the comparison is the catalogue rectangles, including 75 km filing errors (old median 586 m). These criteria say little beyond the median.
*Fix:* Apply the §5.4 caveat to both editions. Replace or add a criterion with information in it, such as a paired test of the improvement against a placebo shift of equal size in a random direction, or the share of sheets under a fixed absolute error.

**W6. MAJOR. Relief-matching acceptance is a weak null and is not a correctness test (§4 Step 3, S2).**
"Beats all 24 nulls" gives a nominal false-accept rate of 1/25 only if the nulls are exchangeable with the true window, and they are not. The nulls are displaced 6-12 km over different terrain. Nulls over sea or flat ground are skipped, so some sheets face fewer nulls and a looser test. Acceptance shows that some correlation exists, not that the peak is the right one: the 13 outlier sheets (1.1-1.9 km) were all accepted. The search bound of ±80 px (about 2 km) is close to those offsets, so peaks at the edge may be truncated.
*Fix:* Report how many nulls each sheet actually faced, the ratio of the top peak to the second peak, and how many sheets peaked at the edge of the search window. Give a bootstrap interval for the 514/−27 pool value ("We computed no interval" is easily fixed).

**W7. MAJOR. Reproducibility.**
Table 6 comes from a private script outside the repository (`~/Work/knowledge/human-cost-sittings-2026-12-09.py`). Several "A" rows run "(main)" against untracked per-sheet JSON. The source grouping (S5) and the km reads were single-reader judgements by the model with no script. §9 says the code is "**[PENDING]**".
*Fix:* Put the answer logs (anonymised), per-sheet records and the time script in the deposit, or label Table 6 as not reproducible. Say whether `points.json` and the per-point offsets will be released.

**W8. MINOR. The sample-size argument ignores the finite population (§6 "Sample size").**
"Only with about 400 sheets, more than the edition holds" uses binomial intervals. Sampling without replacement from 310 sheets calls for hypergeometric intervals, which shrink to zero width at n = 310. Also, the criterion is one-sided (at most 20%), so the one-sided 95% upper bounds apply: 30.8% (4 of 27) and 28.3% (2 of 20), not 34% and 32%.
*Fix:* Use one-sided, finite-population bounds and redo the calculation of the n needed.

**W9. MINOR. Pull test framing (§5.3).**
Under the rule's own reading, the second-edition slope (−0.07, −0.18 to 0.01) is "not resolved". The first-edition result (0.12, −0.04 to 0.37) is left out of the text. Saying the estimate "pointed away" overstates it. A more useful statement is the bias bound: 0.01 × a mean shift of about 1.4 km gives at most about 14 m toward the tested placement.
*Fix:* Report all three slopes with the rule's labels and the implied bias bound in metres.

**W10. MINOR. The sampling frame on the second edition.**
The 310 eligible sheets exclude those with earlier ground points and the 12 irregular sheets. The ledger notes that 310 is also the number of sheets with no hand corners (348 − 38), and that nobody checked whether the two sets are the same. If the excluded 38 are the flagged-frame sheets, the test leaves out the hardest cases.
*Fix:* Check the overlap and state it.

**W11. MINOR. Constant metres versus constant arc-seconds (S1, §4 Step 4).**
The correction is a constant metric translation, but an origin longitude error is constant in arc-seconds. From 11° to 23° N, 17.5" ranges from about 531 to 497 m. That is small, but it is inconsistent with the claimed cause.
*Fix:* Apply the correction in arc-seconds, or justify the metric form.

## Number consistency check

| Location A | Location B | Mismatch |
|---|---|---|
| §7: north slope on 112 sheets "0.39" per 100 km" | S6 and the ledger (origin-pattern): "0.40" (0.27-0.52)" | 0.39 comes from the review-analyses regression and 0.40 from the M3 model. Use one, or explain the difference |
| S6 Clarke paragraph: measured east slope "+0.12"" | S6 origin paragraph: east slope on the same 112 sheets "+0.02"" | Same sheets, two east slopes, no explanation |
| §5.2: "Eleven of the 119 lie more than 250 m from it" | §7: "13 sheets more than 250 m from the median" (125) | Different base sets, not stated in the text |
| §5.2: "all in southern Laos and the adjacent central highlands" | `origin-pattern-561.md`: "all but one or two" | Overstated in the paper |
| Table 1: Vaienti et al. **2025b** (image keypoints) | S7: same row labelled **2025a** | Wrong label in S7 |
| S7 title: "all eight studies" | 7 studies plus this paper | Count |
| §5.1: km values on "140 first-edition sheets" | §5.1 and S6: blind check of corners from "152 sheets" | The relation between 140 and 152 is unexplained |
| §5.1: "the remaining sheet had a cataloguing error" | Table 3: 4 first-edition errors | Say how the other 3 were found (twin comparison) |
| §5.4: "Of 64 corners" | 10 sheets scored plus 1 replaced (44 corners) | 64 = 16 sheets; explain |
| Table 4: first-edition 90th percentile "not computed" | per-point data exist | Compute it |
| §5.2: "17.5" (relief matching, 112 sheets)" | primary-set median 17.65" (125) | Undeclared choice of subset (see W1) |

Values I checked that agree: 201 (123-304), 4 of 27, 25 of 27, 8 of 35, 12 of 35; 190 (135-260), 2 of 20, 20 of 20, 8 of 28, 10 of 28; all the Clopper-Pearson intervals; the distribution-free intervals; 534 → 77 m and 10 of 10; 471 m (455-498); 16.29" (14.95-17.15); 64-73% (11.25/17.5, 12.72/17.5, 12.72/17.7); the remainder of 4.8-5.0"; 11 catalogue errors (7 + 4); 468 minutes and 0.8 minutes per sheet; 187 m on the 17 sheets outside the pool.

## Questions

1. Were the 38 hand-cornered second-edition sheets the same as the 38 not eligible for the blind test?
2. For each sheet, how many of the 24 relief nulls were evaluated, and how many accepted peaks lie within one step of the ±80 px search bound?
3. The first-edition page fix after the draw "needed the frame outline" (`grid-test-325.md`). Was any outline shown to the operator?
4. Will `points.json` (per-point clicks and window shifts) be released so readers can recompute the pull test and the per-point quantiles?
5. Does the Clarke-as-WGS 84 model predict the radial scale term (−76 ppm) found in the 112-sheet subset?

## Minor points

- Table 4 should give the definition of the comparison in each column, not only in Table 2.
- Figure 2 plots the 1:25k fitted offset without an interval, and three of its sheets carry gross point errors. Add a bootstrap interval or mark it as descriptive.
- §5.1 km-read check: the operator settled the single disagreement knowing the model's answer. Say so.
- The first-edition criterion "≥ 75% closer" was set looser than the second edition's 80% without a stated reason.
- "Bootstrap 95% interval" should be named as a percentile bootstrap. With n = 10-27 the distribution-free interval should be the primary one in future rules.
