# What is live on VMA against the run the blind tests scored (14 December 2026; development, reads only)

Live rows and placement files read from the database and its storage (`live_read_both.mjs`, read-only guard, no Worker
requests). Compared at nine points a sheet (`live_compare.py`).

| | 1st edition | 2nd edition |
|---|---|---|
| Live sheets | 219 public | 337 public, 23 draft |
| Within 50 m of the run | 102 | 311 (all within 20 m) |
| 50-100 m | 61 | 0 |
| 100-600 m (largest 326 m) | 25 | 0 |
| Run does not place it (no test covers it) | 31 public | 29 public, 20 draft |

Live placements scored on the blind clicks (same points, after the fact): the 30 random print-placed sheets 179 m median,
2 over 600 m; the 32 typed and twin sheets 168 m, 3 over. 15 live public sheets have clicks putting them over 600 m
(`work/indochine-100k/live-compare/live-on-clicks.json`); see `river-check.md` for why some may be bad clicks.
