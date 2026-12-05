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
