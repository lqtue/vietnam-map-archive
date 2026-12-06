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

## The 8 left sheets: what they are (looked at after the score; exploratory)
Points found before leaving: 0 on five sheets, 1 on three. Small pictures of all eight looked at by Claude.

| Kind | Sheets | What is on them |
|---|---|---|
| **Mostly sea** | Poulo-Canton (E) (1907), Ba-Xa (E) (1906), Tuy-Hoa (1927), Cap Pak-Loung (1906) | open sea with one island (Poulo-Canton), a coast strip (Tuy-Hoa, Cap Pak-Loung), or a strip of land along one edge and blank paper (Ba-Xa) |
| **Remote hills** | Porong (W) (1925), Muong-Soui (E) (1933), Lai-Châu (E) (1934), Phong-Saly (E) (1938) | dense hill shading and forest, few villages or road crossings that can be found on today's imagery |

What it means for the claim:
- **Sea sheets:** little to misplace, and little to test. A random quarter is mostly water. They can be tested only on
  their coast and islands, with a different click rule (points chosen on the coast, not by quarter).
- **Remote hills:** these are the sheets most likely to be worse, not better. In the 2nd-edition test the four far-off
  sheets were all air-photo sketches of remote ground. Leaving them pulls the median down. So the 190 m is
  **for sheets where a reader can find a feature**, not for all sheets.
- Say it this way: "On 20 sheets with findable features, median 190 m. 8 of 28 sheets drawn had too few findable
  features (4 mostly sea, 4 remote hills); their error is not measured."
- Possible follow-ups (not run, each needs its own rule first): (a) coast points on the sea sheets; (b) river
  junctions anywhere on the hill sheets, with the height readout to match printed spot heights.

## Edge check for the left sheets (Tuệ's idea, 6 December): rule, written before any picture or click
A left sheet is checked against its placed neighbours instead of the ground: where a river, road or coast crosses the
shared edge, its two ends should meet. This tests the sheet **against its neighbour**, not against the ground; the
claim is "joins its tested neighbours within X", never a ground miss.
- **Neighbours used:** grid-placed sheets (`grid-place.json`) and live sheets whose corner points are on the grid
  (within 0.5 km). Off-grid live sheets are not used (a break there would be theirs). Poulo-Canton (E) has no usable
  edge (sea on every side) and gets no reading here.
- **Windows:** 5 per edge, 4 x 4 km, centred on the edge at 10, 30, 50, 70, 90% of its length. The left sheet is drawn on
  top inside its frame, the neighbour underneath (live neighbours in their live placement).
- **Clicking (Tuệ):** in each window, one feature that crosses the edge: click its end on one side, then on the other
  (n = nothing crosses here). No offset is shown.
- **Score per sheet:** median distance between the two clicks over all its pairs, all edges together.
  **Joins** if the median is at most **200 m** with at least 2 pairs; fewer than 2 pairs: no reading.
  (200 m is about the ground test's typical miss; two sheets that are each right to that should meet closer.)
- Reported for each of the 7 sheets; there is no overall pass. Nothing is changed in the placement from these clicks.
- Added before any click: Poulo-Canton (E) does have one usable neighbour (Poulo-Canton (W), grid-placed), so its west
  edge is shown; expect "no reading". Sea depth lines count as features; the printed grade lines do not (they test the
  print, not the drawing). Fetch: 61 counted requests, tiles host only.

### Edge check result (6 December)
Scored once (`edge_test_325.py score` -> `edge-test-325/score.json`; answers backed up in vma-snapshots). Tuệ answered all
60 spots: 46 click pairs, 14 "nothing crosses".

| Sheet | Pairs | Median gap | Reading | Neighbours (ground-test miss where it was scored) |
|---|---|---|---|---|
| Ba-Xa (E) | 5 | 32 m | joins | Ba-Xa (W) live; Mon-Cay (E) (41 m) |
| Cap Pak-Loung | 5 | 35 m | joins | Mon-Cay (E) (41 m) |
| Phong-Saly (E) | 5 | 55 m | joins | Phong-Saly (W) (248 m) |
| Muong-Soui (E) | 10 | 56 m | joins | Plaine des Jarres (W) (142 m), Muong-Soui (W) |
| Lai-Châu (E) | 15 | 67 m | joins | Lao-Kay (W), Lai-Châu (W), Phong-Thô (E) live |
| Porong (W) | 5 | 101 m | joins | Porong (E) live, on the grid |
| Tuy-Hoa | 1 | | no reading | Poulo-Gambir |
| Poulo-Canton (E) | 0 | | no reading | Poulo-Canton (W) (sea) |

- **6 of 8 left sheets join their neighbours** (all well under 200 m; worst single pair 149 m). Tuy-Hoa and Poulo-Canton (E)
  are open sea and stay unmeasured.
- What it does and does not say: these sheets sit where their neighbours put them, to about 30-100 m. It is not a ground
  miss. Where the neighbour was in the ground test (Mon-Cay (E), Plaine des Jarres (W), Phong-Saly (W)), the left sheet
  inherits that neighbour's ground error plus the join gap. The four remote-hill sheets are now checked against their
  neighbours only; their own ground error is still unmeasured.
- Quote as: "Of the 8 sheets with too few findable features, 6 join their placed neighbours within 32-101 m (median gap);
  2 open-sea sheets have nothing to check."
