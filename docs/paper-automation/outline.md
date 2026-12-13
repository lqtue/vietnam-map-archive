# Outline: the automation paper (13 Dec 2026, draft outline; Tuệ: "Both")

Working title: **Abstain, route, and count the wrong accepts: automatic placement of a colonial map series with a person
for what the machine declines.** (Alternative: "Most sheets by machine, the rest by a person: measured automation of the
Indochina 1:100,000".)

Companion to the placement paper ("What fit residuals miss"), which reports the error of the published placement. This
paper reports the machine that now produces it, and what each part costs and risks.

## Claim (one sentence)
Every automatic step that can abstain, with its wrong accepts bounded by planted errors and its output tested blind on
the ground, lets a series be placed mostly by machine; a person's time goes to typing the values the machine declines,
and the remaining errors are the catalogue's and the print's.

## Contributions
1. A pipeline of abstaining components with a planted-error bound for each accept rule (corner detector, corner-value
   reader, cell rule with the sibling half, frame checks), packaged so each stage reproduces byte for byte.
2. Routing: what the machine cannot settle goes to a person as a small task (type two values, blind, with fillers),
   not a full placement. 1st edition: 150 sheets by machine, 38 by typed values, 30 to a person.
3. A blind harm test on random sheets, fixed before the draw: the automatic 1st edition is no worse than the person's
   placement (0 of 30 harmed). 2nd edition: router held-out 19 of 21 harm sheets, 3.7% false flags.
4. What the checks find that residuals do not: catalogue errors (16), a misprint (Thakhek), false-origin sheets
   whose labels are turned.
5. Negative results, reported as such: relief as a cell witness (FAIL), latitude labels (none printed), a tight OCR
   re-read (v13 loses sheets; v13b FAIL on a planted cell), MapEdge as a second corner finder (killed), the join check.

## Sections
1. Introduction: automation of map series is judged by its own fit; we judge it by wrong accepts and blind ground tests.
2. Related work: MapSeg/ICDAR graticule tasks, MapEdge, Heitzler 2018, USGS/DARPA georeferencing, Vaienti 2025; none
   bounds wrong accepts or routes to a person with measured cost (`~/Work/knowledge/lit/icdar-map-field-2026-12-11.md`).
3. The series and its two editions (short; refer to the placement paper).
4. The pipeline: stages, what each reads, its abstain rule, its check (`work/placement/ARCHITECTURE.md`, figures).
5. Evaluation design: planted errors (exhaustive shifts, W/E swaps), typed sets, fillers, blind ground tests; the rule
   that no cut-off is chosen on the sheets it is scored on; development vs fresh evidence, labelled throughout.
6. Results per component, then per series (Sankey); the person's time per task.
7. What the machine found: catalogue errors, misprint, false origin.
8. Negative results.
9. Packaging and reproducibility: stages, tile and OCR switches, `verify --all`.
10. Limitations: one person; development evidence on the 1st edition (all its sheets used); typed sheets outside the
    harm draw; the 2nd-edition router has no fresh-series test.

## Evidence status (what is citable now)
| Result | Status |
|---|---|
| 1st-edition harm test | fresh, rule before draw: citable |
| Corner detector v2 test | fresh test set, blind clicks: citable |
| Reader v11 plant check | development (rule before run, but the edition's sheets were used to build it) |
| 2nd-edition router | nested CV held-out; no fresh series |
| Typing (fillers 18/18) | rule before typing; amended after the result for false-origin sheets and one slip |
| Catalogue errors, misprint | evidence per sheet (holder report) |

## Gaps before writing
1. **A fresh series** (Sénégal 1:100,000 or another French series): the transfer test of the readers and the router
   with frozen cut-offs. Needed for any claim beyond Indochina.
2. **A harm draw on the 38 typed sheets** (about 15 min of clicks).
3. **Time per task** for the typing pages (page timers exist; not yet summed).
4. Feature kinds of the blind clicks (needs the OpenStreetMap extracts; noted for later).

## Venue
Same field as the placement paper; a methods venue (e.g. *IJGIS* or *CaGIS*), or ICDAR 2027 workshop on maps if timed.
