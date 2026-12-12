# 1st-edition corner finder v2: frame-band finder (rule, 12 Dec 2026, written before any v2 number)

**Ask (Tuệ, 12 Dec):** fix the corner finder for the 1st edition, the main reason sheets go to a person (97 of 218 sheets have fewer than 2 corners).

**What fails now** (`corner-audit-325`, `docs/research/corner-audit-325.md`): 391 of 872 corners answered (45%). 698 refusals say "no map edge (low contrast)". The old finder needs map ink inside the line and none outside. Near many corners the map is blank paper, so it refuses. But the frame itself is always printed: a thin inner neat line (the map edge), a graduated band of bars, and a thick outer line.

**Idea (v2):** find the frame, not the map. The thick outer line is the strongest line in every window. The map corner sits a fixed number of pixels inward of the outer corner, because the frame is printed to a fixed size and the scans share one resolution (about 8.5 m per pixel). v2 finds the outer line on each axis, and the inner neat line near the learned offset, and answers only when both agree with the frame pattern.

## Data and split (fixed now)
- Population: the 218 live 1st-edition sheets, 4 corners each, the windows already cached (`corner-audit-325/crops`, 600 px around the live corner, as the old finder). No new fetching.
- Reference: the live corners (7 Dec write). Some live corners were placed by hand and some by machine, so "error" here means distance from the live corner, not from the truth.
- Split by sheet, seed 20261216: the 23 sheets the old finder was built on (7 named + 17 clicked first, one in both) go to development; of the rest, half (by the seed) join development and half are **test**. Result: 120 development sheets, 98 test sheets (`corner-audit-325/split-v2.json`). v2 is built and tuned on development only. Test is scored once, after v2 is frozen and committed.
- The window search range follows the old finder's convention: the corner is looked for near the live corner. In the pipeline the starting guess comes from the same place, so this measures refining, not finding from nothing (disclosed, as before).

## Bars (test corners)
1. Coverage: at least **80%** of corners answered (old: 45%).
2. Wrong: an answer more than **12 px** (about 100 m) from the live corner. At most **2%** of answered corners; the one-sided 95% upper bound is reported.
3. Median distance from the live corner of the answered: at most **4 px**.
Reported, not bars: sheets with at least 2 and at least 3 corners answered; what each refusal says.
Any bar missed = FAIL as scored; no retuning on test.

## Development log (12 Dec; development sheets only, test untouched)
Prototype: `scripts/indochine100k/dev/corner_band_325_proto.py`.

| Try | Rule | Answered (480 dev corners) | Median from live | Over 12 px |
|---|---|---|---|---|
| old finder | map ink inside, none outside | 45% (all sheets) | 2.6 px | |
| 1 | fixed offset from the darkest line | not built: the darkest line sits at about 75, 145 or 190 px out, by sheet | | |
| 2 | first line inside the high-variation band | 61% | 32 px | 94% |
| 3 | line with even paper outside, band starting 61-82 px out | 3% | | |
| 4 | line with empty paper 22-62 px out, band 64-92 px out (innermost / outermost) | 39% | 18-19 px | 68-79% |

**What the profiles show.** Across development corners, the band usually starts 62-78 px outside the map edge. But the frames are not one design:
- Some sheets have two thin lines near the edge (for example 0 and +21 px out on Vang-Vieng (W)), others a line about 16 px inside the live edge, others no band near the corner at all (Phu-Gia).
- The live corner often sits on the edge of the printed line, not its centre (Phu-Gia SE: line centre 3 px out).
- So "the" frame line is not fixed by one hand rule. Each rule above picks a neighbouring line on a different subset of sheets.

**Not frozen; test not scored.** No v2 exists yet that is worth a test.
