# Round 6, seat R1: Methodology (evaluation design, bounds, leakage)

Manuscript: `docs/paper-placement/draft.md`, draft 10, "Georeferencing a map series by machine, and measuring the result".
Also read: `docs/research/harm-test-325.md`, `corner-finder2-325.md`, `twin-check-325.md`, `cell-rule-corpus.md`,
`blind-test-561.md`, `grid-test-325.md`; code `work/placement/vma_place/route_325.py`, `cell_325.py`, both 1st-edition
profiles; `routing.json` of run `unify-c-1st`; `harm-test-325/score-matched.json` and `draw.json`; git log for the rule files.
No review-* folder was read.

## 1 Summary

The paper's central claim is about method: every accept rule is bounded with planted errors, every number is labelled
test (T) or development (D), and the output is tested blind on the ground. The second-edition evidence mostly supports
this. The git order checks out: each rule I checked was committed before its draw or score (harm test rule and draw
7351ef67 / 72a3e426 at 13:27, result 15:43; twin check rule 22:21, scorer 22:24; worker transfer rule 16:59, result
22:08; corner finder v2 rule before training). The authors also report failures honestly (26 of 382 as registered, the
twin check fault, the failed repeat test).

The first edition is the problem, and it is worse than §12 says. In the packaged code, the "automatic" first-edition
placement takes its ground rectangle from the operator's live placement, and its corner search windows are centred
on the operator's corners. So the blind harm test compares the operator's placement with a copy of it whose corners
were re-found near the operator's corners. "No wrong cell" cannot happen by construction, and on 20 of the 30 sampled
sheets the two placements differ by at most 50 m, so harm was nearly impossible there too. Several planted-error
figures also hide changes made after a result, or count plants that are not independent. Most bounds are computed
correctly. Some are read as more than they are.

## 2 Strengths

- **T/D labelling exists and is mostly applied with care.** Table 4 reports the corner detector as D because the bar
  was met only after an amendment, and it gives the as-registered failure (26 of 382). Few papers in the field do this.
- **Bounds are computed correctly.** I recomputed the one-sided exact (Clopper-Pearson) 95% upper bounds: 0/30 → 9.5%,
  0/13 → 20.6% (paper: 21%), 7/382 → 3.4%, 0/1,568 → 0.19%, 0/97 → 3.0%, 0/720 → 0.42%, 0/299 → 1.0%, 0/2,676 → 0.11%.
  All match. The 34% in §6 is the two-sided upper limit for 4/27 (33.7%); one-sided would be 30.8%.
- **The matched-shift rescore of the harm test** (146.5 vs 140.1 m) replaces the flattering registered figure. Splitting
  by whether the detector had seen the sheet (13 vs 17) is the right analysis.
- **Missing data are not hidden.** The worst case for unscored sheets (12 of 35 over 600 m, fail) appears in §6 and §12.
- **Planted plus fresh.** The twin check failed as registered, was fixed, and was then tested on sheets no tuning had
  touched (typed sheets, 0 of 97 plants, 15 of 18 confirmed). That order is correct.

## 3 Weaknesses

### W1 CRITICAL: the automatic first-edition placement is built from the operator's placement (leakage)

*Location:* §4 Table 2 rows "Cell" and "Place"; §7 "Blind harm test"; Table 4 harm row; abstract ("places 154 sheets with
no person"); §4 "No remote model takes part in the packaged runs".

*Evidence:* `route_325.place()` fits the detected pixel corners to `s["rect"]`. `sheets()` builds `rect` from the
**live annotation's** ground coordinates, rounded to 100 m (`gm = bonne(live features) - sh`; `rect = {NW: (x0, y1), …}`).
The reader's cell (`cells-325.json`) and the typed values only add or remove a routing signal. They never supply the
ground coordinates. The module docstring says so: "The cell (printed frame) still rests on Claude's reads of the corner
km, taken here from the live placement those reads produced". The corner input is `corners-all.json`, made from 600 px
windows centred on the live corner (`corner-finder2-325.md`: "this measures refining, not finding from nothing").

*Consequences:*
1. In the harm test, "wrong cell" (one of two harm criteria) cannot occur: auto and live share a cell by construction.
2. On standard sheets, auto differs from live only in where the corners fall inside the frame. In `unify-c-1st`, the largest
   auto-vs-live deviation (corners and centre, matched shift) is ≤ 50 m on 20 of the 30 harm-test sheets. Since
   |e_auto − e_live| cannot exceed the distance between the two placements at the clicked pixel, harm was nearly
   impossible on those 20. The test had real power on about 10 sheets.
3. For the 18 odd sheets and the 34 typed sheets, the frame extent comes from the live placement, which came from
   LLM reads during development. That contradicts "No remote model takes part in the packaged runs" and "places …
   with no person".

*Fix:* (a) Make `place()` take the ground rectangle from the confirmed cell (reader, twin or typed values), never from
live. Rerun and report how many placements change. (b) Disclose that corner windows are centred on the operator's
corners, or rerun the detector from catalogue-predicted windows. (c) Report the harm test by stratum: of the 30 sampled
sheets, 10 differ from live by more than 50 m. On those 10, auto was closer to the ground on 7 (Hai-Phong (W) by 157 m)
and further on 3, by at most 44 m (Trang-Bang (W)). That is the informative result: 0 of 10 harmed, bound 26%. Across
the 150 automatic sheets, 45 (30%) depart from live by more than 50 m. Drop "no wrong cell" as a finding. Until (a) is
done, describe the first-edition run as "the operator's placement with automatically refined corners".

### W2 MAJOR: planted-error counts include changes made after the result, which the paper does not report

*Location:* Table 4 rows "Corner-value reader v11" and "Twin check in the cell rule"; §7 "Cells"; §5 "A rule that
accepts any planted wrong cell is not used"; §10 last paragraph.

*Evidence:* (i) `cell-rule-corpus.md`: the first computation placed **13 of 1,568** planted cells. The rule was then
"applied literally (a correction made after seeing that number)", which gave 0 of 1,568. The paper reports only 0 of
1,568. (ii) The reader's plant check excludes plants on Kralanh (W) and Pnom Koulen (E), skipped after v10 failed there
(profile `readers.corner_values`: "passes the plant check amended after results"). Yet §7 says "we planted every
neighbouring cell on every sheet". (iii) v11 was picked from about ten versions, using the same plant set as the gate
(v3, v5, v6, v8, v9b, v10, v12, v13, v13b). The plant set therefore served as a validation set that was reused many times.
Survivor selection makes v11's zero optimistic.

*Fix:* In Table 4 and §7, report the as-first-computed figure (13 of 1,568), the skip list and why it was justified (the
catalogue cell was itself wrong, so a "planted neighbour" could be the true cell), and how many reader versions the plant
set screened. Tone down §10's "the planted-error test caught each of these before the witness was used": the plant
test was also the selection criterion, so it cannot also certify the version it selected. A frozen reader needs fresh
plants on sheets it has not seen (the transfer test gave 0 of 720 on the second edition: report that as the reader's
T evidence).

### W3 MAJOR: plants are counted as independent, and they do not cover the errors actually found

*Location:* §5 "Planted errors bound each accept rule"; Table 4 (0 of 1,568; 0 of 97; 7 of 382); §8 Table 5.

*Evidence:* The 1,568 plants are 196 sheets × 8 neighbours, and the 97 are 18 sheets × about 5. Plants on one sheet share
its scan, OCR output and twin. Their outcomes are correlated, so 0.19% and 3.0% overstate precision. A reader that fails
on a sheet tends to fail on many of that sheet's plants. The corner bound (7/382) also treats corners as independent:
Ban Sot (E) holds two of the seven. At the sheet level the result is 6 of 98 sheets with a wrong corner, bound 11.7%.
Coverage is a second issue. The plant set is the 8 neighbours plus the W/E swap, but 9 of the 16 errors in Table 5 are
75-78 km moves, two half-sheet cells away. The twin returns "silent" whenever the offset exceeds one cell
(`twin_verdict`: `abs(ci) > 1 → silent`), so it has never been tested on the commonest real error.

*Fix:* Report bounds at the level of the sheet (sheets with any accepted plant, out of sheets planted) next to the
per-plant figures, or use a cluster bootstrap. Add plants at ±2 cells across, title swaps (Ya Li / Plei Ku), and
whole-sheet-for-half confusions, matched to Table 5. Rename §5's "wrong-accept rate" as "wrong-accept rate on planted
neighbour cells".

### W4 MAJOR: the router's "harm" labels are agreement with the operator, and the abstract presents them as wrongness

*Location:* abstract ("caught 19 of the 21 sheets that would otherwise have been placed wrongly"); §6 "Router"; Table 3.

*Evidence:* 14 of the 21 harm sheets count as harm because the automatic placement lies more than 50 m from the
published one. §6 then says the blind test "cannot say whether the operator's corrections improved positions". On the
first edition, about 5% of operator corners were 100-270 m off, and the detector was right. The harm set was also
redefined during development (PLAN-100k: 6, then 42, then 21 harm sheets). No interval is given: 19/21 has a 95% CI of
70-99%, and 2/21 missed has a one-sided upper bound of 27%.

*Fix:* In the abstract, say "19 of 21 sheets that were misfiled or departed more than 50 m from the operator's
placement". Report the catch rate with its interval and give the false-flag denominator. Score the 14 departure sheets
blind on the ground (about 40 points, under an hour by Table 6) so that "harm" has a ground meaning.

### W5 MAJOR: the measuring instrument failed its own reliability check, and the ground results ignore that

*Location:* §6 blind test; §12 "One person"; Table 3 and Table 4 T rows for ground tests.

*Evidence:* The repeat test failed its bar (3 of 20 over 500 m; 7 of 44 over all repeats). The second-edition blind test
never reached its repeat spots (`blind-test-561.md`: "Repeatability of the reader: not measured"). That test also stopped
at 27 sheets by choice, without calling reserves 6-8 as the rule required, a departure that §6 does not mention. The
harm-test rule makes repeat failure void the sitting. The 2nd-edition test had no such rule. The per-sheet errors
(medians of 2-3 points) therefore mix placement error with click error that is known to have a heavy tail.

*Fix:* State in §6 the stopping departure and that repeatability was not measured in that sitting. Separate reader
noise from placement error: report the median repeat distance (56-60 m) beside each headline, and either model it or
show the medians with points from "poorly defined" features removed (the harm test recorded feature kind). Keep the T
grade but add "instrument reliability failed separately".

### W6 MAJOR: "random sheets" and "published placement" overstate the first-edition ground test

*Location:* abstract ("blind tests on random sheets measured a median error of about 200 m on both editions"); Table 4
last row; §13.

*Evidence:* `grid-test-325.md`: the population was the 46 sheets whose grade-line fit passed a 30 m bar, out of 159
then placed. It tested the 6 December grid placement, not run v0.11 or the 219 live records. Of 28 sheets tried, 8 were
left; counted as failures, part 2 fails (10 of 28). The 480 m correction that test used is also not the one the packaged
first-edition run applies: profile `shift_m` = 514 E / 27 S, while Table 2 gives 480 E / 26 S.

*Fix:* In the abstract and §13, say "on 20 random sheets among the 46 best-fitting first-edition sheets". Fix Table 2 or
the profile so that the published correction is the one tested. Give the worst-case line as for the second edition.

### W7 MINOR: the T/D counts in the text do not match the tables

*Location:* §5 last sentence ("On the first edition … most numbers are D; one is T"); Table 4 has four T rows. Table 3
grades "14 of 348 sheets move more than 50 m" as T, though it is a computed difference with no pass mark or rule.

*Fix:* Count T rows correctly. Grade descriptive comparisons as "descriptive", not T. Grade the matched-shift harm
figure D, since it was rescored after the result, while the registered verdict (pass) stays T.

### W8 MINOR: the harm test's design choices need a reason

*Location:* §7 "Blind harm test"; `harm-test-325.md` Bars.

*Evidence:* Neither the 50 m per-sheet margin nor the 30 m median margin is justified against reader noise (median
repeat 56-60 m). The imagery view was centred on the live placement, which pulls clicks toward live. The record calls
that conservative for harm, but it is not neutral for the absolute medians (146.5 / 140.1 m). Two drawn sheets got one
point and were replaced from reserve; §7 says "thirty sheets were drawn at random" without saying so. The sample came
from run v0.7, and the paper reports run v0.11: say whether the 150 automatic placements are identical in both.

*Fix:* Give a reason for each margin. Report the two replacements. Confirm that v0.7 and v0.11 are the same for the
sampled sheets.

### W9 MINOR: the twin's independence from the catalogue is asserted, not shown

*Location:* §4 "The twin … is a witness independent of both the catalogue and the sheet's own print".

*Evidence:* The second-edition mosaic places sheets at catalogue cells unless a witness contradicts them, and one
cataloguer made both series. Kralanh (E) is misfiled in both editions (Table 5). Errors in the two catalogues can
therefore be correlated.

*Fix:* Say "independent of the first-edition catalogue record and print, but not of the second-edition catalogue
where no print witness confirmed it". Exclude twins whose own cell rests only on the catalogue, or report them apart.

### W10 MINOR: other interval and missing-data points

- §6: give a worst-case range for the median as well as for the share: imputing the 8 unscored sheets as large errors
  moves the median of 35 toward the upper 200s.
- Table 4, typing: fillers 18 of 18 bound slip rate only at 15.3% (one-sided), and a real slip (Viêt-Trì (W)) was found by
  other means. Report the observed slip rate on real items, not only the fillers.
- §5 "Rules before data": the evidence is the commit order in a local repository written by the same agent that ran the
  analyses. Push rule commits to the public remote (or an OSF timestamp) before each draw, and say which rules were pushed
  when. Several first-edition rules exist only in local commits after 10 December.
- Table 4, corner detector: the amended adjudication re-checked only corners more than 12 px from live. Thanh-Hoa (W) NE,
  a filler the reader clicked 14 px from both model and live, would make it 8 of 382, a fail. Mention it in §7, as the
  record does.

## 4 Recommendation signal

**Major revision.** The second-edition evidence is mostly sound and honestly graded. The first-edition headline
results (154 placed with no person, the 0 of 30 harm test, "no wrong cell", and 0 of 1,568 plants) rest on a placement
whose ground rectangle and corner windows come from the operator's placement, and on plant figures that were changed
after a result. Fix W1 in code or in the claims, report the planted figures as first computed and at the sheet level
(W2, W3), and recast the router and ground claims (W4-W6). With that done, I would expect the paper to stand as a
careful methods paper with one tested edition and one developed edition, which is what §12 already half-says.
