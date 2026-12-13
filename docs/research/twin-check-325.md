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

(none yet)
