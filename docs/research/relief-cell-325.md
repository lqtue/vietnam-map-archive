# 1st edition: can relief confirm a sheet's cell when the print does not?

Written 13 Dec 2026, before any scan was fetched or any fit run (Tuệ's "ok"). Results go under "Results" below.

## Question
On run v0.6, 50 first-edition sheets stop because the corner-value reader cannot fix their cell (`S15 cell not read`):
most print no km value on one axis. Neighbouring cells are 37.5 km (across) and 50 km (up) apart. Can the shape of the
ground (an independent witness: Copernicus GLO-30, not the French survey) confirm the cell the run uses?

## Witness (the 2nd-edition relief match, `terrain_pool_561.py`, unchanged in kind)
- Scan at 1/16 of full size (about 120 m per pixel; amended 13 Dec before any fit was scored: 1/8 cost ~13 tile requests a sheet, ~2,800 in all, over the ~2,000 agreed; the 11 sheets fetched at 1/8 are downsampled). Field = blur(brown ink) - blur(blue ink) inside the sheet's corner
  quad, eroded 3 px.
- Height model feature = band-pass of GLO-30 sampled on the scan grid (sigma 4 px minus 12 px at 1/3 scale, i.e.
  sigma 1.5 and 4.5 px at 1/8; at 1/16 the same in pixels, so twice as wide on the ground).
- Scan pixel -> ground: the run's own placement (corner finder v2 corners -> the run's cell, plus the shared shift
  514 E, -27 N m). Score of a placement = the highest normalised correlation over +-2 km of translation.

## Candidates and margin
- Own = the run's cell. Neighbours = the 8 cells around it on the lattice (+-37.5 km across, +-50 km up).
- A neighbour is fair only if the height model covers at least half of it and its relief (p95 - p5) is at least 50 m.
  A sheet needs at least 5 fair neighbours and own relief of at least 100 m, else it **declines** (flat or sea).
- Margin = score(own) - max score(fair neighbours).

## Cut-off, chosen without scoring on the same sheets
- Development set: the sheets run v0.6 places automatically (their cell is fixed by the print and passed every check).
- Planted wrong cells: on each development sheet, each fair neighbour in turn is treated as the claimed cell; its margin is
  score(that neighbour) - max(score of the other 8 candidates, the true cell included).
- 5-fold cross-validation by sheet (folds by sorted sheet id, k mod 5). In each fold the cut = the highest planted margin
  in the four training folds (no planted cell accepted in training). Held-out: count planted cells with margin > cut
  (wrong accepts) and true cells with margin > cut (confirmed).
- Final cut for use = the highest planted margin over all development sheets.

## Bars (fixed now)
- **Pass:** held-out wrong accepts 0 over all folds, and held-out true cells confirmed on at least 50% of development
  sheets that do not decline.
- **Kill:** any held-out wrong accept above 0.5% of planted cells, or under 30% confirmed.
- Otherwise FAIL (not used).

## Use, only if it passes
- Sheets with `S15 cell not read` and no other signal: relief confirmation removes the S15 signal (the cell witness
  is then relief, recorded per sheet). Declines and non-confirmations keep going to a person.
- The 10 `print contradicts catalogue` sheets and the odd whole sheets: report which candidate the relief prefers,
  as information only; routing unchanged.
- One run, recorded; the result is development evidence (the cut is tuned on this edition), the fresh test is a new series.

## Results
- **Run once, 13 Dec: FAIL** (`work/indochine-100k/relief-cell-325-score.json`, script `scripts/indochine100k/relief_cell_325.py`).
  - Development: 142 placed sheets, 53 decline (flat, sea or too little height-model cover), 89 scored, 658 planted cells.
  - Held-out wrong accepts **1 of 658** (0.15%: under the kill line of 0.5%, over the pass line of 0). The planted cell is
    Gia Ray (E) one cell east (margin 0.0149); it sets the cut in four folds, and the fold that holds it out cut at 0.0092.
  - Held-out true cells confirmed 57 of 89 (64%; pass line 50%).
  - The witness is weak at 1/16: the true cell loses to a neighbour on 22 of 89 scored sheets (own margin < 0), and
    the best correlations are about 0.02 to 0.05.
  - Not used. Had it passed, the final cut (0.0149) would have confirmed 19 of the 50 `cell not read` sheets
    (16 not confirmed, 15 decline). Information on the stopped sheets (preferred candidate, not acted on): the run's own cell on
    Phu-Diên (W), Phu-Diên (E), Cao-Bang (E), Xieng-Thouang (E), Ron (W), Ban Sot (E), Quang Ngai; a neighbour on
    Kralanh (E), Battambang (E), Oudong (E), Vang-Vieng (W, E), Xieng-Khouang (W), Viêt-Trì (W).
- Fetch: 218 scans, about 950 tile requests (tile host only).
