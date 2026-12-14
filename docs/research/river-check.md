# Can OSM rivers say how far off a sheet is? (rule, 14 December 2026, written before any score)

**Question.** Slide a sheet's blue water lines over today's OSM water. Does the best shift agree with the error a person
measured, well enough to flag sheets without clicks?

## Data, all local
- OSM: `~/Work/Data/osm/vn/vietnam-latest.osm.pbf` (rivers, streams, canals, coastline). No download.
- Sheets: the 67 sheets with blind clicks that lie at least 80% inside Vietnam (land boundary), at their **live**
  placement, with the half- or third-size scans on disk. Split by seed "river": 33 to tune, 34 held.
- Truth: per sheet, the median offset (east, north) of the person's points from the live placement.

## Method
- Sheet and OSM drawn on one ground grid of 30 m. Sheet: blueness, fine detail only. OSM: the lines, blurred.
- The frame is cut into 3 x 3 windows; each is correlated over shifts of up to 2 km. A window answers if it has water on
  both sides and its peak stands clear of every other peak more than 300 m away.
- A sheet answers if at least 2 windows do; its offset is the median of their shifts. **Flag:** offset over 600 m.

## Tune half: choose once
Fine-detail width (2 or 4 cells), OSM blur (2 or 4 cells), and how clear the peak must be (1.1, 1.3 or 1.6 times the
next). Chosen by the number of sheets whose offset is within 300 m of the clicks, among settings that answer on at least
half the sheets.

## Marks, on the held half
1. Answers on at least 50% of the sheets.
2. Offset within 300 m of the clicked offset on at least 70% of answered sheets.
3. Of answered sheets the clicks put within 300 m, at most 10% flagged.
4. With a planted 1,000 m shift (random direction), at least 80% of answered sheets flagged.

**Kill:** any mark missed. The held half is scored once. Real sheets over 600 m are reported, not judged: only about 3
of the 67 are, too few. If it passes, the next step is Laos and Cambodia (a download, ask first), where most of the bad
sheets are.

## Result (14 December, held half scored once; `work/indochine-100k/river-check/score.json`): PASS on the four marks

Settings from the tune half: detail 2, blur 4, clear 1.1.

| Mark (34 held sheets) | Got | Needed |
|---|---|---|
| Answers | 33 of 34 | at least 50% |
| Offset within 300 m of the clicks | 32 of 33 | at least 70% |
| Good sheets flagged | 1 of 29 | at most 10% |
| Planted 1,000 m shift flagged | 33 of 33 | at least 80% |

## Read with these (all looked at after the score)
- **Mark 2 is weak.** A check that always answers zero gets 30 of 33 (median gap 119 m; river check 89 m).
- **Mark 4 as written was arithmetic** (the shift was added to the answer). Re-run with the map itself moved by 1,000 m:
  33 of 33 flagged, 32 within 100 m of the expected offset. Moved by the datum correction (-514, 27): 32 within 100 m,
  median estimate -510, 30. **This is the good evidence: the check measures a whole-sheet shift.**
- **It flags none of the 16 sheets the clicks put over 600 m** (all clicked sheets, both halves). 9 give no answer
  (mostly Laos and Cambodia, where the extract has no water). 7 answer, all under 450 m.
- **A small answer can be empty.** Ya Li reads 67 m because windows of 510-2,520 m point different ways and cancel; its
  river is missing from the OSM lines (reservoir). Window agreement should be required; not done.
- **Some "bad" sheets may be bad clicks.** On the Pha Bo (E) overlay the sheet's water follows OSM's, and one of its two
  points pairs two places about 4 km apart along one river; Gia Ray (E) looks similar at one point. This is Claude's
  reading of pictures, not a measurement: no score changes. Overlays: `work/indochine-100k/river-check/overlays/`.

Not wired into any run.

**Tuệ looked (14 Dec): point 2 on Pha Bo (E) is a wrong match.** No registered score changes.

## Click audit (rule, written before it is run)
**Question.** Can the river check catch a wrong click without a person?
- For each blind click, the same match in a 12 km square centred on the point (settings above) gives the local offset.
  **Suspect:** the click's error vector and the local offset differ by more than 600 m. No answer: unknown.
- **Development**, not a test: these sheets and clicks have been seen.
- **To be worth using:** on sheets the clicks put within 300 m, at most 5% of answered points suspect; and with a wrong
  click planted (today's position moved 1.5 km, random direction), at least 80% of answered points suspect.
- Reported beside, never replacing a score: each "over 600 m" sheet with its suspect points left out.

### Click audit result (14 December, development): FAIL on the first mark
- 430 points, 214 answered, 33 suspect. Planted 1.5 km click errors: 212 of 214 suspect (passes).
- Good sheets: 18 of 168 answered points suspect (11%, mark 5%). The mark was badly drawn: a sheet can be good and hold one
  wrong click. Of the 18, 7 clicks are over 600 m off (likely wrong clicks) and 9 are under 300 m (**the check is wrong**).
- By click error: under 300 m, 12 of 156 suspect (the check's own false alarms, about 8%); 600-1,200 m, 8 of 13;
  over 1,200 m, 10 of 10. Only 23 of the 73 clicks over 600 m get an answer.
- So: not a judge. A suspect click is over 600 m off about half the time (18 of 33).

## Sweep test: Laos and Cambodia added (rule, 14 December 2026, written before any score)

**Why.** The check is meant to run on every live sheet with no click. Before that, test it on sheets it has never seen.

**Data.** The Vietnam water plus Geofabrik `laos-latest` and `cambodia-latest` (fetched 14 December, md5 checked), same filter.

**Frozen.** Detail 2, blur 4, clear 1.1. **New, fixed now (not tuned):** a sheet answers only if at least 2 windows answer
and at least two thirds of the answering windows lie within 300 m of the median shift; otherwise "can't tell". Added after
Ya Li, a Vietnam sheet, answered 67 m from windows that disagreed by kilometres.

**Held sheets.** Every clicked sheet that is less than 80% inside Vietnam and has a scan here: none was used to tune or
score the check.

**Marks**, over the held sheets that answer:
1. At least 50% of held sheets answer.
2. With the water moved by 1,000 m (random direction, matched afresh), at least 80% answer over 600 m.
3. With the water moved as in 2, at least 80% answer within 150 m of the first answer plus the move.
4. With the water moved by one half-sheet (37.5 km east or west), at most 5% answer "within 600 m".
5. Of sheets the clicks put within 300 m, at most 10% answer over 600 m.

A moved sheet that answers "can't tell" counts against marks 2 and 3. **Kill:** any mark missed: no run on all sheets.
Scored once. The check cannot see distortion of part of a sheet, or shifts beyond 2 km except as "can't tell"; "within
600 m" is a statement about the whole sheet only.

### Sweep test result (14 December, scored once; `work/indochine-100k/river-check/sweep-test.json`): PASS

| Mark (80 held sheets) | Got | Needed |
|---|---|---|
| Answers | 53 of 80 | at least 50% |
| Water moved 1,000 m: over 600 m | 51 of 53 | at least 80% |
| Water moved 1,000 m: move recovered within 150 m | 51 of 53 | at least 80% |
| Water moved one half-sheet: answered "within 600 m" | 0 of 80 | at most 5% |
| Sheets the clicks put within 300 m: over 600 m | 0 of 36 | at most 10% |

One held sheet reads over 600 m: Chong Kal (E), 780 m (clicks 610 m). Of 13 held sheets the clicks put over 600 m, the
check flags 1, calls 5 "within 600 m" and gives no answer on 7 (first written here as 6 and 6; corrected 15 December):
it measures the whole sheet, not one part.

## Sweep of every live public sheet (14 December; `work/indochine-100k/river-check/sweep.json`)

178 missing scans fetched at quarter size (6,343 tile-host requests, none failed). Reads only; nothing on VMA changed.

| Live public sheets | 1st edition | 2nd edition |
|---|---|---|
| Total | 219 | 337 |
| Within 300 m | 162 | 243 |
| 300-600 m | 2 | 4 |
| Over 600 m | 0 | 6 |
| Can't tell (too little water, or windows disagree) | 55 | 84 |

300-600 m: Pak-sane (W) (1st, 319 m), Xieng - Khouang (W) (1st, 499 m), Kon Plong (E) (2nd, 390 m), Dak To (W) (2nd, 404 m), Russey Chrum (W) (2nd, 481 m), Ya Li (E) (2nd, 400 m).

Over 600 m (metres east and north by which the sheet's water sits from OSM's):

| Sheet (2nd edition) | Off | East | North |
|---|---|---|---|
| Poste Deshayes (W) | 2054 | -1800 | 990 |
| Cheom Ksan (E) | 1583 | -720 | 1410 |
| Bô Kheo (W) | 1324 | -1290 | 300 |
| Attopeu (E) | 1148 | -1080 | -390 |
| Chong Kal (E) | 778 | 360 | -690 |
| Bô Kheo (E) | 708 | -600 | -375 |

All six are printed as compiled from air photos (sketch or mosaic), with no ground survey.

**Looked at (Claude, pictures in `river-check/look/`; not a measurement).** Poste Deshayes (W), Cheom Ksan (E), Attopeu (E),
Chong Kal (E), Bô Kheo (E): the river misses OSM's as placed and lies on it once moved. Bô Kheo (W): moving fixes one
river and breaks another, so it is off unevenly. None had been clicked except Chong Kal (E) (610 m).

**Neighbours.** The only neighbour pairs that both answer are Bô Kheo W/E (differ 965 m) and Attopeu (E)/Dak To (W) (differ
789 m). Moving a single sheet would open gaps of that order at those edges; most neighbours can't be checked at all.

"Within 300 m" speaks for the whole sheet only: it does not rule out a part that is off.

**Blind test of the flags (15 December, `blind-test-flags.md`):** 4 of the 5 unclicked flagged sheets are over 600 m off (fifth 579 m); 1 of 7 controls over 600 m.
