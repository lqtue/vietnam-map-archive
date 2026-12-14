# Devil's Advocate review (round 7)

Calibration status: `NOT_CALIBRATED`.

## Strongest counter-argument

The paper says its pipeline can be trusted because every accept rule had to reject planted errors, and because evidence outside the fit checked the result. The largest result does not meet the first test. The second-edition router, which places 311 sheets with no person, lets 36 planted misfiled cells through, while the paper says any rule that accepts one is not used. The router was also shaped on the 21 sheets it had to catch: the seven known misfiles and the fourteen where it disagreed with the operator. So it is no surprise that the sheets it places agree with the published placement. The roughly 200 m figure is then largely the accuracy of a shift correction on sheets whose corners were never in doubt. The bad tail, 1 to 2.5 km, passes every check without a warning, and the river check catches 1 of 13 known bad sheets. The six sheets that check "found" were mostly never measured. A sceptic would conclude: here is a good series-wide correction and a useful catalogue clean-up, but no shown way to know which sheet is wrong. The strictest standard fell on side witnesses, not on the rule that did most of the placing.

## Issues

### CRITICAL

**C1. The stated acceptance standard is broken by the main rule.** (Logic; confidence 5, read from result file.)
- Where: Abstract; §5 "A rule that accepts any planted wrong cell is not used"; §6 Table 3; §10 "one is enough to fail"; Table 8.
- Evidence: the router catches 1,272 of 1,308 planted misfiles, so it accepts 36, on 11 sheets (`work/indochine-100k/plant-test7-561.json`). Relief, bottom-corner and tight-read rules were dropped for one plant each. Table 8 lists three machine rules, all first edition, all with good bounds, and leaves out the router. `PLAN-100k.md` also notes that the plants move the catalogue cell but not the tick crops, so the test is easier than a real misfile; the draft does not say this.
- Fix: say that the second edition uses a different, weaker standard and why. Add the router row to Table 8 (11 of 327 sheets, with bound). Correct the abstract and §5. State the plant limit.

### MAJOR

**M1. "Found six second-edition sheets 0.7-2.1 km off" is not shown.** (Overclaim; 5.)
- Where: Abstract, §8, §13.
- Evidence: only Chong Kal (E) has clicks (610 m). The other support is the AI assistant looking at overlays, which `river-check.md` calls "not a measurement". On Bô Kheo (W) the shift breaks another river. The test's 0 of 36 false flags still allows about 8% (95% bound), or some 33 of 417 answered sheets. Six flags fit inside that.
- Fix: write "flagged six sheets as possibly off", or blind-click the five unmeasured ones.

**M2. The headline pipeline counts are in-sample.** (Development shown as result; 5.)
- Where: Abstract, §1 contribution 1, §6.
- Evidence: cut-offs were "picked by eye" on these sheets; run 6 was tuned to catch Kralanh (E) (`PLAN-100k.md`). Held out, 2 of 21 harm sheets get through. "Within 10 m of the published placement" is largely by construction: on 310 sheets the published corners are the automatic ones, and the router was set to send out those that differed by over 50 m. The abstract gives 311 and 165 with no label, against its own promise.
- Fix: label 311 as development in the abstract, give 19 of 21 beside it, and say agreement is by construction.

**M3. "About 200 m on both editions" for published placements rests on a selected first-edition sample.** (Overgeneralisation; 5.)
- Where: Abstract, §11, §13.
- Evidence: the first-edition test drew from the 46 of 218 sheets whose grade lines fit best. With unscorable sheets counted as bad it gives 10 of 28 (36%) over 600 m and would fail (ledger, "Blind test of the grid placement"). §12 reports this failure case for the second edition only. §7 gives 11 of 54 without saying it misses the 20% mark, though `blind-pipeline-output.md` says so.
- Fix: name the subset in the abstract; report 10 of 28 and 11 of 54 as misses.

**M4. The tested placement is not the public one on the first edition, and one unfavourable comparison is missing.** (Selective reporting; 4, one result file.)
- Where: §4 "every placed frame equals the published one", §7, Data and code.
- Evidence: `live-vs-run.md` shows 86 first-edition sheets differ from the run by over 50 m (up to 326 m), and 31 public ones are not placed at all. On the same clicks the live placement scores 168 m on the typed and twin sheets, against the run's 190 m. The draft gives only the run's figure.
- Fix: say that equal frames do not mean equal positions; report the live scores, labelled development.

**M5. "Every number is labelled as a test or as development" is false.** (Contradiction; 5.)
- Where: Abstract; compare §8, §9, Tables 5, 6 and 8.
- Evidence: the river sweep, the 514 m pool, the 17 errors and the time figures carry no label.
- Fix: label them or narrow the sentence.

### MINOR

- **N1.** Data and code says the ledger lists every number. I found no rows for the two fresh tests (173 m, 190 m on 35 sheets). Add them. (4)
- **N2.** Supplement S7 says independent checks are "not yet" done for the pipeline's output; Table 1 says they are. S1, S6 and S10 point to old section numbers. (5)
- **N3.** §8 says one exchanged pair was swapped at deposit; Table 5 says two exchanges came with the scans. (4)
- **N4.** §7 cites a power calculation but omits it. The rule gives a 35% chance of passing when 25% of sheets are bad. Print the numbers. (5)
- **N5.** §6 says "within 10 m"; `live-vs-run.md` says within 20 m (different point sets). State which. (3)

## Ignored alternative explanations

1. **The reader's bar moved.** Earlier tests left 8 of 35 and 8 of 28 sheets unscored. The print-placed test left 0 of 30, with a median 15 s between clicks against 20-24 s before. A page change or looser feature choice could explain it. Discuss it.
2. **The river flags may be river change or poor drawing.** All six are air-photo compilations. Channels move, reservoirs appear, and sketches draw rivers loosely.
3. **Large blind misses may be click errors.** The paper finds a 4 km mismatch on Pha Bo (E) and repeats 565 m to 4.5 km apart. The tail may partly measure the one reader, in either direction.
4. **The twin agrees because both editions share one catalogue and one correction.** This applies beyond Kralanh (E).

## What holds up

- Fresh-test rules preceded the draws, and verdicts follow their marks.
- The draft reports that bad sheets carry no warning, that first-edition evidence is mostly development, and that the worker did not transfer.
- Catalogue errors confirmed by the sheets' own print are solid, concrete findings.
- The series offset, measured three ways, is well supported.
