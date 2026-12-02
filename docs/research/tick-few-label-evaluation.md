# Fewer human labels for the blind tick gate: what the literature gives

Date: 2026-12-01. Status: research note, not a decision.
Question: can we cut the ~300 blind human labels and keep valid statistics?

## Reading status (be honest about it)

- Poms et al. 2021 (arXiv 2109.05720v1): read in full from extracted PDF text, main text and Appendix D. Page numbers below are the arXiv v1 layout; I cite sections.
- Katariya, Iyer, Sarawagi 2012: read Sections I to III (problem, stratified and proposal-distribution estimators, optimal allocation). Skimmed the hashing and scaling sections (IV to VI). Not read line by line.
- Nguyen, Ramanan, Fowlkes 2018 (Active Testing): abstract, Section 1 and the estimator setup only. It targets noisy-label vetting for Precision@K and mAP. It does not fit our problem; no detail used below.
- Sawade et al. 2010 (active risk estimation): not read. Only known through Poms Section 3.2.
- Waudby-Smith and Ramdas (confidence sequences), Jennison and Turnbull (group sequential), Clopper and Pearson: cited from memory. Marked "not read".
- The numbers in the tables below are my own calculation (scipy, exact beta quantiles), not from the papers.

## What the papers say

Poms et al. (rare-category F-score, importance sampling plus calibration):
- Abstract: "estimate model F1 scores with a variance of 0.005 using as few as 100 labels", and "up to 10x fewer labels than competing approaches".
- Section 3.2: the importance-sampling estimator (their Eq. 2) is a ratio of weighted sums with weight w = p(x)/q(x) * v. "They prove that G_n,q is a consistent estimator", and Section 3.2 calls it "consistent (asymptotically unbiased)". It is not exactly unbiased at small n.
- Section 3.3: restricting the sampling domain "introduces bias by potentially undersampling false negatives". They accept that bias for lower variance. Any design that gives some crops zero probability of being labelled would break validity for us.
- Section 3.4 and Appendix D: variance comes from the delta method with a Bessel-style correction C. It is a consistent, asymptotic variance estimate. Their Section 5 says the variance estimates "can also be used to construct confidence intervals". They do not build or test an interval, and give no coverage guarantee.
- No stopping rule, no sequential analysis, no exact bound anywhere in the paper.
- Fit to us: their gain comes from rare positives (<= 0.1% of the data) found by a calibrated score. Our rare event is a false accept in ~0 to 1% of crops. The same idea applies, but it needs the reader's confidence score to be calibrated for "accepted and wrong". We have no such calibration yet, and 0 to 3 false accepts cannot train one.

Katariya, Iyer, Sarawagi (accuracy of a classifier, stratified sampling):
- Section II-C: the stratified estimator is a weighted sum, mu_S = sum_b p_b * mu_b, with p_b the stratum share in the unlabelled data. Expected squared error is "sum_b p_b^2 sigma_b^2 / n_b". Perfect strata give "zero error" from "just one sample from each stratum".
- Section II-D: the proposal-distribution estimator mu_q is a self-normalised weighted mean. It depends on a reliable probabilistic classifier.
- Section III: optimal allocation picks stratum b "with probability proportional to p_b sigma_hat_b".
- Their error measure is mean squared error. They give no confidence interval and no exactness claim. The abstract reports "15% and 62% relative reduction in error".
- Warning for us: sigma_hat_b is estimated from labels. A stratum with 0 observed false accepts has sigma_hat = 0 and would never be sampled again. For a rare-event bound that is exactly wrong.

## A. Which design fits

Our target is a bound on FA / scored crops. False accepts live only among accepted crops. That structure is the useful part.

(i) Label every accepted crop, plus a uniform random sample of non-accepted crops, with inverse-probability weights.
- The FA count is a full census over the accepted stratum. It has no sampling error from the label step.
- Numerator: exact. Denominator (scored crops) = labelled accepted crops + the non-accepted crops that have a label. The second part is estimated from the sample.
- The CP bound stays exact if we use a conservative denominator. Use the accepted scored crops plus a one-sided lower confidence limit for the non-accepted scored crops. That lower limit is a Clopper-Pearson limit on the sampled stratum, scaled up by N_nonaccepted. Then run one-sided CP on x / n_low. The smaller denominator can only raise the bound, so the test stays valid (conservative). Reference: Clopper and Pearson 1934 (not read); beta form: upper = Beta^-1(1 - alpha; x + 1, n - x).
- Simpler alternative with no estimation: report the FA rate over the accepted-stratum labels with the full-population denominator treated as fixed at N_drawn x (1 - no-label rate upper bound). Not recommended; more moving parts.
- The 85% condition: numerator = correct accepts (census, known). Denominator = labelled crops = accepted labelled + estimated non-accepted labelled. For a lower bound on the ratio we need an upper limit on the denominator: use the CP upper limit on the non-accepted labelled fraction. One-sided, conservative.
- The two conditions must both hold. That is an intersection-union test: each part may be run at the full 5% level. No Bonferroni split is needed.
- Weighted-estimate intervals if you want a point estimate with an interval rather than a conservative bound: Horvitz-Thompson / stratified estimator with a Wilson or Agresti-Coull style interval on the sampled stratum (reference: Brown, Cai, DasGupta 2001, not read), or a stratified bootstrap. Poms' delta-method variance is the same family. These are asymptotic and unreliable at 0 to 3 events. Do not use them as the pass rule.

(ii) Importance sampling (Poms Section 3, Katariya Section II-D).
- The estimator is consistent, not exact. The intervals are delta-method or normal-theory. Poms offers no coverage guarantee, and a ratio estimator with 0 to 2 events has no useful normal approximation.
- It needs a calibrated "probability this accepted crop is wrong" for q. We have none.
- Verdict: not suitable for a pass/fail gate with a fixed 2% bound. Useful later to find where false accepts hide, not to certify.

(iii) Sequential stopping.
- Valid, but cost depends on the kind of stop.
- Stop-to-fail by curtailment (stop when the pass is already impossible): no cost in error rate. The decision cannot flip.
- Stop-to-pass at an interim look: repeated looks inflate the type I error. Fix by alpha spending (Lan and DeMets 1983; Pocock or O'Brien-Fleming boundaries; Jennison and Turnbull, "Group Sequential Methods", 2000; not read). Or use an anytime-valid confidence sequence (Waudby-Smith and Ramdas 2024, "Estimating means of bounded random variables by betting"; not read). Both are valid; both are wider than a single CP bound at the same n.
- Poms and Katariya do neither. Neither gives a stopping rule.

## B. Label savings for our numbers

Assumptions: 300 drawn, ~80% accepted (240), ~10% no-label (so ~270 scored), FA rate 0 to 1%.

Exact one-sided 95% CP upper bound, FA = x of n scored (my calculation):

| n scored | x = 0 | x = 1 | x = 2 | x = 3 |
|---|---|---|---|---|
| 240 | 1.24% | 1.96% | 2.60% | 3.20% |
| 270 | 1.10% | 1.74% | 2.31% | 2.85% |
| 300 | 0.99% | 1.57% | 2.08% | 2.56% |

Smallest n that passes <= 2.0%:

| Look level | x = 0 | x = 1 | x = 2 |
|---|---|---|---|
| alpha 0.05 (one look) | 149 | 236 | 313 |
| alpha 0.025 (two looks, split evenly) | 183 | 277 | 359 |

Design (i):
- Labels = 240 accepted + sampled share of 60 non-accepted. Sample 50%: 270 labels (saves 30, 10%). Sample 25%: 255 (saves 45, 15%). Sample 0%: 240 (saves 60, 20%), but then the 85% condition and the denominator lose their data. Ceiling is 20%.
- It saves labels without cost to the FA bound. It does not change how many scored crops the 2% bound needs.

The real lever is n, not who is labelled:
- With 0 false accepts, 149 scored crops are enough at 95%. That is ~166 drawn crops at 10% no-label. A fixed plan of "label 166, pass only if 0 FA" saves ~45% of labels. The price is a pass chance: at a true FA rate of 0.5%, P(0 FA in 149) is about 0.47; at 1%, about 0.22.
- A fixed 270 scored with "pass if <= 1 FA" has a pass chance of about 0.61 at 0.5% true FA and 0.24 at 1%. (Approximate hand calculation for the 0.5% cases; the 1% figures are rounded binomial values.)
- So cutting n is cheap if the reader is truly clean. It fails often if the true rate is near 0.5%.

Design (iii) used well:
- Deterministic curtailment: with a planned maximum of ~270 scored and "pass if <= 1 FA", stop and fail the moment the 2nd FA appears. This is exact. Expected savings only occur on failing runs (the last two blind gates failed with 5 and 6 false accepts of 300, which would have stopped very early).
- Interim pass at 183 scored with 0 FA under alpha 0.025, then continue to the final look at 0.025: saves ~87 scored crops only when the reader is clean. Spending is an assumption you must fix before labelling.

## C. Pitfalls

Leak to the labeller:
- Labelling only accepted crops tells the labeller "this one passed the reader", though not the reader's value. The risk is a bias toward typing a plausible label instead of "no label" (confirmation). That would lower the observed FA count and bias the gate in the reader's favour.
- Counter: shuffle accepted and sampled non-accepted crops into one queue, with no flag. Never show confidence scores or order by score. Keep the labeller blind to the sampling plan.
- Diagnostic: compare the no-label rate and the label-disagreement rate between the two strata. If accepted crops show a clearly lower no-label rate than non-accepted ones, suspect bias (a real effect is also possible, since accepted crops are cleaner).
- Do not show the reader's value at any stage (as the current gate does).

Optional stopping and multiple looks:
- Looking at the bound after every label and stopping at first pass inflates the false-pass rate well above 5%. Fix by (a) a fixed n, (b) a fixed two-stage plan with alpha split, (c) alpha spending, or (d) a confidence sequence. Pick one before the first label.
- Re-using the same crops after a reader or threshold change is another multiple-look problem. Freeze the reader version and accept threshold before drawing. Draw a fresh sample for each new version (the project already does this with the blind-2 and blind-3 draws).
- Poms Section 3.3 "reusing prior iteration samples" gives weights |L|/|X| to already-labelled points. This is valid inside their iterative scheme but shows the weights must be set from the design, not from the outcome.
- Non-accepted sampling probabilities must be fixed and non-zero for every non-accepted crop (the Poms Section 3.3 domain restriction is the cautionary case).
- Katariya's sigma_hat-driven allocation can stop sampling a stratum after 0 events. Do not use outcome-driven allocation for a rare-event bound.

## D. Recommended protocol

1. Freeze the reader version and the accept threshold. Record the git hash and the thresholds.
2. Draw N = 300 crops uniformly at random from the whole population (as now). Record the accept flag for each crop; do not show it.
3. Label all accepted crops, plus a uniform random 50% of non-accepted crops, in one shuffled queue with no flags. The sampling probability (1/2) is fixed before labelling. Saves ~30 labels (10%).
4. FA bound: exact one-sided 95% CP on x false accepts over a conservative scored count (accepted scored + CP lower limit on non-accepted scored, scaled up). Pass if <= 2.0%.
5. Correct-accept condition: correct accepts over a CP upper limit of labelled crops. Pass if >= 85%. Both conditions at 5% (intersection-union test, no split).
6. Stop-to-fail early: label in random batches of ~50. Stop as soon as the FA count makes the pass impossible at the planned maximum (the 2nd FA when the maximum is ~270 scored). This needs no alpha spending.
7. Never stop early to pass unless you pre-register it: either a fixed smaller n (e.g. 166 drawn, pass only at 0 FA) or two looks at alpha 0.025 each (interim at ~200 scored).
8. Check blindness: report the no-label rate by stratum. A large gap goes in the report.
9. Skip importance sampling and learned stratification for the gate. Revisit when there are >= 20 false accepts to model.
10. State in the report: what was sampled, the weights, the bound method, and the stopping plan.

## Sources

- Poms, Sarukkai, Mullapudi, Sohoni, Mark, Ramanan, Fatahalian. "Low-Shot Validation: Active Importance Sampling for Estimating Classifier Performance on Rare Categories." ICCV 2021. https://arxiv.org/abs/2109.05720 (read in full)
- Katariya, Iyer, Sarawagi. "Active Evaluation of Classifiers on Large Datasets." ICDM 2012. https://www.microsoft.com/en-us/research/wp-content/uploads/2017/10/icdm2012.pdf (read Sections I to III; rest skimmed)
- Nguyen, Ramanan, Fowlkes. "Active Testing: An Efficient and Robust Framework for Estimating Accuracy." ICML 2018. https://arxiv.org/abs/1807.00493 (abstract and Section 1 only)
- Sawade, Landwehr, Bickel, Scheffer. "Active Risk Estimation." ICML 2010. Not read; cited via Poms Section 3.2.
- Clopper and Pearson 1934; Brown, Cai, DasGupta 2001 (interval estimation for a binomial proportion); Lan and DeMets 1983; Jennison and Turnbull 2000; Waudby-Smith and Ramdas 2024 (JRSSB). All cited from memory, not read, no URLs fetched.
