# Roads as a second signal for the sheet check (rule, 15 December 2026, written before any score)

**Question.** Slide a sheet's road ink over today's OSM roads, as the river check does with water. Does it agree with the
rivers, and does it reach sheets the rivers cannot read?

## Data, all local
OSM roads from the same Vietnam, Laos and Cambodia extracts. Live placements and the scans on disk.

## Method
As the river check (30 m grid, 3x3 windows, detail 2, blur 4, clear 1.1, the two-thirds agreement rule), with road ink for
water ink.

## Choose on the tune half (33 sheets used before to tune; no click is read)
Six variants: ink = **dark** (black lines: darkness, fine detail, not where blue or brown), **red** (red over green, fine
detail) or **both**; OSM roads = **main** (trunk to tertiary) or **wider** (main plus unclassified). Chosen: the variant
with most sheets where the two chessboard halves (3 km squares) both answer and lie within 150 m of each other.

## Judge on the other 114 clicked sheets
1. With the roads moved 1,000 m, at least 80% of answered sheets recover the move within 150 m.
2. Where roads and rivers both answer, at least 80% lie within 150 m of each other (fewer than 25 such sheets: no verdict).
3. Of answered sheets the clicks put within 300 m, at most 10% answer over 600 m.
4. With the roads moved one half-sheet (37.5 km east or west), at most 5% of judged sheets answer within 600 m.

All four: roads run on all 556 live sheets, and each gets one of: both agree / they disagree / one only / neither. Any
missed: roads are not used. Limits: roads were built, moved and straightened since the 1950s; a straight road says nothing
along its length; the clicks have been seen before.

## Result (15 December, scored once; `work/indochine-100k/river-check/road-score.json`): FAIL on mark 2, roads not used

Tune: sheets whose two halves agree, of 33: dark 1, red 5-6, both 1. Chosen: red ink, wider roads.

| Judge (114 sheets; 32 answered) | Got | Mark | Met |
|---|---|---|---|
| Roads moved 1,000 m, recovered within 150 m | 28 of 32 | 80% | yes |
| Agrees with rivers within 150 m | 19 of 25 (76%) | 80% | **no** |
| Good sheets (by clicks) answering over 600 m | 1 of 24 | at most 10% | yes |
| Roads moved one half-sheet, answering within 600 m | 0 of 114 | at most 5% | yes |

**After the score (not part of the test).** In all 6 disagreements the rivers were closer to the clicks. On the six sheets the
river check flags, roads give no answer on 5; on Bô Kheo (E) they say 1.6 km east against the rivers' 0.6 km west.
