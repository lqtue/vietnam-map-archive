# Devil's Advocate report (round 3, 10 Dec 2026)

Manuscript: `draft.md` (title "...blind tests reveal what residuals cannot"). Read with `supplement.md`, `claim-ledger.md` and the rule files `blind-test-561.md`, `grid-test-325.md`, `first-edition-325.md`, `blind-test-25k.md`, `osm-check-561.md` and `origin-pattern-561.md`. I also checked the git order of rule and result commits.

## Strongest counter-argument

The blind tests did not reveal the errors the title credits them with. The paper says so itself: "The errors in this study were found with external evidence: printed coordinates against the catalogue, relief against a modern elevation model..." (§6). The blind tests came afterwards and measured what was left over. Also, "residuals" never ran in this series. Before the study, the second edition was north-up rectangles taken from the catalogue, with no control points. A thin-plate spline through four corners leaves zero residual "by construction" (§6). So the opponent is a straw man: no one would judge such a fit by its residuals, and Affek (2013), Jongepier et al. (2016) and Blakemore and Harley (1980) already state the principle.

What remains is a careful case study whose pass verdicts were very likely in advance. The median limit (300 m) was set after seeing 223 m on 35 non-blind sheets. The "closer than before" limit was set after 35 of 35 non-blind sheets, and 18 of 20 in an earlier first-edition test, had come out closer. The comparison placements sat at about 560-590 m. Only the share of sheets over 600 m carried real risk of failure, and it passed only as a point estimate (upper limits 34% and 32% against 20%). Count the unscorable sheets as failures and it fails on both editions. The operator, who serves as the measuring instrument, has a gross-mismatch rate of the same order as that share: two of 8 repeats were 1.8 and 4.5 km off on the 1:25k, and two were 3.2 and 7.3 km off in an earlier check. So the one hard criterion cannot separate a bad placement from a bad click. The "~200 m on both editions" headline holds for scorable sheets, and on the first edition only for the 46 best-fitting sheets out of 219.

## Issues

**MAJOR 1: Title and framing (claims vs evidence).** Title: "blind tests reveal what residuals cannot". Abstract: "Two types of error had been invisible to the residuals." Contribution 2: "Independent evidence reveals a systematic offset that residuals cannot show." The relief matching and feature rounds that found the offset were not the blind tests, and the catalogue errors were found by an internal consistency check. No residual-based evaluation existed to miss them. *Challenge:* the title credits the wrong instrument and argues against a counterfactual. *Evidence needed:* a retitle, for example "...external evidence finds, blind tests measure". Better still, a real residual baseline: run a standard workflow (corner or graticule fit, RMS report) on the same sheets and show that its quality report passes the 11 misfiled sheets and the 500 m offset.

**MAJOR 2: Acceptance criteria tuned to pass (severity).** §4 Scoring: "The acceptance criteria were set after we had seen the error on earlier, non-blind points (223 m on 35 second-edition sheets)." `blind-test-561.md` adds: "all 35 were closer than before". The first-edition limit of 75% closer was copied from `first-edition-325.md`, which had already passed 18 of 20. *Challenge:* "fixed in advance" is true of timing, but two of the three criteria could hardly fail. *Evidence needed:* state each criterion's prior probability of failing, given what was known; or add a criterion that could have failed, for example an upper limit on the share over 600 m.

**MAJOR 3: Instrument error is comparable to the effect it judges (measurement validity).** §5.4/Table 5: "two repeats 1.8 and 4.5 km from the first measurement". §7: "two repeats lay 3.2 and 7.3 km". Second-edition repeatability: "not measured". The large errors get different explanations by series. On the 1:25k they are "probably wrong matches" (§5.4). On the second edition they are no-ground-survey sheets (S5). On Pha Bo they are "a wrong match or a badly drawn spot". In none of these cases is the placement blamed. *Challenge:* this is asymmetric, post hoc attribution, and with three points per sheet a gross mismatch rate of roughly 10-25% directly drives the "over 600 m" criterion. *Evidence needed:* run the drawn second-edition repeat test; have a second operator score one blind test; report the gross-mismatch rate with an interval.

**MAJOR 4: A robustness check that fails is reported as if it did not.** §5.3: "The other 17 give a median of 187 m (108-480), with 3 over 600 m." The upper end of 480 m exceeds the 400 m limit in criterion 1, but the text says only "verdict unchanged" (and that remark refers to the other check). *Evidence needed:* state plainly that the sheets outside the relief pool fail the interval criterion, or explain why the overlap does not bias the result.

**MAJOR 5: An earlier first-edition blind test is left out (selective reporting).** `first-edition-325.md` (ledger row 48) tested the +480 m shift on 20 of 155 live sheets: 512 to 177 m, 18 of 20 closer, p90 995 to 1,015 m, and a fail when left sheets count as not closer (18 of 25). The draft cites only its repeats (§7). It covers a much wider population than the 46-sheet test, and it shows the tail did not improve. *Evidence needed:* report it in Table 4 or S6. Then say which placement the 219 live sheets carry, and which of them any blind test covers.

**MAJOR 6: Post hoc analyses presented as predictions.** §7: "a pattern we found afterwards. Our method predicts this trend." Contribution 2: "The reading of Clarke 1880 coordinates as WGS 84 explains its small north trend." The Clarke model (`review-analyses-2026-12-10.md`) was built on 10 Dec, after the pattern turned up on 8 Dec. The pre-set origin-pattern verdict was **KILL** (`origin-pattern-561.md`). The 112-sheet subset was declared exploratory, and on that subset the radial scale term was also killed (-81 m at 1,067 km). §7 and S6 leave that out. *Evidence needed:* remove the post hoc explanation from the contributions, report the scale kill, and state whether the ellipsoid model accounts for it.

**MAJOR 7: The 1:25k test shows less than is claimed (overclaiming).** Abstract: "reduced the median error ... from 534 to 77 m". §5.4 admits that B beats A whenever the eastward error exceeds about 240 m, so 10 of 10 was close to certain once A's 534 m was mostly eastward. The informative number is the fitted 505 m, from 30 points by the same operator who measured the 480 m. The test also has other weaknesses: no interval limit; 3 of 10 sheets over 600 m (30%, which would fail the 1:100k bar); a replacement outside the rule; an accepted planted value; and km-scale repeat failures. *Evidence needed:* present it as "the 1:25k carries a similar eastward offset (505 m fitted)", not as an accuracy result. Note that any shared cause (Paris constant, Clarke read as WGS 84, a common datum step) predicts the same outcome.

**MAJOR 8: "Committed before" cannot be checked by others (verifiability).** §9: "**[PENDING]** commit". According to the project map, the paper's branch has not been pushed since 7 Dec, so the 1:25k rule (8 Dec, 1.5 h before its result) and the origin-pattern rule (1 min before its result) exist only in local history, which can be rewritten. §7(4) and Use of AI: the first-edition criteria were approved only "by implication". *Evidence needed:* push now, or timestamp the rule hashes (OSF, OpenTimestamps), and list rule-commit and result-commit hashes in S6.

**MINOR 9: The 14-20" window (§4).** §4 says it was "fixed before either source was read". In `osm-check-561.md`, the window was written after the offset (16.3"/17.7") had been measured, centred on it, and after an AI summary of the Survey of India report had been seen. Say "set from the measured offset, before the primary text was read".

**MINOR 10: "explain 64-73%" (abstract, §5.2).** The records give a size equal to 64-73% of the measured offset. "Explain" goes beyond that. Use "account for", and note that the pre-set test returned "partly explained".

**MINOR 11: Unscorable sheets in the abstract.** "Both tests met their criteria" comes before "neither edition would meet the criteria". These sheets are not missing at random (§7), so give both verdicts equal weight.

**MINOR 12: Cost claim (§8).** "a small cost for a published estimate of error" leaves out code writing, AI supervision and rule drafting. These dominate, and another archive must pay them.

**MINOR 13: Citations.** Table 1 gives Vaienti 2025b for image keypoints; S7 gives 2025a. The MapEdge comparison uses "our settings" with two checks rebuilt from the paper, so it is not a fair test of MapEdge.

## Alternative explanations or paths left out

- **Shared operator and imagery bias.** The first-edition and 1:25k correction (480 m) comes from feature rounds by the same operator on the same imagery as the blind tests, so a constant click bias would cancel out of the test. (The relief-based 514 m and the feature-based 480 m agree within ~35 m, which limits this. Say so.)
- **Sources of the 200 m that remain.** Generalisation and symbol displacement at 1:100,000 (0.5-1 mm = 50-100 m), Esri orthorectification error in uplands, and features that have changed (rivers, coasts). These are not separated from placement error.
- **Origin remainder.** Deflection of the vertical at an astronomically fixed origin in hilly Tonkin could be several arc-seconds. It is named but not bounded with a gravity model (for example EGM2008 deflections).
- **Later networks.** Indian 1960 and Hanoi 1972 tie points at common trig stations, if national agencies hold them, would test the datum directly.

## Stakeholders not consulted

- Mapping agencies of Vietnam, Laos and Cambodia (trig station records, later datum ties).
- CartoMundi and IGN: the 11 cataloguing errors should go back to them.
- Users of earlier VMA positions: changes need a version note.
- People with local knowledge who could identify features on remote Lao and Cambodian sheets, the very sheets that end up unscorable.
- A second, independent operator.

## Observations that are not defects

- Departures, failed checks (Table 7) and unscorable-as-failure verdicts are reported openly. This is unusually candid.
- The relief-based correction does not depend on the operator, and it agrees with the hand-measured offset.
- The withdrawn per-sheet offsets (Figure 6) are a real, useful negative result.
- The pull test against the imagery window, though run after the fact, is the right check, and it comes out against the authors' interest on the 1:25k.
- The two archival sources agree on cause, sign and the decision to keep the error. This is good historical evidence in its own right.
