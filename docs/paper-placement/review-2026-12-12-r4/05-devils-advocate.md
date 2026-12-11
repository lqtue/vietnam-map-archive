# Peer Review Report: Devil's Advocate (round 4)

## Manuscript Information
- **Title**: External evidence finds, blind tests measure: positional error in the georeferenced Indochina 1:100,000 series
- **Manuscript ID**: draft 9.2 (`docs/paper-placement/draft.md`), with `supplement.md` and `claim-ledger.md`
- **Review Date**: 12 December 2026
- **Review Round**: Round 4 (mock panel, full mode)

## Reviewer Information

### Reviewer Role
Devil's Advocate (seat 5 of 5). No sprint contract was supplied, so this report uses the standard Devil's Advocate output format. It gives no dimension scores.

### Reviewer Identity
A sceptical referee for a GIScience journal. Cares about logic chains, claims that outrun their evidence, and explanations the authors did not rule out.

### Review Focus
Does the title's division of labour hold? Is any sentence stronger than its evidence? Is the new material (§5.1 automatic witnesses, §5.5 no-operator rerun, §7 fresh tests of the frame checks) development work presented as validation? What is the best reason to reject, and which other explanations for the ~500 m offset and the ~200 m residual remain open?

Sources opened beyond the draft: `supplement.md`, `claim-ledger.md`, `docs/research/automatic-rerun-561.md`, `docs/research/blind-test-561.md`, `docs/research/osm-check-561.md` (head), `docs/research/grid-test-325.md` (criteria), `work/placement/PLAN-100k.md` (flagger runs 4-6 and fresh tests). No earlier review folder and no other seat's report was read. No web requests.

---

## Devil's Advocate Review

### Calibration Status
`NOT_CALIBRATED`

### Overall Assessment

**Recommendation: Major Revision** (journal). **Preprint: nothing blocks posting**, but four text fixes should go in first (listed at the end). They are wording changes and take under an hour.

**Confidence: 4.** Close to my field (accuracy assessment, historical datums). I did not rerun any script.

**Summary.** The paper places both editions of the SGI 1:100,000 map and finds two errors that fit residuals cannot show: 11 misfiled sheets and a ~500 m westward offset, which the survey's own records partly explain. It then reports a blind random-sheet test with a median of about 200 m. The draft is unusually candid. Nearly every weakness below is disclosed somewhere in §5.3 or §7. The problem is where the disclosures sit. The title, abstract, §6 and conclusion state results more firmly than the limitations sections allow. Three places stand out. (1) The deflection term is post hoc, and its north component contradicts the measured north offset. Yet the abstract reports "87-96%" with no caveat beyond "estimated afterwards". (2) The user guidance in §6 applies blind-test bounds to "a new first-edition sheet", but the sample came only from the 46 best-fitting of 219 sheets and left out unscorable sheets. (3) The new automation material uses development numbers as if they were validation. The 97% planted-misfile rate comes from a flagger version tuned after the frozen test, which scored 95.4%. The "fresh" frame-check tests each measure only one direction. The title's split between finding and measuring is a slogan, not a finding. In this paper, blind-style ground clicks also found the offset, and external evidence also measured it.

### Criterion-Bound Judgements
| Dimension / criterion | Criterion source | Judgement | Evidence anchors | Rationale | Uncertainty or scope limit | Decision bearing? |
|---|---|---|---|---|---|---|
| Title claim holds | caller brief | PARTLY_MEETS | text: §6 "The errors in this study were found with external evidence: printed coordinates against the catalogue" | Printed coordinates are the map's own evidence, and ground clicks both found and measured | one series | yes: title is the thesis |
| No sentence stronger than its evidence | caller brief | DOES_NOT_MEET | text: Abstract "they explain 87-96%" | Abstract, §6 bounds and §5.1 rate outrun §7 | wording fixes suffice | yes for journal, fix before preprint |
| New material not development-as-validation | caller brief | PARTLY_MEETS | text: §5.1 "they flagged 97% of 1,308 plants" | Tuning is disclosed, but the number shown is the tuned one | ledger grades it "A (development)" | moderate |
| Alternatives to the offset and residual ruled out | caller brief | PARTLY_MEETS | text: §6 "Both series also share the assumed longitude of Paris" | Offset cause partly open; residual not split into map, reference and operator error | disclosed in §7 | moderate |
| Pre-commitment of criteria | DA logic-chain check | MEETS (with caveats) | text: §4 "The acceptance criteria were set after we had seen the error on earlier, non-blind points" | Criteria were committed before the blind data but set after seeing 223 m | disclosed | no |

### Strongest Counter-Argument

A sceptical editor would argue this. The paper's method claim is that residuals at self-derived control points cannot detect a datum error, so independent checkpoints are needed. That is accuracy assessment as NSSDA and ISO practice already teach it, and the paper itself cites it: "Favretto (2012) proposed measuring the distance between a georeferenced historical map and the ground at a set of points". What remains is one case. In that case the headline number is weaker than it looks.

The ~200 m median covers only sheets where one operator could find features. A quarter of the drawn sheets were unscorable, and the draft concedes they "are not missing at random". If they count as failures, both editions fail. The first-edition sample came from the 46 of 219 sheets whose grade lines fit best. The pass criteria were set after the author had seen 223 m on non-blind points. The tail criterion passed only as a point estimate: its exact intervals reach 32-34% against a 20% limit. The only operator failed their own repeatability rule, and 16% of repeats fell more than 500 m from the first click.

The most interesting finding is that the SGI kept a known longitude error. It is a reading of SGI (1931) and Survey of India (1948), and both say it outright. The step that turns 64-72% into 87-96% is a gravity-model term fitted after the fact, and its latitude component does not match. So the paper's novelty lies in procedure (random sheets, rules written first, planted checks), and its measurement is not firm enough to serve as a reference figure for the series. A referee could call it a careful project report rather than a research contribution.

The best reply open to the author is to recast the contribution as an audit protocol with honest bounds, and to keep its claims at the scope of the scorable sheets. Not "positional error in the series".

### Issue List

#### CRITICAL
| # | Dimension | Issue Description | Evidence Anchor | Confidence | Field-Norm Boundary | Evidence-Crossing Rationale |
|---|-----------|-------------------|-----------------|------------|---------------------|-----------------------------|
| - | - | None. Each weakness below is disclosed somewhere in the draft. None alone invalidates the core claim that both editions lay ~500 m west, that the correction brought scorable sheets to ~200 m median, and that self-derived residuals could not show this. | absence: whole manuscript — expected an undisclosed defect that voids the core claim; checked draft §1-§9, supplement S1-S8, claim ledger draft 9.2 rows | 4 | | |

#### MAJOR
| # | Dimension | Issue Description | Evidence Anchor | Confidence | Field-Norm Boundary | Evidence-Crossing Rationale |
|---|-----------|-------------------|-----------------|------------|---------------------|-----------------------------|
| M1 | Overclaiming (abstract, conclusion) | **The deflection term is post hoc, and its own north component contradicts the data. The abstract still states 87-96% as a result.** The records alone failed the rule set in advance (§5.2: "Both values lie below the range set in advance"). A term chosen afterwards then lifts both sums into the range. This is a forking path. The same EGM2008 model predicts the astronomic latitude ~75 m north of the geodetic one, but the measured north offset is ~27 m and of uncertain sign. That gap is close to the size of the 4.2" (~120 m) east term the model is said to explain. It also rests on an assumption no source supports. Fix: in the abstract, report 64-72% as the pre-registered result. Give 87-96% as a post hoc estimate that fails on the north component. In the conclusion, change "may account for most of the rest" to "is one candidate for the rest". | text: Abstract "With the deflection of the vertical at the origin, estimated afterwards from a gravity model, they explain 87-96%." and §7 "but the measured north offset is smaller (about 27 m)" | 4 (geodesy, adjacent) | | |
| M2 | Overclaiming (user guidance) | **The user bounds in §6 apply results from scorable, best-fitting sheets to every sheet.** "A new first-edition sheet" will fall below 311 m with 86% probability. But the sample frame was 46 of 219 sheets, the ones whose grade lines fit within 30 m, and 8 of 28 drawn sheets were unscorable. The second-edition bound (1,380 m, 89%) also leaves out the 8 of 35 unscorable sheets, which the draft says are not missing at random and are likelier to be badly placed. These are the sentences a user will act on. Fix: say "a new scorable sheet among the 46 best-fitting first-edition sheets". Give the bound with unscorable sheets as failures, or say none can be given for the other 173 sheets. | text: §6 "a new first-edition sheet one below 311 m with a probability of 86%" | 5 | | |
| M3 | Title and logic chain | **The title's split ("external evidence finds, blind tests measure") does not hold in the paper's own evidence.** (a) One of the three "external" witnesses is the map's printed coordinates. That is the evidence the abstract says cannot check itself. It is external to the catalogue, not to the map. (b) The offset was first seen in operator ground clicks on OSM features, a measurement of the same kind as the blind test (`osm-check-561.md`: "the first check of series-561 placement against a witness the placement never used"). (c) Blind tests also found things: the four >600 m sheets with no ground survey, and the southern-Laos cluster. (d) Relief matching also measured: 471 m (455-498). The honest form is narrower: fit residuals cannot see a common offset or a misfiled cell; independent evidence can; a blind random sample is what gives an error rate. Fix: retitle, for example around "what fit residuals miss", or add a line in §6 saying the split is a rule of thumb. | text: §6 "The errors in this study were found with external evidence: printed coordinates against the catalogue, relief against a modern elevation model" | 4 | | |
| M4 | Measurement validity (the "measure" half) | **The ~200 m figure is conditional and fragile, and the conclusion presents it as a property of the series.** Several weaknesses stack up, each disclosed on its own. Unscorable sheets were about 25% and not missing at random, and if counted as failures both editions fail. The criteria were set after seeing 223 m non-blind. The tail criterion passed only on its point estimate. The single operator failed their own repeatability rule (3 of 20; 7 of 44 repeats over 500 m). The same operator and imagery also produced the first-edition correction. None of these alone voids the result. But the conclusion's "about 200 m at the median on both editions", and the title's "positional error in the ... series", should carry the scope "for sheets with identifiable features, one operator". This is the strongest reason a sceptical editor would reject. | text: §7 "About a quarter of the sampled sheets could not be scored, and they are not missing at random." | 4 | | |
| M5 | Novelty (journal, not preprint) | **The method claim restates standard accuracy assessment.** Independent checkpoints, data independence (Ruiz-Lendínez et al. 2019) and stored ground-distance metadata (Favretto 2012) are all cited in §2. The new part is procedural: random sheets, rules committed first, planted checks, abstaining steps. Plus one historical-geodesy result. Fix: say this plainly in §1. Argue that the gap is in practice, not in principle, which Table 1 already supports. Do not imply a new idea. | text: §2 "Favretto (2012) proposed measuring the distance between a georeferenced historical map and the ground at a set of points" | 3 (field-norm judgement) | Novelty norms for CaGIS research articles [FIELD-NORM UNVERIFIED] | Table 1 shows the practice gap, so the paper survives if the claim is reframed |

#### MINOR
| # | Dimension | Issue Description | Evidence Anchor | Confidence |
|---|-----------|-------------------|-----------------|------------|
| m1 | Development read as validation (§5.1) | **Fix before preprint.** "97% of 1,308 plants" is flagger run 6. Run 6 changed the S12 minimum from 3 to 2 so that the one missed real sheet (Kralanh (E)) would be caught. `PLAN-100k.md` calls it "overfit by construction". The frozen run-4 test, written before any result, scored 95.4% (1,248 of 1,308). Its false-flag rate was 10.7%, which failed bar 2. The plants are also easier than real misfiles, because the tick crops do not move. "Flagged all seven" is on the same seven sheets the witnesses were tuned on. Fix: report the frozen 95.4%, the false-flag rate, and the plant caveat. Give 97% only as the tuned figure. | text: §5.1 "On catalogue errors planted in the other sheets, they flagged 97% of 1,308 plants." | 5 (read the run log) |
| m2 | Development read as validation (§6, §7) | §6 puts the frame checks beside the MapEdge comparison as "tested in the same way ... on two series not used to set them". But neither fresh series tests both directions. On the 1:25k, all 16 frames were bad, so it gives no false-flag rate. Ten of the 16 were caught only because a corner was missing, and the S11b scale came from the bad sheets. On L7014, no frame was bad, so it gives no catch rate, and the maker is different. §7 reports the facts. §6 should not call this validation. | text: §6 "for the frame checks, on two series not used to set them" | 5 |
| m3 | No-operator rerun (§5.5) | "Unchanged at 201 m" holds by construction. The rule predicted in advance that only Pha Bo (E) would differ among the blind sheets, and the 14 sheets that moved were not sampled. The blind test has no power here. The evidence is the 334-of-348 corner comparison, which cannot say which version is right. Also, "found without the operator" refers to a reader that saw the expected value (§4), with an 11% upper bound. Fix: lead with the corner comparison and call the blind result uninformative. Keep the conclusion "coverage and rare large repairs" as plausible, not measured. | text: §5.5 "The cells kept the catalogue corrections, which the coordinate reader had found without the operator." | 4 |
| m4 | Independence of the 1:25k test | The second series shares the author's own conversion: Paris longitude, grades to degrees, Clarke read as WGS 84. So it cannot separate a survey origin error from a pipeline artefact. Only the SGI 1931 text does that. The pass rule is nearly automatic for any eastward error over 240 m. Contribution 3 should say "consistent with an offset common to both series as we process them". | text: §6 "Both series also share the assumed longitude of Paris and the treatment of Clarke 1880 coordinates as WGS 84." | 4 |
| m5 | First-edition offset never measured on the first edition | The first-edition correction comes from second-edition feature rounds. The claim that "both editions" lay ~500 m west rests, for the first edition, on the earlier blind test (512 to 177 m) and 20 of 20 closer. That is fine, but say it in §5.2. | text: §4 "For the first edition it is 480 m east and 26 m south, from the two feature rounds on the second edition, pooled (59 points)." | 4 |
| m6 | Causal wording | "Survey records explain 64-72%" claims cause. The records give a value in the same direction and of similar size. Say "account for" or "match" and keep "explain" for the logic in §3. | text: Abstract "Survey records explain 64-72% of this offset" | 3 |
| m7 | Cost claim | The conclusion calls an hour per test "a small cost for a published estimate of error". But §6 says bounding the tail needs about 240 sheets, roughly 8 times the sample. The cheap test gives the median, not the tail that users need. | text: §8 "For a series of several hundred sheets, this is a small cost for a published estimate of error." | 5 |
| m8 | Time figure in the abstract | The abstract gives 0.8 min per sheet without §5.5's caveats: "probably too low", 51 sheets untimed, and time from the other paper's reader tests included. | text: §5.5 "These figures are estimates and probably too low." | 5 |
| m9 | Criterion drift | The "closer" criterion is 80% on the second edition and 75% on the first, with no reason given. It does not matter here (20 of 20), but a referee will ask. | table: Table 4, row "Acceptance criteria" | 4 |

### Ignored Alternative Explanations/Paths

**For the ~500 m offset**
1. **A pipeline artefact shared by every series the author processes.** Possible sources are the assumed Paris longitude, the grades-to-degrees constant, and Clarke 1880 read as WGS 84 with an assumed origin. The relief and feature checks cannot see this, and neither can the 1:25k transfer test, since all use the same conversion. Only the SGI 1931 and Survey of India texts rule out a pure artefact. They match 64-72%, so up to ~150 m remains unassigned. A check would help: convert one well-documented point (a published SGI trig station with a modern position, if one exists) through the same code.
2. **Datum, not just origin longitude.** The SGI origin was astronomic in both coordinates. A full local-datum model needs both deflection components and the ellipsoid fit, not just the longitude part. The east term helps, the north term contradicts (M1), and the origin-pattern test failed its own rule (§7). Taken together, the evidence fits a datum with more than one parameter about as well as it fits "a longitude error plus deflection". The three-parameter fit missed its 10% threshold by 1 point (9%), which is weak evidence for either reading.
3. **Imagery regional offset.** Ruled out as a main cause, because the Copernicus DEM and the Esri imagery or OSM agree on the offset. It should still be named as ruled out, since some of the residual can come from it.

**For the ~200 m residual**
1. **The map's own cartographic content, not the placement.** Symbol displacement and generalisation at 1:100,000 (a 0.5 mm road symbol is 50 m), and 70 years of change in rivers and roads. The rerun shows that corner changes do not move the median. So the 200 m is mostly a property of the map plus the reference, and no placement method could reduce it. Then the blind test measures the map, not the method, and cannot compare methods at the 10-100 m scale.
2. **Operator and feature identification.** Repeatability gave a median of 56 m with a heavy tail (16% over 500 m). Even ground-survey sheets have a median of 217 m (S5), large for a ground-surveyed 1:100k (graphic accuracy ~50 m). A large share of the 200 m may be click and match error. The draft names this but does not size it. A second operator, or a feature-type split (junctions and bridges only), would size it with the existing data.
3. **Leftover systematic terms.** The 150 m east remainder, the north trend (0.40" per 100 km) and the rotation would add a sheet-dependent bias. Check whether the blind residuals share a direction by region. If they do, part of the 200 m is the offset model's fault, not random error.

### Missing Stakeholder Perspectives
- **Map users at sheet level.** They need the error of the sheet in front of them, including remote and unscorable sheets. The paper's statistic covers the median of scorable sheets only (M2).
- **Geodesists of the period.** Whether the SGI applied the deflection at the Mirador is checkable in SGI technical bulletins. Saying "no source we read" without naming what was searched leaves the 87-96% claim open.
- **A second operator.** All answers are the author's, so the paper cannot separate method error from the operator.

### Unexamined Premise
The paper assumes the georeferencing target is "the ground position of the sheet's content". The pipeline in fact places the printed grid, and §6 grants that the remaining error is mostly the map's own. If that holds, the paper is about the map series' accuracy as much as about a georeferencing workflow. The framing ("positional error in the georeferenced series") hides which of the two the 200 m describes.

### Observations (Non-Defects)
- The disclosure is unusually thorough: worst cases, unscorable sheets counted as failures, withdrawn corrections (S8), departures from the rules (§7). Most of my findings are about the headline prose drifting away from these sections, not about hidden faults.
- The SGI 1931 quote is strong primary evidence, and so is the second-edition offset matching the first. That match shows the SGI did not adopt the correction after 1931.
- The pull test for the imagery window, the robustness check without the relief-pool sheets, and the sheet-edge failure in Figure 6 are good adversarial checks done by the author.

### Before posting the preprint (text fixes, not new analysis)
1. Abstract: 64-72% is the pre-registered result. Give 87-96% as a post hoc estimate whose north component does not fit (M1).
2. §6 user bounds: limit them to scorable sheets and the 46-sheet frame (M2).
3. §5.1: report the frozen 95.4% and the false-flag rate. Label 97% as the tuned run (m1).
4. §6: drop "tested in the same way" for the frame checks (m2).

Nothing needs to block the preprint once these four are made. For the journal, M3-M5 need a reframed title and §1, and M4 needs the scope carried into the conclusion.
