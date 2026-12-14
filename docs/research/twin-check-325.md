# Twin check: a 1st-edition sheet against its 2nd-edition twin (rule)

Written 13 Dec 2026, before any twin was compared (Tuệ's "ok" to treat both editions as one corpus).
Results go under "Results" below.

## Why

The two editions share one grid. Linked by frame overlap (`work/indochine-100k/twins-325-561.json`, step 1):
173 of 218 1st-edition sheets have a 2nd-edition sheet on the same cell (IoU > 0.9), 17 overlap partly, 28 have none.
150 of the 188 placed 1st-edition sheets and 23 of the 30 sent to a person have a same-cell twin.

A twin shows the same ground (rivers, coast, roads, relief shading) from a different survey and print. Matching the
two scans is a witness that is independent of the 1st edition's catalogue and of its own corner labels. It is used here
as a **cell witness**: does the ground drawn on the 1st-edition sheet, placed in a given cell, match the twin there
better than in any neighbouring cell?

Links use both the frame and the name (added 13 Dec, Tuệ, before any comparison): 128 same frame and same name,
45 same frame but a different name (spelling such as Pha-Lane / Muong Phalane, renames such as Plaine des Jarres /
Khang Khai, and possible errors such as Kon-tum (E) / Ya Li (E), a known 2nd-edition misfile), 17 partial frame, 28 no
twin. The test uses same-frame twins; the name is recorded as a second witness. Same frame with a different name that
is not a spelling variant goes on a list for a person to look at (possible misfile or misprint) and, if confirmed, to
the holder report.

The step-1 links use the live 1st-edition placement, so they are only a count. The test below never uses the live
placement to decide a cell.

## Inputs

- 1st edition: the 1/16 scans already on disk (`work/indochine-100k/relief-325/`), placed by the run's corners (corner
  finder v2) into a **candidate cell** (catalogue or typed), plus the shared shift.
- 2nd edition: the twin's scan at 1/16 (downsampled from the cached 1/3 scans in the main checkout's
  `work/indochine-100k/terrain-561/`; the rest fetched from the tile host, about 5 requests a sheet), placed by the
  2nd edition's own run (`grid-trial-561-refined.json`). **Only twins the 2nd edition placed automatically and did not
  route** count; the 7 misfiled 2nd-edition sheets are never twins.
- Common grid: Bonne, 200 m per pixel, over the candidate cell plus one cell margin.

## Score

- Feature per scan: dark-line map (1 - grey value, band-passed: Gaussian sigma 1 px minus 4 px at 200 m) plus the blue
  ink map treated the same way; the two are stacked.
- For a candidate cell c: normalised cross-correlation of the 1st-edition features placed at c with the twin features,
  over the 1st-edition frame only.
- Margin = score(c) - max score over the 8 neighbouring cells and the W/E sibling position.
- **Confirm** when margin >= delta. **Contradict** when a neighbour beats c by >= delta. Otherwise **no answer**.

## Tuning without overfitting

- Development set: the 1st-edition sheets placed **automatically** (cell fixed by the print) that have a usable twin.
  Split in two by sheet id (sha1 of the id, even/odd). Delta is chosen on one half and scored on the other, both ways;
  the frozen delta is the larger of the two.
- Planted wrong cells: every development sheet moved to each of its 8 neighbours and to its W/E sibling position.
- Delta = the smallest value at which no planted cell is confirmed on the tuning half.

## Bars (held-out halves, pooled)

- **Pass:** 0 planted wrong cells confirmed; true cells confirmed >= 70%; true cells contradicted <= 1.
- **Kill:** any planted cell confirmed, or true cells confirmed < 50%.
- Between the two: fail, report, no use.

## Use if it passes (each a separate step, not part of this test)

1. **Typed sheets (38):** score them once with the frozen delta. A confirm is independent support for a cell that
   rests on a person's typing; a contradict sends the sheet back to a person. This covers gap G3 without clicks.
2. **Sheets stopped at the cell checks (12):** report what the twin says (confirms the print, the catalogue, or
   neither). Nothing is placed from this alone; the holder report gains a second witness.
3. A fresh test on a new series is still needed before the method is claimed beyond this corpus.

## Cost

- Local, plus up to about 150 tile requests for twins not cached. No Colab, no clicks.

## Amendment before any comparison (13 Dec, implementation)

- A neighbouring candidate cell lies outside the twin, so the comparison needs the 2nd-edition sheets around it too:
  the twin side is a **mosaic** of every 2nd-edition sheet placed automatically and not routed (the 7 misfiled sheets
  and the 33 routed ones are left out; a ground point with no such sheet is not scored). Each point is sampled from the
  sheet whose frame contains it.
- That needs 1/16 scans of most 2nd-edition sheets: the cached 1/3 scans are downsampled; the rest are fetched from
  the tile host at 1/16, about 5 requests a sheet, roughly 1,000 in all (not 150 as first stated; within the working
  limit of 2,000).
- Fairness, fixed now: a candidate is scored only if the mosaic covers >= 50% of the 1st-edition frame there; a sheet
  answers only if its own cell and >= 5 neighbours are scored (as in the relief check).
- Search: each candidate takes the best NCC over shifts of up to ±4 px (about ±540 m), the same for every candidate.

- Denominator for "true cells confirmed" (fixed before scoring): every development sheet with a usable twin, whether
  or not it answers (the stricter reading).

## Results

### As registered (13 Dec, scored once): KILL, from a fault in the rule

| | Result |
|---|---|
| Development sheets (placed automatically, usable twin) | 116 (halves 59 / 57) |
| Delta per half | -0.053 and -0.153 |
| True cells confirmed (held out) | 89 of 116 (76.7%), 0 contradicted, 27 no answer |
| Planted cells confirmed (held out) | **29 of 567** (5 sheets) |

The fault: the rule set delta to the largest planted margin on the tuning half, and every planted margin there was
negative (no planted cell ever won), so delta went below zero. A negative delta "confirms" a cell that loses to a
neighbour, which the score was never meant to allow. All 29 planted "confirms" are cells that lost.

### Corrected after seeing the result (development only)

With delta floored at 0 (confirm only when the candidate beats all 8 neighbours and the W/E swap): **0 of 567 planted
cells confirmed, 89 of 116 true cells confirmed (76.7%), 0 contradicted**; on every answered sheet the true cell beats
every neighbour. The signal is strong, but the fix was made after the result, so this is development evidence.

## Fresh test of the corrected check (rule, written before it is run)

- **Frozen:** delta = 0, everything else as above.
- **Set:** the 38 sheets placed from a person's typed values (cell or frame), which no step of the tuning used; their
  cell comes from the typing (fillers 18 of 18). Only those with a usable same-cell twin count.
- **Planted:** each sheet moved to its 8 neighbours.
- **Pass:** 0 planted cells confirmed; typed cells contradicted <= 1; confirmed >= 70% of the set. **Kill:** any
  planted cell confirmed, or >= 3 typed cells contradicted. Contradicted typed sheets go to a person.
- Also reported, not scored: what the twin says on the 12 sheets stopped at the cell checks.

### Fresh test result (13 Dec, scored once; `work/indochine-100k/twin-check-325-fresh.json`): **pass**

| | Result | Bar |
|---|---|---|
| Typed sheets with a usable twin | 18 of 38 (the odd sheets have none) | |
| Typed cells confirmed | **15 of 18 (83%)**; 3 no answer (Ban-Poung, Mon-Cay (E), Van Trinh) | >= 70% |
| Typed cells contradicted | **0** | <= 1 |
| Planted cells confirmed | **0 of 97** | 0 |

The twin witness independently confirms 15 cells that rested on a person's typing. Not scored: on the sheets stopped
at the cell checks, the twin agrees with the placed (print-supported) cell on Battambang (E), Vang-Vieng (E),
Xieng-Khouang (W), Ron (W) and Xieng-Thouang (E); the rest have no usable twin (their 2nd-edition twin is misfiled or
routed). Limits: 18 sheets; the corrected threshold was fixed after the development result.

## Amendment: a score floor, so a twin can speak with neighbours missing (14 Dec; written before computing the floor)

**Why.** The run (route-325 0.5.0) lets the twin confirm only when all 8 neighbouring cells have 2nd-edition cover. On 13
of the 16 sheets placed from typed cells, the own cell scores far above every scored neighbour but one or two neighbours
lie on the coast, the border or a flagged 2nd-edition sheet, so the twin stays silent. **I saw those scores before
writing this rule** (14 Dec, while asking why the typing page is used), so the result on those 16 is development, not a
test.

**Rule.** Floor F = the highest score of any wrong cell (every neighbour candidate) on the development sheets (the
1st-edition sheets placed automatically by the print, with a usable twin), plus 0.005. The twin **confirms** a catalogue
cell when its score is at least F, at least 5 neighbours are scored, and it beats every scored neighbour. It
**contradicts** when a neighbour scores at least F and beats the catalogue cell (scored or not). Otherwise silent.
If the lowest true-cell score on the development sheets is below F, report how many true cells fall under it.

**Checks (no tuning on them).** The 16 typed-cell sheets (truth: the typed values = the catalogue cell); Kralanh (W) and
Pnom Koulen (E) (truth: misfiled 75 km; must not be confirmed); plants: on every sheet with a twin, each scored neighbour
in turn treated as the catalogue cell. **Pass:** 0 plants confirmed, 0 misfiled sheets confirmed, at least 8 of 16
confirmed. **Kill:** any plant or misfiled sheet confirmed.

### Result (14 Dec, scored once)
- Floor F = 0.0788 (highest wrong-cell score 0.0738 on 118 development sheets, 670 wrong cells, + 0.005). Lowest true-cell
  score on those sheets 0.113: none under F.
- The 16 typed-cell sheets: **11 confirmed**, 5 silent (3 have no 2nd-edition cover on their own cell, 2 have fewer than
  5 scored neighbours). None contradicted.
- Kralanh (W), Pnom Koulen (E): silent (no 2nd-edition cover on the catalogue cell; no neighbour above F). Not confirmed.
- Plants: 1,142 wrong cells tried, **0 confirmed**. Only 172 of them could have been confirmed (the rest have fewer than
  5 scored neighbours inside the 3x3 window and are silent by construction); 0 of 172, one-sided 95% bound 1.7% per plant.
- **Verdict: pass, as development** (the 16 sheets' scores were seen before the rule was written).
- Run `2026-12-14-twin-floor-1st` (route-325 0.6.0): same 188 placed and 30 to a person, same frames; 11 sheets move
  from "typed cell" to "twin cell". Placed without typing: 165 (150 print + 15 twin); typed: 23 (5 cells + 18 frames).

## Refit v2: from the run's own evidence, in one corpus run (rule, 14 Dec, written before the refit)

**Change.** (1) Candidates are the catalogue cell and its 8 neighbours (basis = the catalogue's lattice cell), not
offsets around the operator's frame. (2) The 2nd-edition mosaic is the set of sheets the 2nd edition placed
automatically **in the same corpus run**, by sheet id, with the frames of the trial that run used
(`grid-trial-561-v2.json`); no name keys, no hand list of misfiles (misfiled sheets are routed, so they drop out).
(3) The floor F is recomputed by the amendment's rule (highest wrong-cell score on the development sheets + 0.005); no
other cut-off changes. Odd sheets with no catalogue cell are not fitted.

**Check.** Every change in the 1st edition's outcome against `2026-12-14-corpus-b` is listed and explained. Must hold:
0 testable plants confirmed; Kralanh (W) and Pnom Koulen (E) not confirmed; no sheet placed at a cell its typed values
contradict. Otherwise the refit is not adopted.

### Refit v2 result (14 Dec, run `2026-12-14-corpus-c`)
- Mosaic: 311 2nd-edition sheets placed automatically in the same corpus run, by sheet id. 196 1st-edition sheets fitted
  around their catalogue cell. Floor by the rule: F = 0.0788 again (highest wrong-cell score 0.0738 on 118 development
  sheets, lowest true score 0.113).
- **Outcome: both editions' routing byte-identical to `2026-12-14-corpus-b`.** Twin verdicts changed on 3 sheets, all
  placed by their print either way: Pha-Lane (W), Phan-Thiet (W), Phan-Rang (W) went from confirm to silent.
- Kralanh (W), Pnom Koulen (E), Kralanh (E): silent, not confirmed.
- **Plants: 2 of 1,055 "confirmed", against the rule's 0.** Both are the exchanged half pair Xieng-Khouang (W) /
  Xieng-Thouang (E) (catalogue error, in the holder report): with the catalogue cell as basis, the cell one step west
  (resp. east) is the sheet's **true** cell, scoring 0.535 and 0.116, the same scores the true cell had in the old fit.
  The plant count treated every non-catalogue cell as wrong, which is false on a misfiled sheet. Not a wrong
  confirmation, but the rule as written is not met: adopting the refit needs Tuệ's yes.
- **Adopted 14 Dec with Tuệ's yes:** the two Xieng cells count as true cells of a known misfile, not failed plants.
  `2026-12-14-corpus-c` is the reference.
