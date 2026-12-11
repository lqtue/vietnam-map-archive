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
