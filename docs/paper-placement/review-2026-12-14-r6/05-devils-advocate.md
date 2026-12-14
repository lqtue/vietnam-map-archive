# Round 6, seat 5: Devil's Advocate

Manuscript: draft 10, "Georeferencing a map series by machine, and measuring the result: two editions of the Indochina 1:100,000" (`docs/paper-placement/draft.md`, commit 2039142e).
Read: draft.md, supplement.md (parts), claim-ledger.md (parts), `docs/research/` records on the harm test, grid test, twin check, automatic rerun and blind test, git log. No review folder read.

## Strongest counter-argument

The paper makes two claims: the pipeline places most sheets of two editions by machine, and its measurement design tells which results to trust. Neither is measured against the ground in the way the abstract suggests.

The "about 200 m" figure does not measure the pipeline. On the second edition it is a blind test of the *published* placement, whose correction was fitted partly on the test sheets (10 of 27 are in the 119-sheet relief pool). On the first edition it is a test of the *pre-study grade-line placement*, run on 20 sheets drawn from the 46 that passed a 30 m fit bar. That sample is not random, and the correction it uses was measured on the other edition. No baseline is given. Corner work did not move the ground error (209 m either way, §11), so a catalogue-cell rectangle plus one shift might score about the same. If so, the 200 m belongs to the maps and the survey, not to the machine.

The router's "harm" is defined against the operator's placement, so it can only see where the machine and the operator disagree. The blind test shows what it cannot see: 4 of 27 random second-edition sheets are 1.0-2.1 km off (air-photo sketches and mosaics), and nothing flagged them. That is about 15% of sheets wrong by more than 600 m and placed silently, inside a design that says it "says which sheets it could not place".

On the first edition, the one test (harm) compares the machine to an operator whose corners trained the machine. Its trained parts did not transfer. The planted-error bounds cover only the error kinds the authors thought to plant, and the reader versions were chosen by passing those same plants. So the design shows which results agree with the authors' own earlier results. It does not yet show which results are right.

## Issues

### CRITICAL

**C1. "About 200 m on both editions" is not a pipeline result and not from random sheets on the first edition.**
Abstract: "After one correction per edition, blind tests on random sheets measured a median error of about 200 m on both editions." Conclusion repeats "the median ground error is about 200 m".
- First edition: Table 4 gives "median 190 m (135-260) on 20 of the 46 best-fitting sheets". The draw (`grid-test-325.md` §Draw) took sheets "whose grade-line fit passed the 30 m bar". That sample is selected for fit quality and so is not random over the edition. It also tests the grade-line placement made before this study (§3: "159 first-edition sheets had been placed from their printed grade lines"), not run v0.11.
- "One correction per edition" is misleading for the first edition. The ledger (row "1st-edition correction source") says +480/-26 comes "from both feature rounds pooled, n = 59". Those rounds were measured on second-edition sheets (`osm-check-561`). The first edition has no correction fitted on itself. And §8 says the second round "left 43 m (T)" after the correction was fixed, yet that same round then went into the pooled first-edition shift.
- Second edition: the 201 m is for the published placement with the relief correction (514 E). Ten of the 27 scored sheets are in the 119-sheet pool that fitted that correction (ledger row "Pool overlap"). Outside the pool: 187 m (108-480), 3 over 600 m. §6 does not say this.
- No baseline. §11 shows corner alignment left ground error at 209 m. The paper never reports catalogue rectangles + shift on the same blind points. Without that number, the reader cannot tell how much of the 200 m the machine bought.
Fix: in the abstract and conclusion, state that the figure applies to the published placements, give the first edition's sample frame, report the borrowed correction, add the rectangle baseline, and either lead with the out-of-pool 187 m or report both.

**C2. The router cannot see errors the operator shares, and the blind test shows them.**
§6: "A harm sheet is one the pipeline would place wrongly without a person: the 7 misfiled sheets, and 14 sheets whose automatic placement lies more than 50 m from the published one." Contribution 1: "says which sheets it could not place."
- Harm is measured against the published placement. The paper admits that published placement is not truth: "the blind test cannot say whether the operator's corrections improved positions on the ground" (§6). So "19 of 21 caught" partly measures agreement with the operator, not correctness.
- Errors common to machine and operator cannot become harm sheets. In the blind sample, Pha Bo (E) 2,112 m, Srépok (W) 1,760 m, Kratié (E) 1,380 m and Chamnop (W) 1,050 m (`blind-test-561.md` l. 90) all passed the router. That is 4 of 27, roughly 15% of the series by this sample, wrong by over a kilometre with no flag. Two of them got *worse* under the correction (l. 91).
- The paper mentions "4 of 27 sheets over 600 m" but never ties it to the router. A reader will take "routes 33 to a person" to mean the other 314 are trustworthy.
Fix: report the router's recall against *ground* harm (sheets over some ground threshold in the blind sample). By this sample it is 0 of 4. Then either explain why these sheet types (air-photo sketches, mosaics, per `blind-test-561.md` l. 102) cannot be routed, or add a lineage check. The margin reads already record survey kind.

**C3. "Places 154 by machine" on the first edition is presented as a result. The evidence is development plus one circular test.**
Abstract, Contribution 1 and Conclusion all state "154 ... by machine" as a plain result. The caveats come only in later sentences.
- Table 4: every row behind the 154 is D (detector v2 passed only after an amendment; reader v11 was picked after v8, v10 and v13b failed; the typing rule was amended after its result; run v0.11 is D).
- The one T test, the harm test, compares the machine with the operator. It is not a ground test: harm = "more than 50 m worse than the operator's". The detector learned from that operator's corners. 17 of 30 sheets were in its training or validation split. On the 13 unseen sheets the bound is 21%. The rule itself notes "the modern view is centred with the live placement, which can only pull clicks toward live" (`harm-test-325.md` §Sample).
- The harm test sampled run v0.7's 150 automatic sheets (`harm-test-325.md` §Sample), not v0.11's 154. The 4 twin sheets and anything else that changed between v0.7 and v0.11 are untested. §7 says "the 129 that the automatic run placed" without naming v0.7.
- The frozen worker failed to transfer (corners FAIL; cells fix 15%). §7 itself concludes "the trained parts do not" transfer.
Fix: in the abstract and Contribution 1, write the first-edition count as development ("in a development run, 154..."), name v0.7 as the tested run, and say "level with the operator" rather than imply correctness.

### MAJOR

**M1. Planted-error bounds cover only the planted error kinds, and the plants also served as a selection filter.** §5: "The count of planted errors accepted ... is the rule's wrong-accept rate." The plants are neighbour cells, W/E swaps and 15-50 px slips. The errors that actually turned up were of other kinds: false-origin turned labels (typing rule amended), a self-contradicting misprint (Thakhek), odd frames, a sheet misfiled in both editions (Kralanh (E)), and air-photo-based sheets 1-2 km off. Plants model none of these. Also, at least 13 reader versions were tried, and the survivor was kept because it accepted 0 plants (v8, v10 and v13b each "failed by one"). Once you select on the plant set, it becomes a tuning set, and "0 of 1,568" is the result of that choice, not a bound. Plants on the same sheet are not independent either, so a bound computed from 1,568 overstates the effective sample. Say "bound on planted neighbour/swap errors, after selection", and report the number of versions tried.

**M2. The twin is not independent of the catalogue.** §4: "It is a witness independent of both the catalogue and the sheet's own print." The mosaic is made of second-edition sheets placed in their *catalogue* cells unless something contradicted them (Table 2, `twin-check-325.md` l. 75). Both editions were catalogued by one holder (CartoMundi), and Kralanh (E) is misfiled in both. An error that runs through both catalogues confirms itself. The 7 known second-edition misfiles were removed from the mosaic by hand, so the fresh test never faced an unknown shared misfile. Say "independent of the first edition's catalogue record" and state the shared-cataloguer risk.

**M3. Pass marks that pass a failing tail.** §6: "The test met its pass marks, but the upper end of the exact interval on the share of sheets over 600 m (34%) exceeds its 20% limit, and 8 of 35 drawn sheets could not be scored." §12 adds that if the unscorable sheets failed, "the test would fail". The test passes only because its pass mark ignored the interval. The headline should not be "met its pass marks". Report the tail result as inconclusive.

**M4. One person as designer, operator, clicker and judge; the repeat test failed.** §12: "3 points did not repeat, more than the limit of 2, so that test failed"; 7 of 44 repeats were over 500 m apart. The same person wrote the rules, had seen the sheets, gave the operator corners the detector learned from, and clicked the blind points. Blinding by displaced imagery does not remove memory of the sheets. The abstract never mentions the failed repeat.

**M5. The second-edition "placed by machine" count also rests on D.** Table 3 grades the packaged run (314) and the router D. The abstract gives "places 314 sheets with no person" and "caught 19 of the 21" with no grade. The one T ground test (201 m) is of the published placement. That the published and automatic placements score the same on those 27 sheets comes from a later rescore (`automatic-rerun-561.md`), and the ledger notes the two "310" sets were never checked to be equal (row "310 appears twice").

**M6. "About 9 hours" leaves out most of the human cost.** §9 excludes "the writing of rules and code, the supervision of the AI assistant and computation", and 334 of 560 minutes are inferred. The per-sheet figures divide by 348 and 219, the published counts, not the pipeline's 314 and 188. For an archivist deciding whether to adopt the method, the left-out hours are the real cost. Either estimate them or move the 9 hours out of the abstract.

**M7. The "so what" for other series is weak.** The method needs one regular projected grid with printed kilometre values, a sheet index with standard cells, and a second edition on the same grid to act as twin. Many series lack these. The trained parts failed to move even to the sister edition and to the 1:25k ("median 118 px off"). §11's "implications for archives" (abstain, plant, pre-register, blind test) is the transferable part. That is a measurement protocol, not a pipeline. The title and Contribution 1 lead with the pipeline.

**M8. The comparison to other methods is uneven.** Table 1 judges other studies by whether they ran "independent check on random sheets". This paper's own first-edition ground test does not meet that bar (C1), and its second-edition test is of the published placement. The only head-to-head is MapEdge on 20 corners. The no-abstention claims ("Our searches found no georeferencing study that uses either idea") rest on the authors' own searches.

### MINOR

- §8 "On 131 hilly second-edition sheets, 127 matched (T)"; the ledger row "Heights under the grid placement" says "125 of 131 pass the null test". Reconcile.
- §8 "480 m west, 30 m north" next to the correction "480 m E, 26 m S": the sign convention (feature vs sheet) is never stated, which invites confusion.
- Table 5 counts 16 "cataloguing errors", but "file names show two exchanges came with the scans". Those are scan-file errors, not catalogue errors. Kralanh (E) is one physical place counted once per edition. Count by kind.
- Table 3 grades "Operator's corners against automatic corners" T. That row is a description with no pass mark, so T/D does not apply.
- Table 3 "1 of 77 ... failed its bar by one corner", yet the detector is used. Say plainly that a failed component is in production behind the frame checks.
- Table 7 "Join check (sheet edges) | failed its own test |" has an empty "Why" cell.
- §6 never names the four sheets over 600 m or their lineage (air-photo sketches, mosaics). That is the most useful sentence a user could get.
- Abstract "an offset of about 500 m that survey records from 1931 explain in part": the second source (Survey of India 1948) "probably drew on French sources" (§3), so the two records are not independent witnesses to the 64-72%.

## Ignored alternative explanations

1. **The maps set the error, not the pipeline.** Pipeline and operator differ by about 5 m (harm test), and corner alignment does not change the ground error. The ~200 m median is then the sheets' own drafting and survey error plus the unexplained ~150 m. If so, the pipeline's value lies only in cell assignment and in catching catalogue errors, and the paper should say so.
2. **The relief correction partly fits the test.** With 10 of 27 blind sheets in the pool, part of the gain from 586 to 201 m is in-sample.
3. **The harm test's tie may come from shared training.** The detector learned the operator's corners, so "level with the operator" is what you would expect whether or not both are right. The 13 unseen sheets are the only exception, and they are few.
4. **The twin agrees because the catalogues agree.** Agreement between editions may reflect one cataloguer's cell assignment, not two witnesses.
5. **Unscorable sheets are not missing at random.** Sea, remote hills and very wrong placements are hard to score. The paper admits this but still reports the medians as the result.
6. **The router's low false-flag rate may follow from its tuning ground.** Cut-offs were cross-validated on the same 348 sheets whose harm labels came from the operator, so the 3.7% rate may reflect operator habits rather than map faults.

## Missing stakeholder perspectives

- **The holder (IGN/CartoMundi).** Sixteen claimed errors are reported in a paper before the holder has seen or answered the holder report (draft, not sent). The holder may know why sheets sit where they do: reissues, joint sheets, or their own numbering.
- **Users of the published positions.** The paper does not say which public sheets carry which tested error, or that about 15% may be over 600 m off with no warning on the site (§11: "VMA does not yet show it").
- **Archivists weighing adoption.** They need the full cost, including code, AI supervision and rule writing, and a statement of which parts need retraining for a new series.
- **Vietnamese, Lao and Cambodian users.** "Research, not boundary questions" is stated once. Some of these sheets cover contested border zones (Annamite border, Kralanh), where a 1-2 km silent error matters.
- **A second, independent operator.** No result has been checked by anyone but the author.

## Observations that are not defects

- The T/D labelling is honest and rare. Most of this review relies on the paper's own admissions (§7 transfer, §12 limitations, the matched harm rescore replacing the flattering 130.5 m).
- The matched-shift rescore, the reported twin KILL, and the 11-row failure table show real discipline. Table 7 alone is worth publishing.
- The catalogue-error finding (cells that fit perfectly and are 75 km wrong) is the strongest result here and does not depend on any contested number.
- The archival account of the 400 m origin shift, which the SGI recorded and kept, is a real contribution to the history of the series.
- Storing placements as annotations, so one change re-places a whole edition, is a sound design choice.
- Rules committed before data, with hashes and the commit order kept, make every point above checkable. That is why this review could be written.
