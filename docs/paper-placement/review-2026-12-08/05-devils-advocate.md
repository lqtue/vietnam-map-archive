# Seat DA: Devil's Advocate report

Manuscript: "Automated georeferencing of the Indochina 1:100,000 map series using printed coordinates and blind checks"
(draft 4.1, 8 Dec 2026). Target: CaGIS. Read: `draft.md`, `supplement.md`, `claim-ledger.md`, `00-field-analysis.md`,
and the rule files `docs/research/blind-test-561.md`, `grid-test-325.md`, `terrain-coast-561.md` (vma-indochine) and
`docs/research/blind-test-25k.md` (worktree `placement-25k`). Same model family as the other seats; role separation,
not independent judgement. No contract was supplied, so no dimension scores: criteria_binding_unavailable.

## Strongest Counter-Argument (about 280 words)

The paper sells a gap it does not fill. Its abstract opens by charging the field with never counting "how often an
automatic step accepts a wrong answer", and its title promises automation judged by blind checks. Yet for no
production step does the paper report a bounded wrong-accept rate. The second-edition corner finder failed its own
bar and was used anyway, behind a shape check that never had a gate. The kilometre values were read by a language
model whose error rate the paper admits is unmeasured. The height fit's "refusal" accepted 127 of 131 sheets, and the
authors' own rule file says that acceptance means "there is terrain signal", not that the fit is right. The one
finder that passed answered 9 sheets with no wrong answer, a sample too small to bound anything a reader would trust.
What the paper actually has is an end-to-end blind audit, which is standard accuracy assessment, run by the author who
built the placement, on sheets where that author could find features. Remove the sheets he could not score and both
1:100k tests pass; count them and both fail. On the first edition the audit drew only from graticule-placed sheets that
had already passed a 30 m fit bar, not from the 219 sheets now live. The headline result, a near-constant 500 m east
shift, is a classical untransformed-datum offset that any reviewer in geodesy would expect; the records explain two
thirds to four fifths of it, below the authors' own pre-set window, and the 1:25k transfer cannot tell origin error
from a shared grade-to-degree constant or datum misalignment. Strip the framing and the contribution is: add 500 m
east, and here is a careful one-reader audit. That is a solid data note for an archive, not a CaGIS method paper on
automation.

## Review Body

The issues below are ordered by decision impact. Confidence is 1-5 with the basis given.

#### CRITICAL

| # | Dimension | Location | Issue | Evidence Anchor | Confidence |
|---|---|---|---|---|---|
| C1 | Contribution / internal validity of the framing | Abstract; §1 claim list; §2 Table 1 last row; §4 Table 2; §6 "Abstention needs a fresh threshold" | The paper's stated gap is that no one counts an automatic step's wrong accepts, and it presents its own steps as refusing under fresh thresholds. No production step has a bounded wrong-accept rate: (a) the 2nd-edition finder failed its bar (13.5 vs 12 px) and ran behind an ungated shape check, which placed 310 of 348 sheets; (b) the km reader (a model) is unmeasured, checked only by lattice consistency; (c) the height gate passes nearly everything, and the rule file says acceptance does not mean the fit is right; (d) the only passing finder answered 9 of 15 sheets, 0 wrong, too few to bound. The only measured error is the end-to-end blind audit. As written, the central novelty claim is not delivered. Repair: either reframe around the end-to-end audit (and drop "counts wrong accepts" as the gap the paper fills), or add a fresh blind gate for the finder + shape-check combination and for the km reader, with an upper bound. | text: Abstract "None of these counts how often an automatic step accepts a wrong answer"; §7 "The model that read the kilometre values has no measured error rate of its own"; terrain-coast-561.md "The null test passes nearly everything, blank-flagged sheets included" | 4 (read the rule files against the text) |

#### MAJOR

| # | Dimension | Location | Issue | Evidence Anchor | Confidence |
|---|---|---|---|---|---|
| M1 | Sampling / generalisation | §5.3 Table 4, 1st-edition column; Abstract "190 m (135-260; 20 sheets)" | The 1st-edition blind test drew only from graticule-placed sheets that had passed a 30 m grade-line fit (46 before re-clicks), not from the 219 live sheets, most placed by model-read corner km values on 7 Dec, after the test. The sample is random within a pre-filtered, well-behaved subset. Table 4 and the abstract present it as a test of the first edition. State the eligible population and limit the claim, or run a blind test on the km-read sheets as published. | text: grid-test-325.md "Eligible: placed sheets whose grade-line fit passed the 30 m bar (46 before the re-click" | 4 (rule file vs Table 4) |
| M2 | Missing data / informative censoring | §5.3 "The figures therefore hold for sheets with findable features"; §7 Left sheets | Left sheets (8 of 35; 8 of 28) are not missing at random. The authors' own 2nd-edition rule file says a sheet with nothing findable may be a badly placed one, since the imagery view follows the placement. The draft reframes this as "sheets with findable features", which hides that findability may depend on the error being measured. Both tests fail when left sheets count as bad. The edge check that rescues six 1st-edition sheets tests joins, not ground. Needs either a censoring analysis (e.g. widen the search window and re-try left sheets under a rule) or the claim restated as a bound that both tests fail on the conservative count. | text: blind-test-561.md "The view follows the placement, so a sheet where nothing can be found may also be a badly placed one" | 4 |
| M3 | Protocol fidelity / transparency | §4 Step 5; §5.3; §5.4 Table 5 | Three departures from committed rules are not in the draft: (1) the 2nd-edition test stopped at 27 sheets and never showed reserves 6-8, which the rule required; the rule file calls this "A departure from the rule"; (2) the 1:25k rule allowed replacement only for an unreadable corner, yet Viet Tri (W) was replaced for too few points; (3) the 1st-edition pass marks were accepted only by implication. None changes a verdict as reported, but a paper whose claim rests on "rules set first" must list each departure. | text: blind-test-561.md "A departure from the rule."; blind-test-25k.md "A sheet is replaced (next in the draw) only if its scan lacks a readable frame corner" | 5 (verbatim in rule files) |
| M4 | Causal inference on the shift | §6 "Fitting the datum versus testing it"; §5.4; Supplement S1 | The draft calls the 1:25k transfer "the strongest evidence for the cause" (the 1902 origin longitude). The 1:25k shares with the 1:100k the grade-to-degree constant (Paris 2.3372291667°), the reading of a Clarke 1880 graticule as WGS 84, and any misalignment of the SGI datum to WGS 84 (deflection of the vertical at the origin). Each would also give one shared shift on both series. So the transfer shows "same geodetic frame", not "origin longitude error". The records explain 2/3 to 4/5, below the pre-set 14-20" window; the unsourced 3-5" (100-190 m) is about as large as the headline 200 m median. Restate the cause claim as partial and list what the 1:25k test cannot separate. | text: §6 "The 1:25,000 test is the strongest evidence for the cause"; supplement S1 "The Clarke 1880 graticule of the time is read as if it were WGS 84; the difference stays inside the measured shift." | 4 (geodesy reasoning; no new numbers) |
| M5 | Measurement validity / one reader | §4 Step 5; §5.3 Table 4 "Reader repeat"; §7 One reader | The author built the placement, clicked most 1st-edition corners, clicked the feature checks that set the 1st-edition shift, and clicked every blind point. Reader repeatability is unmeasured on the 2nd edition (the headline test); where measured, repeats include km-scale wrong matches (3.2 and 7.3 km earlier; 1.8 and 4.5 km on the 1:25k). The feature check and blind tests share reader and imagery, so two of the "three checks that share no input" share a reader. A second reader on one blind test is the minimum before a CaGIS submission. | text: §7 "Repeatability was measured on the first edition only (median 60 m)" | 4 |
| M6 | Practical significance ("so what") | §6 "How the figures compare"; Abstract | The median hides a heavy tail: on the 2nd-edition blind points the 90th percentile is 1,061 m, and after correction the feature check's 90th percentile is about 1 km. The motivating use (Barthelme et al. 2025, change detection) needs per-sheet error, not a median. The claim "enough for change at the scale of fields and villages" is not tested and the tail argues against it for air-photo and mosaic sheets. Report the tail and per-sheet risk (the margin-note lead in S4/S5) beside the median, or soften the claim. | text: blind-test-561.md "Per point (80): median 209 m, 75th percentile 410 m, 90th 1,061 m" | 4 |

#### MINOR

| # | Dimension | Location | Issue | Evidence Anchor | Confidence |
|---|---|---|---|---|---|
| m1 | Consistency of method | §4 People's pages vs §5.4 | §4 says a page whose plants were accepted is not evidence; §5.4 uses the 1:25k corner page although its planted value was accepted. The defence (values come from transcription) is fair but conflicts with the stated rule; state the exception in §4. | text: §4 "a page whose plants were accepted is not used as evidence"; §5.4 "one wrong value was accepted, which changes nothing here" | 5 |
| m2 | Comparison fairness | §2 Table 1, column "Independent random check" | Sheets and quarters are random, but the feature is chosen by the reader. "Check points drawn at random" overstates it and is the column that separates this paper from the rest. Say "random sheets, reader-chosen features". | text: Table 1 caption "check points drawn at random and not used by the method"; §4 "the reader clicks one feature in each of 3 randomly ordered quarters" | 4 |
| m3 | Pass-mark calibration | §5.3 Table 4 pass marks | The 300 m median mark was set after seeing 223 m on earlier non-blind points of the same placement: a mark likely to pass. Say so, and say what a mark set from the field (e.g. one map-scale millimetre) would give. | text: blind-test-561.md "Where the marks come from: on the earlier, not-blind points the typical miss was 223 m" | 4 |
| m4 | Denominators | Abstract "127 of 131 sheets"; §5.2 | 131 is the hilly subset of 348; the shift used (+514) comes from 119 sheets under the grid fit, where 125 of 131 passed (a failed prediction in the rule file, absent from the draft). Give the denominators once, plainly. | text: terrain-coast-561.md "One prediction failed:" | 4 |
| m5 | Comparator | §5.3 Table 4 "Closer than the comparison" | "Closer than the old placement" compares against catalogue north-up boxes, a weak baseline; 25 of 27 and 20 of 20 are expected. It is a sanity check, not evidence of method quality. | table: Table 4, row "Closer than the comparison" | 3 |
| m6 | Novelty claim on the datum | §1 "a series with no published datum" | Check modern geodetic registries and military datum literature for Indochina before claiming none is published; a reviewer in geodesy will. | text: §1 "a series with no published datum" | 2 (not checked by this seat) |
| m7 | Small second round | §5.2 Map features | The frozen-correction check rests on 18 points from 50 fresh sheets; give its interval. | text: §5.2 "18 points left medians of -43 m east and -22 m north" | 3 |

## Ignored Alternative Explanations / Paths

1. **The shift is a datum-to-WGS 84 offset, not (only) an origin error.** Any classical datum misaligned with WGS 84
   gives a near-constant translation over a region. The draft lists deflection of the vertical only for the
   unexplained remainder; it could be a larger share, with the records' 11.25-12.72" overlapping it.
2. **A wrong Paris-Greenwich constant.** Both series go through the same constant in Eq. (1). The draft names this as
   untested; it is also a rival explanation for the 1:25k transfer, not only for the remainder.
3. **Reference error.** Esri imagery and OSM in remote Laos and Cambodia are taken as truth; local imagery offsets
   would land in the far-off sheets and in the left sheets.
4. **The height fit measures the drawing, not the frame.** Hill shading and hachures sit beside slopes; a constant
   bias between drawn relief and band-passed DEM ridges would enter the shift. The agreement with feature clicks
   argues against a large bias, but the paper does not test it.
5. **A cheaper path.** Fit one translation per edition from 20-30 clicked features and stop. The paper should show
   what the five-step pipeline gives that this does not, beyond the filing faults (which the cell read alone finds).
6. **Mosaic and sketch sheets as a separate population** (S4, S5): the far-off tail may be a sheet-type effect that a
   per-type rule would treat, instead of a median over all sheets.

## Missing Stakeholder Perspectives

- **Users of the placed sheets** (land-use and change researchers, as in Barthelme et al. 2025): they need a per-sheet
  error or a risk flag in the annotation, not an edition median. The draft says warning notes are drafted but not live.
- **Geodesists of the region**: national mapping agencies and anyone who has computed transformations from colonial
  Indochina datums; their view on what a 16" east offset is would test the cause claim.
- **Catalogue and scan holders** (CartoMundi, IGN, Nakala): 11 filing faults and two wrong-scan records are findings
  for them; the paper does not say whether they were told or how the fixes reach the source catalogue.
- **Second readers**: the field the paper addresses (crowd georeferencing, Allmaps mapathons) would ask how the method
  works when the reader is not its builder.
- **Laos and Cambodia**: much of the far-off and left ground lies there; the paper's evidence is thinnest exactly where
  the series is the only historical record.

## Observations (Non-Defects)

- The draft is unusually honest: it reports the would-fail count beside each pass, keeps a table of eight failed
  checks, and labels exploratory analysis. These help the paper; the issues above ask it to carry the same candour into
  the abstract and Table 4.
- The 1:25k test does rule out one rival the draft does not claim: an error in the authors' own Bonne parameters,
  since the 1:25k uses grade values only. That is worth one sentence.
- The withdrawn per-sheet correction (passed point tests, broke joins) is the most transferable lesson in the paper
  for CaGIS readers and could carry more weight than the "automated" framing.
- Filing faults found by reading the print are a clean, verifiable result that needs no reader-error caveat.
