# Two blind tests in one sitting (rule, 14 Dec 2026, written before the draw, any fetch or any click)

Both score the run `2026-12-14-corpus-f` as it stands; nothing in it may change between the draw and the score.
**Tuệ accepted the new pass marks of test A, and the fetch (85 half-size scans, about 13,600 requests to the tiles host), on 14 December 2026, before any fetch or click: they are now fixed.**

## A. Does the printed source note flag the bad sheets? (2nd edition)
**Lead (seen after a result, so not evidence).** `blind-pipeline-output.md`: 4 of 9 flagged sheets over 600 m, 0 of 16 others.

**Flag (machine, from `scout-cards-561.json`).** The margin read lists "sketch from air photos" or "photo mosaic" and
neither "régulier" nor "irrégulier". Sheets with no card are out.

**Sample.** Sheets the run places, with no earlier ground click in any points file. Two arms, 20 flagged and 20 not,
simple random, seed "blind2:F" / "blind2:U". A sheet where 2 points cannot be found is replaced by the next of its arm
(5 spares each) and reported.

**Marks.** A sheet's miss is the median of its points; "bad" is over 600 m. **Adopt the flag** only if: bad share of
flagged at least 20%, of unflagged at most 10%, and one-sided Fisher exact p < 0.05. **Kill:** flagged share not above
unflagged. Anything else: not adopted, undecided. Fewer than 15 scored sheets in an arm: no verdict. Beside: the same
with left sheets counted as bad. 20 a side can only detect a large difference.

## B. The 1st-edition sheets no click has tested
**Sample.** Every sheet the run places from a typed value or by the twin, with no earlier **blind-test** click: all of
them, no draw of sheets (order shuffled, seed "blind2:T"). No replacement.
*Amended the same day, before any fetch or click:* the first wording said "no earlier ground click", which left 21 sheets,
under the 25 the verdict needs. 14 more have only hand-placement clicks (`place-61-325`, `first-325`); the run's placement
does not use them, so they stay in. The reader has seen those 14 before.

**Marks (accepted 5 Dec, unchanged).** Median sheet miss at most 300 m, upper end of its 95% bootstrap interval (seed
561) at most 400 m, at most 20% over 600 m. Fewer than 25 scored sheets: no verdict. Reported by how each was placed.

## The sitting (both tests)
- The `blind_harm_325` page: 3 points a sheet in 3 of its quarters; TODAY is moved 0.8-2.0 km at random for every point;
  optional feature kind. Sheets of A and B are mixed in one queue, spread evenly, so stopping early leaves every group
  part-done, not one missing. Every click is saved; any number of sittings.
- **Repeats are spread through the queue** (one after every 9 finished sheets, up to 8), so they are not lost by stopping
  early (they were on 6 Dec). More than a quarter of the repeats over 500 m apart voids the sitting.
- Scored once, when Tuệ says the sitting is over. No look at any miss before that.

## Amendment, 14 December 2026: test A stopped
Tuệ's decision, after 4 flagged, 4 unflagged and 6 typed or twin sheets were finished, and before any miss
was computed or looked at. Reason: test A has low power. If 30% of flagged and 8% of unflagged sheets are truly bad,
it passes 40% of the time (25% against 10%: 20%; 40% against 5%: 78%). This should have been worked out when the rule
was written. The 32 unclicked sheets of test A are off the queue (`draw.json`, `removed`) and no spares are used.
**Test A: no verdict.** Its finished sheets keep their clicks and are reported beside, not tested. Test B is unchanged:
same sheets, same order among themselves, same marks. Repeats stay at one per 9 finished sheets.

## What "blind" does not cover
One reader, who knows the hypothesis of A and can see a sheet's margin if they look. Sketch sheets are harder to match,
so a larger miss there mixes drawing error, placement error and click error; the test cannot separate them.

## Results (14 December, scored once; `work/indochine-100k/blind-mixed/score.json`)

**B: PASS.** 35 sheets, 32 scored (90 points), 3 left (Phu - Gia, Hon -Vat, Cua - Sot).

| Mark | Got | Needed |
|---|---|---|
| Median sheet miss | 190 m | at most 300 m |
| Upper end of its 95% interval (140-277 m) | 277 m | at most 400 m |
| Sheets over 600 m | 3 of 32 (exact 95% interval 2-25%); 6 of 35 with left counted | at most 20% |
| Scored sheets | 32 | at least 25 |

| Placed by | Sheets | Median | Over 600 m |
|---|---|---|---|
| twin cell | 14 | 219 m | 1 |
| typed cell | 4 | 137 m | 0 |
| typed frame | 14 | 204 m | 2 |

**A: no verdict** (stopped; 4 flagged and 4 unflagged sheets, 1 over 600 m in each). The script's line "with left as bad:
kill" ignores the floor of 15 sheets an arm and does not count.

**Repeats:** 11, 18, 275, 565 m. One of four over 500 m: not more than a quarter, so the sitting stands, at the limit.

**After the score (diagnostic, changes nothing).** Over 600 m in B: Ya Li 1,408 m, Borikhane (E) 1,212 m, Bô - Kham
866 m. On each, some pairs of points differ by over 1 km, so a shift of the whole sheet does not explain them;
inaccurate drawing and a wrong match cannot be told apart here. None carried a warning.
