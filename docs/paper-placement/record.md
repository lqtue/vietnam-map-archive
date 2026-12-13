# Placing the Indochina 1:100,000 map, both editions: the record

Written 7 December 2026 to close the run of 3-7 December. Every number below is copied from the research note named
beside it (`docs/research/`); those notes name the script and output file that make it. The preprint draws only from
here. 1st edition = CartoMundi series 325 (1900-47, 220 rows); 2nd edition = series 561 (1947-59, 360 rows).
Reader for every click and look: Tuệ (one reader). "Rule first" = the pass marks were committed before the data they judge.

## The question
Where do the sheets of a map series really sit on the ground, and which check could have shown us wrong?

## Where it ended
| | 2nd edition | 1st edition |
|---|---|---|
| Live | 348 written 5 Dec (337 public, 11 draft), then 12 more as hidden drafts | **219 of 220** (7 Dec) |
| Method | frame corners -> printed 37.5 x 50 km Bonne cell -> one shift +514 m E, -27 m N (heights) | the same grid (found printed on these sheets too) -> +480 m E, -26 m N |
| Blind ground test (rule first) | **pass**: median 201 m (123-304), 27 sheets | **pass**: median 190 m (135-260), 20 sheets |
| Left in the blind test | 8 of 35 tried (counted bad: would fail) | 8 of 28 (counted bad: would fail); 6 of 8 join neighbours at 32-101 m |
| Filing faults found by the print | 7 sheets, 37.5-75.5 km | 9 sheets, 37.5-78 km (3 exchanged W/E pairs; Kralanh W and E, Pnom Koulen E); 2 records pointing at the wrong scan; 1 misprint (Thakhek) |
| Not placed | none | Ke-Bang (W): no scan of the west half in the IGN deposit |

Notes: `blind-test-561.md`, `grid-test-325.md`, `terrain-coast-561.md`, `place-61-325.md`.

## 2nd edition: what was done, in order
1. **Edge finder** (`edge-finder-561.md`, rule first). Round 1 **fail** (median 3.6 px / 31 m, p90 8.0 px against 6, max 31 px
   against 12). Round 2, fixed finder, fresh sheets: **fail on the max only** (median 1.0 px, p90 2.2 px, max 13.5 px against 12).
2. **Where the sheets sit: OSM witness** (`osm-check-561.md`, rule first). Round 1: shared shift 480 m west (n = 41 items).
   Round 2 on 50 fresh sheets: the frozen correction leaves medians of -43 m E, -22 m N: **confirmed**. "Good to 50 m": **no**.
3. **Cause, from a source.** Survey of India, *Technical Report 1947*, Part III, ch. II §4: the 1902 longitude of the
   Hanoi origin was 11.25" in error, found in 1930-33, never put into the sheets. That is 325-341 m, about two-thirds of the
   measured shift; about 150-190 m is left, unsourced.
4. **Second witness, heights** (`terrain-coast-561.md`, rule first). 127 of 131 sheets accepted against nulls; pooled
   east 16.0" (OSM: 16.29"), no shared witness. Coast as a witness: **killed** by its rule (1 of 3).
5. **The sheets are turned** (rule first): fitted on predicted Bonne turn, slope 1.13 (0.99-1.78), 22 of 24 the predicted way.
6. **The printed km grid.** 291 standard sheets sit on one 37.5 x 50 km lattice (centre 15 m median); printed corner km on
   three sheets match exactly. Grid placement against live, rule first: **pass**, point miss 266 -> 173 m, closer on 22 of 24.
   Heights under the grid, rule first: **pass**, spread of sheet shifts 103 -> 66 m; shift +514 E, -27 N.
7. **Trial of all 348**, then refined corners and Tuệ's hand corners on 38 sheets (151 of 152). Hand points (126, 35 sheets,
   **not blind**): 654 -> 223 m; on the 29 sheets that were on the site, 565 -> 210 m, closer 29 of 29.
8. **Published 5 Dec** (Tuệ's yes): 348 written, read back 348 of 348.
9. **Blind test, 6 Dec** (rule first): median 201 m (123-304); 4 of 27 over 600 m; 25 of 27 closer than before.
   After the result, exploratory: the four far sheets are all air-photo sketches or mosaics; the 11 ground-survey sheets
   have median 217 m and none over 321 m.

## 1st edition: what was done, in order
1. **Ground check of the old placement** (`first-edition-325.md`, rule first): does it need +480 / -26? **Pass**: closer on
   18 of 20 sheets, median 512 -> 177 m. The 90th percentile did not improve (995 vs 1,015 m). North not settled (fit +43).
2. **Corner finders**: v1 **fail** (median 8.1 px against 8), v2 **fail** (whole sheets missed: p90 999 px), v3 (v2 + "no
   answer") **pass**: 9 of 15 answered, median 1.6 px, worst 3.3 px, no wrong answer.
3. **Finding, not a test:** the 1st edition is cut on the 2nd edition's km cells (188 corners, median 32 m E, 30 m N from a
   grid line). The km is printed at the corners. Found after Tuệ pointed at the corner hooks.
4. **Grid placement + shift, blind test** (`grid-test-325.md`, rule first): **pass**, median 190 m (135-260), 2 of 20 over
   600 m, closer than unshifted on 20 of 20. Reader repeat: median 60 m.
5. **Every sheet from its own print.** Corner km read from crops on 140 sheets: cell agrees on 139 (the one that did not was a
   filing fault); graticule sheets 48 of 48. On the 49 graticule-placed sheets the printed grade crossings sit a median 31 m from the grid placement (one sheet over 100 m). Odd frames by printed km;
   Vientiane Ban Keun by 12 grade crossings; Ron (W) by its neighbour's cell (rule written after its own test failed).
6. **Joins looked at after every move**: no break seen; a few "can't tell" on sea or blank paper.
7. **Live 7 Dec** (Tuệ's yes): 218 written, read back equal; 159 moved (centre median 477 m, 50 m without the shift); 59
   placed for the first time. Then the catalogue fix and sheet 22 W: 219.

## Checks that failed or were withdrawn (all go in the paper)
| Check | Edition | Result |
|---|---|---|
| Edge finder, rounds 1 and 2 | 2nd | fail (round 2 on one corner, 13.5 px) |
| Printed coordinate ticks on all sheets | 2nd | fail: 86 of 112 pairs agree, bar 80% |
| Coast as a witness | 2nd | killed, 1 of 3 |
| Terrain peak-clarity rule | 2nd | 0 of 3 by the letter; the rule was badly scaled; not changed |
| Own height shift per sheet (south Laos) | 2nd | passed two point tests, then **tore the joins** (1.26-1.35 km); withdrawn |
| Bend Kompong Som (W) to its points | 2nd | fail |
| Corner finders v1, v2 | 1st | fail |
| Ron (W) by grade crossings | 1st | fail: the page asked for a line outside the frame; I first blamed the drawing and withdrew that |

## Lessons
1. **A witness that does not share the method's error decides.** The shift was seen by OSM clicks, by heights and by a 1947
   survey report: three witnesses, no shared input. The method's own agreement (frame fits, joins, print reads) never
   measured the ground.
2. **A point test inside a sheet cannot fail at its edge.** The own-shift fix passed two point tests and broke the joins.
   Check neighbours before moving a sheet.
3. **Read the print first.** The km grid was printed on both editions all along. Finding it replaced days of line finding
   and fitting, and it exposed the catalogue faults.
4. **The catalogue is a witness too, and it errs.** 16 sheets were filed tens of km off (11 counted at first; 5 more found 13 Dec on sheets placed for the first time); two records pointed at the wrong
   scan because the deposit's own file names were wrong. Only the print settled each one.
5. **"Left" sheets are not random.** Both blind tests left about a quarter of the drawn sheets (sea, remote hills). Both pass
   marks fail if those count as bad. The numbers speak for sheets with findable features.
6. **Say when a rule came after the result.** Ron (W), the km-grid build, the 2nd-edition trial and the source-type grouping
   are labelled that way. A test that could not fail is not reported as one.
7. **One reader.** Repeatability 60 m (1st) and 86 m (1st, ground check; two repeats 3-7 km apart, cause not checked); not
   measured on the 2nd. A second reader is the largest open gap.
8. **Cost.** Local crop runs through the image Worker used up the site's free quota on 4 Dec and took the site down. Bulk
   jobs now read from the tile store only (`VMA_TILES_R2=1`).

## Open
- North value: -26 (OSM), -27 (heights), +43 (1st-edition fit, not used). Not settled.
- South Laos air-photo sheets 0.5-1.7 km off inside; Kompong Som (W) about 1 km. Warning notes drafted, not published.
- Ke-Bang (W): a 1949 print sits in another Nakala collection (IDC, CC BY-NC-SA); not used.
- L7014 (1:50k): no absolute check. Out of this paper's scope (Tuệ, 7 Dec); stated as a limit.
