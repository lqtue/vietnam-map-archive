# Placing a sheet by joining its edges to its neighbours (rule, 14 Dec 2026, written before any score)

**Question.** Lines that cross a neat line should continue on the neighbouring sheet. Is that enough to tell a
sheet's right neighbour from wrong ones, and so to place odd 1st-edition sheets that have no twin?

**Looked at before writing.** Counts only, no score: 11 of the 12 odd sheets have a placed neighbour on some edge at
their typed cell (that count read the typed frame); 211 neighbour pairs with a 1st-edition sheet have scans on disk.

## Score
- Scans already on disk (half size, or the 2nd edition's third size). No downloads.
- Each side of the shared edge: a strip just inside the neat line, resampled to the ground at 34 m, from the sheet's own
  corners (run `2026-12-14-corpus-f`). Ink = darkness and blueness; profile along the edge = mean across the strip,
  high-pass 500 m.
- Score = correlation of the two profiles, best over a shift of 600 m along the edge; mean of the channels used.

## Stage 1: can it tell a true join from a false one? (ordinary sheets)
- 60 neighbour pairs, drawn with seed "join", each holding a 1st-edition sheet, both sheets placed automatically, none of
  the 12, no sheet used twice. First 30 = tune, last 30 = held.
- Per pair: the true score, and 20 false scores: the same edge of sheet A against the facing edge of 20 other drawn-at-
  random sheets, moved to the neighbour's place (none that shows that ground).
- Settings chosen on the tune half only, by how often the true join ranks first (ties: median lead over the best false):
  strip 100-400 m or 100-800 m; smoothing 1 or 2 samples; both inks or blue only.
- Floor F = the highest false score of the tune half under the chosen settings.
- **Pass, on the held half:** true join ranks first in at least 24 of 30; true score above F in at least 15 of 30;
  false scores above F at most 3 of 600. **Kill:** any mark missed; the 12 odd sheets are then not scored.

## Stage 2: the 12 odd sheets (only after a pass)
- Candidates and prior as in `odd-frames-number-325.md` (number and name). Neighbours: placed sheets of either edition,
  never one of the 12. A candidate is scored if some edge has a neighbour over at least 10 km; score = mean over those edges.
- Answer the best candidate if its score is at least F, beats every other scored one and at least 5 others are scored.
- **Pass:** 0 wrong and at least 6 of 12 right. **Kill:** any wrong answer. The twin's 2 answers are reported beside.
- These 12 have served twice before, so this is development, not a fresh test. Wiring into a run needs Tuệ's yes.

## Result of stage 1 (14 Dec, scored once; `work/indochine-100k/edge-join-325.json`): KILL

| Held half (30 pairs) | Got | Needed |
|---|---|---|
| True join ranks first of 21 | 14 | 24 |
| True score above the floor (0.256) | 4 | 15 |
| False scores above the floor | 2 of 600 | at most 3 |

Settings from the tune half: strip 100-400 m, smoothing 2, both inks (true join first 12 of 30; the eight settings gave
5 to 12). Held medians: true 0.159, false 0.079. So there is a signal (first 14 of 30 where chance gives about 1.4) but
it is far too weak to place a sheet. **Stage 2 not run.** Why it is weak was not examined.
