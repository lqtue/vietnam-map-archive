# Peer Review Report

## Manuscript Information
- **Title**: External evidence finds, blind tests measure: positional error in the georeferenced Indochina 1:100,000 series
- **Manuscript ID**: draft 9.2 (`docs/paper-placement/draft.md`)
- **Review Date**: 12 December 2026
- **Review Round**: Round 4 (mock panel; this seat saw no earlier round and no other seat)

---

## Reviewer Information

### Reviewer Role
Peer Reviewer 3 (Perspective)

### Reviewer Identity
A researcher in human computation and selective prediction (abstention, risk and coverage, the cost of human review), who also uses placed historical maps from archives in digital-humanities work.

### Review Focus
How the paper measures human effort and what that effort bought (§5.5, especially "What the operator's time bought"); how abstention and routing to the operator are validated (§5.1, §6 "Abstention requires validation", §7 "Uneven automation"); whether the advice to archives (§6, §8) follows from the evidence; and what an archive user needs from the published error record.

Sources read: `draft.md` in full; `supplement.md` S3-S8; `claim-ledger.md` (rows on human time, plants, reruns, flaggers); `docs/research/automatic-rerun-561.md` and `automatic-rerun-325.md`; `work/placement/PLAN-100k.md` (flagger runs 1-6 and the planted-fault tests). No web, no earlier review folders.

---

## Overall Assessment

### Recommendation
- [ ] Accept
- [ ] Minor Revision
- [x] **Major Revision**
- [ ] Reject

Most of the fixes are rewording plus numbers the author already has. One small new test (about 20 minutes of blind points) would turn the main claim of §5.5 from an assumption into a result.

### Confidence Score
4. Selective prediction, human review cost and quality control with gold items are my core field. Geodesy and the datum argument are outside my seat, and I do not judge them.

Confidence is an uncertainty/scope disclosure only; it never changes consensus counts, severity, decision bearing, or arbitration.

### Calibration Status
`NOT_CALIBRATED`

### Criterion-Bound Judgements
| Dimension / criterion | Criterion source | Judgement | Evidence anchors | Rationale | Uncertainty or scope limit | Decision bearing? |
|---|---|---|---|---|---|---|
| Human effort measured honestly | seat brief (§5.5) | MEETS | `table: Table 6`; `text: §5.5 "These figures are estimates and probably too low."` | Logged answer times, a pause cap, timer share stated, exclusions stated | 51 first-edition sheets have no time record | no |
| What the effort bought is shown | seat brief (§5.5 new paragraph) | PARTLY_MEETS | `text: §5.5 "The operator's time therefore bought coverage and the repair of rare large errors"` | Coverage is shown; "repair" assumes the operator was right on sheets no test saw | W1 | yes: the paragraph's conclusion |
| Abstention and routing validated | seat brief (§5.1, §6, §7) | PARTLY_MEETS | `text: §7 "a corner moved by 30 px ... was flagged in 69% of cases, and one moved by 15 px in 8%"` | Recall at the scale of the median error is low; the paper says so in §7 but §6 reads stronger | W3 | partly |
| Advice to archives follows from evidence | seat brief (§6, §8) | PARTLY_MEETS | `text: §8 "this is a small cost for a published estimate of error"` | True for the median, not for the tail share; planted-error advice rests on thin data | W2, W4 | yes |
| Error record usable by an archive user | seat brief | PARTLY_MEETS | `text: §6 "a new first-edition sheet one below 311 m with a probability of 86%"` | Statement reaches beyond the 46 sheets sampled | W5 | yes |
| Links to selective-prediction and human-computation work | seat brief | PARTLY_MEETS | `text: §2 "(Geifman and El-Yaniv 2017; Angelopoulos et al. 2025)"` | Core risk-control papers cited; reject-option, learning-to-defer, automation-bias and rare-target work missing | W8 | no |

Do not total, weight, average, or mechanically map these judgements to the recommendation.

### Summary Assessment
The paper places both editions of the French 1:100,000 map of Indochina, finds a common offset of about 500 m with relief matching and explains most of it from survey records, and then measures the remaining error with blind tests on random sheets (about 200 m median). From my seat, the paper is unusually careful about human work. It logs answer time, states that the log is probably low, reports verdicts with unscorable sheets counted as failures, and, new in this draft, reruns the second edition with no operator under a rule written first. Few georeferencing papers try to say what the human was for; this one does, and that is its most useful contribution to people who run archives.

The weak points are in what the paper concludes from that work. The new paragraph says the operator's time "bought ... the repair of rare large errors", but the blind sample held none of the 14 sheets the operator changed, so whether the operator or the detector was right on those sheets is untested. The advice to plant errors rests on a few plants and one page that failed and was used anyway. The closing claim that a published error estimate is "a small cost" holds for the median but not for the share of bad sheets, which §6 says needs about 240 sheets. The first-edition probability statement in §6 reaches beyond the 46 best-fitting sheets that were sampled. Each of these can be fixed in the text, with one small optional test. Hence major revision, with the core result intact.

---

## Strengths

### S1: The no-operator rerun, with its rule written first
§5.5 asks the right counterfactual: what if no person had touched the second edition? The rule (`automatic-rerun-561.md`, commit e6efa20c) was fixed before scoring and even predicted that the blind test would see only one changed sheet. This is the ablation that human-in-the-loop papers usually skip.
**Evidence Anchor**: `text: §5.5 "We repeated the second edition without the operator."`

### S2: Verdicts reported at full coverage, not only on what could be scored
The blind test is itself a selective measurement: a sheet with a large error is harder to score. The paper reports the median and the over-600 m share with unscorable sheets counted as failures, and says plainly that both editions "would fail". In selective-prediction terms this is reporting risk at full coverage beside risk on the accepted set, which is what a reader needs.
**Evidence Anchor**: `table: Table 4, rows "Unscorable sheets" and "Over 600 m if unscorable sheets count as failures"`

### S3: Abstention framed as a trade between coverage and wrong accepts
The MapEdge comparison reports both sides: MapEdge accepted 10 of 20 sheets with no wrong corner; the paper's detector answered on all 20 and accepted one wrong corner. The §6 critique of Vaienti et al. (threshold set on the evaluation maps; accepted error not reported) is fair and well put.
**Evidence Anchor**: `text: §5.1 "accepted 10 of the 20 sheets. None of the 40 measured corners on those sheets was more than 12 px wrong"`

### S4: Human time measured from logs, with its gaps stated
Table 6 splits 468 minutes into correcting, checking positions and checking readers, states the 120 s pause cap, says that only 193 minutes come from page timers, and lists what is excluded. Per-item medians (1-2 s for yes or no, 9 s per blind point) are the numbers a project planner can use.
**Evidence Anchor**: `text: §5.5 "Page timers recorded only 193 of the 468 minutes; the rest was inferred from the gaps between answers."`

### S5: Storage that lets one fix re-place everything
Keeping the scans unchanged and storing each placement as an annotation means an edition-wide correction is a change of control points, and earlier versions stay. For an archive this is what makes a published error record maintainable.
**Evidence Anchor**: `text: §4 "A correction of a whole edition is therefore a change to the control points, not a new set of rasters."`

### S6: Failures kept in view
Supplement S8 lists nine checks that failed or were withdrawn, and §6 explains the withdrawn per-sheet offsets with a figure. Reporting the failed edge check is what justifies the manual edge inspection in step 4.
**Evidence Anchor**: `table: Supplement Table S8`

---

## Weaknesses

### W1: "Repair of rare large errors" is assumed, not measured
**Problem**: The paragraph concludes that the operator's time "bought coverage and the repair of rare large errors". The rerun shows that the operator's corners moved 14 of 348 sheets by more than 50 m, three by 0.8-1.2 km. It does not show which version is right on those sheets. The rerun's own rule says so: "Measure 2 sizes what the hand corners changed but does not say which version is right." None of the 14 was in the blind sample, so the blind test cannot tell. The paper states the cause ("the detector took the wrong line") as fact. That is likely, but it is untested on the ground. Two more points from the first-edition rerun are left out of §5.5: (a) its rule notes that the finder "was tuned on 1st-edition sheets, possibly including some of these 20", so the 142 against 146 m comparison may favour the finder; (b) the automatic relief offset did as well as the operator's feature offset (186 against 190 m), which says the operator's feature rounds were not needed for the first-edition correction either.
**Evidence Anchor**: `text: §5.5 "The operator's time therefore bought coverage and the repair of rare large errors, not a lower typical error."`
**Why it matters**: This is the paper's only direct answer to "what is the human for?", and it is the line an archive manager will quote. As written, it turns an observed difference into a claimed improvement.
**Suggestion**: Either (a) reword to "changed 14 sheets by more than 50 m; on three, the detector visibly took the wrong line", or, better, (b) run a small blind test on the 14 changed sheets (three points each, same page, both versions scored; about 20 minutes at the paper's own 9 s per point plus search time) with a rule written first. Add the tuning caveat and the B-shift result for the first edition.
**Severity**: Major
**Confidence**: 4 (core expertise: human-in-the-loop ablations)

### W2: The planted-error advice rests on few plants, and one failed page was used
**Problem**: §6 tells archives that "Pages for human checks should contain planted errors". The evidence the paper gives for plants is thin. The only operator plant results I can find are: 5 of 5 corner plants rejected and 1 of 1 value plant accepted (1:25,000 corner page, used anyway, §7 departure 3); 2 of 2 plants accepted on a survey-key page where the operator answered yes to all 16 items (S8); 4 of 4 altered km digits caught; one plant refused on a field page. No pooled plant-catch rate is given across the 52 sessions, though the design (§4) puts plants in every yes-or-no page. The plants are also used only as a page-level gate, with "about one item in ten", so a page with two plants that both pass says little about the miss rate on real errors. Real errors are rarer than one in ten (14 of 348 is 4%), and in visual search a rare target is missed more often than a common one (the prevalence effect), so plant catch rates likely overstate real catch rates. The median yes-or-no answer took 1.4 s with plants, which is fast for a verification task. The step that guards against the failure of Figure 6, the manual edge inspection, has no plants and no miss rate.
**Evidence Anchor**: `text: §4 "Pages that ask for a yes or no contain planted errors, about one item in ten, and the browser does not receive the key."`
**Why it matters**: Plants are one of the four practices the paper recommends. A reader cannot tell from the paper whether they worked here, beyond catching one bad page.
**Suggestion**: Report all plants in one table: page type, items, plants, plants caught, and whether the page was used. Give a pooled catch rate with an exact interval. State that plant catch rates at 10% prevalence may not carry to rarer real errors. Say that the edge inspection is unchecked, or add plants to it. Soften the advice to "plants detect a careless page; they do not measure the miss rate on real errors unless they are many".
**Severity**: Major
**Confidence**: 4 (core expertise: gold questions and quality control in crowdsourcing)

### W3: Routing to the operator is weak at the scale of the reported error, and §6 reads stronger than §7
**Problem**: §6 says the checks that route sheets to the operator "were tested in the same way" as MapEdge. They were not quite. MapEdge was tested on blind corner measurements for wrong accepts. The routing checks were tested on planted catalogue errors, on 16 bad 1:25,000 frames (recall) and on 38 good US Army frames (false flags: "flagged none (95% upper bound 7.6%)" is a bound on false flags, not on misses, and a reader may take it the other way). §7 then gives the result that matters most for a user: a corner moved by 15 px, about 128 m on the second edition, is flagged in 8% of cases; 30 px, about 250 m, in 69%. Corner errors of the size of the median ground error therefore pass the routing almost always. The checks used in production (the shape check that sent 38 sheets) differ from the later flagger runs that were tested, and those were tuned with the labels in view (PLAN-100k runs 2-5). The "harm" set they were scored against is defined by the operator's answers, so it inherits W1.
**Evidence Anchor**: `text: §6 "The later checks that route sheets to the operator were tested in the same way"`
**Why it matters**: The paper's fair critique of Vaienti et al. should apply equally to its own routing. §6 also tells archives that automatic steps "should be able to abstain", yet the paper's own evidence is that abstention and routing bought coverage and changed a few sheets, not a lower typical error.
**Suggestion**: In §6, replace "in the same way" with what was measured: recall on planted misfiles 97%, recall on bad 1:25,000 frames 16 of 16, false flags 0 of 38 on US Army frames, recall on corner slips 8% at 15 px and 69% at 30 px. Say that the production shape check was not tested before use. Present the three configurations (no operator; automatic plus routing; full operator) as a small risk-coverage table: sheets placed, blind median, sheets over 600 m, operator minutes. That table is the paper's real contribution to selective prediction and would make the abstention advice concrete.
**Severity**: Major
**Confidence**: 4 (core expertise: selective prediction and risk-coverage evaluation)

### W4: "A small cost for a published estimate of error" holds for the median only
**Problem**: The conclusion says each blind test took under an hour and calls this "a small cost". §6 shows that the over-600 m share, the number that tells a user how often a sheet is badly wrong, is poorly bounded at 20-30 sheets and needs "about 240 sheets, most of the 310 eligible sheets". At the paper's own rate (51 minutes for 35 drawn sheets, about 1.5 minutes each, with about a quarter unscorable), bounding the tail would take roughly 300 draws and 7-8 hours: as long as the whole operator effort in Table 6.
**Evidence Anchor**: `text: §8 "For a series of several hundred sheets, this is a small cost for a published estimate of error."`
**Why it matters**: Archives will plan from this sentence. The cheap part of the estimate is the median; the part a user most needs, the rate of badly placed sheets, costs as much as the placement.
**Suggestion**: Split the claim: "Under an hour bounds the median; bounding the share of bad sheets to within a few points would take roughly as long as placing the series." Consider a stratified sample (for example by the margin's survey note, S5), which could bound the tail more cheaply where it lives.
**Severity**: Major
**Confidence**: 4 (core expertise: sample size for proportions and annotation budgets)

### W5: The first-edition probability statement reaches beyond the sampled sheets
**Problem**: §6 gives a user a simple bound: "a new first-edition sheet one below 311 m with a probability of 86%". The first-edition sample came from the 46 sheets whose grade lines fit within 30 m, out of 219 published. The statement holds for a new sheet from those 46, not for a new first-edition sheet. The second-edition statement has a similar, smaller limit (310 eligible sheets; unscorable sheets excluded; §7 says they are not missing at random).
**Evidence Anchor**: `text: §6 "a new first-edition sheet one below 311 m with a probability of 86%"`
**Why it matters**: This is the one sentence written for a user who opens one sheet. For about 173 first-edition sheets the paper has no direct current estimate (the earlier test used the previous placement).
**Suggestion**: Write "a new sheet from the 46 tested" and say how many first-edition sheets fall outside any test under the current placement. Both statements should also say "among sheets with identifiable features".
**Severity**: Major
**Confidence**: 5 (core expertise: what a prediction statement covers)

### W6: The error record an archive user needs is not specified
**Problem**: §6 says the result "should then be published with the map" and that the annotation "could carry this record", but does not say what the record holds. From a user's side, the useful fields per sheet are: how it was placed (automatic corners or the operator's; corrected cell or not); whether it was flagged and why; whether it is inside a tested population; its blind error if sampled; and the margin's survey note, which S5 suggests predicts large errors (ground survey median 217 m, none over 321 m; mosaics median 1,380 m, post hoc). The known bad sheets (southern Laos, Kompong Som) have warnings drafted but not published.
**Evidence Anchor**: `text: §6 "The annotation that places each sheet could carry this record. Our own archive does not yet show it."`
**Why it matters**: The paper's case for blind tests is that users need an error for sheets nobody checked. A series-level median does not help someone choosing between two sheets; per-sheet provenance does.
**Suggestion**: Add a short list or table of per-sheet fields, tied to an existing standard (ISO 19157 positional-accuracy elements, or the quality-metadata idea of Favretto 2012, already cited). Publish the warnings for known bad sheets before the preprint, or say they are not published.
**Severity**: Minor
**Confidence**: 4 (practical: DH user of archive maps)

### W7: Time is split by task, not by what it bought; set-up cost is absent
**Problem**: Table 6 groups minutes by task type. The §5.5 paragraph then talks about outcomes (coverage, repairs). The two do not meet. The blind tests and feature rounds bought the error estimate, the paper's main product; the 38 flagged second-edition sheets bought 14 changes; the first-edition corners bought coverage, but "the corner measurements of 51 first-edition sheets have no time record", so the outcome the paper credits to the operator is the one with the least recorded time. "Checking the automatic readers" also includes work for another paper. The abstract's "0.8 minutes per sheet" excludes rules, code and supervision of the AI assistant, which for an archive adopting the method is probably the larger cost; no order of magnitude is given.
**Evidence Anchor**: `text: §5.5 "The total excludes the writing of rules and code, the supervision of the AI assistant, the interpretation of results and the cost of computation."`
**Why it matters**: Archives decide on cost per outcome. The headline figure is precise but covers the cheapest part.
**Suggestion**: Add a column to Table 6 or a sentence: minutes per outcome (per blind sheet scored, per flagged sheet resolved, per sheet placed by hand). Remove or separate the Lê (2026) minutes. Give a rough set-up figure (calendar days, sessions or commits) and say it was done with an AI coding assistant.
**Severity**: Minor
**Confidence**: 4 (core expertise: annotation cost accounting)

### W8: Missing links to selective prediction and human-automation work
**Problem**: The paper cites Geifman and El-Yaniv (2017) and Angelopoulos et al. (2025) for abstention, and Hettiachchi et al. (2021) for gold questions. Its design also touches: the reject option and risk-coverage trade-off (Chow 1970; El-Yaniv and Wiener 2010); learning to defer to a human (Madras, Pitassi and Zemel 2018; Mozannar and Sontag 2020), which is exactly the detector-plus-operator split; human-AI complementarity (Bansal et al. 2021); automation bias when a person approves machine proposals (Parasuraman and Manzey 2010), relevant to the 1:25,000 page where an AI agent proposed corners and to the all-yes survey-key page; the prevalence effect in visual search (Wolfe, Horowitz and Kenner 2005) and planted test items in baggage screening, relevant to W2; and programmatic gold (Oleson et al. 2011).
**Evidence Anchor**: `absence: §2 "Abstention and planted errors" — expected reject-option, learning-to-defer, automation-bias and rare-target references; checked §2, §6, §7 and the reference list`
**Why it matters**: A CaGIS reader from outside GIScience will look for these, and they sharpen W2 and W3. I cite these from memory without a web check; the author should verify each before use.
**Suggestion**: Add two or three of these where they do work (prevalence effect in the plant discussion; learning to defer in §2; automation bias in §7), not as a list.
**Severity**: Minor
**Confidence**: 4 (core expertise; citations unverified in this review)

### W9: The same person corrected, built the first-edition offset and tested
**Problem**: §6 recommends that "the person who corrects a sheet should not also test it", but here the author did all three. §7 notes this for the first edition. From the human-computation side, this also affects W1: the operator judged which corners were right on the 38 flagged sheets, and the "harm" labels for the routing checks come from those judgements.
**Evidence Anchor**: `text: §7 "The author made every measurement and had seen the sheets during georeferencing."`
**Why it matters**: Already disclosed; I list it because it links W1 and W3 and because the paper's own small test ("a second operator repeats one blind test") would also check the operator's corner judgements.
**Suggestion**: Extend the suggested second-operator test to the 14 changed sheets of W1.
**Severity**: Minor
**Confidence**: 3 (applying general standards; other seats may cover this)

---

## Detailed Comments

### Title and Abstract
- The abstract's last sentence gives 0.8 minutes per sheet but not what the time bought. One clause would help: "and a rerun without the operator matched the blind result, so this time bought coverage and a few corrected sheets" (once W1 is settled).

### Method (§4)
- Table 2 is clear on who does what. Add a column for how each abstain or flag rule was validated (blind sample, planted faults, other series, not validated). That makes §6's argument visible in one place.

### Results (§5.1, §5.5)
- §5.1: "Both witnesses were tuned on these sheets and have not been tested on a new series" is the right caveat; keep it next to the 97% figure everywhere it appears.
- §5.5: "about one would be expected in a sample of 27" is a good touch. Add the converse: so the blind test could not have detected the operator's contribution on the second edition by design, which the rerun rule itself predicted.

### Discussion (§6)
- "Our steps are poorly bounded" is honest and the reliance on the final blind test is the right answer. The paragraph before it should not suggest the routing was validated to the same standard as MapEdge (W3).
- "More than one operator" is a good, modest plan. A design note: with two operators, report agreement on plants and on real items separately; agreement on plants is easy.

### Assumption Audit
- **Explicit**: unscorable sheets are reported both ways; imagery and OSM are treated as truth (stated).
- **Implicit**: the operator's corners are correct where they differ from the detector (W1, W3); plant catch at 10% prevalence reflects catch on real errors (W2); a statement about sampled sheets holds for the edition (W5).
- **Paradigmatic**: human time is treated as the scarce input. For an archive, engineering and supervision time are scarcer (W7).

### Cross-Disciplinary Connections
- **Parallel research**: learning to defer and selective classification report coverage and risk together; this paper has the data for such a table (W3).
- **Borrowing**: threat-image projection in baggage screening plants targets at a known low rate to track screener vigilance over time; the plant design here could borrow its rate and its long-run reporting.
- **Methodological**: stratified sampling for the tail share (W4).

### Practical Impact
- **Real-world application**: The four practices are sound and cheap to state. Of the four, blind random testing is the best supported by this paper; abstention and plants are supported only weakly here (W2, W3).
- **Implementation**: The annotation-based storage (S5) is what makes a per-sheet error record feasible; specifying its fields (W6) would make the advice usable.
- **Stakeholders**: Users of single sheets (local historians, land researchers) are the ones most exposed to the long tail; the per-sheet record and published warnings matter most to them.

---

## Severity-ranked list

| Rank | Severity | Finding |
|---|---|---|
| 1 | MAJOR | W1: "repair of rare large errors" untested; first-edition rerun caveats omitted |
| 2 | MAJOR | W2: planted-error advice rests on few plants; no pooled catch rate; prevalence effect; edge inspection unchecked |
| 3 | MAJOR | W3: routing recall is 8% at 15 px; §6 "tested in the same way" overstates; 7.6% is a false-flag bound |
| 4 | MAJOR | W5: first-edition probability statement covers 46 sampled sheets, not the edition |
| 5 | MAJOR | W4: "small cost" holds for the median; bounding the tail costs about as much as placing the series |
| 6 | MINOR | W6: per-sheet error record not specified; warnings unpublished |
| 7 | MINOR | W7: time not tied to outcomes; set-up cost absent; Lê (2026) minutes mixed in |
| 8 | MINOR | W8: missing reject-option, learning-to-defer, automation-bias, prevalence-effect references |
| 9 | MINOR | W9: one person corrected and tested; extend the second-operator test to the changed sheets |

No CRITICAL findings from this seat: the blind-test result and its limits stand.
