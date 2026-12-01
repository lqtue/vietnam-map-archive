# Sheet-level verification of tick placement: what the literature gives us

Date: 2026-12-02. Web only. Draft, not committed.

**How I read.** "Read" means I extracted the PDF text and read the quoted parts. "Abstract only" means a search snippet or abstract page. Where a small model summarised a web page for me, I say so. Statements marked **(mine)** are my reasoning, not from a source.

## Short answer

1. No source gives a ready false-placement guarantee for graticule labels. Heitzler 2018 and later map work (Milleville 2022, Gede and Varga 2021) check reads with heuristics, not with a stated error bound.
2. Two methods do give a bound, and both fit our problem:
   - **A-contrario NFA** (Moisan and Stival; ORSA). Accept a placement when `NFA = (number of placements tried) x P(k or more of n ticks agree by chance) <= epsilon`. Expected false detections are then at most about epsilon. It needs a null model, not training data.
   - **Bayes factor with a cost-set threshold** (astrometry.net). Accept when the odds of "right placement" against "wrong placement" pass a threshold set from prior odds and the cost of a false accept. They report no false positives in 182,221 test images.
3. Baarda's w-test (surveying) is the right tool for the least-squares step: it tells us how many redundant ticks we need to catch and name one wrong read, and it sets the per-test level.
4. Cheque reading shows what agreement of two fields buys: a modest loss of accepted items for a large cut in errors. Its numbers are from one system and old.
5. Every guarantee rests on the null model. Ours is not "random labels". It is "the neighbouring sheet", whose labels overlap ours. Set the null from real neighbours or the bound is false **(mine)**.

## 1. Lang et al. 2010, astrometry.net (arXiv 0910.2233)

URL: https://arxiv.org/abs/0910.2233 (PDF text extracted and read: Section 2.4 "Verification of hypotheses", Section 3.1 results, Section 3.5 "False positives", Section 1 summary).

**What it does.** A proposed alignment is tested by asking where else stars should appear if it were true.

**Decision rule (read, Section 2.4).**
- Two models. Foreground F: the alignment is true. Background B: it is false.
- Bayes factor `K = p(D|F) / p(D|B)` over the observed stars. Stars are added in order of brightness until K passes the threshold or the stars run out.
- Accept when `K > p(B)/p(F) x [u(TN) - u(FP)] / [u(TP) - u(FN)]`.
- Their numbers: prior `p(F)/p(B) = 1e-6` ("conservatively"); utilities TP +1, FN -1, TN +1, FP -1999. That gives `K > 1e6 x (1+1999)/(1+1) = 1e9`.
- Equivalent **(mine, arithmetic)**: accept only when the posterior odds exceed 1000, so the model-implied chance that an accepted alignment is false is about 0.1%.

**Distractors and missing stars (read).** The foreground model is a mixture: a uniform part (a query star with no counterpart in the index: planets, artefacts, detection errors) plus a Gaussian blob around each index star, sized by the combined position variances. The background is uniform over the image. They tried a background that adapts to the image and did not report it.

**Reported result (read).** All 182,221 "excellent" SDSS images recognised, no false positives; about 6 million verification runs. The text gives no numeric false-positive rate beyond "almost never" and this count.

**Warning (read, Section 3.5).** Images that break the model give false positives "at much higher rates than predicted". Example: a streak of detections lined up with a linear flaw in the reference catalogue. Our parallel: a misread that is wrong in a regular way (see risks below).

## 2. Reliability in geodesy: Baarda's data snooping

Source read in full text: Rofatto, Matsuoka, Klein, Veronez, Bonimani, Lehmann, "A half-century of Baarda's concept of reliability: a review, new perspectives, and applications", Survey Review 2018, DOI 10.1080/00396265.2018.1548118. Copy found at https://agrimensura.florianopolis.ifsc.edu.br/wp-content/uploads/2026/07/A-half-century-of-Baarda-s-concept-of-reliability-a-review-new-perspectives-and-applications.pdf (reads: model, w-test, MDB, MIB, type III error sections; not the Monte Carlo sections in detail).
Baarda 1968 itself: not read. Teunissen: only through this review and search snippets (abstract only).

**Model and test (read).**
- Linear model `E{y} = A x`, n observations, u unknowns, redundancy `r = n - u`.
- Baarda's alternative `H_i`: observation i carries a shift `nabla_i`. The w-test statistic is the normalised least-squares residual `w_i`, standard normal under H0. Example given: at alpha0 = 0.01 the two-sided critical value is `k = 2.576`.
- Data snooping runs the test on every observation and flags the largest `|w_i|` above k.

**Minimal detectable bias (read).** `MDB(i) = sigma_nabla_i x sqrt(lambda(alpha0, gamma0))`. `lambda` is the non-centrality parameter, a function of the false-alarm level alpha0 and power gamma0 (and r = q = 1). The MDB is smaller for larger alpha0, lower power, and more precisely estimated bias. The review says the set of MDBs describes internal reliability. (I did not extract a table of lambda values; compute them from the non-central chi-square.)

**Identification is harder than detection (read).** The review defines the minimal identifiable bias (MIB) and states `MIB >= MDB0 >= MDBn` (their eq. 38 in my extraction): to name the wrong observation you need a larger error than to notice that something is wrong. A third error exists: flagging a good observation while the bad one stays (type III error, eq. 18).

**Redundancy needed.** The review states `r = n - u` and that with `r = 0` there is no test at all. It does not give a rule of the form "k blunders need m extra observations" in the parts I read. **(mine, standard logic):** one redundant observation lets you detect that something is wrong; naming which one needs `r >= 2` and a blunder that stands out from the noise. Check against Teunissen 2006 (*Testing theory*) before relying on it.

**Setting levels.** The review treats alpha0 (false alarm) and gamma0 (power) as the two choices; the MDB follows. Multi-test: the data snooping rejection region is the union over n tests, so the overall false-alarm level is larger than alpha0 per test. **(mine):** divide the sheet-level level by n (Bonferroni) to set the per-tick alpha0.

## 3. A-contrario RANSAC: Moisan and Stival 2004, ORSA

- Original: Moisan and Stival, IJCV 57:201-218 (2004), DOI 10.1023/B:VISI.0000013094.38752.54. **Abstract and citing papers only; not read.** Abstract claim: the criterion controls the expected number of false rigid sets under random points, and the algorithm copes with up to 90% outliers.
- Read in full: Moisan, Moulon, Monasse, "Automatic Homographic Registration of a Pair of Images, with A Contrario Elimination of Outliers", IPOL 2012, https://www.ipol.im/pub/art/2012/mmm-oh/article.pdf (Sections 1.2, 3.1.1, 4.3).

**How NFA is computed (read).** With n data, a model from `N_sample` of them, and `k` inliers within error `eps_k`:

`NFA = N_outcomes x (n - N_sample) x C(n,k) x C(k, N_sample) x (d x eps_k x alpha0)^(k - N_sample)`

- `alpha0` is the chance that one random datum has error at most 1 under the background model (uniform points). `d` is the dimension of the error region. All k from `N_sample+1` to n are tried, which is the factor `(n - N_sample)`.
- IPOL states `NFA = N_tests x P(k, n)`: number of tests times probability. They keep the k with lowest NFA and accept if it is below a threshold epsilon.

**Why it bounds false detections without training data.** IPOL says the background model of uniform points makes strong deviations "significant" and gives "a natural threshold" that controls the expected number of false alarms. The proof that the expected number of detections with `NFA <= eps` under the null is at most eps is the standard a-contrario lemma; I did not see it written out in the text I read (**cite Desolneux, Moisan, Morel for it**).

**Threshold (read, Section 3.1.1).** Epsilon = 1 is "standard". For a unique detection they suggest `1e-3` is "more reasonable"; their demo uses 1 so it always shows an answer.

**Note.** The tolerance is chosen by the method itself, which we do not need: our tick values are discrete.

## 4. Redundant reading: cheques and addresses

**Cheques (read: Suen, Liu, Strathy, "Sorting and Recognizing Cheques and Financial Documents", LNCS 1655, 1999, https://rd.springer.com/content/pdf/10.1007/3-540-48172-9_15.pdf, Section 3 and Table 1).**
- Courtesy amount only (CAR), handwritten US cheques: top systems 60-75% raw recognition (no error detection).
- Combining with the legal amount (LAR): "most significant improvements"; top commercial systems claim raw 80%. Cost: a CAR+LAR engine handles about 1 cheque a second against 3 to 4 for CAR alone.
- CENPARMI CAR on 400 blind Canadian cheques (Table 1): 72% correct raw; 62% at 1% error; 56% at 0.5%; 51% at 0.25%. Others at 1% error: Lucent 44%, ParaScript 47% (Dzuba et al 1997), Mitek 55% (Houle et al 1996). Error rates are quoted over the whole test set, not over accepted items.
- They note that garbage (bad segmentations) is accepted as valid when the classifier is not built to reject it.

**Kim and Govindaraju 1997 (abstract only; page read via a summariser).** "Bankcheck recognition using cross validation between legal and courtesy amounts", Int J Pattern Recognition and AI 11(4):657-674. Abstract: 43.8% of check images read correctly at 0% error. No other numbers on that page. Dzuba et al 1997 (same journal, 11(4):639-655) is cited but not read.

**Addresses (abstract level only).** CEDAR/Srihari work uses city and state to constrain ZIP digits (state fixes the first digit, city the second and maybe third). Lee and Leedham 2004 describe a verification stage that checks the postcode against the rest of the address. I found no error or reject numbers for these.

**Lesson.** Agreement of two fields lets you accept fewer items at much lower error, but the numbers depend on the fields being independent. Same writer, same scanner: errors correlate.

## 5. Graticule and tick reading with consistency checks

- **Heitzler et al 2018**, "A modular process to improve the georeferencing of the Siegfried map", e-Perimetron 13(2):85-100. **Not read (abstract-level mentions only).** You know it; I found nothing new on its decision rule.
- **Gede and Varga 2021**, ICA Proceedings 4:38, https://ica-proc.copernicus.org/articles/4/38/2021/ (page read through a summariser, not the PDF). Sheet IDs read with Tesseract and checked with regular expressions: 75.9% success. Corners from OpenCV; false corners filtered "by geometric analysis". Corner error under 1% of sheet size for 89% of sheets, under 2% for 99%. It reads sheet IDs, not graticule values.
- **Milleville et al 2022**, ISPRS IJGI 11(7):387, https://mdpi.com/2220-9964/11/7/387 (HTML read through a summariser; Sections 3.1-3.8, 5). Place names, not ticks. It removes coordinate-like labels first. Outliers go out by geocoder-match filters, DBSCAN, then RANSAC with a relative-position check at threshold 0.05 over 10,000 iterations, then removal of the farthest point until no outlier is left. Mean error 316 m (historical) and 287 m (contemporary). Authors say automatic accuracy checking is "difficult" and their warning heuristics are "not very robust". So no guarantee there either.
- **Weinman 2017** (map-aligned OCR correction, 36% word-error cut): abstract only; the PDF fetch failed.
- **Luft and Schiewe 2021** (content-based georeferencing, 101 m error), **Arriaga-Varela 2020**, **Rusinol et al 2010 / Titova and Chernov 2009** (grid lines and cross marks): snippets only; none reads tick values with a fit-based reject.
- Petitpierre 2026 (arXiv 2603.05037) is map segmentation; it reads no coordinates. Not relevant.

I found no 2015-2026 paper that rejects graticule-label reads with neighbour consistency and states a false-placement bound. This is a gap, and the NFA route would fill it.

## How to apply to our sheet-level check (ranked)

### 1. A-contrario NFA on the agreement count (best fit)

- **Decision rule.** Propose the catalogue box. For each tick crop that returns a value (loosened per-crop gate), compare it to the value the proposed placement predicts. Let n = ticks read, k = ticks that agree. Accept the sheet when `NFA = N_hyp x P[Binomial(n, p0) >= k] <= epsilon`.
- **N_hyp.** The number of placements the catalogue step could have proposed: all sheets that overlap the search area, times any shift options. If the proposal is a single catalogue box with no search, N_hyp is still the number of competing sheets you would have accepted had the reads pointed there.
- **Threshold for a stated bound.** The expected number of false placements over a run is at most `epsilon x (number of sheets)` under the null **(mine, from the a-contrario lemma)**. For "under 1 false sheet in the whole series" use `epsilon = 1 / number of sheets`. IPOL suggests 1e-3 for single detections.
- **Getting p0.** Do not use 1 / (number of label values). Estimate p0 from data you have: take reads from sheet A and score them against the predicted values of the competing placements (the neighbours, and shifts by 1, 2, ... steps). Use the worst competing case and a Clopper-Pearson upper bound on p0. Needs: the 300 + 300 blind reads, the 240 dev labels, and the catalogue boxes. No new labelling.
- **Bare whole-grade labels.** Treat them as "unread, value free": they add a tick to n only after the rest of the edge fixes their value. Or leave them out of k, and use them only as a consistency check.
- **Risks.**
  - Neighbouring sheets share edge labels and the 0.2-grade grid; p0 for the right-hand neighbour may be high. The binomial also assumes independent reads. Top/bottom crops of one sheet share a font and printing, so count each edge as one unit (n at most 4) or estimate the dependence from the blind sets.
  - NFA bounds false alarms under the stated null only. If a real sheet has a systematic misprint or the CRNN reads a digit wrongly the same way every time, the bound does not hold (compare astrometry.net Section 3.5).

### 2. Bayes factor with a cost-set threshold (the same idea, richer model)

- **Decision rule.** `K = product over ticks of p(read | placement right) / p(read | placement wrong)`. Foreground per tick: agrees with probability `1 - m` (m = miss/misread rate), else uniform over plausible values. Background: the competing-placement distribution from item 1. Accept if `K > (prior odds wrong:right) x (cost ratio)`. Astrometry.net: prior 1e-6, FP cost 1999 times TP gain -> K > 1e9.
- **Threshold for a stated bound.** The model says accepted placements are false with probability about `1 / (1 + posterior odds)`. Pick the target (say 0.1%) and solve for K. Then **check it empirically**: if a held-out set of n sheets has 0 false accepts, the one-sided 95% upper bound on the false-accept rate is about 3 / n (the "rule of three", **mine, standard**). With n = 100 sheets you cannot claim better than about 3%; the model bound is only as good as the null.
- **Needs.** Per-tick match and miss rates from the blind sets; crop-level confidence from the CRNN if you want it to loosen thresholds in a principled way (it enters p(read | right)).
- **Risk.** Model-based, so the guarantee is only as true as the likelihoods. Prefer item 1 for the claim and use this for ranking and for loosening per-crop thresholds.

### 3. Least-squares fit per edge with a w-test (geometric check, resolves whole-grade labels)

- **Decision rule.** On each edge fit `value = a + 0.2 x index` (step known, so u = 1 per edge, or share a across top/bottom for the same meridian). Compute standardised residuals; flag the largest `|w_i|` above k (k = 2.576 at alpha0 = 0.01; use `alpha0 = alpha_sheet / n`). Remove it and refit. Accept the edge only when no flag remains and `r = n - u >= 2`.
- **Bare whole-grade labels.** After the fit, the bare label takes the value the neighbours dictate; accept it only when the fit is unique and has `r >= 2`.
- **Threshold for a stated bound.** The per-test alpha0 gives the false-alarm level (reject a good tick). It does **not** bound false placement by itself. The MDB tells you the smallest blunder you are sure to catch; a misread of one tick step is `0.2` grade, which in tick-position terms is one tick spacing (large against pixel noise), so detection is easy. Identification is the hard part (MIB larger than MDB; type III error). **(mine)**
- **Needs.** Tick pixel positions with their noise (sigma), and the tick spacing check. Use the continuous pixel residual, not just the integer step.
- **Risks.** Several blunders at once, or the same blunder repeated on every tick of an edge (e.g. the tens digit read as 6 for 5 along the whole edge) give a perfectly consistent but wrong fit: zero redundancy against a common error. Only the top/bottom agreement and the catalogue box catch that. So item 3 is a filter feeding item 1, not a guarantee.

### 4. Two-field agreement rule (cheque style)

- **Decision rule.** Accept a crop only if two independent reads agree: top and bottom edge values for the same meridian, or two different crops of one label.
- **Threshold.** There is no tuning: it is a rule. Error is roughly the product of per-read errors if independent. Cheque data: 72% raw falling to 62% accepted at 1% error and 56% at 0.5% (Suen et al, one system, 1998-99): expect the accepted share to fall noticeably as you move to a lower error rate.
- **Needs.** The pairing of top and bottom labels, which you have.
- **Risks.** Correlated errors (same font, same scan). Measure the correlation on the blind sets before multiplying.

### 5. ORSA-style adaptive tolerance (low priority)

Use only if tick pixel positions need a self-chosen inlier tolerance. Our label values are discrete, so the choice mostly does not arise.

## Suggested minimum set

Items 3 then 1, with item 4 folded in: fit and filter per edge, then count agreements with NFA against the real competing placements, edges counted as units. Verify the claimed bound on the second blind 300 before use. Report the upper confidence bound on the false-placement rate, not the point estimate.

## Gaps to close

- Read Moisan and Stival 2004 and Desolneux-Moisan-Morel for the exact NFA lemma and the dependence assumption.
- Read Teunissen 2006 for redundancy rules for identifying k blunders.
- Read Heitzler 2018, Weinman 2017, Kim and Govindaraju 1997, Dzuba 1997, Lee and Leedham 2004 in full.
