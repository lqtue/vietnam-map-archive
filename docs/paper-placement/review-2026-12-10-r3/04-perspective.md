# Reviewer 3: cross-disciplinary perspective

**Role and focus.** I work in human computation and selective prediction / conformal risk control, and I use placed historical maps as a digital-humanities and archive user. I judge the human-in-the-loop design (abstention, planted errors, one operator, LLM-assisted steps), how the paper uses abstention and bounded error, what an archive user can do with the reported error, the AI-use disclosure, the transfer claims, the new sample-size paragraph in §6, and ethics and rights. I read draft.md in full, along with supplement S3-S6, the claim-ledger rows I needed and `docs/research/blind-test-561.md`. I did not open earlier review rounds.

**Recommendation:** Major revision. **Confidence:** 4 of 5 (high on the statistics and HITL design, lower on geodesy).

## Summary

The paper places two editions of the SGI 1:100,000 Indochina map (and tests one more series) with a workflow of steps that can abstain, plus one operator. It then measures ground error blind on random sheets, against criteria written beforehand. Its main claim, that residuals cannot reveal errors in a map's own coordinates, is correct and worth saying to CaGIS readers. The pre-registered blind test is the strongest part, and the paper is unusually frank about its failures (Table 7, §7).

Seen from my fields, the framing promises more than the design gives. "Abstention" and "bounded error" are taken from selective prediction and Learn-then-Test, but no step has a calibrated threshold or a guaranteed risk level. Planted errors guard yes/no pages but not the ground clicks, which carry the main result. There, the only quality check (repeatability) was not run on the second edition and was alarming where it was run (repeats 3.2 and 7.3 km apart). The new sample-size paragraph gets its number wrong. The archive user gets a median of sheet medians, which is not the quantity they need: a bound on the error of the sheet in front of them. A single author-operator who also supervised the AI that wrote the rules and the scoring code weakens the claim of independence more than §7 admits. All of this can be fixed without new fieldwork, except the second-edition repeat test.

## Strengths

1. **A clear negative point** (§1 para 4; §6 "Can a placed map check itself?"). A thin-plate spline through corner-derived points has zero residual by construction, so no residual threshold could have rejected either version. This is the right lesson, and the sheet-edge example (gap 7.0 → 2.5 m while ground error stays at 209 m) makes it concrete.
2. **Pre-registration with dated departures** (§4 "Second", §7 "Departures"; `blind-test-561.md` header). Changes logged "before any click" are what a reader from the reproducibility field wants.
3. **Honest reporting of the bad-share criterion and the unscorable sheets** (Table 4, last rows; §5.3 "Verdicts and their uncertainty").
4. **A post-hoc test for anchoring to the imagery window** (§5.3 "Pull toward the imagery window"). A regression on the hidden displacement is a neat design and rarely done.
5. **Table 7 lists failed checks.** This is rare and valuable.

## Weaknesses

**W1 (MAJOR): The sample-size paragraph gives a wrong number.** §6 "Sample size": "the upper end of the exact interval falls below 20% only with about 400 sheets, more than the edition holds." Using the paper's own method (two-sided exact, 97.5% upper, k = round(0.15n); claim-ledger line 262), the bound first falls below 20% at n ≈ 242, not 400 (my check: n = 200 → 20.7%, n = 242 → under 20%). With a one-sided 95% bound it happens at n ≈ 176. The paper also samples *without replacement* from a finite frame (310 eligible sheets). A hypergeometric bound crosses 20% at about n ≈ 140. So "more than the edition holds" is false. The practical point survives (100-250 blind sheets is costly), but the argument does not. **Fix:** recompute with the finite-population correction. Restate it as a hypothesis test (H0: share ≥ 20%), and give the n needed for 80% power at a true share of 15% (about 370 with no correction, fewer with it). Mention sequential or group-sequential designs, which stop early once the bound is clear. Also note that if unscorable sheets count as bad, the observed share is 34% (12/35) and the question is moot.

**W2 (MAJOR): The selective-prediction framing is borrowed but not applied.** §2 "Abstention and planted errors" cites Geifman and El-Yaniv (2017) and Angelopoulos et al. (2025) for "the error among its accepted answers is bounded on held-out data." No step in this paper does that. The step 3 rule ("exceeds all 24 displaced matches") is a Monte Carlo test at about p < 1/25, not a risk-controlled threshold. The step 1 shape check "was not tested separately" (§7). The third first-edition detector has 9 answers and a 28% bound. The paper says as much ("Our steps are poorly bounded", §6), but Table 1 still credits this paper with "Abstains: yes (steps 1-3)" on equal footing. **Fix:** for each step, report coverage (share answered) and selective risk (wrong among answered) with an exact bound, in one table. Call step 3 a permutation test. Say plainly that no threshold was calibrated in the LTT sense, and move the LTT citation to the future work it supports. Otherwise readers from ML will see a mismatch between citation and practice.

**W3 (MAJOR): No gold items or second rater guard the ground clicks, which carry the result.** §4 "Checks on the operator": planted errors appear only on yes/no pages. The blind clicks, which produce every number in Tables 4-5, have no known-answer items. Their only check, repeatability, was "not measured" on the second edition (Table 4; `blind-test-561.md`: "The 8 repeat spots were never reached"). The one earlier repeat check found disagreements of 3.2 and 7.3 km (§7), and the 1:25k repeats include 1.8 and 4.5 km. Errors of that size, in a test where 600 m defines a bad sheet, could flip sheets. **Fix:** run the drawn second-edition repeat before submission. Add known-answer click items (features with surveyed modern positions, e.g. geodetic marks or bridges placed independently) to a re-scoring. Report the share of repeats over 600 m, not only the median. Count "operator click error" as a named component of the 200 m.

**W4 (MAJOR): Planted errors are used as a gate, not as a measurement.** "about one item in ten … If a planted error is accepted, the answers on that page are not used" (§4). This follows the crowdsourcing practice, but with one known operator the gate gives no error rate. Four plants bound the miss rate only at 53% (§5.1), and five corner plants leave it near 45%. Plants may also be easier to spot than real errors (Hettiachchi et al. 2021 discuss exactly this). The rule was also broken once (departure 3). **Fix:** pool plants across all pages and report one detection rate with a bound. Describe how the plants were made (digit edits, offset size) and say whether they resemble real errors. Drop the gate language, or keep it and apply it without exception.

**W5 (MAJOR): Independence of the operator and of the AI.** The author designed the method, saw the sheets during georeferencing (§7) and approved rules that an AI drafted. The AI also wrote the scoring code and "ran the experiments" (Use of AI), and one set of criteria was approved only "by implication". The pre-registration lives in a git repository the author controls, where commits can be rewritten. **Fix:** deposit the rule files with a third-party timestamp (OSF, or Zenodo with DOI) before the next test. State who wrote each rule, and which human checked the scoring code against hand calculation (`blind-test-561.md` has a reproduction check: cite it). Fix the order in §4 ("The rule is committed … before the data are collected") so it matches §7 departure 4.

**W6 (MAJOR): The LLM saw the expected answer.** §4 step 2 admits this, and the blind check (40 corners, 1 disagreement, model right) is good. The 1:25k corners, however, were *proposed by an AI agent and accepted by the author* (§5.4), which is a textbook automation-bias setup: 45 of 64 corners were accepted as proposed. A planted value error was accepted, and the survey-key page lost both its plants (Table 7). The Cheng et al. (2026) result cited in §2 predicts exactly this failure. **Fix:** report how far the accepted AI corners lie from a blind remeasurement of a sample. Add one sentence to Use of AI naming every place the model saw an expected value, and what check followed.

**W7 (MAJOR): What can an archive user do with the reported error?** A median of 201 m of sheet medians (Table 4) is not a statement about the sheet a user opens. **Fix:** (a) give a distribution-free *prediction* bound for a new sheet. With n = 27, the 25th order statistic covers a new exchangeable sheet with probability 25/28 ≈ 0.89 (a split-conformal argument; Angelopoulos and Bates 2023). (b) Give point-level quantiles, since users measure points (the p90 of 1,061 m is reported only for the second edition). (c) Since the large errors follow survey method (S5), stratify, or at least put the margin's survey-method field in each annotation, flagged as unvalidated. (d) State the error for sheets that resemble the unscorable quarter as "unknown", not as covered. §6 "Implications for archives" should say what metadata fields would hold this.

**W8 (MINOR-MAJOR): Selection effects in the first-edition result.** The sample frame is "the 46 sheets whose grade lines fit within 30 m" of 219. The abstract and conclusion pair 190 m with 201 m as if they were comparable. **Fix:** in the abstract, say "on its best-fitting fifth".

## Cross-field links

- Geifman and El-Yaniv 2017; Angelopoulos et al. 2025 (AoAS, DOI 10.1214/24-AOAS1998): verified to exist (search).
- Cheng et al. 2026, arXiv:2609.34781: verified to exist (search); the paper says "abstract read". Quote only the abstract.
- Hettiachchi et al. 2021: real, and fits; use its point about visible gold.
- Suggested: Angelopoulos and Bates (2023), *A gentle introduction to conformal prediction* (prediction bound for a new sheet). Dawid and Skene (1979) and inter-rater agreement work, for the two-operator design. Parasuraman and Manzey (2010) on automation bias (AI-proposed corners). Stehman (1997/2009, thematic accuracy sampling) for the sample-size argument and finite-population inference; the remote-sensing accuracy literature has this exact problem solved.

## Questions

1. Who proposed the 300/400/600 m marks, the model or the author? §4 says they were set after seeing 223 m on non-blind points: how far could they move and still pass?
2. On the second edition the imagery window "followed the placement under test", unlike the other two tests. Why, and would the verdicts change under the other choice?
3. How many plants in total were shown across all yes/no pages, and how many were caught?
4. Will the drawn second-edition repeat test be run before submission?

## Minor points

- §6 "Sample size": "as ours was" reads as if a point-estimate criterion were a choice to recommend. It is a weaker criterion; say so.
- §5.4: "B is closer than A whenever … eastward component above about 240 m": good. Say in the abstract that this rule was weaker.
- Rights: the ground points were measured on Esri World Imagery and checked against OSM (ODbL). Say whether publishing the clicked coordinates is allowed under Esri's terms and whether ODbL share-alike applies to the feature-check points.
- Ethics: the boundary disclaimer (§6 "Use") is welcome. Add one line on colonial survey context for a DH reader.
- §5.5: "0.8 minutes per sheet" excludes supervising the AI. For transfer to other archives, estimate that time too, even roughly; otherwise the cost claim in §8 ("a small cost") is unsupported.
- Use of AI: "Claude Opus 5.5, December 2026": give the model version as the vendor names it, and say whether any model output entered the figures' numbers without a human check.
