# Peer Review Report

## Manuscript Information
- **Title**: Automated georeferencing of the Indochina 1:100,000 map series using printed coordinates and blind checks
- **Manuscript ID**: draft 4.1 (`docs/paper-placement/draft.md`), with `supplement.md` and `claim-ledger.md`
- **Review Date**: 2026-12-08
- **Review Round**: Round 1 (simulated, academic-paper-reviewer full mode)

---

## Reviewer Information

### Reviewer Role *
Peer Reviewer 1 (Methodology)

### Reviewer Identity *
Statistician of positional accuracy assessment (NSSDA-style check-point design, sampling for map accuracy audits,
bootstrap and small-sample intervals), reviewing for Cartography and Geographic Information Science (Card #2).

### Review Focus *
Whether the blind tests, the height-fit null and the gates support the three claims as worded: the sampling frames and
left sheets, the sample sizes (27 / 20 / 10) and the width of their intervals, the bootstrap over sheets, pass marks and
the evidence that they came first, one reader, the independence of the witnesses, and which results are confirmatory.

Read: draft, supplement, claim ledger; rule files `blind-test-561.md`, `grid-test-325.md`, `terrain-coast-561.md`
(pool sections), `osm-check-561.md` (git order only), `first-edition-325.md`, `place-61-325.md` (frame lines), and
`placement-25k/docs/research/blind-test-25k.md`; git log of the rule files. Nothing rerun. Interval figures marked
"(my arithmetic)" are exact binomial or order-statistic calculations from counts printed in the draft.

---

## Overall Assessment *

### Recommendation *
- [ ] **Accept**
- [ ] **Minor Revision**
- [x] **Major Revision** — the design is sound and unusually well documented; the claims are worded wider than the
  tests reach, and several numbers a methods reader needs are missing. Most fixes are rewording and reporting; one
  (a blind test of the full first edition) needs new clicks.
- [ ] **Reject**

### Confidence Score *
4 — accuracy-assessment design and small-sample statistics are my core area; the historical geodesy (SGI origin,
Bonne grid) I take as given.

### Summary Assessment *
The paper places both editions of the SGI 1:100,000 map with a five-step pipeline in which automatic steps may
refuse, then tests the result on randomly drawn sheets clicked against today's imagery under rules committed first:
median sheet errors of 201 m (27 sheets) and 190 m (20 sheets), and a blind transfer of the shift to the 1:25,000
(10 of 10 sheets closer). As a design this is better than most of the field: seeded draws, a hidden 0.8-2.0 km offset
per point, the sheet as the unit, left sheets reported both ways, failed checks in a table, and a ledger with rerun
commands. The git history bears out the order of rule, draw and clicks for the blind tests.

The weaknesses are about scope and precision, not honesty. The first-edition test drew from 46 graticule-placed sheets,
not the 218 now live. Pass marks are applied to point estimates of shares whose exact intervals are wide (4 of 27 over
600 m has an upper bound near one in three). The height-fit null shows there is terrain signal, not that the offset is
right, by the authors' own record, yet the paper treats it as an accept gate. The paper's own selling point, counted
wrong accepts with bounds, is mostly absent from its results. One reader made every click, with gross repeat errors of
1.8-7.3 km seen. The 1:25,000 test confirms "closer", but "within about 25 m" carries the causal claim without an
interval. Major revision: narrow the claims to the frames tested, add the bounds, and run one fresh first-edition test.

---

## Strengths *

### S1: Rules really were committed before the data
For each blind test the rule file states marks, seed, replacement and scoring, and the git order matches the claim:
the 2nd-edition rule and draw (23:27, 5 Dec) and accepted marks (23:42) precede the frozen points (86aed503, 6 Dec
00:56), which were recorded as "stopped at 27" before any miss was computed; the 1st-edition rule (19:17) precedes its
draw (19:19) and result (19:59); the 1:25k rule (ef53d5b1, 16:30) precedes its result (343ca811). This is real
pre-registration, rare in map-accuracy work.
**Evidence Anchor**: `dataset: docs/research/blind-test-561.md — "Written before score was first run; no miss on these points had been computed or shown"`

### S2: The click page cannot show the placement
Today's imagery opens 0.8-2.0 km off in a random direction, new for every point, with no outline or miss shown. That
removes the main anchoring path in check-point work and makes the reader's clicks a fair witness of where the
placement is wrong.
**Evidence Anchor**: `text: §4 Step 5 "opens 0.8-2.0 km off in a random direction so the page cannot show the placement"`

### S3: Left sheets are reported both ways, up to the abstract
Both 1:100k verdicts are given with the left sheets counted as failures, and the abstract says both would then fail.
Few accuracy papers state their conditional coverage this plainly.
**Evidence Anchor**: `table: Table 4 — "Over 600 m if the left count as bad: 12 of 35 / 10 of 28, would fail"`

### S4: Out-of-sample prediction, not refitting
The shift is fixed on one edition (feature clicks on the 2nd) and tested blind on the 1st and on a second series; the
fitted shifts (+509/-11, +505/-16) are reported but not used. This is the right logic for showing a shared datum error
rather than fitting it away.
**Evidence Anchor**: `table: Table 5 — "Shift fitted on these points +505 E, -16 N m; predicted +480, -26"`

### S5: Failures are kept, exploratory work is labelled
Table 6 lists eight failed or withdrawn checks, including one that passed two point tests and then broke the joins.
S4 and S5 of the supplement are labelled exploratory and S5 is called "a lead for a fresh test, not a result".
**Evidence Anchor**: `table: Table 6 — eight rows of failed or withdrawn checks`

### S6: Every number has a rerun path
The claim ledger grades each number (A = rerun byte-identical, B = recorded), with the command that produces it.
Planted wrong items on yes/no pages, and the rule that a page whose plants were accepted is not evidence (applied
against the authors' own interest to the 1:25k survey-key sitting), add a check on the person as well as the machine.
**Evidence Anchor**: `dataset: claim-ledger.md — "Rerun check, 7 Dec: every A command below was run; all outputs came back byte-identical"`

---

## Weaknesses *

### W1: The first-edition blind test covers 46 sheets, not the first edition as live
**Problem**: The 1st-edition blind test drew 20 sheets from 46 eligible ones: sheets placed by printed grade lines whose
fit passed a 30 m bar. The 152 sheets later placed from corner kilometre values, the 7 odd frames and the others now
live (218 of 220) were never in the frame. Table 4 and the abstract present 190 m as the first edition's figure. The
earlier first-edition ground check, to which §4 refers ("tested for it rather than assumed"), tested the old placement
and is not reported: it passed on 18 of 20 closer, but the p90 did not improve (995 to 1,015 m) and counting left
sheets as not closer gives 18 of 25 (72%), under its mark.
**Evidence Anchor**: `dataset: docs/research/grid-test-325.md §Draw and grid-test-325/draw.json — "eligible": 46; place-61-325.md: "graticule (49) or corner km (152)"`
**Why it matters**: The sampling frame defines what a random-sample result speaks for. The corner-km sheets were placed
by a different reading route (AI reads checked by the lattice) and were never drawn; the result cannot be carried to
them by randomisation, only by argument.
**Suggestion**: (a) State the frame in Table 4 and the abstract ("46 graticule-placed sheets"). (b) Report the
first-edition ground check in Table 4 or §5.3, with its p90 and left-sheet line. (c) Best: one fresh blind test drawn
from all 218 live first-edition sheets (or stratified: graticule / corner km / odd frames), same page and marks,
rule first.
**Severity**: Major
**Confidence**: 5 — core expertise: sampling frames for accuracy audits

### W2: Left sheets are informative, and the "findable" condition also works inside sheets
**Problem**: About a quarter of drawn sheets were left (8 of 35; 8 of 28), and they are not random: four sea, four
remote hill sheets on the first edition, while the four worst scored 2nd-edition sheets are air-photo sheets of remote
ground. The authors' rule file notes that "a sheet where nothing can be found may also be a badly placed one". Within a
sheet the reader chooses which feature to click in each quarter, so points also lean toward well-drawn, easy features.
The edge check of left sheets tests joins, not the ground, as the draft rightly says.
**Evidence Anchor**: `text: Abstract "both would fail if the quarter of sheets without findable features counted as bad"`
**Why it matters**: The 201 m and 190 m are estimates for "sheets and points a reader can match", a population that is
likely better placed than the series as a whole. The direction of the bias is known (downward); its size is not.
**Suggestion**: Report a worst-case median alongside the median: with the left sheets set to the top, the median of 35
is the 18th-smallest of the 27 scored sheet errors, and of 28 it lies between the 14th and 15th of the 20 scored (my
arithmetic on ranks; the values are in `score.txt` / `score.json`). Word every headline figure as "on sheets with
findable features". For the next test, fix before the draw a scoring route for left sheets (coast points, or a
height-fit offset as the reading), and a rule for point choice inside a quarter (e.g., nearest listed feature to a
random location) so the reader does not pick the easy ones.
**Severity**: Major
**Confidence**: 5 — core expertise: missing data in check-point designs

### W3: Pass marks are set on point estimates, and the samples are too small to bound the shares
**Problem**: Parts 2 and 3 of each test compare a sample share with a mark (≤ 20% over 600 m; ≥ 80% or 75% closer).
With these sample sizes the exact 95% intervals are wide (my arithmetic, Clopper-Pearson): 4 of 27 over 600 m, 4% to
34%; 2 of 20, 1% to 32%; 10 of 10 closer on the 1:25k, 69% to 100%. So "≤ 20% bad sheets" is not shown; the data are
compatible with a third of sheets over 600 m. No sample size is justified (30, 20, 10). The marks were set from earlier
non-blind points (223 m typical) rather than from a use, so they were sized to be passable. The 1:25k rule has no
interval mark at all; under the 1:100k rule's own mark (upper end ≤ 400 m) its 61-712 m interval would fail.
**Evidence Anchor**: `table: Table 4 — "Sheets over 600 m: 4 of 27 / 2 of 20"; "Pass marks: median ≤ 300 m, upper ≤ 400 m; ≤ 20% over 600 m"`
**Why it matters**: The paper argues that automation should be judged by bounded error on fresh data (its tick-reader
work reports a 95% upper bound of 1.0%). Its own audit reports shares without bounds, which a methods reader will
notice at once.
**Suggestion**: Report an exact interval for every share in Tables 4 and 5 and in Table 6. Say in §4 why the marks are
300 / 400 / 600 m (e.g., tie them to the change-detection use in §1, Barthelme et al.). Note that the 1:25k marks differ
from the 1:100k marks and say what the 1:25k result is under the 1:100k marks. For future tests, size the draw to the
mark: to show "under 20% bad" with a one-sided 95% bound when the true share is about 10%, the sample needs to be several
times larger than 27.
**Severity**: Major
**Confidence**: 5 — core expertise: interval estimation for proportions

### W4: Wrong accepts, the paper's central measure, are barely counted
**Problem**: The abstract opens by saying no current check "counts how often an automatic step accepts a wrong answer",
and §4 says each step's wrong accepts are counted on fresh data. The results give one such count: finder v3 "gave no
wrong answer" on 9 answered sheets. With 0 of 9 the exact one-sided 95% upper bound is 28% per sheet (about 8% per
corner if the 36 corners were independent, which they are not; my arithmetic). The kilometre reads by a model (139 of
140 agree; 140 read) have no error rate, as §7 admits. The height fit's accept has no wrong-accept count, although the
authors' rule file records that 12 accepted sheets have clicks and 9 agree with the terrain within tolerance.
**Evidence Anchor**: `text: Abstract "None of these counts how often an automatic step accepts a wrong answer"`
**Why it matters**: The framing promises a number per step; a reader who looks for it finds coverage and medians.
Without it, the "automated" claim rests on the end-to-end audit alone.
**Suggestion**: Add one table: for each automatic step, items tried, accepted, refused, checked against an independent
answer, wrong among accepted, and the exact upper bound, each on data not used to set the step. Include the height fit
(the 12 clicked sheets, 3 disagreeing, with the tolerance), finder v3, the cell reads (lattice disagreements found /
confirmed by a person), and the 1:25k corner proposals. Where no count exists, write "not measured".
**Severity**: Major
**Confidence**: 4 — core expertise: error bounds for selective prediction; the step data are the authors'

### W5: The 24-displaced-fit null tests "terrain is here", not "the offset is right"
**Problem**: A sheet is accepted if its best correlation beats the same search against the elevation model moved 6, 9
and 12 km. This guards against a sheet with no terrain signal; it does not test whether the peak within ±2 km is at the
correct offset. The rule file says so: "acceptance says 'there is terrain signal', not 'the fit is right'", and the null
passed nearly every sheet, blank-flagged ones included. Nulls over sea or flat ground are skipped and refilled, so the
nominal 1-in-25 chance is approximate. The pooling rule (5cab0ef4, 13:32, 4 Dec) was committed three minutes after a
first terrain-fit result on three design sheets (c40116f6, 13:29) and a day after the feature clicks gave 480 m west,
so the expected answer was known; the rule asks for pooled numbers with and without the design sheets, which the draft
does not give.
**Evidence Anchor**: `text: §6 "The height fit is an automatic check with a null built in"`
**Why it matters**: The second claim leans on the height fit being both automatic and self-checking. It is a strong
witness of the pooled shift (a median over 127 sheets is robust to a few wrong peaks), but not a per-sheet accept gate
with a known false-accept rate.
**Suggestion**: Reword step 3 and §6: the null screens for signal; correctness of per-sheet offsets is checked by
clicks on the overlapping sheets (report 9 of 12 and what "tolerance" was). Report the pooled shift with and without the
three design sheets, as the rule required. State in §4 that the expected direction was known from the feature clicks
before the pool ran; the pooled median is still a fair witness because the search is symmetric, but the reader should
know the order.
**Severity**: Major
**Confidence**: 4 — core expertise: null and permutation tests; adjacent: image matching

### W6: "Shared by every sheet" goes beyond the pool, and the shift used has no interval
**Problem**: The height pool is the 130-131 sheets with relief of 700 m or more (uplands only; deltas, plains and south
Cambodia are not in it). Within it, 23 of 127 accepted sheets lay more than 250 m from the pool median (a south Laos
cluster), and the draft itself reports south Laos sheets 0.5-1.7 km off. The shift actually applied, +514 / -27 m, comes
from 119 sheets under the grid placement and is given without an interval; §5.2 places it in the same sentence as "127
of 131".
**Evidence Anchor**: `text: Abstract "found a shift of about 500 m east shared by every sheet"`
**Why it matters**: "Every sheet" is a universal claim; the data show a median shift with a spread and a known regional
exception. The interval of the shift that is applied is the number a user of the placements needs.
**Suggestion**: Write "shared by most sheets; a cluster in south Laos departs by 0.5-1.7 km". State the pool frame
(upland sheets only) in §4. Give the bootstrap interval for +514 / -27 (119 sheets) and the spread under the grid
(the rule file has 103 to 66 m) in §5.2.
**Severity**: Major
**Confidence**: 5 — core expertise: reporting of pooled estimates

### W7: One reader, with gross repeat errors, and repeatability missing for the main test
**Problem**: The author made every click, had seen the sheets while building the placement, and wrote the rules.
Repeatability was not measured on the 2nd-edition test (the repeats were never reached when the sitting stopped);
on the first edition it is 8 points, median 60 m; on the 1:25k 8 points, median 53 m, with two repeats 1.8 and 4.5 km
from the first click; an earlier test had repeats 3.2 and 7.3 km off. Two of eight repeats being km-scale is a high
gross-error rate. Per point on the 2nd edition the 90th percentile is 1,061 m and on the 1:25k 8 of 30 points are over
500 m, and the paper attributes the far 1:25k sheets to wrong matches after scoring.
**Evidence Anchor**: `text: §4 Step 5 "One reader (the author) made every click."`
**Why it matters**: The "sheets over 600 m" part mixes reader blunders with placement error, in both directions:
reader blunders can fail a good sheet, and a reader who knows the sheets can be drawn to the features they used before.
With a 60 m reader median, a fair share of the 200 m may be the reader. §7 says this; the design does not yet bound it.
**Suggestion**: Have a second reader, with no part in the work, redo a random half of one blind test on the same page,
rule first (agreement measure and mark fixed before). Fix a point-level gross-error rule before the next test (e.g., a
point more than k times the sheet's other points' spread is sent to a second reader, not dropped). Report repeats as
counts over thresholds, not only medians.
**Severity**: Major
**Confidence**: 5 — core expertise: reader reliability in check-point collection

### W8: The witnesses are less independent than "share no input" says
**Problem**: Figure 2 shows "three checks that share no input". The height fit is reader-free. But every click-based
result (feature rounds 1 and 2, the three blind tests, the 1:25k fit) shares one reader, one page design and one imagery
reference (Esri, OSM), and the +480 / -26 used for the first edition and the 1:25k came from the same reader's feature
clicks. The written records are not a third measurement: they explain cause and direction, and the 14-20" window used
to judge them was written after the shift (16.0-16.3") was known. The two records may also not be independent of each
other (the Survey of India reports time-signal results on the French longitude).
**Evidence Anchor**: `figure: Figure 2 caption — "The east shift from three checks that share no input (95% intervals)"`
**Why it matters**: Agreement among witnesses counts only as far as they could have failed separately. A reader or
imagery bias would move all click results together; only the height fit would catch it, and for the 1:25k there is no
height fit.
**Suggestion**: Add a small table: for each witness, its reader, its reference, the sheets it used and what it shares
with the others. Call the records an explanation of part of the shift, not a check of its size. Optionally run the
height fit on the 1:25k sheets as a reader-free witness there.
**Severity**: Major
**Confidence**: 4 — core expertise: validation design; the archival reading is outside my remit

### W9: The 1:25,000 test confirms "closer"; the causal claim rests on an unbounded "within 25 m"
**Problem**: The pre-set pass was B closer than A on 8 or more of 10, and median under B ≤ 150 m. With A at 534 m and a
fixed 480 m east move, B wins on almost any true eastward error of a few hundred metres, so the first part has little
power to tell "the same origin error" from "some eastward error". The match of the fitted +505 / -16 to the predicted
+480 / -26 was not a pass mark, has no interval, and is fitted on 30 points of which 8 are over 500 m. Yet §6 calls the
test "the strongest evidence for the cause" and says the correction "belongs to the triangulation". The corner values
for A came from an AI transcription; the y/n page accepted its one planted value, so values were not checked by the
person (the draft says so).
**Evidence Anchor**: `text: §6 "The 1:25,000 test is the strongest evidence for the cause"`
**Why it matters**: Confirmatory and descriptive results are merged in the strongest sentence of the discussion.
**Suggestion**: Give a bootstrap interval over sheets for the fitted 1:25k shift and compare it with the first-edition
interval; label "within about 25 m" as descriptive. For the next series, fix an equivalence margin before the draw
(e.g., fitted shift within ±100 m of the prediction) so the claim becomes a test. Soften §6 to "consistent with a shared
origin error". State how the transcribed corner values were checked, since the person check failed its plant.
**Severity**: Major
**Confidence**: 5 — core expertise: test power and equivalence testing

### W10: Departures from the rules are in the rule files but not in the paper
**Problem**: On the 2nd edition, the sitting stopped at 27 scored sheets by choice; the rule called for replacing every
left sheet and reserves 6-8 were never shown; the repeat points were never reached; part 3 was amended after the draw
(counted over sheets with an old placement). Part 3 includes two sheets filed 75 km off before (23 of 25 without them).
On the first edition, the pass marks were "implied, not stated" as accepted. Table 4's header says marks were committed
before any click, which is true, but the reader is not told of these changes.
**Evidence Anchor**: `dataset: docs/research/blind-test-561.md §Stopped at 27 — "A departure from the rule"`
**Why it matters**: Each is small and was recorded before scoring, but a pre-registered study must list its departures
in the paper, not only in the repository.
**Suggestion**: Add a "Departures" row or footnote to Tables 4 and 5, one line each, and give part 3 with and without the
two filing-fault sheets.
**Severity**: Minor
**Confidence**: 5 — core expertise: reporting of pre-registered studies

### W11: Interval method and effect sizes
**Problem**: A percentile bootstrap of a median with 10-27 sheets is discrete and can under-cover. "Closer on N of M"
gives a sign but not a size of the improvement. The grid-turn pass rule ("holds 1 and not 0") rewards a wide interval
(0.99-1.78 passes). The three-parameter datum was rejected at 9% against a 10% bar with no interval on the difference.
**Evidence Anchor**: `text: §5.1 "pass if it holds 1 and not 0"`
**Why it matters**: The intervals are the paper's main numbers; a check that does not lean on the bootstrap makes them
safer. A paired size makes "better than before" interpretable.
**Suggestion**: Report distribution-free order-statistic intervals for the medians beside the bootstrap (ranks 8 and 20
of 27, 98% coverage; 6 and 15 of 20, 96%; 2 and 9 of 10, 98%; my arithmetic). Add the median paired improvement per
sheet (old minus new) with an interval. For the turn, say what slope range would have failed, and prefer a margin
(e.g., interval inside 0.8-1.25) in future rules. Give a bootstrap interval for the datum's leave-one-out gain.
**Severity**: Minor
**Confidence**: 5 — core expertise: bootstrap and nonparametric intervals

### W12: Many gates, several retried: give the full register
**Problem**: The work ran many pre-set gates, and some were retried with new versions (corner finders v1-v3 on the
first edition; corrections leading to "option C", which "passes by one sheet"). Table 6 lists eight failures, which is
good, but the reader cannot see the full set of tests run, so cannot judge how many chances each claim had.
**Evidence Anchor**: `table: Table 6 — eight failed or withdrawn checks; no list of all gates run`
**Why it matters**: The gates are mostly descriptive, so a family-wise correction is not needed, but selective framing
across retries is the risk that pre-registration alone does not remove.
**Suggestion**: A supplementary register of every gate run (rule commit, date, data, verdict, whether it was a retry),
including the first-edition ground check, the spread-out hand set and the survey-key sitting. State that each of the
three claims rests on one pre-set test, and name it.
**Severity**: Minor
**Confidence**: 4 — core expertise: multiplicity; the full list is the authors'

### W13: The reference is treated as true
**Problem**: Today's imagery and OSM are the ground; their own position error in Vietnam, Laos and Cambodia is not
given. The draft lists this as a limit.
**Evidence Anchor**: `text: §7 "Today's imagery and OpenStreetMap are treated as true; their error is inside our figures."`
**Why it matters**: Likely small against 200 m, but it is a term in every number and in the shift.
**Suggestion**: Quote a published accuracy for the imagery in the region, or click a handful of points with known
survey coordinates as a sanity check; give the stated horizontal accuracy of GLO-30 for the height fit.
**Severity**: Minor
**Confidence**: 4 — core expertise: reference data in accuracy assessment

---

## Detailed Comments *

### Title & Abstract
- "Automated" is earned for the 2nd edition (310 of 348 sheets with no person on the corners) but not the 1st (mostly
  clicked corners; §5.5 says so). The Journal-Fit seat will weigh the title; from the methods side, the abstract's
  "190 m (20 sheets)" needs its frame (W1), and "every sheet" needs softening (W6).

### Introduction
- The three claims are clear and each maps to a test. Claim 3 "pass, with a stated limit" is fair only if the limit
  includes the frame of the first-edition test (W1) and the share bounds (W3).

### Methodology / Research Design
- Design type: a system with gated steps plus a design-based accuracy audit (simple random sample of sheets, three
  points per sheet, sheet as unit). The right design for the question.
- Sampling: 2nd edition from 310 sheets with no earlier click (good: excludes sheets whose points built the placement);
  1st edition from 46 (W1); 1:25k from 143. Stratifying the next draws by the printed survey source (S5 shows it
  matters) would sharpen both the estimate and the "which sheets need a look" claim.
- Data collection: the hidden-offset page is the best feature of the design (S2). The point-choice rule within a
  quarter is the weak spot (W2).
- Analysis: median of three points per sheet, median over sheets, bootstrap over sheets: sound in principle, resamples
  the right unit. Add the order-statistic check and paired effect (W11).

### Results / Findings
- Table 4 should carry frames, departures, exact intervals for shares, the worst-case median and the first-edition
  ground check (W1-W3, W10).
- §5.2 should give the interval of the applied shift and the with/without-design-sheets pool (W5, W6).
- §5.3: "The figures therefore hold for sheets with findable features" is the right sentence; move it into Table 4.
- §5.4: separate the pre-set verdict from the descriptive shift match (W9).

### Discussion
- "Machines as witnesses" and "Fitting the datum versus testing it" overstate the null (W5) and the 1:25k (W9).
- "Half are within about 2 mm of the ground at map scale" should read "half of the scored sheets with findable
  features".

### Conclusion
- §7 Limits is candid. Add: the first-edition frame, the share bounds, the unknown wrong-accept rate of the height fit.

### References
- Not assessed (Reviewer 2's remit). One consistency point: the ledger cites the Survey of India at pp. 11-14, the
  draft at pp. 10-12, 16.

---

## Questions for Authors *
1. Will you run a blind test drawn from all 218 live first-edition sheets (or the 152 corner-km sheets), and if not, how
   do you argue the 190 m carries to sheets placed by a different reading route?
2. Of the 12 height-accepted sheets with clicks, what tolerance defined "agree", and how far off were the 3 that did
   not? Is that the step-3 wrong-accept rate you would quote?
3. On the 2nd-edition test, when the sitting stopped at 27, could the reader see anything that hinted at the misses
   (e.g., how far the imagery had to be dragged)? If so, the stopping point is not fully blind.
4. On the 1:25k, who transcribed the corner grade values, and how were they checked once the person page accepted the
   planted value?

---

## Minor Issues

### Language / Grammar
- §4 Step 5 says "3 randomly ordered quarters"; the rule says 3 of 4 quarters chosen at random per sheet. Use the
  rule's wording.

### Citation Format
- Survey of India page numbers differ between draft (pp. 10-12, 16) and ledger (pp. 11-14).

### Figures and Tables
- Figure 4: add the left sheets as marks at the top edge so the reader sees them, as Figure 3 does.
- Table 2, step 3 "Refuses or flags when": the fit "does not beat all 24 displaced fits" — add "(fewer where sea or
  flat ground is skipped)".
- Table 5 lacks the 1:100k interval mark; add a line "under the 1:100k marks".

### Layout
- None.

---

## Criterion-Bound Judgements *
Calibration status: `NOT_CALIBRATED`

| Dimension | Criterion source | Judgement | Evidence anchor(s) | Rationale | Uncertainty / scope limit | Decision bearing? |
|---|---|---|---|---|---|---|
| Originality | Card #2 (methods remit only) | NOT_ASSESSED | — | Journal-Fit and Reviewer 2 remit | — | no: outside remit |
| Methodological Rigor | Card #2; methodology_reviewer Steps 2-3 | PARTLY_MEETS | `table: Table 4`; `dataset: grid-test-325/draw.json "eligible": 46` | Pre-registration, random draws and hidden offsets are strong; frame of the 1st-edition test, left sheets and one reader limit what is shown | Reader effect size unknown until a second reader | yes: W1, W2, W7 need a new test or narrower claims |
| Evidence Sufficiency | statistical_reporting_standards §1.3, §4.4 | PARTLY_MEETS | `table: Table 4 — 4 of 27, 2 of 20`; `table: Table 5 — 61-712 m` | Medians have intervals; shares, the applied shift and the 1:25k fitted shift do not; per-step wrong accepts mostly not counted | Bounds computed from printed counts only | yes: W3, W4, W6, W9 |
| Statistical reporting adequacy | statistical_reporting_standards §1.2-1.5, §4.5 | PARTLY_MEETS | `text: §5.1 "pass if it holds 1 and not 0"` | Intervals and seeds given; no exact share intervals, no paired effect, no sample-size reasoning, no departures list | No arithmetic recompute possible beyond counts (no test statistics reported apart from S4) | yes, jointly with Evidence Sufficiency |
| Argument Coherence | Card #2 (claims vs tests) | PARTLY_MEETS | `text: Abstract "shared by every sheet"`; `text: §6 "the strongest evidence for the cause"` | Claims 2 and 3 are worded wider than the tests (null as gate, every sheet, 1:25k causal) | Rewording fixes most of it | yes: W5, W6, W9 |
| Writing Quality | — | NOT_ASSESSED | — | Not my remit; plain English suits the content | — | no |
| Literature Integration | — | NOT_ASSESSED | — | Reviewer 2 | — | no |
| Significance & Impact | — | NOT_ASSESSED | — | Reviewer 3 / Journal-Fit | — | no |
| Reproducibility | methodology_reviewer Step 6 | MEETS | `dataset: claim-ledger.md — A rows rerun byte-identical` | Ledger with commands, seeds, rule commits; code commit still [PENDING] and the 1:25k work is on a local branch | Public release not yet made | no, provided the commit is public at submission |
| Confirmatory vs exploratory labelling | Card #2 | PARTLY_MEETS | `text: §5.4 "within about 25 m of the one predicted from the other"` | S4, S5 and the far-sheet notes are labelled; the 1:25k shift match and the S4 "margin note says which sheets to look at" are used as findings | — | yes, via W9 |

Recommendation rationale: the unresolved decision-bearing items are the first-edition frame (W1, needs a test or a
narrower claim), the missing bounds on shares and per-step wrong accepts (W3, W4, reporting), the reading of the null
and the 1:25k (W5, W9, rewording plus one interval), and the single reader (W7, needs a second reader on a subset or a
firmer limit). All are repairable; none undoes the core result that a shared eastward shift of about 500 m exists and
that correcting it lowers the error on randomly drawn sheets with findable features. Strengths in design do not offset
these: they are reporting and scope gaps on the paper's own central measure.
