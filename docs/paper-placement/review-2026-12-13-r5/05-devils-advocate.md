# Round 5, seat 5: Devil's Advocate (draft 9.4, "What fit residuals miss")

Blind seat. Read: draft.md, claim-ledger.md (9.4 rows), and the records `harm-test-325.md`, `type-cells-325.md`, `type-odd-325.md`, `holder-report-indochine-100k.md`, `corner-finder2-325.md`, `corner-audit-325.md`, `km-reader-local-325.md` (v7 section), `place-61-325.md`, `new12-561.md`. Checked: `work/indochine-100k/harm-test-325/{draw,score}.json` and `corner-audit-325/split-v2.json`.

## Strongest counter-argument

The new §5.5 says that a placement made "without the operator's corners" matched the operator's on 30 blind sheets, so "the operator's corner work did not improve positions on the ground." The records show the automatic placement was built on the operator's corners. The corner detector was trained with the live (operator's) corners as labels (`corner-finder2-325.md`, "Labels: the live corners"). At run time it looks only inside a 600 px window centred on each live corner (`corner-audit-325.md`: "centred on the live corner"; `corner-finder2-325.md`: "this measures refining, not finding from nothing"). Of the 30 harm-test sheets, 14 were in the detector's training set and 3 in its validation set. Only 13 were held-out test sheets (draw.json against split-v2.json). The two placements differ by a median of 17 m per sheet, which is less than the operator's own repeat spread of 12 to 90 m. So the test compares the operator's corners with a smoothed copy of them. It shows that the copy is no worse. It cannot show that the operator's work added nothing, because the copy could not exist without that work, and on almost half the sample it was fitted to it.

The same pattern runs through the other 9.4 additions. Each is a good engineering result, written up as a stronger claim:

- The count of catalogue errors went from 11 to 16. Six of the new first-edition entries rest on a machine reader plus grade-label readings from reader v7, which failed its own plant check and was dropped. The ledger itself grades them B.
- The Thakhek "misprint" is one reading of a label. The record names an alternative (a label on the standard cell line of an extended sheet) that the paper drops.
- The 38 typed sheets are counted as placed, but the harm test did not cover them, and their typing rule was changed after the result.

None of this touches the 2nd-edition headline (201 m). But it weakens the abstract's new sentence and the claim, made in §5.5 and §7, that automation now stands up on the first edition.

## Issue list

### CRITICAL

**C1. §5.5's automatic placement is seeded by the operator's corners and trained on them, so "did not improve positions" is circular.**
- Dimension: logic and validity.
- Location: §5.5, "the first edition was placed again without the operator's corners ... On this edition, then, the operator's corner work did not improve positions on the ground." Abstract: "A later blind test of an automatic placement ... found no sheet more than 50 m worse than the operator's." §7: "a later blind test found the automatic placement no worse than the operator's."
- Why: the detector's labels are the live corners, and its search window is centred on the live corner. 17 of the 30 harm-test sheets were in its training or validation split, and only 13 are held-out test sheets. The two placements differ by a median of 17 m per sheet, and the biggest gaps are -123 m and +30 m. That is inside the operator's repeat noise. So the test is non-inferiority of a refinement against the thing it refines. "Placed without the operator's corners" is false as written.
- What would fix it:
  - Say that the windows and labels come from the operator's corners.
  - Report the result on the 13 held-out test sheets separately.
  - Drop the sentence "did not improve" (the test design cannot show equivalence or that the work was useless).
  - Or rerun with windows seeded from the catalogue cell.
- The abstract sentence should then be qualified or removed.

### MAJOR

**M1. The five new catalogue errors are not held to the standard of the original eleven.**
- Dimension: evidence standard.
- Location: §5.1, "The printed coordinates revealed 16 sheets"; Table 3, first-edition rows; Abstract and §8, "sixteen".
- Why: by the ledger's own grades, three first-edition sheets were confirmed by the author's blind look (grade A). The exchanged halves and Vang-Vieng rest on "reader + grade labels, no person" (grade B). The grade-label witness is reader v7, which failed its amended plant check by one and was dropped (`km-reader-local-325.md`). Its "side finding" that confirms the swaps came from a reader the project had itself rejected. The holder report also lists these pairs with no printed values ("Add the printed values of the three exchanged pairs": still open). An earlier record (`tick-blind-gate-325.md`) supports the swaps for Xieng-Khouang and Phu-Diên through the tick reader. Vang-Vieng appears to rest on less.
- What would fix it:
  - Split Table 3 by the kind of evidence (person's blind look / two machine witnesses / one).
  - Or get a blind look at the six swapped-pair crops before calling them established.
  - Also say whether a W/E swap is a footprint error in the catalogue or a mix-up between record and scan. The paper already blames scan mix-ups on "the files" for two other records.

**M2. Internal contradiction left over from 9.3.**
- Dimension: consistency.
- Location: §5.1, "The remaining sheet, Kralanh (W), had a cataloguing error. The other three first-edition errors in Table 3 lay outside these 140 sheets."
- Why: Table 3 now lists nine first-edition errors, so it should say eight. The "five found only later" also needs naming. The text does not say which five. A reader cannot tell whether they sit inside the 140 sheets for which "139 gave the expected cell." If they did, that statement would be false.

**M3. The Thakhek "misprint" is one interpretation, stated as fact, while an alternative is on record.**
- Dimension: alternative explanation and overreach.
- Location: §5.1, "The labels are therefore wrong, and the published frame (west edge at 127.5 km) is right." Abstract and §8: "one sheet misprints its own frame".
- Why:
  - `type-odd-325.md` itself says the west labels are "a misprint (or label the standard cell line, not the extended frame)".
  - Thakhek is an extended sheet in both editions. `new12-561.md` measures the 2nd-edition Thakhek at 52.4 x 50.0 km, with "map content outside the frame".
  - A label giving the standard 112.5 km cell line on an extended frame is a printing convention, not an error.
  - The 1st-edition Thakhek also failed its 30 m grade-fit bar, so the "published frame" the paper calls right was "placed with a failed fit" and widened 15 km west (`place-61-325.md`). Thakhek was excluded from the blind test.
  - The aspect-ratio argument (52.5 x 50 at one scale) is sound for the frame's size. It says nothing about where on the ground the frame lies, or about which reading of the label is right.
- What would fix it: say "the labels disagree with the frame's size", give both readings, and keep it out of the abstract unless the label position is checked against the grid lines inside the frame.

**M4. Post-hoc amendments to the typing rule are not disclosed.**
- Dimension: post-hoc reasoning presented as planned.
- Location: §5.5, "typing the printed values of 38 sheets, blind and mixed with filler crops of known value (18 of 18 typed correctly), placed them as well, so 188 of 218 sheets are placed."
- Why: after the cell-typing result, the rule was amended in two ways (`type-cells-325.md`, "Amendment after the result"):
  - a conversion for false-origin labels, which moved Borikhane (W), Borikhane (E) and Battambang (W) from "contradicts" to "fixed";
  - the author's typed value for Viêt-Trì (W) was replaced by Claude's reading of the crop.

  So the typed set includes a model's reading standing in for the human value it was meant to check. The odd-sheet check also judged the typing against a frame "taken from the live placement, which came from Claude's earlier reads". "Fixed" therefore means agreement with an earlier machine reading, not independent confirmation of the ground position. Finally, the harm test explicitly "does not cover the sheets typed by a person". "Placed them as well" implies a validation they never received.
- What would fix it:
  - Report 170 placed under the frozen rules and 188 after the amendments.
  - Name the amendments.
  - State that the 38 typed sheets have no ground test.

**M5. The harm test's comparison is not "the operator's published placement".**
- Dimension: accuracy of description.
- Location: §5.5, "compared it with the operator's published placement".
- Why: the rule defines e_live as the live placement with its shift removed and +514/-27 added. That is the 2nd-edition correction, not the 1st-edition +480/-26 that §4 says is used. The figures 130.5 and 140 m therefore describe neither the published 1st edition nor what a user sees. They also cannot be compared with Table 4's 190 m.
- What would fix it: say so, or rescore both placements under +480/-26.

**M6. Selection: the harm test samples only sheets the automation accepted, and the conclusion is stated for the whole edition.**
- Dimension: overgeneralization.
- Location: §5.5, "On this edition, then, ...".
- Why:
  - The population is the 150 sheets that passed every automatic check, minus earlier test sheets. These are the easy sheets by construction.
  - The 68 declined sheets are where corner work matters: misses of 140 px and 52 px, paper stretch, odd frames.
  - The statement should be scoped to "sheets the pipeline accepts".
  - The same sample also has 3 of 30 sheets over 600 m under the live placement (Kon-tum (E) 649, Cam-Ranh (W) 621, Pak-Hin-Boun (E) 826), plus several at 430-550 m. §5.5 reports only medians.

**M7. Imagery window centred on the reference placement.**
- Dimension: measurement bias.
- Location: §5.5 (not mentioned). The rule says: "The modern view is centred with the live placement."
- Why: the rule calls this "conservative" for harm. That holds only for the harm bar. It biases e_live down and so favours the comparator. But it also means the absolute 130.5 and 140 m are not blind in the sense of Table 4's 1st-edition test, where the window followed the uncorrected placement. With the two placements 17 m apart, any pull applies to both alike, which makes the test even less able to separate them.
- What would fix it: disclose the window and its effect in §5.5.

### MINOR

- **m1.** §5.5, "a corner detector trained on 100 sheets (test: 7 of 382 corners wrong ...)". The 7 is the count after an amendment made after validation. As scored against the original reference it was 26 of 382 (6.8%), a fail. One filler, if counted, gives 8 (2.09%), also a fail (`corner-finder2-325.md`). Say "passed under a rule amended before the test run" and give the as-scored figure.
- **m2.** §5.5, "a local reader ... that accepted none of the deliberately wrong cells planted on every sheet". The ledger grades this as development. The planting scheme and skip list were changed after results (Cao-Bang, Kralanh (W), Pnom Koulen (E) skipped with approval after failures). "None" is a development figure, not a fresh test.
- **m3.** "18 of 18 typed correctly" fillers: these are equality with the reader's values, not with ground truth. That is fine as an attention check, but calling them "of known value" overstates it.
- **m4.** Abstract: "150 of 218 sheets" against §1 and §3, which say 220 records, and §9, which says 219 of 220. Give the denominator once.
- **m5.** Table 3 gives "37.5-37.9 km" for exchanged halves. An exact swap should be 37.5 km. Explain the 37.9 (catalogue box widths?) or make the figures consistent.
- **m6.** §5.5: "The operator's measurements repeated within 12-90 m on 8 of 8 points". That is a small repeat set, against the failed 2nd-edition repeat test (7 of 44 over 500 m overall). Avoid implying the operator problem is solved.
- **m7.** §8: "Sixteen sheets would have fitted grid cells that were not theirs". Swapped halves would not "fit" the wrong cell any worse than the right one, which is the paper's point, but six of the sixteen were caught only because the sibling half contradicts. Say that the pair structure, not residuals, exposed them.

## Ignored alternative explanations or paths

- **Harm test:** the automatic and live placements agree because they share an origin (live corners as windows and labels), not because the operator added nothing. A seeding-free rerun (window from the catalogue cell or a coarse frame finder) is the direct test.
- **Thakhek:** the labels mark the standard cell line on an extended sheet (a convention), or a different scan scale. On scale: 15 sheets come from a 121.5 px/km batch, against a bulk of 117-118, and the 2nd-edition Thakhek has its own scale. The aspect ratio rules out only an anisotropic 37.5 km reading.
- **Swapped halves:** the swap may be between records and scan files (as for the two "wrong scan" records), not between catalogue footprints. That would change what the holder should fix.
- **False-origin sheets:** the after-the-fact conversion turned three "contradicts" into "fixed". The alternative, that the rule was wrong and these sheets are genuinely unresolved, was settled by the same party who wanted the coverage.

## Missing stakeholder perspectives

- **The catalogue holder (CartoMundi or IGN).** The paper now publishes 16 named errors, but the holder report is a draft, unsent, with evidence still missing for the swapped pairs. Publishing B-grade findings as errors before the holder can reply risks public correction.
- **Users of the live first edition.** About 5% of live 1st-edition corners are 100-270 m off (`corner-finder2-325.md`). The paper's comparator therefore carries a known error that §5.5 does not mention, and users of the published sheets are not told.
- **A second operator.** Every human value here (corners, typing, looks, ground points) comes from one person. In the new 9.4 material that person also approved the rule amendments.

## Observations (non-defects)

- The harm test's rule was committed before the draw (7351ef67 before 72a3e426). The sitting was scored once, and the feature-kind change during the sitting was disclosed in the record. That is good practice, and the paper could cite it.
- §5.5 now scopes the earlier "not measured" sentence to the 2nd edition. That is correct.
- The record behind the Thakhek finding is careful and states its own alternative. The paper should carry over that caution.
- Splitting "automatic" (150) from "typed by a person" (20 + 18) in the routing is the right structure. Only the prose merges them.
- The 2nd-edition headline (201 m, Table 4) and the offset argument are untouched by the 9.4 additions.
