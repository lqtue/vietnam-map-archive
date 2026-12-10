# Devil's Advocate report: "Can a placed map check itself?" (draft 7, 10 Dec 2026)

Seat: Devil's Advocate. No score. Read: `draft.md` in full; `docs/research/blind-test-561.md`, `blind-test-25k.md`, `grid-test-325.md`; git log of the rule files; `work/indochine-100k/blind-561/points.json` against `terrain-grid-561.part{0,1}.json`.

## Strongest counter-argument

The title question is answered by construction, not by evidence. Each sheet is placed by a thin-plate spline through its four neatline corners (§4 step 2). A four-point TPS goes through every control point exactly, so its residuals are zero whatever the placement. "A residual threshold would accept both versions" (§6) is therefore true of any four-corner placement, right or wrong, and needs no data. That datum offsets of hundreds of metres escape internal fit is already stated in the literature the paper cites (Affek 2013; Gede 2022). Once the rhetorical frame is removed, what remains is a standard accuracy assessment: independent checkpoints on a random sample, in the NSSDA tradition the paper cites (Ruiz-Lendínez 2019). It was run by one person who had built and seen the placements. Its thresholds were set after a non-blind pilot had already shown about 223 m. Its comparison baselines (catalogue rectangles; the same placement without the shift) are almost certain to lose. A quarter of the sheets could not be scored, and with them counted the verdict flips on both editions. The first-edition number comes from the 46 best-behaved of 219 sheets. The cause of the offset is reported as "the survey knew and kept it", yet the prediction fixed in advance (14-20") failed, and the spatial test that an origin error predicts also failed on the full set (§7). The 1:25k "transfer" rests on a weaker rule than the 1:100k tests and shares the pipeline's own assumptions (Paris longitude, Clarke 1880 read as WGS 84). So the result can be read as: one careful operator showed that about 500 m east helps, and that the rest is about 200 m on easy sheets. That is useful archive metadata. It is not yet evidence that a protocol makes unchecked sheets trustworthy.

## Issue list

**C1. CRITICAL · evidence / reporting · §4 "committed to the repository before the data are collected"; Use of AI "The commit history preserves the order"; §9 "[PENDING] commit".**
The paper's central claim of method is that criteria were fixed in advance. The only evidence is local git commits on `tick-publish`, not pushed since 7 Dec (per the project record). The author controls these timestamps and can rewrite them. The local order looks right (e.g. `acbb4e5f` rule 23:27 → `21dcf3dd` marks 23:42 → `86aed503` stop 00:56 → `318447d2` result 00:57 for the second edition; `ef53d5b1` → `343ca811` for the 1:25k). But no reader can check it. *Answer:* push to the public repo, and deposit the rule files with a DOI (Zenodo or OSF) before submission. Cite the commit hashes in Table 4 and Table 5. Without this, "fixed in advance" is an assertion.

**M1. MAJOR · logic / overclaim · Title; §6 "It can check its fit to its own grid. It cannot check its position"; Abstract "invisible to the residuals".**
No residual was computed and shown to miss the errors. With four control points and a TPS, residuals are zero by design, so the finding is a tautology. *Answer:* either show a real residual-based check (e.g. an affine fit on the 4 corners plus grade-line or tick crossings, with its residuals before and after the 500 m shift and on the 11 miscatalogued sheets), or reframe the title around what is actually new: the blind protocol and its numbers.

**M2. MAJOR · overclaim · Abstract "Survey records account for 64-80% of this offset: the survey knew that its origin longitude was wrong and retained it"; Conclusion "The survey had recorded most of this error and kept it."**
§5.2 says both record values "lie below the range set in advance (14-20"), so by that rule the records explain the offset only in part". §7 adds that the origin-error spatial test fails when the 13 distant sheets are included, and that the north offset grows with distance, a pattern found afterwards. A failed prediction has been recast as a percentage. *Answer:* state in the abstract that the prediction set in advance failed. Give the share as "part" with the remainder. Drop "most" from the conclusion.

**M3. MAJOR · design / alternative explanation · §5.4, Table 5; `blind-test-25k.md` rule part 5.**
The 1:25k pass requires B closer than A on 8 of 10 and a median under B of at most 150 m. Because B = A + a fixed 480 m vector, B wins on any sheet whose true eastward error exceeds about 240 m. That part cannot tell 300 m from 700 m. The 1:100k tests also required the upper end of the 95% interval to stay under the limit. Here the interval is 61-712 m and the verdict uses the point estimate. Under the 1:100k standard this would not pass. *Answer:* report the result under the 1:100k rule (it fails on the interval). Say "consistent with" rather than "transfers". Add the same-pipeline alternative (see below).

**M4. MAJOR · overclaim / generalisation · Abstract "190 m (135-260) on the first"; §3; §7 "only 46 of 219 sheets".**
The first-edition sample was drawn from sheets whose grade lines already fit within 30 m, the best 21%. Most first-edition corners were hand-marked, and 73 of 218 sheets later had corners moved by up to 40 px (§7). The abstract gives 190 m as a property of the edition. *Answer:* qualify it in the abstract ("on the 46 sheets with a good grade-line fit"). Better, run a second draw from the 173 ineligible sheets.

**M5. MAJOR · design · §5.3 Table 4 "≥ 80% closer"; `blind-test-561.md` "Where the marks come from: on the earlier, not-blind points the typical miss was 223 m".**
The 300 m / 400 m marks were set with a non-blind pilot at 223 m in hand. The "closer than before" baselines are weak: catalogue rectangles for the second edition, the unshifted placement for the first. The test was designed to pass, and it was not a risky prediction. *Answer:* say openly that the marks were calibrated on a pilot. Report a stronger baseline, e.g. the per-sheet relief fit, or a random 0-1 km shift.

**M6. MAJOR · design · §4 step 5 "The imagery window follows the sheet"; §7 "Unscorable sheets".**
A blind test can be passed by a placement that is wrong by more than the search radius. The window opens within 0.8-2.0 km of the placement. On repetitive ground (delta villages, forest), the operator may match the nearest look-alike, which bounds the measured error near the placement. The 1:25k "wrong matches" and the earlier repeats 3.2 and 7.3 km off show that this happens. Large true errors can then be scored as moderate errors or as unscorable. Both biases favour the placement. *Answer:* plant a few points with a known large offset on the test page to measure capture. Or open the window at the catalogue position, which is independent of the placement under test.

**M7. MAJOR · reporting · §4 step 4 "Both values were fixed before the blind tests that use them".**
Fixed before, yes, but not on separate sheets. 15 of the 35 second-edition blind sheets I matched by id appear among the accepted relief fits in `terrain-grid-561.part0/1.json`, the pool behind +514 / -27 m. *Answer:* report the overlap and score the 20 sheets outside the pool on their own.

**m1. MINOR · evidence · Abstract "0.8 minutes per sheet".** Page timers covered 193 of 468 minutes. The figure includes reader tests from Lê 2026b, excludes the corner work on 51 sheets and inherits 159 placements from earlier work. Give a range, not a point.

**m2. MINOR · reporting · §7 (4) "began without explicitly confirming"; Use of AI "one set of criteria by implication".** For a paper whose claim is pre-commitment, put this in Table 4, not only in Limitations.

**m3. MINOR · design · Table 4 repeatability "not measured" (2nd edition).** The headline number mixes placement error with operator error that was never measured on that edition. Since the 1:25k median (77 m) is well below the 1:100k median (~200 m), part of the 200 m may be drawing or matching error, not placement.

**m4. MINOR · logic · §5.1 cataloguing errors as an "invisible to residuals" error.** These are metadata faults that any printed-coordinate reader catches. Their link to the title question is weak.

**m5. MINOR · reporting · §5.3 "All four second-edition sheets over 600 m state that they had no ground survey".** The grouping was read by Claude from header strips after scoring and was not checked by a person. Say so.

## Ignored alternative explanations or paths

- **An ordinary datum shift, not (only) a wrong origin longitude.** If a non-geocentric Clarke 1880 datum is treated as WGS 84, the result is a near-uniform offset of hundreds of metres, from deflection of the vertical at the Mirador and the ellipsoid's placement. The 1931 time-signal correction is astronomic, so it already includes part of the deflection. The 3-parameter fit improved leave-one-out error by 9% (§5.2) and the north offset grows with distance (§7). Both fit a datum explanation at least as well as a longitude error. The causal story needs a comparison with published Indian 1960 / Hanoi 1972 parameters, or a statement that none apply.
- **Shared pipeline, not shared survey.** The 1:25k and 1:100k share the author's Paris longitude (2.33722°) and the Clarke-as-WGS 84 step. A shared processing bias would "transfer" as well. §6 notes this, but the 25k record's "So what" ("a property of the survey's origin") does not.
- **Per-sheet relief fits as the test,** not only as the correction: an automatic, operator-free witness exists, and the paper uses it only to estimate the shift.
- **No-placement path:** the paper never asks whether, at 200 m, the catalogue rectangles plus one shift would do as well for typical users. That check would show what the corner work adds.

## Missing stakeholder perspectives

- **Users of derived data** (e.g. Barthelme et al.-style land-use studies) need per-sheet error flags, not a series median. The sheets most likely to be used in remote areas are exactly the unscorable ones.
- **IGN / Nakala and CartoMundi:** 11 catalogue errors and 2 wrong-scan records are reported but there is no word on reporting them back.
- **Vietnamese, Lao and Cambodian geodesy agencies and historians** of the SGI. The latitude question (410 m at Thanh Hoa) and the datum used after 1931 may already be known locally.
- **Other operators:** the method claims shareable pages but has n = 1, and that one operator is the author.

## Observations that are not defects

- The verdicts with unscorable sheets counted as failures are reported beside the main verdicts ("would fail"). That is honest and rare.
- Failed and withdrawn checks are listed (Table 7), including the southern Laos edge failure.
- In the local log, the second-edition stop at 27 sheets was recorded before scoring (`86aed503` precedes `318447d2`).
- The SGI 1931 quotation is a real find. That a survey knowingly kept a ~400 m origin error is worth publishing whatever the share it explains.
- The MapEdge comparison is fair and states what was rebuilt from the paper.
