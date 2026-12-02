# Series 325: minutes-only labels (exploratory, 2026-12-02)

**Question → Answer → So what.**
- **Question.** 26 of the 54 sheets stuck on latitude print the second tick as minutes alone (`40'`, no grade; `tick-325-sheet-count-2.md`). Can a minutes read, with the grade taken from a tick read in full on the same axis, place them safely?
- **Answer.** (Filled in after the count.)
- **So what.** (Filled in after the count.)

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
