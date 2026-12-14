# Peer Reviewer 1: methodology

Recommendation: **Major revision**. Confidence: 4 of 5. Calibration: NOT_CALIBRATED.

## Summary

The paper georeferences two editions of a 1:100,000 series and tests the result against evidence outside the fit. The two fresh blind tests are sound and their numbers match the result files. The river check, the newest work, is weaker than the abstract and conclusion suggest. Its six findings are not verified against the ground, its pass marks do not test whether it detects a bad sheet, and it carries no test or development grade.

## Strengths

1. Rule commits precede score commits for the river, road, move, variant and click-audit work (git log, 14-15 Dec).
2. The two fresh blind tests drew sheets with a seed, fixed marks first and passed as stated.
3. The marks bite: roads and the sharper variant were dropped, and these failures are reported.

## Weaknesses

**1. CRITICAL. Six sheets are reported as found to be off, but this is unverified detector output.**
Place: abstract, line 7 ("found six second-edition sheets 0.7-2.1 km off"); §13, line 281; §8, line 191.
- Only Chong Kal (E) has blind points (610 m). The other five have none.
- The check flagged 0 of 36 good sheets. The one-sided 95% upper bound on false flags is therefore 8%, or up to about 33 of 417 answers. The test cannot rule out that several of the six are false.
- The overlay inspection is not independent. It uses the same water lines, and `river_sweep.py` line 145 picks the 8 km crop "where the sheet's blue lies most on the moved water". The panel is chosen to favour the shift.
- Adverse evidence is left out. Moving the six raises the median river mismatch on their 11 edges from 488 to 1,211 m (`move.json`; local matches are noisy). `road-check.md` (lines 39-40) says roads put Bô Kheo (E) 1.6 km east, against the rivers' 0.6 km west. I found no result file for that road figure.

Fix: run a blind click test on the five unclicked sheets, mixed with unflagged sheets (about three points a sheet), with a rule set first. Until then write "flagged six sheets; one has blind points (610 m)", report the edge and road conflicts, and take "found ... off" out of the abstract and conclusion.

**2. MAJOR. The sweep test's marks cannot show that the check detects a real error.**
Place: §8, line 189; `river-check.md`, "Sweep test".
- Marks 2 and 3 move the water 1,000 m and ask for the same move back. A template match shifts with its reference, so a wrong first peak moves too. All 53 moved answers stayed inside the 2 km search box, and 51 returned.
- Mark 5 (good sheets not flagged) would be passed by a check that always says zero. The paper rightly called this kind of mark too weak in the first test.
- Mark 4 is a useful control against unrelated water. No mark uses a sheet that is really off.
- Agreement with clicks is not reported for the 80 sheets. My own recount (my spline on the live control points, so approximate): median gap 105 m for the river answer against 162 m for "no shift"; within 300 m, 45 against 41 of 53. The gain is modest.
- Sensitivity is 1 of 13, and the one caught is borderline (610 m). At the first test it flagged none of 16 clicked-bad sheets (both halves together); the paper omits this.
- "misses parts that are off" (line 277) does not explain all the passes. On Muong-May (W) the median click vector is 677 m and the river says about 215 m. On Borikhane (E) it is 752 m against about 110 m. Two or three points make this rough.

Fix: state 1 of 13 in the abstract and limitations, give the click agreement beside the no-shift baseline, and call the planted move a check of equivariance. In §12, "cannot tell on a quarter" should add "and on 7 of 13 bad test sheets".

**3. MAJOR. The river work has no T or D grade, and by §5's definition it is D.**
Place: §8, lines 189-191; §5, lines 96 and 100; §1, line 19.
- §5 says D applies if "the sheets had been seen, or the rule changed after a result". The 80 sheets had been clicked. The two-thirds agreement rule was added after the first result (after Ya Li), and the marks were rewritten after it.
- Line 189 says the settings "were chosen on 33 sheets". That is true of three numbers, not of the agreement rule.
- "committed ... before its data existed" (line 19) is not true here: the clicks, scans and map extracts existed. The rules preceded the scores only.
- The same clicks are then reused by the audit, move, variant and road studies.

Fix: grade the river numbers D, say when the agreement rule was added, and change lines 19 and 96 to "before the score" for tests on existing data.

**4. MAJOR. A summary sentence about the failures is false.**
Place: line 245: "The planted-error test caught each of these before the witness was used."
Table 7 itself shows otherwise. Roads failed on agreement with rivers. The sharper check failed on repeatability. The second-opinion check passed its planted test (212 of 214) and failed on false doubts. The move simulation failed on ground gain or edges. The name witness failed on false flags. The southern Laos offsets were used and then withdrawn after they tore edges.
Fix: delete the sentence, or add a column naming the mark each idea failed.

**5. MAJOR. A disputed blind result is still stated as fact.**
Place: line 121 ("4 of 27 sheets were 1.0-2.1 km off on the ground"), against line 189.
Pha Bo (E) is one of the four. It has two points: one about 310 m off, one about 3.9 km off, and the paper says the second is a wrong match. Its 2.1 km is the mean of the two.
Fix: keep the registered score, but mark it at lines 121 and 126 and say that one of the four rests on a match later found wrong.

**6. MINOR. The move simulation is reported in part.** Line 191 omits that the 12-sheet and 6-sheet policies improved the few clicked sheets (558 to 177 m on 3; 610 to 199 m on 1; no verdict). It also omits that "move all" missed the edge-river mark by one edge of 731. Add both.

**7. MINOR. The blind tests' power is not given.** Line 161. With 30 sheets the tail mark is met with probability 0.61 at a true share of 20% and 0.35 at 25% (recomputed). State these, so "passed" is read correctly.

**8. MINOR. The public positions differ from the scored run on the first edition.** `live-vs-run.md`: 25 public sheets lie 100-600 m from the run and 31 are not placed by it. The river sweep scored the public positions; the fresh blind tests scored the run. Say so in "Data and code".

**9. MINOR. Reproducibility of §8.** The method text omits the grid size, filter settings and window thresholds. The claim ledger (lines 359-360) grades the river rows A, defined as rerun on 7 December, a week before the work; the listed `test` command also refuses to run twice. Add the settings to the supplement, record the database snapshot and extract checksums, and regrade B.

**10. MINOR.** Table 8 appears before Table 7 (lines 209 and 225).

## What I verified

Recounted from JSON, all matching the paper: first river test (33 of 34, 32 within 300 m, 1 of 29, no-shift 30 of 33); sweep test (53 of 80; 51; 0 of 80; 0 of 36; 1, 5, 7 of 13); sweep of 556 (417 answered; both editions' bands; the six sheets); move simulation (173 to 151 m; 345 to 441 m); variants (42 to 39 m); roads (19 of 25, 32 of 114); click audit (212 of 214, 18 of 168); blind tests (173 m, 145-227, 2 of 30; 190 m, 140-277, 3 of 32; groups, repeats, intervals).

Not verified: the overlay pictures; "printed corners sit on the neat line"; the Pha Bo (E) picture; the road figure for Bô Kheo (E); the older tests in §6, §7 and §9. I ran no project script.
