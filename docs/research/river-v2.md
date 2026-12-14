# A more accurate river check (rule, 14 December 2026, written before any score)

**Question.** Is the check's error from what it reads (marsh symbols, text, missing river banks) or how it matches, and
can either be fixed? (Corners were looked at first: on the six flagged sheets all 24 sit on the neat line.)

## Yardstick without clicks
**Split half:** the sheet's blue is cut into 3 km squares like a chessboard; the check runs on the black squares and on the
white ones; the distance between the two answers is its random error. Click repeats differ by 59 m (median of 33), so
clicks cannot show gains much below that.

## Variants (fixed now)
| | Windows | Sub-cell peak | Drop blue specks under 300 m | OSM water-body outlines |
|---|---|---|---|---|
| base | 3x3 | | | |
| A | 3x3 | yes | | |
| B | 4x4 | yes | | |
| C | 3x3 | yes | yes | |
| D | 3x3 | yes | | yes |
| E | 4x4 | yes | yes | yes |

## Choose on the tune half, judge on the held sheets
- **Choose** (clicked Vietnam sheets used before to tune; no click is read): the variant with the smallest median split-half
  distance among those answering at least as many whole sheets as base, less 2.
- **Judge** (the other 114 clicked sheets), chosen against base, on sheets both answer. Adopt only if all hold:
  1. median split-half distance at least 25% smaller;
  2. whole-sheet answers not fewer than base less 3;
  3. median distance to the clicks not larger by more than 5 m;
  4. with the water moved 1,000 m, at least 80% recover the move within 150 m.

## Result (15 December, scored once; `work/indochine-100k/river-check/v2.json`): keep base

Tune (33 sheets, split-half median): base 64 m, A 61, B 37, C 34, D 39, E 33. Chosen: C (the smallest with enough answers).

| Judge (114 sheets) | base | C | Mark | Met |
|---|---|---|---|---|
| Split-half median (41 sheets) | 42 m | 39 m | 25% smaller | no |
| Sheets answered | 85 | 85 | at most 3 fewer | yes |
| Median distance to clicks (81 sheets) | 105 m | 93 m | not over 5 m larger | yes |
| Moved 1,000 m, recovered within 150 m | - | 80 of 85 | 80% | yes |

The gain seen on the tune half did not hold. The check's random error (two halves of one sheet) is about 40 m, under the
59 m by which repeat clicks differ.

## Within a sheet (diagnostic, after the score; 66 random answered sheets, settings C)
A window's shift differs from its sheet's by a median 74 m (24% of windows over 150 m); two halves of one window's water
differ by 127 m, which suggests a full window is noisy to roughly 60 m. So most of the window-to-window spread may be the
check's own noise; 9 of 66 sheets typically differ by over 150 m between windows.
