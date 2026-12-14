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
