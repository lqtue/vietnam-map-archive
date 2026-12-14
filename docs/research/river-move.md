# Should sheets be moved to fit the rivers? (rule, 14 December 2026, written before any score)

**Question.** If every live public sheet the river check answers were moved by its answer, would positions on the ground
get better, and what would happen at the sheet edges? A simulation: nothing is moved on VMA.

**Policies** (judged apart, same marks): move **all** answered sheets; only those **over 300 m**; only those **over 600 m**.
A sheet the check cannot answer stays where it is.

## Marks
- **A. Ground (blind clicks).** On clicked sheets that answer and were not used to tune the check: median sheet miss
  falls by at least 30 m; no more sheets over 600 m than now; sheets better by over 50 m outnumber sheets worse by over
  50 m at least two to one.
- **B. Frame edges.** Of all pairs of neighbouring sheets (same edition, at least 10 km of shared edge), at most 5% would
  open or overlap by more than 300 m.
- **C. Rivers at edges.** Local river matches just inside each side of an edge (12 km squares, the click audit's
  settings): where both sides answer, the median mismatch across the edge does not rise, and the share over 300 m does
  not rise.

A policy is supported only if it meets A, B and C. A policy that moves fewer than 25 clicked sheets gets "no verdict" on A,
judged on the sheets it moves.

## Limits, known before
The check's settings were chosen on click agreement (the tune half is left out of A); on the Vietnam held half it was
already seen that the answer lies 89 m from the clicks against 119 m for no move, so A is development, not a fresh test.
Three policies are tried. Local matches are noisy (about 8% off by over 600 m).

## Result (14 December, scored once; `work/indochine-100k/river-check/move.json`): no policy supported

556 sheets, 417 answered, 884 neighbour pairs, 731 edges with a river match on both sides.

| | Move all (402) | Over 300 m (12) | Over 600 m (6) | Mark |
|---|---|---|---|---|
| Clicked sheets judged | 85 | 3 | 1 | 25 for a verdict |
| Median miss, now -> moved | 173 -> 151 | 558 -> 177 | 610 -> 199 | falls by 30 m or more |
| Better / worse by over 50 m | 21 / 10 | 3 / 0 | 1 / 0 | 2 to 1 |
| Neighbour pairs opening over 300 m | 37 (4%) | 35 (4%) | 16 (2%) | at most 5% |
| Edges with rivers over 300 m apart, now -> moved (all 731) | 217 -> 218 | 217 -> 222 | 217 -> 221 | does not rise |
| River mismatch on the moved sheets' edges, median | 135 -> 121 | 345 -> 441 | 488 -> 1,211 | reported |

Move all misses A (22 m gain, 30 needed) and C (by one edge). The large movers get better inside, on very few clicked
sheets, and worse at their edges. The local edge matches are noisy: 30% of edges already read over 300 m apart.
