# Blind ground test: the 1st-edition sheets placed on the km grid

Rule written 6 December 2026, before the re-clicked corners were used, before the draw, and before any point was clicked
for this test. Pass marks proposed with the rule; fixed once Tuệ accepts them, before the first click.

## What is tested
The grid placement of the 1st-edition sheets placed on 6 December (`place-61-325.md`, 'Placement on the km grid'):
`work/indochine-100k/place-61-325/grid-place.json`, rebuilt once after Tuệ re-clicks the two dropped corners
(Muong-May (W), Cap Pak-Loung). Its sha256 is recorded in the draw file; nothing in it may change between the draw and
the score.

- **Candidate:** the grid placement moved **+480 m east, -26 m north** (the shift the 1st-edition ground test passed on;
  `first-edition-325.md`). This is what would go live.
- **Unshifted:** the same placement with no shift (how the 159 live sheets sit now).

## Draw
- Eligible: placed sheets whose grade-line fit passed the 30 m bar (46 before the re-click; the count after the rebuild is
  recorded in the draw file). Not eligible: Thakhek, Plaine des Jarres (E) (fit failed), Vientiane Ban Keun (not counted as placed).
- 20 sheets, simple random, seed `325:grid-test`; the rest in the same random order is the reserve.
- The draw is final: no sheet is dropped for what it turns out to be. A sheet where fewer than 2 points can be found is
  left, replaced by the next in reserve, and reported.

## Clicking
As the 2nd-edition blind test (`blind-test-561.md`, including its 5 December page changes), same page code:
- One reader (Tuệ). 3 points a sheet, in 3 of its 4 quarters chosen at random per sheet; if a quarter has nothing to
  click, the fourth takes its place.
- TODAY follows the old sheet through a straight-line fit of the **unshifted** placement around the spot, moved by a hidden
  random 0.8-2.0 km, new for every point. No outline, no miss and no earlier offset is shown.
- At the end 8 points are shown again: the reader's repeatability, reported, not part of the pass.

## Score
A point's miss: distance from where the placement puts the clicked pixel to the click on today. A sheet's miss: median
of its points.

**Pass needs all three**
1. **Typical:** median of the candidate's sheet misses at most **300 m**, and the upper end of its 95% interval (10,000
   resamples of sheets, seed `325:grid-test`) at most **400 m**.
2. **Bad sheets:** at most **20%** of scored sheets with a candidate miss over **600 m**.
3. **Shift:** the candidate closer than the unshifted placement on at least **75%** of scored sheets.

Fewer than 16 scored sheets: no verdict. Left sheets are also reported counted as failures (as a "quote with" line).
A failed part is reported as failed. These points are never used to change the placement and then re-score it.

Where the marks come from: parts 1 and 2 are the 2nd-edition blind test's marks; part 3 is the 1st-edition ground test's.

## What "blind" does not cover
The reader has seen these sheets while clicking crossings and corners, knows the method and wrote none of the code. The
satellite picture is not checked against survey control. Click error is inside the miss.

## Result (6 December): pass
Draw: `work/indochine-100k/grid-test-325/draw.json` (placement sha 0d9726ce3255). Scored once with `grid_test_325.py score`
(`score.json`). The pass marks were put to Tuệ before the first click; Tuệ clicked without a separate "ok", so the
acceptance is implied, not stated. After the draw, before any click, the page code was fixed (it needed the frame outline;
placement unchanged, commit 6d89b30b).

| Part | Result | Mark |
|---|---|---|
| Median sheet miss, candidate (+480, -26), 95% interval | **190 m (135-260)** | 300 m, upper 400: pass |
| Sheets over 600 m | **2 of 20** (Ma-Li-Po 841 m, Muong-May (W) 680 m) | at most 20%: pass |
| Candidate closer than unshifted | **20 of 20** (unshifted median 562 m) | at least 75%: pass |

**Quote with these:**
- **8 of 28 sheets tried were left** (fewer than 2 points found): Poulo-Canton (E), Porong (W), Muong-Soui (E), Lai-Châu (E),
  Ba-Xa (E), Tuy-Hoa, Cap Pak-Loung, Phong-Saly (E). Counting them as bad gives 10 of 28 over 600 m (36%), which would
  fail part 2. Same pattern as the 2nd-edition test (8 of 35 left).
- Fitted shift on these points: +509 m east, -11 m north (the 2nd edition's is +514, -27). Not used.
- Reader repeatability: 8 points shown again, median 60 m, worst 133 m.
- One reader; Tuệ had seen these sheets while clicking crossings and corners.
- Muong-May (W) holds a re-clicked corner (top left, re-clicked before the draw).
