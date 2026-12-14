# Journal-Fit Review (associate editor, CaGIS)

**Recommendation: Major revision.** Confidence 4 of 5. NOT_CALIBRATED.

## Summary

The paper georeferences both editions of the French Indochina 1:100,000 and checks the positions against evidence outside the fit. The topic suits CaGIS, which has published work on automated georeferencing that the paper cites. The design is worth publishing. The draft is not ready: newer results sit beside older text that denies them, the only figure is out of date, and the reader must work hard to learn what the paper contributes.

## Strengths

1. **Blind tests on random sheets with marks set first** (§5, §7), now including two tests of the pipeline's own output.
2. **Candour.** The matched-shift rescore, the failed methods, and "it flagged 1, passed 5" build trust.
3. **Findings an archive can use** (§8): named catalogue errors and the Thakhek sheet that contradicts its own labels.
4. **An explained offset**, tied to the survey's 1931 account, with the unexplained part stated.
5. **A clear limit on planted errors** (§2): they are not an error rate among accepted sheets.

## Weaknesses

1. **CRITICAL. The paper contradicts itself on its main tests.** §7 reports that all 35 typed and twin-placed sheets were blind tested (190 m). But §12 says "35 have no blind ground point"; §7 Typing says "a test of them is prepared"; §5 says "Four first-edition numbers are T" although Table 4 now shows more; Supplement S7 says "not yet for the pipeline's output". A reader cannot tell which is true. Fix: rewrite these passages and read the whole draft once for stale text.

2. **MAJOR. Figure 1 is out of date.** It shows "127 accepted, 4 not" (§8: 125 of 131), "311 sheets: no operator" under the corner stage alone, and stages (Offset, Blind test) unlike those in Table 2. Fix: redraw from the reference run.

3. **MAJOR. No maps.** A cartography paper on map placement shows no sheet, study area, offset or error. Fix: add (a) coverage by how each sheet was placed, (b) offset vectors, (c) blind errors on a map, (d) one sheet before and after. Panel (a) can carry contribution 1.

4. **MAJOR. The river check (§8) muddles the paper as it stands.** It is not in Table 2 or §5, moves nothing, and arrives after the blind tests as a fourth kind of evidence. The draft never states its marks or says the 80-sheet test passed. On known bad sheets it flagged 1 of 13 and passed 5, yet the abstract and the last sentence of §13 say it "found six" sheets 0.7-2.1 km off. The support is overlays inspected by the AI, with one sheet ambiguous. "162 within 300 m" will read as accuracy, yet the check passes some bad sheets. Fix: keep it as a short subsection, "a screen for gross errors"; blind-click the six flagged sheets (only Chong Kal (E) has been clicked); say a pass proves little; move its offshoots in Table 7 to the supplement; drop it from §13's close and shorten it in the abstract.

5. **MAJOR. The structure hides the results.** Splitting by edition puts the 30-sheet test, mostly second-edition sheets (22 of 30), under "Results: first edition"; Table 3 omits it. The offset is applied in Table 2 and §6 but explained in §8. Fix: order as catalogue and cells; the offset; ground accuracy (one table of all blind tests: placement tested, sample, n, median, share over 600 m, grade); routing; the person's time.

6. **MAJOR. The contribution is stated as outputs, and the gap is unclear.** "Georeferenced positions" is not a research contribution, and a search summary of the journal's aims says data acquisition should not be the primary focus (I could not open the page). §1 says machines "are judged mostly by their own fit", then lists official outlines and manual georeferencing, which are not the fit. "Automatic georeferencing is judged by how well it fits... we test the second... and show what the first misses" does not parse. Fix: lead with the transferable method (abstain, plant, fix rules, blind-sample) and what it found that residuals could not; narrow the gap to what Table 1 supports.

7. **MAJOR. §10 does not match its own table.** Contribution 4 says "Eleven"; Table 7 has 15 rows. "The planted-error test caught each of these" is false: the southern Laos offsets failed at a sheet edge, moving sheets failed in simulation, the join check failed its own test. "Most failures share a cause" is also unsupported. Fix: recount and group by how each failed.

8. **MAJOR. An agreement is not explained.** §6 says all 311 placed sheets lie within 10 m of the published placement, while the operator's corners moved 14 sheets by more than 50 m. The reader cannot reconcile these. The code shows the run fails its gate if any of the 14 is placed; they are all routed out, by checks developed on them. Fix: say so, and that the agreement is partly built in.

9. **MAJOR. Title, abstract and length.** The abstract is about 365 words, dense with counts, and uses "the twin" and "passed their marks" undefined. Fix: about 200-250 words: problem, method, three results (catalogue errors, offset, blind error), one limit. "Automatic" in the title overstates a paper with typed values and operator-based published positions; try "Georeferencing a colonial map series with abstaining automation: accuracy tested outside the fit". The text before the references is about 10,000 words (17-page PDF); I could not check the journal's limits (publisher refused the fetch). Cut §10 and the run-version detail.

10. **MAJOR. Evidence is not yet citable.** The reported runs are unpublished, the DOI "will follow", a key component rests on an unpublished manuscript (Lê 2026), and the claim ledger, said to list every number, has no rows for the two fresh tests. Fix: deposit before submission and complete the ledger.

11. **MAJOR. The supplement is stale.** It points to sections that no longer exist (§4 step 2, §5.3, §5.4), repeats two paragraphs in S6, and S11 is promised as a chart but holds none. Fix: renumber, deduplicate, add the chart.

12. **MINOR.** Table 8 precedes Table 7. Table 6 stops at 13 December, so omits the fresh test sittings (14 December). §8 says one exchanged pair was swapped at deposit; Table 5 says two. The 1:25,000 map appears unannounced. Explain 218 run sheets against 220 records. Use one of "person", "operator", "author". Prepare an anonymised copy for review.

## Questions

1. What should a reader take to another series: the design, the thresholds or the code?
2. Why do edge warnings remain in Table 2 when the join check "failed its own test"?
3. Which positions can a user download today, and do they match the tested ones?
