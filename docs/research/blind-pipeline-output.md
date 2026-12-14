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
