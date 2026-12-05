# Blind test of the published second-edition placement

Rule written 5 December 2026, before the sheets were drawn, any picture fetched for this test or any point clicked. The pass marks were
proposed with the rule and **accepted by Tuệ on 5 December 2026, before any point was clicked: they are now fixed.**

## What is tested
The placement in `grid-trial-561-hand.4f8a9adeaf0d.json` (published 5 December), 348 sheets. The 12 placed later by
another rule are not in it. Nothing in the placement may change between the draw and the score.

## Draw
- Eligible: sheets with **no** earlier ground click in any points file (310).
- 30 sheets, simple random, seed 561; the rest of the eligible list in the same random order is the reserve.
- A sheet where fewer than 2 points can be found is left, replaced by the next in reserve, and reported.

## Added after the draw, before any picture was fetched for this test or any point clicked
- The draw is final. No sheet is dropped for what it turns out to be (south Laos sketch, one of several printings of a
  ground, provisional frame). The score lists which drawn sheets are such cases; they stay in.
- If a chosen quarter has nothing to click, the fourth quarter takes its place.
- Pass part 3 is counted over the scored sheets that had an old placement (some reserve sheets were drafts with none).

## Clicking
- One reader (Tuệ). 3 points a sheet, in 3 of its 4 quarters (chosen at random per sheet).
- The old sheet is shown; the reader picks a feature there, then finds it on today's satellite or map.
- **The satellite view opens shifted** from where the placement says the spot is, by 0.8 to 2.0 km in a random direction,
  a new shift for every point. No outline, no miss distance and no earlier point's offset is shown or used.
- At the end 8 points, drawn at random from those clicked, are shown again (old-sheet spot marked, today's click hidden):
  the reader's own repeatability. Reported, not part of the pass.

## Score
A point's miss is the distance from where the published sheet file (thin-plate spline) puts the clicked pixel to the
click on today. A sheet's miss is the median of its points. The same pixel through the placement that was live before
(`261205-561-live-before-publish.json`) gives the old miss.

**Pass needs all three**
1. **Typical:** median of the sheet misses at most **300 m**, and the upper end of its 95% interval (10,000 resamples of
   sheets, seed 561) at most **400 m**.
2. **Bad sheets:** at most **6 of 30** with a miss over **600 m**.
3. **Better than before:** closer than the old placement on at least **24 of 30** sheets.

With other than 30 scored sheets the counts in 2 and 3 become the same shares (20%, 80%). Fewer than 25 scored: no verdict.
A failed part is reported as failed. These points are never used to change the placement and then re-score it.

Where the marks come from: on the earlier, not-blind points the typical miss was 223 m, 8 of 35 sheets were over 500 m
and all 35 were closer than before (29 of 29 among those that had been on the site).

## What "blind" does not cover
The reader has seen the placement on check pages and on the site, knows the method and wrote none of the code. The
satellite picture itself is not checked against survey control. Click error is inside the miss.

## Changed before any click (5 December): the page was too hard to use
Tuệ could not find the area: TODAY showed the whole region until a point was picked on the old sheet. No point had been
saved and no old-sheet pick made (no `points.json`). Changed, pass marks and draw unchanged:
- TODAY now follows the old sheet from the start, through a straight-line fit of the placement around that spot, **moved
  by the same hidden random 0.8-2.0 km as before**, new for every point. This replaces "the satellite view opens" after
  the pick. The reader drags TODAY to line the two up, as on the earlier page.
- A height readout under the mouse on TODAY (Copernicus GLO-30), to match the heights printed on the old sheet.

## Checked before the first click (5 December)
- Scoring code: gives back 223 m on the earlier points, and matches the misses recorded at the click within 4 m.
- Page: real clicks at four earlier points were stored within 0.2 scan pixel, and scored to the same miss (1 m).
- Fixed before any real click: the satellite shift was reused on a re-pick; the page's maps kept a stale size.
- Not checked: pictures still to be fetched (the fetch asserts each is half the scan's size).
- After the change: re-run, same four points within 0.2 scan pixel; TODAY's centre sits off the placement by the drawn
  shift (within 3 m).

## Stopped at 27 scored sheets (6 December), before any miss was computed
Tuệ chose to score without going on. Written before `score` was first run; no miss on these points had been computed or shown.
- 35 sheets tried: the 30 drawn and reserves 1-5. 27 have 2 or more points (23 drawn, 4 reserve). 8 were left.
- Left: Vang Vieng (E), Pak Hin Boun (E), Luân Châu (E), Phong Thô (W), Thmar Puok, Sop Cop (E), Than-Poun (W), Prek Preas (E).
- **A departure from the rule.** The rule replaces every left sheet, which calls for reserves 6-8 (Siem Réap (E), Thanh-Ba (E),
  Poste Deshayes (W)). Only 5 spare pictures had been fetched, so the page stopped at Siem Réap (E). They were never shown.
- 27 is above the floor of 25, so there is a verdict; parts 2 and 3 use the shares (20%, 80%).
- The 8 repeat spots were never reached (they come after the last sheet). The reader's repeatability is unmeasured.
- **Reported beside the verdict, not part of it:** part 2 with every left sheet counted as over 600 m (out of 35). The view follows
  the placement, so a sheet where nothing can be found may also be a badly placed one; the left sheets are not a random part.

## Result (6 December): pass
Run once, `blind_561.py score`; output `work/indochine-100k/blind-561/score.txt`, clicks `points.json`, the annotations scored
`annotations.json` (same folder). 27 sheets, 80 points, 35 sheets tried, 8 left.

| Part | Result | Mark | |
|---|---|---|---|
| 1 median sheet miss (95% interval) | 201 m (123-304) | at most 300 (upper at most 400) | pass |
| 2 sheets over 600 m | 4 of 27 (15%) | at most 20% | pass |
| 3 closer than before | 25 of 27 (93%) | at least 80% | pass |
| Beside the verdict: part 2 with the 8 left sheets counted as over 600 m | **12 of 35 (34%)** | 20% | **would fail** |

- Old placement on the same 27 sheets: median sheet miss 586 m.
- Per point (80): median 209 m, 75th percentile 410 m, 90th 1,061 m.
- Over 600 m: Pha Bo (E) 2,112 m, Srépok (W) 1,760 m, Kratié (E) 1,380 m, Chamnop (W) 1,050 m. Further from the clicks
  than the old placement: Pha Bo (E) (2,112 against 2,034) and Kratié (E) (1,380 against 916).
- So the pass speaks for sheets where the reader could find at least two things, not for all sheets.
- Repeatability of the reader: not measured.
- Part 3 includes two sheets that were filed about 75 km off before (Ya Li (E), Khong (W)). Without them: 23 of 25 (92%).
- Placement unchanged: the 348 `publish-561/ready` files (not tracked) are dated 5 December 18:40:07, before the draw
  (055a5704, 23:27). `annotations.json` holds what was scored.

## After the result: the four sheets over 600 m (exploratory, not part of the test)
Looked at on 6 December, with the misses known. Nothing in the placement changed; no point relabelled or re-scored.

**What each sheet prints about its sources** (top left margin). All four are "Édition provisoire" with no ground survey:
Chamnop (W) and Pha Bo (E) are sketches from air photos (R.A.F. 1945; I.G.N. 1953); Kratié (E) and Srépok (W) are photo
mosaics (R.A.F. 1945, 1950). The 27 scored sheets, grouped by that note (read from the header strips by Claude):

| Source printed on the sheet | Sheets | Median miss | Worst | Over 600 m |
|---|---|---|---|---|
| Ground survey (some updated from photos or maps) | 11 | 217 m | 321 m | 0 |
| Part survey, part air-photo sketch | 6 | 109 m | 199 m | 0 |
| Air-photo sketch, no survey | 7 | 316 m | 2,112 m | 2 |
| Photo mosaic | 3 | 1,380 m | 1,760 m | 2 |

Groups: survey = Thanh Hoa (E), An Khê (E), Phan Rang (W), Son Tây (W), Prek Preas (W), Trapéang Chong (W), Khong (W),
Hai Phong (W), Dong-Van (W), Saravane (W), Ban-Calan (W); part = Kompong Trabeck (W), Luang Prabang (E), Cheo Reo (W),
Bô Kham (E), Borikhane (E), An Khê (W); sketch = Mahaxay (E), Sam Teu (W), Chhuk (W), Russey Chrum (E), Ya Li (E),
Chamnop (W), Pha Bo (E); mosaic = Ban Song Kon (W), Kratié (E), Srépok (W). The grouping was made after seeing which
sheets were far off, so it is a lead to test on fresh sheets, not a result.

**Point by point** (click minus published, east and north):
- Chamnop (W): +566 +523, +913 +520, +795 +1096. All three off to the north-east: the drawing, or this sheet's frame.
- Srépok (W): +1736 -288, +3453 -648, +1236 +771. Kratié (E): -1290 +490, -98 -293, -1382 -112. The points of one sheet
  disagree by 1-2 km or more, which no single shift of a rigid frame gives: uneven drawing (a mosaic), or wrong matches.
- Pha Bo (E): +127 +283, -3841 -753. The elevation fit (no clicks, `terrain-grid-561.part1.json`) puts this sheet's own
  shift at +600, -59 against the shared +514, -27, so its frame is within about 90 m: the 3.9 km point is a wrong match
  or a badly drawn spot. Which of the two was not checked.
- No elevation fit exists for the other three.
