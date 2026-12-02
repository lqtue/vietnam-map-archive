# Series 325: minutes-only labels (exploratory, 2026-12-02)

**Question → Answer → So what.**
- **Question.** 26 of the 54 sheets stuck on latitude print the second tick as minutes alone (`40'`, no grade; `tick-325-sheet-count-2.md`). Can a minutes read, with the grade taken from a tick read in full on the same axis, place them safely?
- **Answer.** No, as built. The kill rule fired on both counts. It gained only 9 of the 26 minutes-only sheets (13 needed). And 2 minutes accepts were wrong against held labels, both on longitude: `10` on a crop labelled 114.6, and `50` on a crop labelled none. Both were off-target reads, so they refused their axis rather than placing it: no sheet was placed wrong, and no fault sheet was placed. But they cost coverage. In all, 17 off-target minutes reads refused 5 sheets that were placed before. Net result: 63 sheets placed against 55 (+13 −5).
- **So what.** Stopped here. The rule is not carried into gate C. Any next version (for example, only even minutes, since series 325 ticks step 0.2; or latitude only) would be tuned on these same crops after the kill, so it would need its own kill rule and fresh crops.

Not a gate: development on held crops (`tick-325-sheet2`, 1,257 crops, no gate-C crop). Nothing frozen for gate C changes.

## Rule (`scripts/indochine100k/tick_minutes_325.py`)

- **Read:** v3 on the full crop, with ten minute forms (`00`…`90`) added to the lexicon. Minutes m pass when one chain gives them a margin of at least 3.0 over every other form (the other nine minutes, every full and whole form) and passes the guard.
- **Axis:** at least one tick read in full at exactly the expected value, and at least two distinct ticks confirmed (full, or minutes equal to the expected minutes). A minutes read can't see a whole-grade offset (24.4 and 23.4 both print `40'`), so it never stands alone.
- **Refuse** the axis when any crop on it accepts an off-target full value or off-target minutes.

## Kill rule (set before the first count)

Stop, and report it, if:
- any minutes accept is wrong against a held label (gate A and B checked labels; a `none` label counts as wrong), or against Claude's by-eye dev labels; or
- fewer than 13 of the 26 minutes-only sheets are gained.

Claude's dev labels (`work/indochine-100k/tick-325-minutes-dev-claude.json`) are for development only and are never test labels. The 26 is a ceiling from one reader's sort.

## What a test would need

Gate C's 300 crops are the only fresh series-325 set ready. If this rule is kept, it should be pre-registered beside the stack-join reader **before** gate C is typed. The blind typed page then needs a minutes-only entry, and it still must not show the expected value. Expect about 25 minutes-only crops in gate C: 0 errors in 25 bounds the error rate only at about 11%, so the rule's accepts count inside the 300-crop false-accept total, and the sheet gain stays exploratory.

## Result (`tick_minutes_325.py count tick-325-sheet2`)

| | Count |
|---|---|
| Crops with a minutes accept | 118 of 1,257 |
| Sheets placed | 63 (candidate alone: 55) |
| Gained / lost | 13 / 5 |
| Gained among the 26 minutes-only sheets | **9** (kill: < 13) |
| Minutes accepts on crops with a held `label` | 15: 14 right, **1 wrong** (`10` on 114.6, `tick-325-lon-v2`) |
| Minutes accepts on crops held as `none` | **1** (`50`, `tick-325b`, lon 118.6) |
| Minutes accepts on crops held as `cut` | 17 (most are minutes-only labels; truth not typed) |
| Off-target minutes reads (refuse the axis) | 17; 7 of them on longitude, 5 read an odd minute (`10`, `50`) that series 325 does not print |
| Fault sheets placed | 0 |

Lost sheets (an off-target minutes read now refuses an axis that passed): 13c46626, 88670b1a, a04a2c88, c5a6776f, fe62430e. Gained: 19d4396c, 45d39f7a, 4891053d, 49d28930, 5cbd1eeb, 744055c6, 7e18a262, 8fb1e1bf, c8af856b, c8d3e7fa, e178b85b, e31a3d7e, f9425582.

No dev labels were made: the held labels fired the kill first. Raw output (untracked, main checkout): `tick-325-sheet2/minutes-reads.json`, `minutes-accepts.json`, `placed-cand-min.json`.

## Fresh crops for a second version? (checked 2026-12-02, nothing fetched)

A second version (even minutes only) was to be judged on crops cut at ticks we don't hold yet. There are almost none. On the 195 graticule sheets (probe and fault sheets left out), `label_boxes_v2` gives a box for 751 of 841 ticks. Of the 90 without one (40 longitude, 50 latitude), only 3 sit on an axis with at least 2 traced lines, so few can be placed from the sheet's own lines. **None of the 90 is on the 26 minutes-only sheets.** Gate C's 300 crops are the only unread series-325 crops left on those sheets.

## Even minutes only, tuned after the kill (Tuệ: B; exploratory, held crops only)

Series 325 ticks step 0.2 grade, so `10`, `30`, `50`, `70`, `90` are never printed. Variant `even`: an odd-minute read is ignored, neither accepted nor counted as off-target. Variant `even-lat`: the same, latitude only. Same crops, reads and thresholds (`tick_minutes_325.py count tick-325-sheet2 <variant>`).

| Variant | Sheets placed (cand alone 55) | Gained / lost | Gained of the 26 | Minutes accepts vs held labels | Fault sheets placed |
|---|---|---|---|---|---|
| all (killed) | 63 | 13 / 5 | 9 | 14 right, 2 wrong | 0 |
| **even** | **66** | 13 / 2 | 9 | **14 right, 0 wrong** | 0 |
| even-lat | 64 | 11 / 2 | 9 | 10 right, 0 wrong | 0 |

Both wrong reads were odd minutes, so `even` removes them. That fix was found by looking at them, so the 0 is not evidence. Still lost: 88670b1a, fe62430e (an even off-target minutes read on latitude).

**Why 17 of the 26 still fail** (latitude, `even`):
- **6 sheets read the minutes, but no tick on the axis is read in full** (14d25f66, 3d8d5d6c, 58bb9367, 5ba27947, 6bc2c66d, a5e4cf58). The rule needs a full read to pin the grade. It must stay: a5e4cf58 prints `15ᴳ` where 13.0 is expected, and its `20'` and `40'` read cleanly. Minutes alone would place it, possibly two grades out.
- **11 sheets: the minutes are not read**, or no crop holds them (1cc1b0aa, 2bb8c8a2, 3c89705e, 427427a1, 74b3514d, 85cce041, a73229cf, bd2fc4d2, c92d6c6c, d51c7031, f6dad58d).

So the minutes rule's ceiling on held crops is close to 9. Raising it needs either a better minutes read (11 sheets) or a safe way to get the grade without a full read (6 sheets; none found).
