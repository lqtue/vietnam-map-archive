# Peer Review Report

## Manuscript Information
- **Title**: External evidence finds, blind tests measure: positional error in the georeferenced Indochina 1:100,000 series
- **Manuscript ID**: draft 9.2 (`docs/paper-placement/draft.md`, last commit 33bc4a4e)
- **Review Date**: 2026-12-12
- **Review Round**: Round 4 review

---

## Reviewer Information

### Reviewer Role
Journal-Fit Reviewer (EIC seat)

### Reviewer Identity
Associate editor, *Cartography and Geographic Information Science* (CaGIS), handling automated georeferencing and map-series processing.

### Review Focus
Fit to CaGIS; novelty against the related work; whether title, abstract and the three contributions match what is shown; structure and length; and whether the material added after the blind tests (§5.1 witnesses, §5.5 no-operator rerun, §6 routing checks, §7 frame checks) belongs in this paper.

---

## Overall Assessment

### Recommendation
- [ ] Accept
- [ ] Minor Revision
- [x] **Major Revision** — the core paper is sound and fits CaGIS; the revision is about scope, length and making the new material either reproducible or gone.
- [ ] Reject

### Confidence Score
4 — automated georeferencing and evaluation are my core area; datum history of the SGI is adjacent.

### Summary Assessment
The paper georeferences both editions of the SGI 1:100,000 map of Indochina from printed coordinates, finds 11 catalogue errors and a ~500 m westward offset with external evidence, traces most of the offset to the survey's own records, and then measures the remaining error with blind tests on random sheets under rules fixed in advance (median ~200 m on both editions). This is a good CaGIS paper in waiting. The question ("what evidence can show that a placed series is wrong?") is general, the field mostly reports residuals or agreement with official outlines (Table 1), and the paper is unusually honest: it prints the "would fail" rows, the failed repeat test and nine failed checks. The archival result (SGI 1931 kept a known 12.72" origin error) is a genuine finding for the series. The weaknesses are editorial, not fatal. The paper is about 8,600 words of main text plus a 330-word abstract, and its last round grew sideways: §5.1, §5.5, §6 and §7 now report routing checks and an automatic rerun done after the blind tests, partly on other series, and the files behind several of these numbers are git-ignored and absent from the commit that §9 cites. The 1:25,000 test is billed in the abstract and contribution 3 more strongly than its rule allows. I recommend major revision: cut to the evaluation story, move or drop the development material, and tighten the claims around the 1:25,000 test and the first-edition sample.

---

## Strengths

### S1: The paper asks a general question that CaGIS readers share
The introduction states a problem that holds for any series placed from its own coordinates: "If the survey's origin was wrong, every sheet carries the same offset, and the residuals do not change. If the catalogue assigns a sheet to the wrong grid cell, the sheet fits that cell equally well." This links directly to CaGIS's recent automated georeferencing papers (Burt et al. 2020; Vaienti et al. 2025b) and to the residual-only practice documented by Liu and Yang (2026). The fit to the journal is good.
**Evidence Anchor**: `text: §1 para 4 ("Residuals cannot answer this question...")`

### S2: Evaluation design is the real novelty, and Table 1 shows it
Table 1 and S7 compare eight studies on what they report, whether they abstain, whether thresholds were fixed in advance and whether any independent check on random sheets exists. Only this paper has the last column. The novelty claim in §2 is hedged and tied to documented searches ("it may miss work that they did not reach"). This is the right way to make a novelty claim.
**Evidence Anchor**: `table: Table 1 (§2) and Supplement S7`

### S3: The datum finding is sourced, not fitted
§3 quotes the SGI's own 1931 statement that the Mirador longitude "devrait subir une correction la reportant vers l'Est de 0 seconde de temps 848, soit 400 mètres environ" and that the survey kept the old value, and a second, independent account (Survey of India 1948). The paper then contrasts this with fitting datum parameters until sheets agree (Gede et al. 2022). Readers of a historical-cartography journal will value this more than another fitted shift.
**Evidence Anchor**: `text: §3 "The survey's own account" and "A second account"`

### S4: Negative results are reported, not hidden
Table 4 prints "12 of 35: **would fail**" and "10 of 28: **would fail**"; §7 reports the failed repeat test; S8 lists nine failed or withdrawn checks; §6 explains the withdrawn per-sheet offsets with Figure 6. This candour is rare and makes the main numbers credible.
**Evidence Anchor**: `table: Table 4 rows "Over 600 m if unscorable sheets count as failures" and "Repeatability of the operator"`

### S5: Numbers trace to files
I checked five groups of numbers against the ledger's sources and all matched (see "Numbers verified" below). The ledger's per-number provenance is a model for the field.
**Evidence Anchor**: `dataset: claim-ledger.md rows for 2nd-edition blind test, 1st-edition grid test, 1:25k test, no-operator rerun, planted catalogue errors`

---

## Weaknesses

### W1: Material added after the blind tests rests on files the cited commit does not hold
**Problem**: §9 gives the code and records as commit 3cb0d704. Several numbers added in draft 9.2 come from later or untracked files. `docs/research/automatic-rerun-561.md` (the §5.5 rerun: "14 of 348 moved by more than 50 m ... by a median of 142 m") was committed later (bcf35025). `work/indochine-100k/plant-test6-561.json` (§5.1 "97% of 1,308 plants"; §7 "flagged in 69% of cases ... 8%") and `work/indochine-100k/automatic-rerun-561.json` are git-ignored (`.gitignore:71: work/indochine-100k/*.json`). `work/benchmark/flag-l7014.json` (§7 "95% upper bound 7.6%") is untracked. A reader following §9 cannot reproduce these numbers.
**Evidence Anchor**: `text: §9 "Code, rules and records: https://github.com/lqtue/vietnam-map-archive/tree/3cb0d704"`
**Why it matters**: The paper's whole argument is that a claim must rest on a check others can repeat. Numbers that cannot be found at the cited commit undercut that argument, and a CaGIS data-availability check would catch it.
**Suggestion**: Either drop these numbers (see W2) or commit the rule and result files and update §9 to the new commit. Do not cite git-ignored JSON as evidence.
**Severity**: Major
**Confidence**: 5 — checked with `git cat-file`, `git ls-files` and `git check-ignore` on the worktree.

### W2: The post-blind-test development work dilutes the paper and belongs in a follow-up
**Problem**: The paper's unit of claim is "a placed series, tested blind". Draft 9.2 adds a second story about making the pipeline need less of a person: automatic catalogue witnesses "tuned on these sheets" (§5.1: "Both witnesses were tuned on these sheets and have not been tested on a new series"), routing checks tested on planted slips and on "38 sheets of a US Army 1:50,000 series" (§7), a no-operator rerun (§5.5), and a pointer to both in §6 ("The later checks that route sheets to the operator were tested in the same way"). None of these changed a published position or a verdict. The US Army series appears nowhere else in the paper. The witnesses report in-sample recall (7 of 7 on the sheets they were tuned on).
**Evidence Anchor**: `text: §7 "Uneven automation" ("On 38 sheets of a US Army 1:50,000 series with published corner coordinates...")`
**Why it matters**: It adds ~350 words, a third series and a set of in-sample numbers to a paper already at the length limit, and it blurs the contribution list: none of the three contributions is about routing. A reviewer will ask why a paper about the SGI datum reports frame checks on a US series.
**Suggestion**: Keep one result from this round: the §5.5 no-operator rerun on the same 27 blind sheets, cut to three sentences, because it answers a question the paper raises ("what did the operator's time buy?") on the paper's own blind sample. Move the catalogue witnesses, the planted slip tests and the L7014 frame checks to a separate benchmark paper or to one sentence of future work. Remove the last sentence of §6 "Abstention requires validation".
**Severity**: Major
**Confidence**: 4 — editorial judgement on scope.

### W3: The 1:25,000 test is billed more strongly than its rule allows
**Problem**: The abstract gives "reduced the median error of a second series ... from 534 to 77 m", and contribution 3 says "The same correction also improves a second series that was not used to estimate it. This result is consistent with a common origin error." But §5.4 itself concedes the rule was weak: "B is A moved by 480 m, so B is closer than A whenever a sheet's error has an eastward component above about 240 m", and "It set no limit on the upper end of the interval". The interval is 61-712 m (bootstrap) or 50-927 m (distribution-free), and 3 of 10 sheets stay over 600 m. The more telling number is the fitted offset, 505 m east against 480 m predicted, which has no interval.
**Evidence Anchor**: `text: §5.4 para 4 ("The series meets both criteria, but this rule was weaker...")`
**Why it matters**: The 1:25,000 result is the only out-of-series support for the origin-error reading, and the contribution list leans on it. A sceptical reader will see that a "closer on 10 of 10" test was nearly guaranteed once version A sat ~500 m off.
**Suggestion**: In the abstract and contribution 3, lead with the fitted offset (505 m east vs 480 m predicted) and give it a bootstrap interval over sheets; report 534 → 77 m as secondary, with the 3 of 10 over 600 m. Drop "improves" from contribution 3 in favour of "agrees in direction and size".
**Severity**: Major
**Confidence**: 4 — the arithmetic is in the paper.

### W4: Too long, and the Limitations section is longer than the Discussion
**Problem**: Main text (§1-§8) is about 8,600 words; abstract 328 words; six tables and six figures. §5 alone is ~3,000 words. §7 Limitations (1,282 words) is longer than §6 Discussion (1,181) and holds several post hoc analyses that read as results (origin-pattern models, "One candidate for the north trend", "Frame geometry" rebuilt versions that "are not published").
**Evidence Anchor**: `text: §7 "Frame geometry" ("These rebuilt versions are not published, and the figures in this paper do not refer to them.")`
**Why it matters**: CaGIS full articles have a word limit (check the current instructions; I expect it near 8,000 words including references). The density hides the central result.
**Suggestion**: Target ~7,000 words. Cut or move to the supplement, in order: (1) §7 "Uneven automation" second half and §5.1 catalogue witnesses (W2), ~300 words; (2) §6 "More than one operator" to two sentences (segmentation and volunteers are off topic), ~150; (3) §5.3 "An earlier first-edition test" to the supplement, ~90; (4) §7 "Frame geometry" and "One candidate for the north trend" to S6, one sentence each in place, ~200; (5) §5.1 "Comparison with MapEdge" to one sentence, ~70; (6) §6 "Sample size" and "Use of the corrected maps" merged, ~100; (7) abstract to ≤250 words (drop the 1:25k interval detail and the time sentence, or the 87-96% sentence).
**Severity**: Major
**Confidence**: 4 — word counts measured; journal limit not verified here (no web access).

### W5: "About 200 m on both editions" generalises from the best-fitting fifth of the first edition
**Problem**: Contribution 3 says "The median error is close to 200 m on both editions", and the conclusion says "about 200 m at the median on both editions". The first-edition sample came from "the 46 sheets whose printed grade lines fit within 30 m" of 219 (§4, step 5). The abstract and the conclusion's limits paragraph disclose this; the contribution list does not.
**Evidence Anchor**: `text: §1 contribution 3 ("The median error is close to 200 m on both editions.")`
**Why it matters**: A reader of the contributions alone will take 190 m as an edition-wide figure.
**Suggestion**: Add "on the 46 best-fitting first-edition sheets" to contribution 3 and to the first sentence of the conclusion's result.
**Severity**: Minor
**Confidence**: 5 — direct reading.

### W6: Contribution 1 is the weakest novelty claim
**Problem**: Reading printed coordinates or sheet numbers to place sheets is established (Heitzler et al. 2018; Gede et al. 2022, both cited). What is new is the use of the regular lattice to catch catalogue errors. As written, "Printed coordinates identify the sheet and expose errors in the catalogue" reads as a method claim.
**Evidence Anchor**: `text: §1 contribution 1`
**Why it matters**: Reviewers in this area will push on novelty first; the strongest claims are 2 and 3.
**Suggestion**: Reframe contribution 1 as a finding ("11 catalogue errors of 37.5-78 km that residuals cannot reveal, found by checking each sheet against one printed lattice") or fold it into contribution 2 as the first kind of external evidence. Consider reordering so the blind-test protocol is contribution 1.
**Severity**: Minor
**Confidence**: 4 — knowledge of the georeferencing literature.

### W7: First-edition catalogue errors are counted in two ways
**Problem**: §5.1 says "The kilometre values at the corners of 140 first-edition sheets gave the expected cell on 139. The remaining sheet had a cataloguing error." Table 3 lists four first-edition sheets with catalogue errors (two exchanged halves, Kralanh (W), Pnom Koulen (E)).
**Evidence Anchor**: `table: Table 3 vs §5.1 "Grid cells"`
**Why it matters**: A reader cannot reconcile 1 with 4.
**Suggestion**: Say where the other three were found (outside the 140, or by another check).
**Severity**: Minor
**Confidence**: 4

---

## Detailed Comments

### Title & Abstract
- The title is accurate. "External evidence finds, blind tests measure" is a slogan; CaGIS titles are usually descriptive. Consider "Positional error in the georeferenced Indochina 1:100,000 series: external evidence and blind tests".
- The abstract is honest (it states the would-fail result) but long (328 words) and dense with numbers. Keep: question, method in one line, 11 catalogue errors, ~500 m offset and its sourced share, 201 / 190 m with the first-edition sample caveat, the unscorable caveat. Move the 1:25k interval and the human-time line to the body or shorten them.
- The abstract quotes 87-96% from a post hoc gravity-model estimate. "Estimated afterwards" is there; keep it.

### Introduction
- Clear question and motivation (Barthelme et al. 2025 is a good "why it matters").
- Contribution list: see W3, W5, W6.

### Related Work
- Good coverage for a CaGIS reader; Table 1 earns its space. The "Abstention and planted errors" paragraph reaches into crowdsourcing and VLM literature; fine at its current length, do not grow it.
- The self-citation Lê (2026) is an unpublished manuscript on GitHub `main`; give a stable version (commit or DOI).

### Method
- Table 2 and the five steps read well. The disclosure of which steps abstained and which the operator did is clear.
- "The acceptance criteria were set after we had seen the error on earlier, non-blind points (223 m on 35 second-edition sheets)." Good that this is stated; it should also appear in Table 4's caption.

### Results
- §5.1 has grown into three topics (corners, grid, catalogue witnesses). Trim per W2/W4.
- §5.2-5.3 are the paper's core and are well done.
- §5.5: the human-time table fits a paper about semi-automated workflows; keep it. The no-operator rerun is useful (same 27 blind sheets, nothing refitted); keep it short and make its files reproducible (W1).

### Discussion
- "Can a placed map check itself?" is the best paragraph in the paper; consider moving its first three sentences into the abstract.
- "More than one operator" drifts to block segmentation and volunteer georeferencing; cut to the one testable proposal (a second operator repeats one blind test).
- "Implications for archives" is suitable for CaGIS's applied readership; keep.

### Limitations
- Honest but long; several items are results of post hoc analyses (W4).

### Conclusion
- Short and good. Qualify the first-edition figure (W5).

### References
- Cheng et al. (2026) has a stray space before the final period. Trachet et al. (2026) cites an institutional record; give a DOI if one exists.

---

## Numbers verified

| Claim in draft | Source opened | Result |
|---|---|---|
| 2nd edition: 201 m (123-304), 4 of 27 over 600 m, 25 of 27 closer, 8 unscorable (Table 4) | `work/indochine-100k/blind-561/score.txt` | matches |
| 1st edition: 190 m (135-260), 2 of 20 over 600 m, 20 of 20 closer, 562 m unshifted, 8 of 28 left, repeat 60 m (Table 4) | `work/indochine-100k/grid-test-325/score.json` | matches |
| 1:25k: A 534 m, B 77 m, 10 of 10 closer, fitted 505 E / 16 S; over 600 m 712, 927, 1,216 (Table 5) | `work/indochine-25k/score.json` | matches |
| No-operator rerun: 201 m (123-304), 4 over 600 m; 14 of 348 moved >50 m, median 142 m; three at 0.8-1.2 km (§5.5) | `work/indochine-100k/automatic-rerun-561.json` | matches (git-ignored; W1) |
| Planted catalogue errors 97% of 1,308; slips 30 px 69%, 15 px 8% (§5.1, §7) | `work/indochine-100k/plant-test6-561.json` (1,272 / 1,308 = 0.972; 0.687; 0.076) | matches (git-ignored; W1) |

---

## Questions for Authors

1. If the routing checks (§5.1 witnesses, §7 frame checks) leave this paper, does any claim in §6 or §8 depend on them? If not, will you move them to a separate benchmark paper?
2. What is the bootstrap interval on the 1:25,000 fitted offset (505 m east), and does it include 480 m? That number, not "10 of 10 closer", is the test of a common origin.
3. Will the public repository at a new commit (or a Zenodo DOI) contain every rule and result file the ledger cites, including the files now git-ignored under `work/indochine-100k/*.json`?

---

## Minor Issues

### Language / Grammar
- §3 "the correction equals 12.72" of arc, or 367-386 m across the map area": say why it varies (cos latitude).
- §4 step 5: "On the second edition the window followed the placement under test. On the first edition and the 1:25,000 series it followed the uncorrected placement." Say in one clause why they differ.

### Citation Format
- Lê (2026): stable version needed. Cheng et al. (2026): stray space.

### Figures and Tables
- Table 4 caption: add that the criteria were set after seeing 223 m on 35 non-blind sheets.
- Table 1 is labelled "one study per route" but has four rows plus this paper; fine, but say S7 has the other four.

### Layout
- Section 7 has eight bold-headed paragraphs; group into "measurement", "sample", "cause of offset" and "geometry".

---

## Criterion-Bound Judgements

Calibration status: `NOT_CALIBRATED`

| Dimension | Criterion source | Judgement | Evidence anchor(s) | Rationale | Uncertainty / scope limit | Decision bearing? |
|---|---|---|---|---|---|---|
| Originality | quality_rubrics | MEETS | Table 1; §2 last para | Blind random-sheet test with fixed criteria and sourced datum offset are new for map series | Searches may miss work | No |
| Methodological Rigor | quality_rubrics | NOT_ASSESSED | — | Methodology seat's remit | — | — |
| Evidence Sufficiency | quality_rubrics | PARTLY_MEETS | §5.4; §9 | 1:25k test weak (W3); new numbers not reproducible at cited commit (W1) | — | Yes, repairable |
| Argument Coherence | quality_rubrics | PARTLY_MEETS | §5.1, §5.5, §7 | Post-blind development material pulls off the main line (W2) | — | Yes, repairable |
| Writing Quality | quality_rubrics | MEETS | whole draft | Plain, precise; too long (W4) | — | No |
| Literature Integration | quality_rubrics | MEETS | §2, Table 1, S7 | Good fit to CaGIS lineage | — | No |
| Significance & Impact | quality_rubrics | MEETS | §1, §6 "Implications for archives" | Practice transferable to other series | Tested on one survey only | No |

The recommendation is major revision because W1-W4 each need real rewriting or file work, but none threatens the core result (two editions, ~500 m sourced offset, ~200 m blind median). All are repairable within one round.
