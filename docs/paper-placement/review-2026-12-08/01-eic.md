# Peer Review Report

## Manuscript Information
- **Title**: Automated georeferencing of the Indochina 1:100,000 map series using printed coordinates and blind checks
- **Manuscript ID**: draft 4.1 (8 Dec 2026), pre-submission
- **Review Date**: 2026-12-08
- **Review Round**: Round 1 (simulated panel, full mode)

---

## Reviewer Information

### Reviewer Role
Journal-Fit Reviewer (EIC seat)

### Reviewer Identity
CaGIS associate editor who handles computational historical-cartography submissions from Time Machine labs (Venice, Paris, Amsterdam, Jerusalem). Reads the paper against Vaienti, di Lenardo and Kaplan (2025, CaGIS), Heitzler et al. (2018) and the USGS collection.

### Review Focus
Is wrong-accept counting plus a blind random audit new against Vaienti 2025, Heitzler 2018 and USGS? Is "automated" earned? One paper or several? Would a DHLAB reader cite it? I do not judge the statistics in depth; that is Reviewer 1's job.

---

## Overall Assessment

### Recommendation
- [ ] Accept
- [ ] Minor Revision
- [x] **Major Revision**
- [ ] Reject

### Confidence Score
4: mostly within my remit (journal fit, positioning against the DHLAB/CaGIS georeferencing line). I read the Vaienti et al. 2025 PDF to check the comparison. I did not rerun any number.

### Calibration Status
`NOT_CALIBRATED`

### Summary Assessment
The paper places both editions of the SGI 1:100,000 map of Indochina (580 catalogue rows) with a five-step pipeline. Each step may refuse, and each test has a rule committed before its data. Reading the printed cell exposes 11 filing faults of 37.5-78 km. A height fit, accepted only where it beats 24 displaced fits (127 of 131 sheets), finds a shared shift of about 16" east. Clicked features and two period sources confirm the shift; the sources trace two-thirds to four-fifths of it to a known and deliberately kept origin error. Blind random tests give a median sheet error of about 200 m on each edition, and the shift transfers to the 1:25,000 of Tonkin.

For CaGIS the paper is a good fit and unusually honest: it reports eight failed checks, a verdict that flips if the left sheets count as bad, and a claim ledger. Its best contribution is the design, not the number: an independent automatic witness with a decoy null, plus a random blind audit, finds an error that residual-based checks cannot see. A DHLAB reader would cite that, along with the SGI datum finding.

The main weakness is the frame. The abstract and title promise to count how often automatic steps accept wrong answers. The results deliver that count for only one finder (9 answered sheets), with no bound. The model that read the kilometre values, and the height fit, have no wrong-accept rate. Two more problems: the code and data are not yet deposited, and the 1:25,000 test is called "the strongest evidence for the cause" on 10 sheets, 3 of which are over 600 m. All three can be fixed without new fieldwork. Hence major revision, not reject.

---

## Strengths

### S1: An independent witness that finds an error the placement cannot see
The height fit shares no input with the placement and is accepted only against 24 displaced fits. It found a shift on every sheet, which residuals at the fit's own points would never show. This makes Jongepier et al.'s planimetric-geodetic split operational at series scale. It is the most transferable idea in the paper, and CaGIS readers working on any series with an unknown datum can reuse it.
**Evidence Anchor**: `text: §5.2 "127 of 131 hilly second-edition sheets beat all 24 displaced fits"`

### S2: Testing on random sheets under rules set first, with a hidden-offset page
Sheets are drawn with a committed seed. The comparison imagery opens 0.8-2.0 km off so the page cannot leak the placement, and pass marks were fixed before any click. Table 1 makes a fair case that none of the compared works runs an independent random check. That case directly answers Vaienti et al. 2025, where the 100-keypoint threshold was chosen on the evaluation maps.
**Evidence Anchor**: `table: Table 4 — "Pass marks were committed before any point was clicked"`

### S3: A historical finding with a sourced cause
The SGI 1931 account and the Survey of India report agree on cause, direction and the decision to keep the error. They explain 11.25-12.72" of the measured 16.0-16.3". Few automatic-georeferencing papers reach a documented historical cause. This one gives the paper a second readership, historians of colonial surveying.
**Evidence Anchor**: `text: §3 "la longitude du Mirador devrait subir une correction la reportant vers l'Est de 0 seconde de temps 848"`

### S4: Failures reported as results
Table 6 lists eight failed or withdrawn checks. The withdrawn per-sheet shift (Figure 6) passed two point tests but tore the joins. That is a useful lesson for any lab that corrects sheets one at a time, and CaGIS rarely sees it written down.
**Evidence Anchor**: `figure: Figure 6 — own height shift tears the Haute-Sé Kong (W) / Lao-Bao (W) join by 1.26-1.35 km`

### S5: Every number traced to a rerun command
The claim ledger grades each number (A rerun, B recorded, C checked against a publication, D arithmetic). Its 7 Dec rerun returned byte-identical outputs. This meets reproducibility standards above the CaGIS norm, once the code is deposited (see W3).
**Evidence Anchor**: `dataset: claim-ledger.md — "every A command below was run; all outputs came back byte-identical to the committed files"`

---

## Weaknesses

### W1: The headline gap (counting wrong accepts) is only partly filled
**Problem**: The abstract and §1 set up the paper as the answer to a missing number: how often an automatic step accepts a wrong answer. The results give that number for one component only. The first-edition corner finder answered 9 of 15 sheets with no wrong answer, and no upper bound is given. The second-edition finder failed its bar and was used behind a shape check, whose own miss rate is not measured. The model that read the kilometre values "has no measured error rate of its own" (§7). The height fit's 127 accepts carry no wrong-accept estimate. The wrong-accept count the paper does cite (0 of 299, bound 1.0%) comes from a different, unpublished study (Lê 2026b).
**Evidence Anchor**: `text: Abstract "None of these counts how often an automatic step accepts a wrong answer"`
**Why it matters**: A CaGIS reader will hold the paper to its own opening sentence. As written, the paper delivers something else, and arguably better: an independent witness and a random end-to-end audit. The promised per-step wrong-accept bounds are not there.
**Suggestion**: Pick one of two routes. (a) Reframe the abstract and §1 around what the paper measures: end-to-end error on random sheets, plus a witness that shares no input. Keep wrong-accept counting as the design principle, demonstrated in the tick-reader paper. (b) Add a short table that gives each automatic step's wrong accepts with a one-sided 95% upper bound where data exist (finder v3: 0 wrong of the corners answered; lattice check of the km reads: 139 of 140, with the one disagreement a filing fault). Mark the steps with no measure as "not measured". Route (b) costs little and keeps the current frame honest. I prefer (b), plus a softer first sentence.
**Severity**: Major
**Confidence**: 4 (core remit: structural coherence and over-promise)

### W2: The 1:25,000 test is asked to carry more than ten sheets can bear
**Problem**: §6 calls the 1:25,000 result "the strongest evidence for the cause" and a prediction for any SGI series. The test passed its pre-set rule (closer on 10 of 10; median 77 m). But its interval is 61-712 m, and Figure 4 shows 3 of 10 sheets over 600 m. That share would fail the 20% mark used for the 1:100,000 (Table 4), and Table 5 does not report it. The shift fitted on these points (+505 E) includes the three far sheets, which were judged wrong matches only after scoring. No source states that the 1:25,000 rests on the same triangulation (§3; the ledger marks that "not claimed").
**Evidence Anchor**: `text: §6 "The 1:25,000 test is the strongest evidence for the cause"`
**Why it matters**: The cause claim is the paper's most citable historical result. It is better supported by the two written sources than by ten sheets clicked by one reader. Overreach here invites a reviewer to discount a sound finding.
**Suggestion**: Call the 1:25,000 test "consistent with" the origin cause and "a test the cause survived". Add the over-600 m count and the interval to Table 5 and the abstract sentence. Also report the fitted shift without the three far sheets, labelled exploratory. Move "strongest evidence" to the written records, which share no input with any click.
**Severity**: Major
**Confidence**: 4 (journal-fit judgement of claim strength; detailed statistics left to Reviewer 1)

### W3: Code and data not yet deposited; some rerun inputs are untracked
**Problem**: §4 and §8 rest the paper's credibility on every number being rerunnable. The repository commit is still [PENDING]. The placements exist only as live annotations on the project site, with no versioned, citable deposit. The claim ledger shows that several A-graded commands read per-sheet records that are untracked in the main checkout, and the 1:25,000 work sits on a local, unpushed branch.
**Evidence Anchor**: `text: §4 "here they matter only as the reason every number can be rerun"`
**Why it matters**: CaGIS asks for a data availability statement. DHLAB practice is a citable dataset (JOHD-style). A reader cannot rerun a ledger whose inputs are not public, and a live site can change after publication.
**Suggestion**: Before submission, deposit a frozen snapshot with a DOI (Zenodo): code, rule files with their commit dates, per-sheet records, blind-click files and the placed annotations as IIIF/Georeference Annotations. Cite it in §8. Consider the JOHD companion data paper the field card suggests.
**Severity**: Major
**Confidence**: 5 (venue policy and reproducibility norm)

### W4: "Automated" in the title overstates the first edition and the 1:25,000
**Problem**: The second edition is largely automatic (310 of 348 sheets with no person on the corners). The first edition was placed mostly from clicked corners. The 1:25,000 corners were proposed by an AI agent and answered yes or no by the author, because both frame finders failed. The paper says this openly in §5.5 and §7, but the title and abstract do not.
**Evidence Anchor**: `text: §5.5 "On the first edition, placed before a finder passed, most corners were clicked"`
**Why it matters**: A CaGIS referee will test the title against §5.5 first. The mismatch costs goodwill that the paper's honesty elsewhere has earned.
**Suggestion**: Retitle to the contribution, for example "Placing the Indochina 1:100,000 map series from its print, with an independent height check and blind random tests". Alternatively, keep "automated" and add one abstract sentence giving the automatic share per edition.
**Severity**: Minor
**Confidence**: 4 (title/abstract fit)

### W5: Table 1 marks "fresh threshold: yes" for steps whose gates failed or were set after a result
**Problem**: Table 1's row for this paper claims abstention at steps 1-3 with fresh thresholds. But the second-edition finder failed its pre-set bar and was used anyway, behind a shape check. The join rule in step 4 was added after a correction failed (§4). Both facts are in the text; the table compresses them away.
**Evidence Anchor**: `table: Table 1 — row "This paper", column "Fresh threshold" = "yes"`
**Why it matters**: Table 1 is the paper's positioning device against Vaienti et al. 2025, whose row says "no (set on the test maps)". The comparison must hold up cell by cell, or the DHLAB authors (likely referees) will find the asymmetry.
**Suggestion**: Change the cell to "yes, except the 2nd-edition finder (failed, used behind a shape check)". Add a footnote that the join look was added after a failure.
**Severity**: Minor
**Confidence**: 4

### W6: The Vaienti et al. 2025 comparison is ambiguous and slightly one-sided
**Problem**: §6 says "the 86 new maps it accepted were not checked". Vaienti et al. evaluated on 86 maps and then accepted 86 of 113 new maps; the two 86s are different sets, and the sentence blurs them. Their 27 rejected maps were examined for the cause of failure. The text also does not say that their maps (heterogeneous Jerusalem city maps) print no coordinates, so the printed-cell route was not open to them.
**Evidence Anchor**: `text: §6 "the 86 new maps it accepted were not checked"`
**Why it matters**: This paper will likely be read, and perhaps refereed, by those authors. A precise, fair contrast strengthens the point that the threshold was fitted on the evaluation set.
**Suggestion**: Write "accepted 86 of 113 new maps, which were not checked against independent points". Add half a sentence noting that their maps print no coordinates, so content matching was their only route. Then make the narrower point: a threshold chosen on the test maps cannot be tested on them.
**Severity**: Minor
**Confidence**: 5 (checked against the Vaienti et al. 2025 PDF: abstract and the text after Fig. 17)

### W7: Missing DHLAB and distortion-analysis literature
**Problem**: §2 cites the DHLAB line only through Vaienti et al. 2025 CaGIS. It omits the same group's work on local planimetric distortion in historical maps of Jerusalem. That work bears directly on the planimetric-geodetic split (§1, §6) and on the south Laos sheets that "sit 0.5-1.7 km off within the sheet" (§7). It also omits the standard distortion-analysis reference and a survey of archive-scale extraction from topographic series.
**Evidence Anchor**: `absence: §2 Related work — expected the DHLAB distortion-pattern paper and classic distortion analysis; checked §1, §2, §6, References`
**Why it matters**: The DHLAB readership will notice. Citing these also sharpens the claim: distortion analysis measures the within-map error, and this paper adds a check of the shared, between-map error.
**Suggestion**: Consider (all checked on Crossref, 8 Dec; OpenAlex quota was exhausted):
- Vaienti, B., di Lenardo, I., Kaplan, F. (2025). Segmentation and clustering of local planimetric distortion patterns in historical maps of Jerusalem. *ISPRS IJGI*. https://doi.org/10.3390/ijgi14030132
- Jenny, B., Hurni, L. (2011). Studying cartographic heritage: analysis and visualization of geometric distortions. *Computers & Graphics*. https://doi.org/10.1016/j.cag.2011.01.005
- Uhl, J. H., Duan, W. (2020). Automating information extraction from large historical topographic map archives: new opportunities and challenges. *Handbook of Big Geospatial Data*. https://doi.org/10.1007/978-3-030-55462-0_20
- For check-point design, the FGDC NSSDA standard (FGDC-STD-007.3-1998), unverified here.
**Severity**: Minor
**Confidence**: 4 (references verified to exist; their fit judged from titles and known content)

### W8: The pass verdicts hide their condition in the table
**Problem**: Table 4 says "Verdict: pass" for both editions. Two rows below, it says each test "would fail" if the left sheets count as bad. The prose gets this right ("The figures therefore hold for sheets with findable features"). The table and §1 claim 3 ("pass, with a stated limit") put the condition second.
**Evidence Anchor**: `table: Table 4 — "Verdict" row "pass" vs "Over 600 m if the left count as bad" row "would fail"`
**Why it matters**: Readers lift verdicts from tables. Since about a quarter of drawn sheets were left, the honest headline is conditional.
**Suggestion**: Change the row to "pass on scored sheets; fail if left sheets count as bad". Say the same in the claim-3 bullet.
**Severity**: Minor
**Confidence**: 4

### W9: A key comparator is described from its code, and two sources from abstracts only
**Problem**: Wu et al. (2026, IJGIS) appear in Table 1 and §2 as judged "from their code release, not the paper". Cheng et al. 2026 and Gong et al. 2026 are cited from abstracts, with "(abstract read)" left in the reference list.
**Evidence Anchor**: `text: §2 "read from their code release, not the paper"`
**Why it matters**: Wu et al. is the most recent automated-georeferencing paper in a sister journal. Describing its evaluation from code risks a wrong cell in Table 1, and reference-list notes like "(abstract read)" are not acceptable in CaGIS.
**Suggestion**: Read Wu et al. in full and correct their row if needed. Either read Cheng and Gong or cut them; the selective-prediction point stands on Geifman and El-Yaniv and on Angelopoulos et al.
**Severity**: Minor
**Confidence**: 4

### W10: The Survey of India citation does not agree with itself
**Problem**: §3 cites the "report for 1947 (Part III, pp. 10-12, 16)". The references give the year as 1948 with pp. 10-12, 16. The claim ledger cites "ch. II §4, pp. 11-14" and says the page numbers still need checking against the page image. This source carries the 11.25" figure and the "need increasing by 11″" quote.
**Evidence Anchor**: `text: §3 "report for 1947 (Part III, pp. 10-12, 16)"`
**Why it matters**: It is one of the two sources behind the cause claim. A historian referee will check it.
**Suggestion**: Settle pages and year against the page image, make the text, reference list, Figure 2 caption and ledger agree, and give a library or archive locator.
**Severity**: Minor
**Confidence**: 5

---

## Detailed Comments

### Title & Abstract
- The title promises automation, and the abstract promises wrong-accept counts. The strongest content is an independent witness, a random blind audit and a sourced datum error. Align the frame with that (W1, W4).
- The abstract is clear and number-dense, and it states the left-sheet condition, which is good. Add the 1:25,000 interval or its far-sheet count (W2).

### Introduction
- The Barthelme et al. (2025) opening, where placement error limits the change one can claim, is a strong motivation for CaGIS readers.
- The three numbered claims are clear. Claim 3's "with a stated limit" should name the limit (W8).

### Literature Review
- Table 1 is the right device. Its fairness matters more than its coverage (W5, W6). Add the DHLAB distortion work (W7).
- The point that no historical series was tested on randomly drawn points with pre-set marks appears well founded for the works listed. Keep it phrased as "we found no", as it is now.

### Methodology
- Left to Reviewer 1. From the journal-fit side, one reader (the author) made every click and saw the sheets while building the placement. §7 states this. A second reader on one blind test would turn the limit into a number and is the cheapest large gain in credibility.

### Results
- Results follow the claims in order. §5.5 ("how much was automatic") is the section a CaGIS reader most needs, and it is honest. Move its numbers forward into the abstract (W4).
- Figures are clean and readable. Figure 4 carries the 1:25,000 over-600 m count that the text omits (W2).

### Discussion
- "What the usual checks would have shown" and "Machines as witnesses" are the transferable parts. A short closing paragraph would help: what a Time Machine lab can reuse without printed coordinates (decoy-null acceptance, hidden-offset blind page, planted items), and what needs a printed grid. That would widen the readership beyond Indochina.
- "Fitting the datum versus testing it" is fair to Gede et al. 2022.

### Conclusion
- There is no conclusion section; §7 Limits ends the paper. CaGIS papers usually close with a short conclusion. Three or four sentences restating the two transferable findings would do.

### One paper or several?
- One paper. The series placement, the witness and the datum cause belong together: the datum finding is the proof that the witness works. The pipeline software is rightly deferred to a separate paper. The tick-reader study (Lê 2026b) should be posted before this one, since §2 leans on its bound.

### Journal fit
- In scope for CaGIS: automated georeferencing, accuracy assessment and historical geodesy, with direct dialogue with Burt et al. 2019 and Vaienti et al. 2025 (both CaGIS). At ~5,800 words plus a supplement, the length is reasonable. ISPRS IJGI is the fallback if CaGIS finds it too case-bound. The plain style suits the journal.

### References
- 31 references, with a sound mix of geodesy, georeferencing and selective prediction. Remove the reading notes ("abstract read") from entries. Cite the unpublished Lê 2026b by a stable deposit, not a GitHub blob URL.

---

## Questions for Authors

1. For each automatic step (finder, km reader, height fit), how many accepted outputs were checked against independent truth, how many were wrong, and what is the one-sided 95% upper bound? If a step has no such count, will the paper say so in the abstract?
2. What is the 1:25,000 fitted shift and median when the three sheets judged wrong matches after scoring are set aside (labelled exploratory)? Does the cause claim still lean on this test once the interval (61-712 m) is stated?
3. Can a second reader, who has not seen the placement, repeat one blind test (for example the 20 first-edition sheets) before submission?
4. Will the placements be deposited as versioned Georeference Annotations with a DOI, so that the paper's numbers can be checked after the live site changes?

---

## Minor Issues

### Language / Grammar
- §5.5: the sentence beginning "The 38 flagged second-edition sheets took 187 answers..." runs long; split it.
- §2: "Machine learning's answer is selective prediction" — the line exceeds the paragraph width in the source; reflow it.

### Citation Format
- The reference list is not in alphabetical order: Wu et al. sits between Heitzler and Janata; Trachet sits before Meijers.
- The draft header (lines 3-7: internal paths, "Not for posting", [CHECK]/[PENDING] legend) and the internal path `work/placement/` in §4 must go before submission.

### Figures and Tables
- Figure files do not match figure numbers (Figure 2 = `fig3.png`, Figure 3 = `fig2.png`, Figure 5 = `figflow.png`). Rename them to avoid production errors.
- Figure 2: the top metres axis is "at 16° N", but the 1:25,000 point is at 20.5°N. Note that on the plot, not only in the caption.
- Figure 5 is cited in §5.5 but placed after Figure 4's discussion; check its order of first mention.
- Table 5: add the over-600 m count (3 of 10) shown in Figure 4.

### Layout
- Add a short Conclusion section after §7, or merge Limits into the Discussion and close with a conclusion.

---

## Criterion-Bound Judgements

Calibration status: `NOT_CALIBRATED`

| Dimension | Criterion source | Judgement | Evidence anchor(s) | Rationale | Uncertainty / scope limit | Decision bearing? |
|---|---|---|---|---|---|---|
| Originality | Card #1: new against Vaienti 2025, Heitzler 2018, USGS? | MEETS | `table: Table 1`; `text: §5.2 "127 of 131 hilly second-edition sheets beat all 24 displaced fits"` | Witness with decoy null plus random blind audit is not in the compared works; the datum cause is new | Literature search is the author's; I checked only Vaienti 2025 | yes: carries the case for CaGIS |
| Methodological Rigor | Card #1 (overview only; Reviewer 1 owns it) | PARTLY_MEETS | `table: Table 4`; `text: §7 one reader` | Pre-set rules and seeded draws are strong; one reader and the left sheets limit it | Not assessed in depth | yes, via W2/W8 |
| Evidence Sufficiency | Card #1: is "automated" earned; are claims supported | PARTLY_MEETS | W1, W2 anchors | Per-step wrong-accept counts are largely missing; the 1:25,000 is stretched | — | yes (W1, W2) |
| Argument Coherence | Title → abstract → claims → results | PARTLY_MEETS | W1, W4 anchors | The frame promises more than §5 counts; the rest is tight | — | yes (W1) |
| Writing Quality | Venue norm; author's plain style | MEETS | `text: §5.1 "Reading the print exposed 11 sheets filed under the wrong cell"` | Plain, exact and short; housekeeping left in the draft | — | no |
| Literature Integration | DHLAB / CaGIS readership | PARTLY_MEETS | W7 anchor | Good breadth; DHLAB distortion work and classic distortion analysis missing | References verified via Crossref only | no (repairable) |
| Significance & Impact | Would a DHLAB reader cite it? | MEETS | `text: §6 "the case for judging automation by its wrong accepts on independent data"` | Yes, for the witness design and the blind audit; transferability could be stated more plainly | Regional series may narrow uptake | yes |

**Recommendation rationale.** Major revision. The decision-bearing gaps are W1 (the frame promises per-step wrong-accept counts the results do not give), W2 (the cause claim leans on a ten-sheet test with a 61-712 m interval) and W3 (no deposited code or data for a paper whose case is reproducibility). Each can be fixed without new fieldwork, by reframing, adding a table and depositing a snapshot. A second reader on one blind test is optional but the most valuable addition. The core contributions are original, in scope and well evidenced: the independent witness, the random blind audit, the filing faults and the sourced datum error. Reject is not warranted.
