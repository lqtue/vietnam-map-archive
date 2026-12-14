# Editorial decision (mock), round 7: draft after 11.3 (commit a14909d5), 15 Dec 2026

**Decision: Major revision.** All five seats say so.

**Panel.** Five fresh subagents of one Claude model, no access (by instruction, not enforced) to each other's reports or
earlier rounds. Role separation, not independent reviewers: they can share the same blind spots. No cross-model seat.
NOT_CALIBRATED. The paper's author is also Claude-assisted, so this is a mock review by the family that helped write it.

**What holds up (several seats).** The two fresh blind tests had rules before the draw and their numbers match the result
files (R1 recounted); the catalogue errors are concrete and useful; the offset is well traced; failures are reported.

## Devil's Advocate CRITICAL, adjudicated
**C1, the router breaks the paper's own standard: VALIDATED.** §5 says "A rule that accepts any planted wrong cell is not
used", but the second-edition router catches 1,272 of 1,308 planted misfiles, so it accepts 36 (11 sheets,
`plant-test7-561.json`), and it places the 311 sheets. Table 8 leaves it out. Fix: state the weaker standard for the
second edition and why, add the router row (11 of 327 sheets, with bound), correct §5.

## Roadmap (by what each item takes; no ranking within a group)

### A. Errors of fact or stale text (checked here; text only)
| # | Item | Seats |
|---|---|---|
| A1 | §7 "a test of them is prepared", §12 "35 have no blind ground point", §5 "Four first-edition numbers are T", S7 "not yet for the pipeline's output": all contradict the 14 Dec results | EIC (CRITICAL), R2, R3, DA |
| A2 | §3 says the author marked corners "and printed values by hand on both editions"; Claude read the kilometre values of 152 first-edition sheets seeing the expected value (blind check: 1 of 40 wrong accepts, bound 11%). Say so, and which comparisons rest on those reads | R3 (CRITICAL) |
| A3 | §10 "The planted-error test caught each of these" is false; "Eleven" against a table of 15 rows | R1, EIC |
| A4 | §8 cites S6 for a deflection estimate that S6 says "was not computed"; "explains the north trend" against S6's "a candidate" | R2 |
| A5 | Claim ledger: no rows for the two fresh tests; river rows graded A (A means rerun on 7 Dec) | DA, EIC, R1 |
| A6 | Figure 1 shows old counts (127 accepted); Table 8 before Table 7; supplement old section numbers and a repeated paragraph | EIC, R3, R2 |

### B. Claims stronger than the evidence (text only)
| # | Item | Seats |
|---|---|---|
| B1 | "Found six sheets 0.7-2.1 km off": only Chong Kal (E) has blind points. Say "flagged"; report 1 of 13 bad test sheets caught, passed 5, and that moving the six worsens the edge river mismatch | R1 (CRITICAL), DA, EIC, R2 |
| B2 | River results carry no T/D label and are D by §5's definition; the agreement rule and new marks came after a result; "before its data existed" is not true for tests on existing data | R1, DA |
| B3 | The planted-move marks show the matcher follows its reference, not that it detects a real error | R1 |
| B4 | 311 and 165 are development counts, unlabelled in the abstract; agreement "within 10 m" with the published placement is largely by construction | DA, EIC |
| B5 | "About 200 m on both editions": the first-edition published test drew from 46 of 218 best-fitting sheets (10 of 28 over 600 m with unscorable counted) | DA |
| B6 | Pha Bo (E) is one of the "4 of 27 off" and §8 calls one of its matches wrong; keep the score, mark it | R1 |
| B7 | Equal frames are not equal positions: 86 first-edition public sheets differ from the run by over 50 m; live scores 168 m where the run scores 190 m | DA, R1, R3 |
| B8 | §11 "compare at the scale of fields" is too generous; give shares over 300 m, 600 m, 1 km | R3 |
| B9 | Person's time ends 13 Dec and omits the 14 Dec sittings and earlier corner work | R3 |
| B10 | §1 gap overstated ("judged by how well it fits") against the paper's own Table 1 | R2, EIC |

### C. Missing literature (needs reading)
| # | Item | Seats |
|---|---|---|
| C1 | Matching sheet water to OpenStreetMap is prior art: Luft and Schiewe 2021 (two papers); Duan et al. 2020 | R2 |
| C2 | Relief-to-elevation matching for datum shifts: Gonçalves and Morgado 2008 | R2 |
| C3 | A paragraph on survey control and compilation sources | R2 |

### D. Structure and length (author's choice)
Abstract near 250 words; results ordered by question, not edition; one table of all blind tests; maps (coverage, offsets,
errors); the river check as a short "screen for gross errors", its offshoots to the supplement. (EIC)

### E. New evidence (needs a person or a run)
| # | Item | Seats | Cost |
|---|---|---|---|
| E1 | Blind clicks on the five unclicked flagged sheets mixed with unflagged ones, rule first | R1, EIC, DA, R2 | about 15 min of clicking |
| E2 | A person judges the six overlays blind, mixed with good sheets | R3 | minutes |
| E3 | Public per-sheet status and warnings before submission | R3 | a production write: author's yes |
| E4 | Public code and a DOI archive; the public branch stopped at 11 Dec | R3, EIC | push done after this review; DOI open |

## Questions to the author
What should a reader carry to another series: design, thresholds or code? Which positions can a user download today, and
were they the ones tested?

## After the review (15 Dec, same day)
Fixed in the text: A1-A6, B1-B10, C1, C2 (the three works opened and checked); C3 only as a stated limit (no paragraph on
survey control: no checked source). Not done: D (structure, maps, one blind-test table; the abstract was shortened and
rewritten), E2-E4. E1 (blind clicks on the five unclicked flagged sheets): `docs/research/blind-test-flags.md`, drawn
before any fetch or click.
