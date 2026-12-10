# Repeatability of the reader on the second-edition blind test

Rule written 8 December 2026, before the sample was drawn and before any repeat click. The pass marks below are
proposed with the rule; they are fixed once Tuệ accepts them, before the first click. Nothing here changes the
blind test's result (`blind-test-561.md`: pass, 27 sheets, median 201 m) or the published placement.

## Why
One reader made every click of the blind test. Its own repeat check (8 points) was never reached when the sitting
stopped, so reader noise on this test is unmeasured. Elsewhere it is: 1st edition (`grid-test-325.md`) 8 points, median
60 m, worst 133 m; 1:25k 8 points, median 53 m, but two repeats 1.8 and 4.5 km from the first click; an earlier
test two repeats 3.2 and 7.3 km out. A reviewer asked for it (`paper-placement/review-2026-12-08/02-methodology.md`, W7).

## What is repeated
The 80 points the reader clicked on the 27 scored sheets (`work/indochine-100k/blind-561/points.json`). Placement
unchanged: the same published files, sha `4f8a9adeaf0d`.

## Draw
- 20 sheets, simple random from the 27 scored sheets, `random.Random("561:repeat")` (sorted sheet ids).
- One point per sheet, chosen at random from that sheet's clicked points (2 or 3). So 20 points, one per sheet.
- The draw is final: no sheet or point is dropped for what it turns out to be (including the four sheets over 600 m).
- The draw is made once, by `scripts/indochine100k/repeat_561.py draw`, after this file is committed. The sheets and
  point numbers are added below; no click position is in this file.

## Clicking
- Same reader (Tuệ). One session, at least a day after the first (the first was 5-6 December, so any day after 8 December).
- For each drawn point the old sheet is shown with a **red box 1.5 km wide** around where the first click was, the
  point at a random place inside the box (not its centre). **No marker, no earlier click, no miss and no earlier
  offset is shown.** The reader finds the feature they would have picked, clicks it on the OLD SHEET, then on TODAY.
- TODAY follows the old sheet, moved by a **new hidden random 0.8-2.0 km** (same page code and fit as the blind test).
  The satellite and the height readout are as before.
- `x` = "cannot tell which feature I picked here". It is reported, and counted as over 500 m below.
- The reader does not look at the old points file or the first score before finishing. Order of the 20: random.

## Measures
For each point, from the first click (pixel p1, today t1) and the repeat (p2, t2):
- **Repeat distance** = ground distance between t1 and t2 (where the reader says the feature is today). The measure for the pass.
- Old-sheet distance: ground distance between the placed p1 and p2 (what the reader does on the old sheet).
- Change in the point's miss: miss(p2, t2) - miss(p1, t1), miss as in the blind test (published placement).
- Change in the sheet's error: the sheet's median miss with this point replaced by its repeat, against the original.
- Beside, as a sensitivity run, not a verdict: the blind test's three parts recomputed with the 20 repeats replacing the
  20 first clicks.

## Pass
**Pass needs both**
1. **Median repeat distance at most 60 m.**
2. **At most 2 of 20 over 500 m** (an `x` counts as over).

Reported with them: p90, max, old-sheet distance, the changes above. Fewer than 18 answered or `x`: no verdict.
A failed part is reported as failed.

Where the marks come from: 60 m is the 1st edition's repeat median (60 m) and the 1:25k's (53 m). Those repeats re-clicked
only today's view, with the old spot marked; this one re-clicks both views blind, so a figure above them is expected, and
60 m is under a third of the blind test's 201 m median miss: if the median repeat is at most that, reader noise explains
little of it. 2 of 20 (10%) is stricter than the 2 of 8 km-scale slips seen on the 1:25k and the earlier test, and below
the 4 of 27 sheets (15%) the blind test found over 600 m: with 3 or more slips of 500 m in 20, a slip could explain
a far-off sheet, and the four are not safe to read as placement faults.

## What it does not cover
One reader, so it measures the reader's repeatability, not agreement between readers. The reader has seen the sheet and
the first answers (a memory of where the feature was). Today's imagery is the same as before. 20 points: a median
to about 15 m, a rate of slips only coarsely (2 of 20 is 10%, 95% interval 1-32%).

## How it enters the paper
As **reader noise**: one sentence and the cells now marked "not measured" in the 2nd-edition tables (draft §5, limits),
with n = 20 and the median and p90. Not as a new verdict on the blind test and not as a change to its 201 m. If both
parts pass: "the reader repeats to X m (n = 20)". If part 2 fails: the sentence says slips of 500 m or more happen, and the
four sheets over 600 m are reported as possibly reader slips.

## Draw (8 December 2026, made after the rule was committed, d11b976d; before any repeat click)
`repeat_561.py draw`, seed `561:repeat`. Order of clicking is this order. Pictures copied from the blind test's (no fetch).
Sheet (which of its points): 1 Chamnop (W) (1 of 3), 2 Srépok (W) (2 of 3), 3 Bô Kham (E) (1 of 3), 4 Ban Song Kon (W) (2 of 3),
5 Khong (W) (3 of 3), 6 Kratié (E) (3 of 3), 7 Saravane (W) (2 of 3), 8 Cheo Reo (W) (2 of 3), 9 Thanh Hoa (E) (1 of 3),
10 Dong-Van (W) (2 of 3), 11 Mahaxay (E) (2 of 3), 12 Ya Li (E) (3 of 3), 13 Borikhane (E) (3 of 3), 14 Pha Bo (E) (1 of 2),
15 Ban-Calan (W) (2 of 3), 16 Russey Chrum (E) (2 of 3), 17 Hai Phong (W) (3 of 3), 18 Prek Preas (W) (3 of 3),
19 Chhuk (W) (1 of 3), 20 An Khê (W) (2 of 3). Not drawn: Sam Teu (W), Phan Rang (W), Trapéang Chong (W), Son Tây (W),
An Khê (E), Luang Prabang (E), Kompong Trabeck (W). By chance the draw holds all four sheets over 600 m (Chamnop, Srépok, Kratié, Pha Bo).

## How to run
Page `scripts/indochine100k/repeat_page_561.html`, code `scripts/indochine100k/repeat_561.py` (port 8812). Clicks and pictures
stay in `work/indochine-100k/repeat-561/` (git-ignored, never committed). About 15 minutes (the first sitting: median 25 s
between clicks; a box search takes longer). Score: `python3 scripts/indochine100k/repeat_561.py score` (run once, after the 20).
Tested with a dummy click (stored, scored, removed) and a simulated file (4 px and 30 m noise: verdict path runs).

## Result (10 December 2026): FAIL on part 2
Clicked by Tuệ on 10 December (one session, two days or more after the first). Scored once with
`repeat_561.py score` (`work/indochine-100k/repeat-561/score.txt`, local).

| Part | Result | Mark | |
|---|---|---|---|
| 1 Median repeat distance | **56 m** (19 answered) | at most 60 m | pass |
| 2 Over 500 m | **3 of 20**: Hai Phong (W) 882 m, An Khê (W) 653 m, Srépok (W) `x` | at most 2 | **fail** |

- p90 264 m, max 882 m. Old-sheet distance: median 61 m, max 1,092 m (Hai Phong (W): the reader picked a different
  feature on the old sheet, so the two clicks mark different places).
- Effect on the blind test (sensitivity, not a verdict): with the 20 repeats in place of the first clicks, the median
  sheet error stays 201 m; sheets over 600 m go from 4 to 5 of 27 (19%, still under the 20% mark); 25 of 27 still closer.
  Each sheet's median moves by 0 m typically, at most 88 m (Ban-Calan (W)).
- The four sheets over 600 m: three repeat within 56 m (Pha Bo (E) 109 m, Kratié (E) 55 m, Chamnop (W) 27 m), so their large
  errors are not reader noise; Srépok (W) could not be re-identified.
- **Reading:** the typical point is repeatable to about 60 m, well under the 200 m sheet error, but some points are a
  different feature. The sheet median absorbs these because a sheet has 3-4 points.
- All four repeat sets held (this test 20; 1st-edition grid test 8; 1:25k 8; earlier 1st-edition test 8): **7 of 44 over
  500 m (16%, exact 95% interval 7-30%)**.
