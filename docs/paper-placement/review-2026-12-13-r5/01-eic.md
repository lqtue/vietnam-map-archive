# Round 5, seat 1: Journal-fit reviewer (EIC), *Cartography and Geographic Information Science*

Manuscript: "What fit residuals miss: positional error in the georeferenced Indochina 1:100,000 series" (draft 9.4).
Checked against: `claim-ledger.md`, `supplement.md`, `docs/research/harm-test-325.md`, `type-odd-325.md`,
`corner-finder2-325.md`, `scripts/indochine100k/harm_test_325.py`, `work/placement/vma_place/route_325.py` and the
first-edition profile `work/placement/vma_place/profiles/indochine-100k-1st.json`.

## 1. Summary

The paper georeferences both editions of the SGI 1:100,000 map of Indochina (580 catalogue records) from their printed Bonne kilometre grid. It uses automatic steps that can abstain, with a single human operator for the cases they decline. It argues that residuals at self-referential control points cannot reveal two kinds of error, and it shows both with external evidence: 16 catalogue misfilings found from printed corner values, and a common offset of about 500 m west found by relief matching against GLO-30. It traces 64-72% of that offset to an origin-longitude error that the survey knew about and kept (SGI 1931; Survey of India 1948). Blind tests on random sheets, with criteria committed in advance, give a median sheet error of about 200 m on both editions after one translation per edition, with a long tail, a quarter of sampled sheets unscorable and a failed operator-repeat test. A fitted offset on the 1:25,000 Tonkin series (505 m) agrees with the correction (480 m), and a new non-inferiority test finds an automatic first-edition placement no worse than the operator's on 30 sheets.

## 2. Strengths

- **A sourced cause for a systematic error.** §3 quotes the SGI's own 1931 statement that the Mirador longitude "devrait subir une correction ... 400 mètres environ" and that the old values were kept, with a second, partly dependent account (Survey of India 1948). Archival explanation of a measured datum offset is rare in the georeferencing literature and gives the paper real interest beyond method.
- **Tests that could have failed, with failures reported.** Criteria are committed before measurement (§4, "the rule is committed to the repository before the data are collected"), and the paper reports failed or withdrawn checks: the operator-repeat test (§7), the spatial-pattern test (§7), the withdrawn per-sheet offsets with Figure 6 (§6), coastlines dropped (§5.2), the "would fail" rows in Table 4.
- **A clear demonstration of the central point.** §6: aligning corners cut the median edge gap from 7.0 to 2.5 m while the ground error stayed at 209 m. This is the best single illustration that internal agreement does not measure position, and it belongs near the top of the paper.
- **Positioning.** Table 1 sets the work against one study per route on the same axes (abstention, prior threshold, independent check). It makes the gap concrete without overclaiming, and §2 hedges the novelty claim to the searches made.
- **Practical numbers for users and archives.** §6 "Use of the corrected maps" and "Sample size" translate the results into what a user can rely on and what a tighter bound would cost (about 140 sheets, 4.5 h).
- **Reproducibility.** Code at a fixed commit, a claim ledger that ties every number to a file or command, and placements stored as IIIF georeference annotations (§4 "Storage"), so a correction is a change of control points, not a new raster.

## 3. Issues

**CRITICAL 1. The new first-edition material contradicts the older counts in §5.1.**
§5.1 "Grid cells" still says: "The kilometre values at the corners of 140 first-edition sheets gave the expected cell on 139. The remaining sheet, Kralanh (W), had a cataloguing error. The other three first-edition errors in Table 3 lay outside these 140 sheets." Table 3 now lists nine first-edition errors (six exchanged halves, three at 75-78 km), so "the other three" should be eight. And "139 of 140" cannot stand next to "Five ... were found only later, when a local reader went through all four corners of every sheet" unless the five lay outside the 140; the text does not say. **Fix:** rewrite the paragraph around the final count: how many sheets the original check covered, how many errors it found, how many the later reader found, and whether any of the later five were inside the 140 (if so, the 139/140 figure was wrong and must be corrected, not kept).

**MAJOR 2. The harm test does not compare against the "published placement", and the automatic version uses a different correction from the one in §4.**
§5.5: "compared it with the operator's published placement ... the median error was 130.5 m against 140 m." In the code, the first-edition profile sets `shift_m` = 514 E / -27 N (the second-edition correction) and `compare_shift_m` = 480 / -26; `route_325.sheets()` removes the 480 m shift from the live placement, and the harm-test rule says the live arm gets "the same shift added". Both arms therefore carry 514/-27. The comparison of corners is fair, but (a) the 140 m is not the error of anything published, and (b) the automatic first edition uses a correction that §4 Step 4 says belongs to the second edition, without comment. **Fix:** say in §5.5 that both arms were scored with the 514/-27 m correction, explain why the automatic version uses it, and either report the published-placement error (480/-26) on the same points or drop the word "published".

**MAJOR 3. The harm-test sample implies a lower first-edition error than Table 4, and the paper does not discuss it.**
Table 4 gives 190 m on the 46 *best-fitting* first-edition sheets. The harm test, on 30 random sheets from the 150 automatically placed, gives 140 m for the operator's corners (with the 514 m shift) and 130.5 m automatic. A wider population scoring lower than the best-fitting subset needs an explanation: the different shift, the sheets the detector accepts being easier, the feature-type prompt, or chance. Either way, the paper has a second, pre-registered first-edition ground estimate on a broader population and uses it only as a difference. **Fix:** report the harm-sample medians with intervals in §5.3 or §7 ("Uneven automation"), say which population they describe (sheets the automatic version accepts, so not random over the edition), and reconcile with 190 m. This partly answers the limitation "the first-edition sample also came from only 46 of 219 sheets".

**MAJOR 4. Scope: §5.5 now carries a second paper.**
The added paragraph brings in a new corner detector (trained on 100 sheets, 7 of 382 wrong), a new "local reader of the corner values" with planted cells, typed values for 38 sheets with fillers, and run counts (150, 188 of 218). §4 never describes the new reader (Step 2 describes only the vision-language model) and still says "three detectors were tested in turn". §7 still says "the detector that met its criteria abstained on 6 of 15 sheets" and that routing checks "will be reported separately", and the repository holds an outline for a separate automation paper. For CaGIS the paper's argument is about evidence and validation, not pipeline development, and the paragraph says itself that "the automatic version is development work and is not yet published". **Fix (pick one):** (a) cut §5.5's last paragraph to two sentences (design, result 0 of 30 harmed with its bound, pointer to the automation paper or a supplement section), and leave the detector and typing details to that paper; or (b) keep it, but add the new reader and detector to §4 and Table 2, update "three detectors" and §7, and give the reader's own test as a test, not as "accepted none of the deliberately wrong cells". I recommend (a).

**MAJOR 5. The harm-test conclusion is stated more broadly than the test supports.**
"On this edition, then, the operator's corner work did not improve positions on the ground." The test is non-inferiority with a 50 m margin on 30 sheets drawn from those the automatic version *accepted*; the bound on harmed sheets is 9.5%; the declined 68 sheets are not covered. **Fix:** "On the sheets the automatic version accepts, the operator's corners did not measurably improve positions (0 of 30 harmed by more than 50 m; bound 9.5%)."

**MAJOR 6. The typed sheets are presented as placed but are not covered by any ground test, and an amendment is omitted.**
"Typing the printed values of 38 sheets ... (18 of 18 typed correctly), placed them as well, so 188 of 218 sheets are placed." The harm-test rule says it "does not cover the sheets typed by a person". The ledger notes that the typing rule was "amended after the result for false-origin sheets and one slip", and the typing results record six contradictions with the catalogue. None of this is in the text. **Fix:** say the 38 typed sheets have no ground test, report the after-the-result amendment (this paper's own rule in §4 is to label such changes), and report the contradictions.

**MAJOR 7. The conclusion's thesis does not fit the misprint.**
§8: "Sixteen sheets would have fitted grid cells that were not theirs, and one sheet misprints its own frame. Independent evidence revealed both errors." The misprint was found by checking the print against itself (§5.1: "A check of the print against itself, not against the catalogue, finds this kind of error"), which is internal evidence. "Both" was written when the two errors were misfiling and offset; it now reads as if the misprint was found externally. **Fix:** reword so the misprint is credited to a self-consistency check of frame size against labels. Better still, use it to sharpen the thesis: some internal checks (size against labels) do catch errors; what internal fit cannot catch is a common offset or a consistent misfiling.

**MAJOR 8. Originality is framed on a point the paper itself calls true by construction.**
The title and opening sell "what fit residuals miss", but §6 concedes that "in our workflow this holds by construction", and §2 cites Jongepier et al. (2016), Blakemore and Harley (1980) and Affek (2013) for the same principle. A CaGIS reviewer will say the principle is known. What is new is (i) the measured size of a documented, deliberately retained origin error on a whole national series, (ii) pre-registered blind random-sheet tests with planted checks on the operator, and (iii) the cross-series check. **Fix:** lead the abstract and contributions with (i) and (ii), and present the residual point as motivation. Consider a title that names the finding, for example the offset and its archival cause.

**MINOR 9. Abstract order.** "A later blind test of an automatic placement ... (0 of 30). The share of sheets over 600 m, however, met its limit only as a point estimate ..." The "however" now seems to qualify the harm test, but it refers to Table 4. **Fix:** move the harm-test sentence after the limitations sentence, or after the 1:25,000 sentence.

**MINOR 10. Sheet counts.** The first edition is 220 records (§3), 219 public (§9), 218 in §5.5 and 46 "of 219" (§7). **Fix:** give the denominator once and say why it is 218 in §5.5.

**MINOR 11. Table 3, first-edition row.** It lists four names (Phu-Diên, Vang-Vieng, Xieng-Khouang, Xieng-Thouang) as "3 pairs, 6 sheets". **Fix:** list the three pairs explicitly. Also say whether the "two other first-edition records [that] pointed to the wrong scan" are inside or outside the 16.

**MINOR 12. Evidence grade of the 16.** The ledger grades the exchanged halves and Vang-Vieng as B ("reader + grade labels, no person"); only three first-edition errors were confirmed by the author's blind look. "The printed coordinates revealed 16 sheets" reads as uniformly confirmed. **Fix:** add a clause, for example "(10 confirmed by eye, 6 by the reader and printed grade labels agreeing)", with the true split.

**MINOR 13. Thakhek: an alternative reading.** `type-odd-325.md` records "a misprint (or label the standard cell line, not the extended frame)". The paper says only "the labels are therefore wrong". An extended sheet whose west label marks the standard cell line is a different finding from a misprint. **Fix:** give both readings, or drop "misprint" for "labels that disagree with the frame". Also state what makes the live frame (127.5 km) "right" beyond the scan geometry: neighbours or ground points.

**MINOR 14. Unchecked sources.** The ledger marks the NIMA TR8350.2 datum-table statement "from memory [CHECK before submission]" and the Survey of India misclosure figures "page image not checked". **Fix:** verify both or remove them before submission.

**MINOR 15. Length and density.** At about 9,900 words with dense numerals, the paper is long for CaGIS (check the current limit). Material that does not carry the argument (MapEdge comparison, §5.5 timing detail, deflection discussion in two places) could go to the supplement. The deflection is treated in both §5.2 and §7 with slightly different emphasis; keep one.

**MINOR 16. Self-citation.** Lê (2026) is an unpublished GitHub manuscript, cited for a 1.0% bound that the related-work section uses as evidence. **Fix:** deposit it (preprint with DOI) before submission, or flag it as unpublished where used.

## 4. Specific check: the draft 9.4 additions

**Fit with the argument.** The catalogue errors fit well: five more misfilings, which no move revealed because those sheets "had been placed for the first time at their printed cell", are a strong example of the paper's claim that a misfiled sheet fits its wrong cell equally well. The Thakhek misprint fits less well. It is an internal error found by an internal check, so it cuts against the conclusion as worded (Issue 7). It earns its place only if the paper uses it to separate which internal checks work from which cannot. The harm test is a well-designed, pre-registered non-inferiority test (rule committed before the draw, seed, planted repeats, conservative imagery window centred on the live placement), but it answers a question about automation, not about what external evidence finds. It fits the automation paper better (Issue 4).

**Development or validation.** The paper labels the automatic version "development work and ... not yet published", and the harm test itself is validation-grade. But the surrounding claims mix the two. The detector's "7 of 382 wrong" is a test result. The reader's "accepted none of the deliberately wrong cells planted on every sheet" is a development result: the ledger grades it "A (development)", and the reader went through v3 to v11 with plant checks amended after results. The typed values went through a rule amended after the result. None of this is labelled in §5.5, against the paper's own rule (§4: "we label them as made after the fact"). **Fix:** label the reader and typing results as development, and keep "validation" for the harm test alone.

**Inconsistencies created.**
1. §5.1 "139 of 140" and "the other three first-edition errors" against nine first-edition rows in Table 3 (Issue 1).
2. §4 "three detectors" and §7 "abstained on 6 of 15" against the new detector in §5.5 (Issue 4).
3. §4 Step 4 gives 480/-26 m for the first edition; the automatic version and both harm-test arms use 514/-27 m; §5.5 calls the comparison arm "published" (Issue 2).
4. The 190 m first-edition headline (best 46 sheets) against 130-140 m in the harm sample (Issue 3).
5. Abstract and §8 "Independent evidence revealed both errors" against the misprint found by a self-check (Issue 7).
6. §7 still says routing checks "will be reported separately", while §5.5 reports part of them.
7. Counts 218, 219 and 220 (Issue 10).

The arithmetic checks out: 0 of 30 gives a one-sided 95% bound of 9.5%; 7 + 9 = 16; the Thakhek frame of 6,374 by 6,060 px at 121.5 px/km gives 52.5 by 49.9 km, as stated.

## 5. Recommendation

**Major revision.**

The core contribution suits CaGIS and is honest: a documented, deliberately kept origin error measured on a whole national series, and pre-registered blind tests that report their own failures. Draft 9.4's additions bring new internal contradictions (the 139/140 count, detector history, the shift used in the harm test, the "independent evidence" conclusion), and they widen the scope toward pipeline development that the paper says is unpublished. Fix the counts, state the harm test's shift and population, label development results as such, and move most of the automation detail to the planned companion paper; after that, the paper should need only minor work.
