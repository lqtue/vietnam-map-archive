# Do the river flags hold on the ground? (rule, 15 December 2026, written before the draw)

**Question.** The river check flags six live sheets as over 600 m off. One has blind points. Are the other five off?

## Sample
- **Flagged:** Poste Deshayes (W), Cheom Ksan (E), Bô Kheo (W), Attopeu (E), Bô Kheo (E).
- **Controls:** 7 drawn (seed "flags") from the live public 2nd-edition sheets printed with no ground survey, answering
  within 300 m in the river check, never shown in a blind test; 4 spares replace a control left with under 2 points.
- Placement tested: the **live** annotation.

## The sitting
The `blind_harm_325` page: 3 points a sheet, TODAY moved 0.8-2.0 km at random for each. **Sheets are shown as numbers, not
names,** in random order. One repeat after every 3 finished sheets, up to 4; more than 1 of them over 500 m apart voids the
sitting. Scored once, when Tuệ says it is over.

## Marks
- A flagged sheet is **confirmed** if its median miss is over 600 m.
- **The flags hold** if at least 4 of the 5 flagged sheets are confirmed and at most 1 of the scored controls is over 600 m.
  Fewer than 4 flagged sheets scored: no verdict on the set; each confirmed sheet still counts as confirmed.
- Reported beside: each sheet's click offset against the river's shift (agree if within 500 m), and the click audit's
  suspect points (a second opinion; it drops none).

## Limits
One reader, who has read the list of flagged sheets and can see a sheet's printed title if they look in the margin. A
flagged sheet may be 2 km off, so the matching spot can lie well away from where TODAY opens: pan, or press `h`.

## Result (15 December 2026, scored once)
**The flags hold.** 4 of the 5 flagged sheets are confirmed; 1 of 7 controls is over 600 m. All 12 sheets were answered
with 3 points; 3 repeats landed 29, 40 and 69 m from the first click.

| Sheet | Median miss on clicks | River shift | Apart | |
|---|---|---|---|---|
| Poste Deshayes (W) | 2,093 m | 2,054 m | 60 m | confirmed |
| Cheom Ksan (E) | 1,547 m | 1,583 m | 111 m | confirmed |
| Attopeu (E) | 1,040 m | 1,148 m | 136 m | confirmed |
| Bô Kheo (W) | 689 m | 1,324 m | 639 m | confirmed |
| Bô Kheo (E) | 579 m | 708 m | 179 m | not confirmed (bar 600 m) |

- Click offset and river shift agree within 500 m on 4 of 5. The exception is Bô Kheo (W), which the sweep had already
  marked uneven: its clicks give about half the shift the rivers give.
- Controls: medians 56, 124, 213, 258, 264, 420 and **1,412 m (Muong Khoua (W))**. Muong Khoua's three points are 17,
  1,412 and 2,601 m, and the river check answers it at 100 m: the points disagree with each other, and nothing here says
  whether the clicks or the sheet are at fault. It counts as over 600 m, as the rule says.
- Click audit (reported beside, drops none): it answered 10 of 36 points and marked 2 as suspect, Ban Mé Thuot (E)
  point 1 (1,571 m) and An Diêm (W) point 3 (5,941 m), both controls whose medians are under 600 m. It answered 1 point
  on the flagged sheets (Attopeu (E), agreeing with the click) and none on Muong Khoua. The audit failed its own mark
  earlier, so this is weak support.
- What this does not show: the same reader had seen the list of flagged sheets, and a 2 km offset is visible while
  clicking. It says nothing about sheets the check passes or cannot answer.

Clicks and scores: `work/indochine-100k/blind-flags/` (`points.json`, `score.json`, `click-audit.json`).

**Read with care (added after the score).** "River shift" and "Apart" above compare medians. Point by point:
Attopeu (E) and Bô Kheo (E) are off the same way at all three points; Cheom Ksan (E) at two (the third is off 1.0 km
east, 1.1 km north); Poste Deshayes (W) is off 3.9 km west, 2.1 km north-west and 2.0 km north-east, so its 60 m
"agreement" is the middle point alone; Bô Kheo (W) also points three ways. No single shift corrects the last two.
