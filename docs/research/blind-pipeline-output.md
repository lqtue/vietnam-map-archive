# The pipeline's own placements on the existing blind clicks (rule, 14 Dec 2026, written before scoring)

**Question.** The blind tests scored the published placements (2nd edition) or an earlier run (1st edition). How far from
the ground is what the current run (`2026-12-14-corpus-f`) places?

**Status: development (D).** The clicks exist and the published scores were seen. Most positions are expected to be
close to the ones already scored, so this is bookkeeping on known data, not a fresh test.

**Placements scored.** Only sheets the run places. Grouped by how: by machine (`automatic`, `twin cell`) or from a typed
value (`typed cell`, `typed frame`).
- 2nd edition: each sheet's `gcps` in the run's `routing.json`, drawn as a thin-plate spline.
- 1st edition: the run's corners and frame (`route_325.place`) plus the profile's `shift_m` (the pipeline's own shift).

**Clicks (none added, none dropped).** 2nd edition: `blind-561/points.json` (random sample of 30 + reserves).
1st edition: `harm-test-325/points.json` (random 30 of an earlier run's automatic sheets) and `grid-test-325/points.json`
(random sample of the 46 grid-line sheets only, so it speaks for that group), reported apart and together. A sheet is
scored with 2 or more points; its miss is the median of its point misses.

**Marks (the ones Tuệ accepted on 5 Dec for the 2nd-edition blind test, unchanged), on machine-placed sheets:**
median sheet miss at most 300 m with the upper end of its 95% bootstrap interval (10,000 resamples, seed 561) at most
400 m; at most 20% of sheets over 600 m. Fewer than 25 sheets: no verdict. Beside: the share over 600 m with sheets the
reader left counted as over.

**Also reported:** sheets over 600 m by name; and how many placed sheets of each group have no blind click at all. That
gap, not this score, is what a new click sitting would be for.

## Result (14 Dec, `scripts/placement/blind_pipeline.py` -> `work/indochine-100k/blind-pipeline-output.json`; D)

Machine-placed sheets only:

| Edition, sample | Sheets (points) | Median sheet miss (95% interval) | Over 600 m | With left sheets counted as over | Verdict on the marks |
|---|---|---|---|---|---|
| 2nd, blind-561 | 25 (74) | 199 m (110-304) | 4 (16%) | 12 of 33 (36%) | pass |
| 1st, harm-test sample | 30 (87) | 130 m (111-206) | 2 | 4 of 32 | pass |
| 1st, grid-test sample | 16 (48) | 215 m (133-287) | 1 | 7 of 22 | no verdict (under 25) |
| 1st, both | 46 (135) | 153 m (124-251) | 3 (7%) | 11 of 54 (20.4%) | pass |

- **With left sheets counted as over 600 m, both editions miss the 20% mark** (36% and 20.4%). The pass speaks for
  sheets where the reader could find two things.
- **The run does not flag its bad sheets.** All four 2nd-edition sheets over 600 m (Srépok (W), Kratié (E), Chamnop (W),
  Pha Bo (E)) and the three 1st-edition ones (Kon-tum (E), Pak-Hin-Boun (E), Muong-May (W)) are placed by machine with
  no signal. `blind-test-561.md` found, after its result, that the 2nd-edition four print "air-photo sketch" or "photo
  mosaic": a lead, not tested.
- The two misfiled sheets the blind test had clicked (Ya Li (E), Khong (W)) are sent to a person by the run, so they
  drop out of this score.
- **No blind click:** 1st edition typed frame 17 of 18, twin cell 14 of 15, typed cell 4 of 5 (35 sheets). Two typed
  sheets were clicked (one over 600 m, Ma-Li-Po): too few to say anything.
