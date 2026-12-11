# Placement benchmark v0: frame corners, scored by coverage and wrong answers (rule, 11 Dec 2026, before any scoring)

**Question.** With the labels we already hold, can a small benchmark tell corner-finding methods apart, when each may
decline to answer? **Bet.** Bet 2, measured gates. Local only: nothing is published (scan rights, basemap terms unchecked).
**Kill.** If on both datasets every pair of methods has overlapping exact 95% intervals on both coverage and wrong-answer
rate, the benchmark is too small to separate methods: stop at v0 and say so.

## Datasets (fixed)
- **D1, L7014 fresh (US 1:50,000):** the 50 sheets of `l7014-edge-fresh.md` (drawn 9 Dec, seed 20261222; no finder was
  built or tuned on them). 200 corners. Truth: the GeoPDF NEATLINE corner in pixels (`truth.py` read), which sits on the
  outer edge of the frame line, 1-3 px from its centre. Wrong = more than **50 m** on the ground (the gates' bar, about 7 px).
  Dev set for any method that needs settings: the 68 sheets already used (`truth.json`); never the 50.
- **D2, Indochina 1:100,000 2nd edition:** the 20 sheets of `edge-finder-561.md`, Tuệ's blind corner clicks (77 corners).
  Wrong = more than **12 px** (about 100 m), the bar of that rule.

## Methods
- **M1, ours.** D1: the whole-edge finder and the centre-corner finder (`l7014_neatline.py` at f335b268, outputs in
  `edge-fresh/finder-*.json`, already run). D2: the refined finder (as scored in `edge-finder-561.md`).
- **M2, MapEdge** (Meijers & Schoonman 2025). D2: the 10 Dec run (`edge-finder-561.md`), checks as there. D1: settings
  chosen on D1's dev sheets only and committed before the run on the 50; same acceptance checks as on D2.
- **M3, a vision-language model** (Gemini, as in the L7014 value reader): shown a 480 px window around each corner (the
  corner-click windows on D2; windows drawn the same way on D1, seed 20261211), asked for the corner pixel or "none".
  Runs only after Tuệ's yes to the spend; prompt committed before the run.
- **M4, keypoint matching (Vaienti et al. 2025b)** finds no corners, so it is out of this task. Its place is a later
  end-to-end task scored on ground error (L7014 GeoPDF georeferencing).

## Measures (per method, per dataset)
Corners answered (coverage, exact 95% interval); answered corners over the bar (wrong answers) with exact 95% upper bound
per answered corner; median and p90 error of answered corners (px and m); sheets with all four answered and none wrong.
D1 errors are reported as measured, with the truth's outer-edge offset noted, not corrected.

## Order
1. This rule. 2. Score M1 on D1 and M1, M2 on D2 (outputs exist). 3. MapEdge settings on D1 dev, commit, run on the 50.
4. M3 after the yes. 5. Result section, once per method.
Script: `scripts/benchmark/corners_v0.py` -> `work/benchmark/corners-v0.json`.

## Result, step 2 (11 Dec 2026): methods whose outputs already existed
Scoring fix found before reading any score: GDAL opens 17 of the D1 PDFs at half the finder's resolution (about 3,380
against 6,760 px wide), so the truth is rescaled to each finder's pixel grid (finder W / GDAL W). Methods and truth unchanged.
D1 has truth on **38 of 50** sheets: 11 fail the truth rule's own check (XMP corners and control points differ by
0.02-0.1') and 1 has no XMP; they are left out for every method alike.

| Dataset | Method | Corners answered | Wrong answers (95% upper bound) | Median error, answered | Sheets all four right |
|---|---|---|---|---|---|
| D1 L7014 (152 corners) | M1 whole-edge | 152 (98-100%) | 0 (2.0%) | 2.6 px, 11.0 m (p90 20.3 m) | 38 of 38 |
| D1 L7014 | M1 centre-corner | 47 (24-39%) | 0 (6.2%) | 1.9 px, 11.6 m (p90 23.6 m) | 10 of 38 |
| D2 Indochina (77 corners) | M1 refined | 77 (95-100%) | 1 (6.0%) | 0.9-1.0 px | 19 of 20 |
| D2 Indochina | M2 MapEdge | 40 (40-64%) | 0 (7.2%) | 2.0 px | 10 of 20 |

**Kill check: not met.** On each dataset, two methods' coverage intervals do not overlap (D1 98-100% vs 24-39%; D2
95-100% vs 40-64%), so the benchmark separates methods; no dataset separates them on wrong answers yet (too few).
D1 truth sits on the outer edge of the line, so its medians include 1-3 px of offset by construction.
