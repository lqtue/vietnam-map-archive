# 1st edition (series 325): ground check of the placement

Written 5 December 2026, before any point on a 1st-edition sheet was clicked. Code: `scripts/indochine100k/first_325.py`.

## Where it stands (read from the live data, 5 Dec)

- 220 rows; 159 public and placed from their printed grade lines (4 corners, first-order fit, no shift); 61 public and
  unplaced. No ground check of any kind so far.
- Of the 61 unplaced: 34 "graticule line not found near its predicted position", 14 line fit failed, 5 no border pair,
  8 other (`work/indochine-100k/325-graticule/`, main checkout).
- Compared with the published 2nd-edition sheet of the same number and half (127 have one): centres differ by a median
  505 m east, 30 m south. Both editions used the same grade-to-degree conversion, so this restates the shift the
  2nd edition received. It is **not** a ground check.

## Filing suspects (more than 20 km from the 2nd-edition twin)

| Sheet | Lies, from its twin | Same, against the twin's box from before 5 Dec |
|---|---|---|
| 85 W Xieng-Khouang (W) | 35.9 km east | (read as wrong on 2 Dec) |
| 88 W Phu-Dien (W) | 37.1 km east | 37.6 km east (read as wrong on 2 Dec) |
| 159 W Kralanh (W) | 77.4 km east | **2.9 km east**: both editions were filed alike; the 2nd was then moved from its print |
| 159 bis E Pnom Koulen (E) | 78.3 km west | **2.8 km west**: the same |

The last two very likely carry the misfiling the 2nd-edition print confirmed. Each still needs its own print read.
They are left out of the sample.

## The question

Does the live placement of the 1st edition need the same shift the 2nd edition needed: **+480 m east, -26 m north**
(the 2nd edition's figure for a placement made from printed grade lines; `osm-check-561.md`, option C)?
The older survey may use another origin, so this is not assumed.

## Sample and clicks

- 20 sheets drawn at random (seed 325) from the 155 public placed sheets that are not suspects.
- Pictures come from the tiles host only (the script refuses any other address). The page opens on the busiest part of
  each quarter: coloured pixels, or dark ink on a grey scan.
- 4 points a sheet, one in each quarter: the same feature on the old sheet and on today's satellite or street map.
  The page shows the sheet in its live placement only. Tuệ knows the direction of the shift under test, so this is not
  blind to the idea, but the page never draws the candidate.
- A sheet with fewer than 4 points (key x) drops out. No replacement.

## Rule

For each sheet: median distance from the clicked truth, live against candidate.

- **Pass:** the candidate is closer on at least 75% of the scored sheets, **and** the median over all points falls by at
  least 150 m.
- **Fail:** anything else. No shift is carried to the 1st edition, and its error is reported as measured.
- **No verdict:** fewer than 16 sheets scored.
- Reported whatever happens: median and 90th percentile for both, every sheet, and the median shift the points
  themselves ask for (an estimate, not a test).

A pass allows a trial copy of the 155 shifted; publishing it needs Tuệ's yes. It would not touch the suspects, the 61
unplaced sheets, or the joins between sheets, which get their own look first (a point test passed on the 2nd edition
once and still tore sheets apart).

## Not in this run

- The 61 unplaced sheets. Next step for them: find their frame corners as on the 2nd edition (needs corner pictures from
  the tiles host, about 4 a sheet plus an overview).
- The suspects: read each print.

## Changed on 6 December, before any picture was fetched or any point clicked
The 2nd-edition blind test showed two faults in the page planned above: it opens today's map where the live placement
says and then reuses the first click's offset (pushing later clicks toward it), and a rule that needs 4 points on every
sheet, with no replacement, would likely end with no verdict (8 of 35 sheets were left there at 2 points).
- **Page:** the blind-test page (`blind_561.py`, run through `first_325.py`). Today's map follows the old sheet from a
  fit of the live placement **moved 0.8-2.0 km in a random direction, new for every point**; height under the mouse
  (one GLO-30 tile of the 35 needed is not on disk: no height there).
- **Points:** 3 a sheet in 3 of its 4 quarters (the fourth if one is empty). A sheet counts with **2 or more** (was 4).
- **Replacement:** a left sheet is replaced by the next in a reserve (the other 135, order from seed `325:reserve`,
  `work/indochine-100k/first-325/draw.json`). The 20 drawn are unchanged. Spare pictures are fetched only on a yes.
- **Repeats:** 8 points shown again at the end; reported, not part of the pass.
- **Unchanged:** the candidate (+480, -26 m), never drawn; both pass marks; no verdict below 16 sheets.
- **Added to the report, not the verdict:** the closer count with every left sheet counted as not closer.

## Checked before the first click (6 December)
- 20 pictures fetched, tiles host only (2,901 requests), each whole and half the scan's size. No spares yet.
- Page, on a scratch copy: renders; a click was stored within 1 picture pixel; leave, second look and end work.
- Placement used by the page and scorer meets the live annotation's 4 corners within 5 m (first-order fit of 4 corners).
- Scorer, with made-up points: truth = live + (480, -26) gives candidate 0 m, closer 20 of 20, pass; truth = live gives
  closer 0 of 20, fail.
- `live.json` holds public 2nd-edition rows only (the hidden drafts are left out). Re-running `prep` on it gives the same
  20 sheets and 4 suspects; only 85 W's distance from its twin comes out empty, because that twin is hidden.
