# Tick reader: a guarded whole-grade form (2026-12-02)

**Question.** Can v3 accept a bare whole grade (`116ᴳ,` with no minutes) safely, if it first checks that no minutes line can hide below or beside the label? (`tick-what-to-try-lit.md`, item 7.)

**Answer.** It is safe on every spent set (0 false accepts on all five, same as without it) but it does not help enough. It reads 12 more whole-grade-only labels over the five sets, and only 4 of the 32 on series 325. **Stop test: fail** (needs half of series 325's whole-grade-only labels; got 6 of 32, 2 of them already read without the flag; by eye those 2 (#77, #108) print `,00′`, so on true bare grades it is 4 of 30, none read without the flag).

**So what.** Bet 2: the guard can stay as an option, but it cannot lift series 325 past the 85% coverage bar (63.5% against 61.5% without it). On series 325, most whole-grade-only labels fail for other reasons: the reader's score is too low even with the guard forced open (13 of the 26 still unread), or map ink beside the label trips the guard (the rest). The next step for 325 is reader and crop work, not a looser guard.

## The rule (`scripts/indochine100k/tick_whole_guard.py`, flag `NN_WHOLE_GUARD=1`, needs `NN_NOWHOLE=1`)

A chain may count its whole form for an expected whole-grade tick only if all hold:
1. **Cover.** The crop holds the label plus 0.5 glyph heights (h) each side, 2.2 h below it and 1.5 h to its right, and 0.2 h above. h = median glyph height of the chain (the raised G makes the box taller).
2. **Blank.** `tick_locate.second_line_box` finds nothing, and the region below the label and the region right of it hold at most 0.03 h² ink pixels (enhanced gray under 140) after long rules are removed (vertical or horizontal runs at least 2.5 h long, opened and dilated by 1 px).
3. **Score.** The v2 LLR test (tau 3, guard -1, as v3) with the whole form in the numerator, and the window rule `NN_WIN=1.0`.

Where the guard fails, the whole form stays a rival, exactly as in v2w. Only integer values have a whole form in the lexicon (`tick_nn.lexicon`), so a non-integer expected value is scored as before; there was no extra integer test to add. Flag off, v3 is unchanged: the new reads have the same chains as the old caches on all five sets, and flag-off outputs on both caches are identical (`whole-guard/report.log`).

## Method

- New reader `read_lex_v3g`: v3's chains plus raw guard features per chain, in new cache files (`work/indochine-100k/whole-guard/reads-*-v3g.json`, not committed). Region and ink counts are stored for a grid of settings, so tuning never re-runs the net.
- **Tuned on the validation set and gates 1 and 2 only** (`whole_guard_tune.py`; log `whole-guard/tune.log`, grid `tune.json`). Validation: 353 crops on 19 sheets and 330 label-erased copies; negatives are every integer within 1.0 grade of the target (and the target itself on erased crops). Rule written in the script before the run: keep points with 0 false accepts on validation and gates 1-2, take the most whole-grade-only labels read on gates 1-2. All 128 grid points had 0 false accepts, so the data gave no safety signal; the rule picked the loosest ink limit (0.1 h²).
- **Amendment before freezing**, made after seeing ink margins (`whole_guard_margin.py`): at 0.1 h², one attack chain without a detected second line sat at 242 px against a limit of 240. I capped the ink limit at 0.03 h² and took the larger region on ties. Frozen: top 0.0, bottom 2.2, side 0.5, right 1.5, threshold 140, ink 0.03 (`whole-guard/FREEZE.md`, commit `9ab38973`, before any flag-on read of gate 3 or series 325). Cost on the tuning sets: 17 of 24 whole-grade-only labels read, against 18 at 0.1.
- **Attack test** (`whole_guard_attack.py`, `attack.log`): with the guard forced open, the whole form brings 4 false accepts on validation crops and 5 on gates 1-2: gate 1 #60 (cut `117G,`), #132 and #140 (stacked), gate 2 #47 (113.4 as 113.0) and #279. The frozen guard stops all of them. Most are stopped by the second-line test or cover; the closest ink call is on a validation chain (`6e9b839f..._R_latitude_21.0`, chain 3: 68 px below against a limit of 52, so a margin of only 1.3x). Gate 1 #295 does not appear (the window or LLR already blocks it).
- **Scored once, frozen, on all five sets** (`whole_guard_final.sh`, `final.log`; tables from `whole_guard_report.py`, `report.log`).

## Result (frozen v3, `READER=nnlex3 NN_NOWHOLE=1 NN_TAU=3 NN_G=-1 NN_WIN=1.0`)

Bound = one-sided 95% Clopper-Pearson upper bound on false-accept crops, `beta.ppf(0.95, k+1, n-k)`, n = scored crops.

| Set | Flag off: correct / labelled, false accepts | Flag on: correct / labelled, false accepts | 95% bound (on) | Whole-grade-only read, off → on | New reads (crop #) |
|---|---|---|---|---|---|
| Gate 1 (adjudicated labels) | 241 / 264, 0 | 242 / 264, 0 of 300 | 0.99% | 0 → 1 of 6 (see Correction) | 76 |
| Gate 2 | 237 / 265, 0 | 241 / 265, 0 of 298 | 1.00% | 12 → 16 of 18 noted; bare only 0 → 4 of 6 | 181, 218, 276, 283 |
| Gate 3 | 243 / 261, 0 | 246 / 261, 0 of 299 | 1.00% | 20 → 23 of 28 noted; bare only 0 → 3 of 8 | 88, 146, 253 |
| Series 325 stage 1 (all 96 labelled) | 49 / 96, 0 | 52 / 96, 0 of 184 | 1.61% | 2 → 5 of 19 noted; bare only 0 → 3 of 17 (the 2 read without the flag, #77 and #108, print `,00′`) | 11, 42, 190 |
| Series 325 longitude, new boxes (Claude's labels) | 86 / 116, 0 | 87 / 116, 0 of 120 | 2.47% | 0 → 1 of 13 | 28 |

No correct read was lost on any set. Whole-grade-only counts come from the labels' note (`whole grade only`); for the longitude set they are the 13 crops listed in `tick-blind-gate-325.md`, "Coverage ceiling". Stage 1 holds 19 such labels by note (that note says 17 for latitude; both counts are of 'only' labels, the file has 19).

**Series 325 coverage** (stage-1 latitude 84 + longitude new boxes 116 = 200 labelled; the longitude labels are Claude's, not blind): flag off 123 / 200 = 61.5%; **flag on 127 / 200 = 63.5%**; bar 85%. Whole-grade-only: 2 → 6 of 32 by note; on true bare grades (stage 1: 17 by eye, longitude: 13 by eye) 0 → 4 of 30. The 170-of-200 ceiling is unchanged.

## Failures with crop numbers

- No false accept on any set, so no failure of the safety part. The guard rejected every attack crop above.
- **Whole-grade-only labels still unread with the flag on** (`diag.log`):
  - The LLR test fails even with the guard forced open: gate 1 #271, #283; gate 2 #18; gate 3 #0, #66, #240; series 325 stage 1 #21, #39, #64, #74, #82, #146, #166, #193; longitude #201, #219, #224, #259, #281. These are reader limits (score margin), not guard limits.
  - The guard stops them (cover, second line or ink): gate 1 #30, #117, #223; gate 2 #147; gate 3 #50, #59; stage 1 #9, #53, #75, #110, #113, #139; longitude #51, #90, #153, #179, #226, #246, #267. Ink beside the label (frame lines too short to remove, map detail) is the usual cause on 325.
- Series 325's other limits are untouched by this: stacked labels, minutes-only labels, crops that miss the margin.

## Limits

- All five sets are spent. Gates 1-2 and validation shaped the parameters; gate 3 and series 325 were read once with the frozen rule, but they are not fresh now. The next fresh gate is the real test.
- 0 false accepts bounds the rate at about 1% on 300 crops; the longitude set (120 crops) can only bound it at 2.5%.
- The 'blank' test has a thin margin on one validation chain (1.3x). A fainter minutes line on new sheets could pass it.
- The series-325 longitude labels are Claude's, not typed by Tuệ.
- Parameters sit at a grid edge on ink (0.03 of 0.0 to 0.1); no finer search was done, to avoid tuning on these sets.

## Correction (2026-12-02, found while making Figure 1)

The "whole-grade-only" counts above come from the label note `whole grade only, no minutes printed`. That note is not the labeller's judgment: `label_page.py` (line 113) sets it whenever a bare grade is typed (`24g`), which is also how a label printed `24ᴳ,00′` is typed. By eye on a contact sheet, most of gate 3's 28 noted crops print `,00′` (for example #26, #38, #113, #118, #122), and 2 of series-325 stage 1's 19 do (#77, #108). Label values and every gate score are unaffected (24g and 24ᴳ,00′ are the same value). What is affected: the per-set whole-grade-only columns for gates 1–3 overstate the true bare-grade labels, so the guard's gain on true bare grades there is not measured. The series-325 figures (6 of 32) stand within 2 crops. The longitude whole-only list was made by eye and is not affected.

**Recount, by what the crop prints (2026-12-02).** Method: `label_page.py` set the note on every bare grade typed, and the labellers typed `24g` for both `24ᴳ` and `24ᴳ,00′` (in gate 1 the labeller typed `24g00` for the second form, so its note is reliable; in gates 2 and 3 the typed text cannot tell them apart). So the text and the target do not settle it, and I looked at every noted crop (gate 1: 6, gate 2: 18, gate 3: 28) on contact sheets and sorted each by what it prints. The list is `work/indochine-100k/whole-bare-recount.tsv` (first viewer, Claude; the label files are unchanged). A second reader (Tuệ) then sorted the same 52 crops blind on a shuffled page with Claude's calls hidden: 52 of 52 agree (20 bare, 32 `,00′`; `work/indochine-100k/whole-bare-check-blind.json`). A first pass marked all 52 bare because the question was read as "is it a whole grade"; the page was reworded to ask what is printed and the pass redone from scratch. `whole_guard_report.py` prints the guard counts from it.

| Set | Noted by the page (old) | Print a bare grade (new) | Print `,00′` | Bare read, flag off → on | `,00′` read, off → on |
|---|---|---|---|---|---|
| Gate 1 | 6 | 6 | 0 | 0 → 1 (#76) | none |
| Gate 2 | 18 | 6 | 12 | 0 → 4 (#181, #218, #276, #283) | 12 → 12 |
| Gate 3 | 28 | 8 | 20 | 0 → 3 (#88, #146, #253) | 20 → 20 |
| **Gates 1–3** | **52** | **20** | **32** | **0 → 8 of 20** | **32 → 32** |

So the guard's gain on true bare grades is 8 of 20 on the three blind gates (old reading: 12 of 52 added). All 8 new reads are bare grades; flag off, no bare grade was read, as designed; the `,00′` labels were read in full with or without the guard. The series-325 counts (6 of 32) and the ceiling of 170 of 200 are not changed here. Fix: from now on the page sets the note only when the labeller ticks "bare grade, no minutes printed" (or Shift+Enter).
