# Peer Review Report

## Manuscript Information
- **Title**: Automated georeferencing of the Indochina 1:100,000 map series using printed coordinates and blind checks
- **Manuscript ID**: draft 4.1 (2026-12-08), with `supplement.md` and `claim-ledger.md`
- **Review Date**: 2026-12-08
- **Review Round**: Round 1 (simulated, academic-paper-reviewer full mode)

---

## Reviewer Information

### Reviewer Role *
Peer Reviewer 3 (Perspective)

### Reviewer Identity *
Card #4: Time Machine infrastructure and ML evaluation. I work on selective prediction, annotation quality control,
and on how placements become reusable data (IIIF and Allmaps georeference annotations, 4D city models, linked data,
JOHD-style datasets). I am not a geodesist or a historian of the SGI; I read the datum and map-history parts as an
outsider.

### Review Focus *
Is "each step may refuse, and its wrong accepts are counted" real selective prediction, with thresholds set on one set
and risk measured on another? Do the planted items work as gold questions? How far are the AI-read kilometre values and
the AI corner proposals bounded? What can an archive or a Time Machine node take away and reuse?

---

## Overall Assessment *

### Recommendation *
- [ ] **Accept**
- [ ] **Minor Revision**
- [x] **Major Revision**
- [ ] **Reject**

### Confidence Score *
4. Core expertise in selective prediction, annotation QA and data release; I take the datum and survey history on
trust from the other seats.

Confidence is an uncertainty/scope disclosure only; it never changes consensus counts, severity, decision bearing, or arbitration.

### Calibration Status
`NOT_CALIBRATED`

### Summary Assessment *
The paper places both editions of the SGI 1:100,000 (580 catalogue rows) with a five-step pipeline in which automatic
steps may refuse, people see only refusals and flags on pages with planted wrong items, and the result is tested on
random sheets under rules committed first. It reports 11 filing faults found by reading the print, a shared east
shift of about 500 m found by a height fit with a built-in null, blind medians of 201 m and 190 m, and a clean
transfer of the shift to the 1:25,000 (10 of 10 closer, 534 to 77 m).

From my side the evaluation design is unusually good for this field: rules before data, a hidden-offset click page,
left sheets counted both ways, a table of failed checks, and a separate test series that never touched the
estimate. The weak point is the claim the abstract leads with. Wrong accepts are counted for one step (the
first-edition corner finder, 9 answers) and for the whole pipeline (the blind audits); they are not counted for the
selector actually used on 310 second-edition sheets, nor for the AI reads of kilometre values. The data release is a
live, changing endpoint with no version, licence or per-sheet provenance, which limits reuse by an archive.

All of this can be fixed with tables the author mostly already has, a small blind check of the AI reads, and a
versioned deposit. Major revision.

---

## Strengths *

### S1: A true held-out transfer test
The 1:25,000 test takes the shift estimated on another series and edition and applies it, unchanged, to a randomly
drawn set with a rule committed first. This is the cleanest calibration-versus-test separation in the paper and the
best evidence that the shift is a property of the triangulation, not of the fit.
**Evidence Anchor**: `text: §5.4 "different scale, frame and printing, never used to estimate the shift"`

### S2: An automatic witness with its own null
The height fit is accepted only if it beats 24 displaced copies of the elevation model. That is a per-item
significance gate a machine-learning reader recognises at once, and it shares no input with the placement.
**Evidence Anchor**: `text: Abstract "accepted only where it beat 24 displaced fits (127 of 131 sheets)"`

### S3: A click page that cannot show the answer
Opening today's imagery at a random 0.8-2.0 km offset is a simple, transferable way to stop the reader from seeing the
placement. Other Time Machine audits could copy it as is.
**Evidence Anchor**: `text: §4 Step 5 "opens 0.8-2.0 km off in a random direction so the page cannot show the placement"`

### S4: Gold questions brought into georeferencing
Planting known-wrong items in yes/no pages, and refusing to use a page whose plants were taken, carries a standard
crowdsourcing control into map placement. I know of no georeferencing paper that does this, and the paper cites the
right source (Hettiachchi et al. 2021).
**Evidence Anchor**: `text: §4 People's pages "the page carries planted wrong items (about one in ten, never sent to the browser)"`

### S5: Coverage loss reported, not hidden
Left sheets are counted both ways and both tests are said to fail if left sheets count as bad. This is the honest
form of a risk-coverage report.
**Evidence Anchor**: `table: Table 4, row "Over 600 m if the left count as bad" (12 of 35; 10 of 28: would fail)`

### S6: AI kept out of the ground truth
Model reads are placement inputs, never test labels; every test point was clicked by a person on a blind page. This is
the separation an evaluator needs to trust an AI-assisted pipeline.
**Evidence Anchor**: `text: Use of AI "Model reads of printed values are placement inputs, checked by the lattice, never test labels."`

### S7: Failures tabled
Table 6 lists eight failed or withdrawn checks, including a correction that passed two point tests and tore the joins.
This is the kind of negative result infrastructure teams need and rarely get.
**Evidence Anchor**: `table: Table 6, row "Own height shift per sheet, south Laos" (passed two point tests, broke the joins: withdrawn)`

---

## Weaknesses *

### W1: The lead claim is measured for one step, not for the pipeline
**Problem**: The abstract and §1 frame the contribution as counting how often an automatic step accepts a wrong answer.
In the results, a per-step wrong-accept count on fresh data exists only for the first-edition corner finder v3 (9 of 15
sheets answered, no wrong answer). Step 2 (AI-read cells) has no error rate (§7 says so); step 3 has a per-sheet null
but no count of wrong accepts among the 127 accepted fits; step 4 is a person's look. Table 1 marks this paper "yes"
on abstention and fresh threshold as a whole. A reader from selective prediction will ask for coverage and risk per
step, and will not find it.
**Evidence Anchor**: `text: Abstract "None of these counts how often an automatic step accepts a wrong answer"`
**Why it matters**: Selective prediction means a stated coverage and a bounded error among the accepted items,
estimated on data not used to set the threshold (Geifman and El-Yaniv 2017, which the paper cites). Without a per-step
table the paper shows a pipeline with refusal points judged end to end, which is valuable but is a different claim.
The companion tick paper does make the per-step claim properly (0 of 299, bound 1.0%), so the gap is visible.
**Suggestion**: Add one table, one row per automatic step: items seen; share answered (coverage); wrong accepts on
fresh data and the one-sided 95% upper bound; where the threshold was set (which set) and where it was tested; and
"not measured" where that is the truth. Then align the abstract: "each step may refuse; wrong accepts are bounded for
steps X and Y and for the whole placement by blind audit". With 0 of 9 the bound is wide; say so in plain words.
**Severity**: Major
**Confidence**: 5 — core expertise: selective prediction evaluation

### W2: The selector used on 310 sheets was never tested as a unit
**Problem**: The second-edition finder failed its bar on its worst corner (13.5 px against 12) and was then used
"behind" a shape check. The combination of finder plus shape check is the selector that placed the corners of 310 of
348 sheets with no person, but its wrong-accept rate was not measured; the shape check's threshold and when it was set
are not stated. At about 8.5 m per pixel (ledger), the failing corner is of the order of 100 m on the ground (my
arithmetic), which is half the reported median.
**Evidence Anchor**: `text: §5.1 "It was therefore used only behind the shape check, which sent 38 of 348 sheets to a person"`
**Why it matters**: In selective prediction the deployed selector must be the tested one. A post-hoc composite of a
failed model and a new filter is a new selector, and its risk is unknown until scored. The blind audit covers it only
indirectly (27 sheets, mixed with hand-cornered ones).
**Suggestion**: (a) State when and on what the shape-check threshold was set. (b) Score the composite on the 77
round-2 blind corners already clicked: would the shape check have flagged the sheet with the 13.5 px corner? Label it
exploratory, since the data were seen. (c) Better, draw a fresh random set of 10-15 of the 310 unflagged sheets,
click their corners blind, and report wrong accepts with a bound. (d) In the blind-audit table, split sheets by
machine versus hand corners.
**Severity**: Major
**Confidence**: 4 — core expertise: selective prediction; pixel-to-metre scale taken from the ledger

### W3: The AI reads of kilometre values are bounded only by structure
**Problem**: An AI model read the corner kilometre values of 140 first-edition sheets; the lattice and the catalogue
are the only checks, and the ledger grades the read B (one reader). The lattice catches a misread that breaks the
37.5 x 50 km pattern. It does not catch a read that is wrong but consistent, and the paper itself cites the failure
mode: vision-language models rewrite text toward what the context makes plausible (Cheng et al. 2026). If the model saw
the catalogue cell or neighbours, a fluent wrong read would agree with the catalogue, and claim 1 ("the print catches
the catalogue") would be weakest exactly where it matters.
**Evidence Anchor**: `text: §7 "The model that read the kilometre values has no measured error rate of its own; it is checked only by the lattice."`
**Why it matters**: The paper's own discussion says a model read can flag a field but not replace a person "until its
wrong accepts are bounded". Step 2 uses model reads to place 217 of 220 first-edition cells. The rule the paper sets
for others is not yet met here.
**Suggestion**: (a) State exactly what the model was shown: the crop only, or also the expected cell, catalogue record
or neighbours; keep the prompts and raw outputs as data. (b) Run the tick-paper protocol on a small scale: draw 30-50
corner crops at random, have the author type the values blind before seeing any read, and add a few crops with edited
digits as plants; report wrong accepts with a one-sided bound. (c) Record the model name and date beside each read,
since a model call is not rerunnable byte for byte.
**Severity**: Major
**Confidence**: 5 — core expertise: VLM reading evaluation and annotation QA

### W4: The planted-item rule is stated one way and applied another
**Problem**: §4 says a page whose plants were accepted is not used. On the 1:25,000 corner page a planted wrong value
was accepted and the page was used, with an argument that values come from transcription. The argument may be right,
but the rule as written does not allow it.
**Evidence Anchor**: `text: §4 People's pages "a page whose plants were accepted is not used as evidence"`
**Why it matters**: Gold questions only work if the rule for a failed plant is fixed in advance. An exception granted
after the fact is the same move the paper criticises in Vaienti et al. (threshold set on the test maps).
**Suggestion**: Write the rule per item type before the sitting ("a page is void for the field type whose plant was
taken"), say in §5.4 that the value field was voided and the corner field kept, and point to where that rule was
committed. If it was not committed first, say so.
**Severity**: Minor
**Confidence**: 4 — core expertise: crowdsourcing quality control

### W5: Plants test attention, not anchoring on AI proposals
**Problem**: On AI-proposal pages the person answers yes or no to a suggested corner. The plants described are wrong
corner marks, of unstated size. A gross plant checks that the person is looking; it does not measure the subtler risk
that a person accepts a proposal a few pixels off. The project's own record shows anchoring on yes/no pages: the
survey-key sitting accepted both plants and was dropped (ledger, "16 of 16 yes, both plants accepted").
**Evidence Anchor**: `text: §5.4 "five wrong corner marks were all refused"`
**Why it matters**: For corners, the error that matters is tens of metres, not a wrong corner. If plants are all
large, a 5 of 5 refusal says little about the accepted 45 of 64.
**Suggestion**: State the plant offsets. In future pages, plant at graded distances (small, medium, large) and report
refusal by distance; that gives an estimate of the smallest error a person catches. Mention the dropped survey-key
sitting in the text, as it is evidence for the design.
**Severity**: Minor
**Confidence**: 4 — core expertise: annotation QA design

### W6: Reader bias is not measured by known-answer points
**Problem**: Repeat clicks measure the reader's precision (60 m, 53 m), not bias. The reader is the author, who built
the placements. No known-answer points (gold) are mixed into the blind audit pages.
**Evidence Anchor**: `text: §4 Step 5 "One reader (the author) made every click."`
**Why it matters**: A small systematic offset in how the reader picks a feature on imagery would move every e_s the
same way and would not show in repeats. The 3-5" with no source (§5.2) lists "a bias in our clicks" as a candidate,
so the paper already sees this.
**Suggestion**: In the next audit, plant points whose ground position is known from elsewhere (a feature already
clicked by a second person, or a mapped survey point) and report the reader's mean offset on them. A second reader on
one blind test, as §7 proposes, also settles this.
**Severity**: Minor
**Confidence**: 3 — adjacent: evaluation design; the size of reader bias here is unknown to me

### W7: The data release cannot be cited or reused as tested
**Problem**: Placements are given as a live endpoint per sheet; the code commit is [PENDING]. There is no versioned
snapshot that matches the numbers in the paper, no licence for the derived annotations, no per-sheet record of how a
sheet was placed, and no release of the blind clicks, AI reads or plant logs (the companion tick paper promises its
labels, crops and weights; this paper does not).
**Evidence Anchor**: `text: §8 "Placements: live on maparchive.vn, each sheet's annotation at"`
**Why it matters**: A live endpoint changes: 159 first-edition sheets moved on one day (ledger, "Live write"). A Time
Machine node or a user like Barthelme et al. needs the state that was tested, with a DOI and a licence, or the
paper's figures cannot be tied to the data they describe. For the target readership (CaGIS, DHLAB practice of JOHD
companion papers) this is expected.
**Suggestion**: Deposit a snapshot (Zenodo or Nakala) with: one Georeference Annotation per sheet in the Allmaps / IIIF
georeference format; a table keyed by CartoMundi row, Nakala DOI and VMA slug with, for each sheet, corner source
(machine / flagged-and-clicked / earlier placement), cell source (print / catalogue), shift version, survey source from
the margin, warning flag, and blind error if sampled; the blind clicks, AI reads with prompts, and plant logs. State a
licence for the annotations (compatible with the CC BY 4.0 scans). Then cite the DOI in §8 and consider the JOHD data
paper the field analysis suggests.
**Severity**: Major
**Confidence**: 5 — core expertise: research data release for map archives

### W8: The correction is baked in, though part of it is open
**Problem**: Each sheet carries one edition shift inside its stored thin-plate spline. The north component is not
settled, 3-5" has no source, and §6 predicts the same correction for any SGI series computed from the Hanoi origin.
**Evidence Anchor**: `text: §4 Step 4 "Every sheet of an edition takes one translation, fixed before the blind test"`
**Why it matters**: If the shift is revised, every annotation must be rewritten, and other projects cannot apply the
finding without copying VMA's placements. The paper's most general result is the correction itself.
**Suggestion**: Publish two layers: the native placement on the SGI Bonne grid (pixel to printed grid), and the shift
as a separate, versioned parameter, for example a PROJ pipeline or CRS definition for the SGI grid as kept, with the
shift and its interval. Each annotation then records which shift version it uses.
**Severity**: Minor
**Confidence**: 4 — core expertise: georeference data models; PROJ details for this datum taken from the paper

### W9: Users get an edition median, not a per-sheet warning
**Problem**: The motivating user (land-use change from series sheets, §1) needs to know which sheets to trust. The
paper finds that sheets without ground survey carry the far errors (S5: mosaic median 1,380 m; south Laos 0.5-1.7 km)
but the warnings are not yet shown.
**Evidence Anchor**: `text: §7 "Warning notes are drafted, not yet shown on the site."`
**Why it matters**: A median of about 200 m is quoted as "enough for change at the scale of fields and villages". A
user who applies that to a mosaic sheet will over-claim change, the very risk §1 opens with.
**Suggestion**: Add a per-sheet quality class (survey source from the margin, plus known bad ground) to the release
(W7) and to the site, and state in §6 that the 200 m figure applies to ground-survey sheets with findable features.
**Severity**: Minor
**Confidence**: 4 — adjacent: downstream use of historical map data

### W10: Fixes to the catalogue stay inside VMA
**Problem**: Eleven filing faults and two wrong scans were found in records held by CartoMundi and IGN/Nakala. The paper
does not say whether the holders were told or how the fixes reach them.
**Evidence Anchor**: `absence: §5.1, §8 and Use of AI — expected a statement on reporting the filing faults to CartoMundi and IGN; checked §3, §5.1, Table 3, §7, §8, claim-ledger`
**Why it matters**: Other users of CartoMundi will keep placing these sheets in the wrong cell. For an archive, a
correction that flows back is worth more than one held locally.
**Suggestion**: List the faults with their evidence (crop of the printed value) in the release, report them to the
holders, and say so in §5.1 or §8.
**Severity**: Minor
**Confidence**: 4 — core expertise: archive infrastructure

### W11: Person-time per sheet is not summed
**Problem**: §5.5 gives times for some sittings (187 answers in 11 minutes; 64 corners in 4.5 minutes) but not a total
per placed sheet, and first-edition clicks were not timed.
**Evidence Anchor**: `text: §5.5 "First-edition corner clicks were not timed."`
**Why it matters**: An archive deciding whether to run this on its own series needs the person-cost per sheet by step;
it is the "price" side of selective prediction (deferral costs a person's time).
**Suggestion**: Add one row per edition: person-minutes per placed sheet for corners, faults, joins and the audit,
with "not timed" where true.
**Severity**: Minor
**Confidence**: 4 — adjacent: digitisation project planning

---

## Detailed Comments *

### Assumption audit
- **Explicit**: a refusal is "no answer, never an error". Sound for a finder, but only if coverage is also reported
  next to risk (W1).
- **Implicit**: that the lattice is a strong enough check on AI reads (W3); that a person's yes on a proposal is
  independent of the proposal (W5); that a live site is a publication (W7).
- **Paradigmatic**: the paper treats placement as one answer per sheet. A Time Machine reader would treat it as a
  versioned claim with provenance, which W7 and W8 ask for.

### Cross-disciplinary connections
- The pipeline is "learning to defer": a model answers or hands the item to an expert, and the system is judged on
  error and expert load together (Madras et al. 2018; Mozannar and Sontag 2020). Naming this helps an ML reader and
  turns §5.5 into the expert-cost half of the result.
- Risk-coverage as a pair (El-Yaniv and Wiener 2010) is the right frame for Table 4's "left sheets" rows.
- With a second reader, observer error models (Dawid and Skene 1979) separate reader error from placement error.
- Datasheets (Gebru et al. 2021) and FAIR (Wilkinson et al. 2016) give a ready checklist for the W7 deposit.

### Practical impact
- Strong for any archive holding a gridded colonial series: read the printed cell, test with a null, audit at random.
- The barrier is the release (W7) and the per-sheet warning (W9), not the method.
- Stakeholders: catalogue holders (W10) and downstream users of change maps (W9).

### Broader implications
- The scans are colonial survey products; the paper treats them technically, which is fine for CaGIS. A line on who
  holds and can correct the records (IGN, CartoMundi, VMA) would help readers in Vietnam, Laos and Cambodia know where
  to send fixes.
- Future direction: the paper's prediction that the same shift applies to every SGI series from the Hanoi origin is a
  clean, falsifiable test any partner holding another SGI series could run, if the shift is published as a parameter
  (W8).

### Title & Abstract
- "Automated" fits the second edition better than the first; the abstract should say which steps carry a measured
  wrong-accept bound (W1).

---

## Questions for Authors *
1. When the model read the corner kilometre values, did its input include the catalogue cell, the expected value or
   neighbouring sheets?
2. When, and on what data, was the shape-check threshold set, and how many of the 77 round-2 blind corners would it
   have flagged?
3. How large were the planted corner offsets on the 1:25,000 page, and was the "void per field" reading of the plant
   rule committed before the sitting?
4. Will the placements be deposited as a versioned set with a licence, and will the native-grid placement and the
   shift be released as separate layers?

---

## Minor Issues

### Language / Grammar
- §4 "never sent to the browser": say plainly that the page does not know which items are plants.

### Figures and Tables
- Table 1: the "This paper" row says "yes" for fresh threshold as a whole; mark which steps.
- Table 4: add a row splitting scored sheets by machine and hand corners.

---

## Cross-Disciplinary Reading Recommendations
Checked on OpenAlex (8 Dec 2026):
- Madras, D., Pitassi, T., Zemel, R. S. (2018). Predict Responsibly: Improving Fairness and Accuracy by Learning to
  Defer. NeurIPS. https://doi.org/10.48550/arxiv.1711.06664. Deferral to a person as part of the model.
- Mozannar, H., Sontag, D. (2020). Consistent Estimators for Learning to Defer to an Expert. ICML.
  https://doi.org/10.48550/arxiv.2006.01862.
- El-Yaniv, R., Wiener, Y. (2010). On the Foundations of Noise-free Selective Classification. JMLR. Risk-coverage
  trade-off.
- Dawid, A. P., Skene, A. M. (1979). Maximum Likelihood Estimation of Observer Error-Rates Using the EM Algorithm.
  JRSS C. https://doi.org/10.2307/2346806. Reader error with several readers.
- Kaplan, F., di Lenardo, I. (2017). Big Data of the Past. Frontiers in Digital Humanities.
  https://doi.org/10.3389/fdigh.2017.00012. The Time Machine framing of reusable historical data.
- di Lenardo, I., et al. (2025). The 1808 Napoleonic Land Registers of Venice: Spatial and Textual Dataset. JOHD.
  https://doi.org/10.5334/johd.371. Model for a DHLAB-style companion data paper.
- Wilkinson, M. D., et al. (2016). The FAIR Guiding Principles for scientific data management and stewardship.
  Scientific Data. https://doi.org/10.1038/sdata.2016.18.
- Gebru, T., et al. (2021). Datasheets for datasets. CACM. https://doi.org/10.1145/3458723.
- Hanlon, A., Spangler, I. (2025). Allmaps: Open source georeferencing for historical maps, or What to do with a
  million maps? Zenodo. https://doi.org/10.5281/zenodo.17641976 (found on OpenAlex; content not read) [UNVERIFIED
  content].
- IIIF Georeference Extension (community specification) [UNVERIFIED: web resource, not checked on OpenAlex]; search
  lead for the annotation format in W7.

---

## Criterion-Bound Judgements *

Calibration status: `NOT_CALIBRATED`

| Dimension | Criterion source | Judgement | Evidence anchor(s) | Rationale | Uncertainty / scope limit | Decision bearing? |
|---|---|---|---|---|---|---|
| Originality | Card #4 | MEETS | Table 1; §2 gold questions | Gold items and a fresh-threshold audit are new in this field | Novelty vs Vaienti 2025 is R2's call | no |
| Methodological Rigor | Card #4 (evaluation lens only) | PARTLY_MEETS | W1, W2, W3 | Audits strong; per-step risk not measured where the paper claims it | Statistics of the audits left to R1 | yes: W1-W3 need tables and one small blind check |
| Evidence Sufficiency | Card #4 | PARTLY_MEETS | W2, W3 | Composite selector and AI reads unbounded | Could be resolved by existing data plus a short sitting | yes |
| Argument Coherence | Card #4 | MEETS | S1, S6 | Claims and limits are stated plainly | Internal consistency is DA's | no |
| Writing Quality | Card #4 | MEETS | — | Plain and exact | none identified | no |
| Literature Integration | Card #4 (cross-disciplinary only) | PARTLY_MEETS | Detailed Comments | Learning-to-defer and data-release literature missing | Domain coverage is R2's | no |
| Significance & Impact | Card #4 | PARTLY_MEETS | W7, W8, W9 | High potential for archives; limited until a versioned release with per-sheet provenance | none identified | yes: W7 |

Recommendation rests on W1, W2, W3 and W7, all repairable.
