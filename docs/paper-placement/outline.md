# Preprint outline: placing two editions of the Indochina 1:100,000 map, with checks that could fail

*Outline, 2026-12-07. Not prose yet. Source of every number: `record.md` beside this file, then the research notes it
names. Scope (Tuệ, 7 Dec): the 1st and 2nd edition only; L7014 is a stated limit. Third of three: cites "Blind by
construction" (`docs/paper/draft.md`) and "Count the wrong accepts" (`docs/paper-ticks/draft.md`), repeats neither.*

**Working title.** *Where the sheets sit: placing two editions of a colonial map series, and the checks that could
have shown us wrong.*
Alternative: *Read the print, then ask the ground: placing 579 sheets of the Indochina 1:100,000 map.*

## The claim, in one line
A map series is placed best from what each sheet prints, and judged only by a witness that shares none of the method's
error. Done that way for 579 of 580 catalogue rows (all 360 of the 2nd edition, 12 of them hidden drafts; 219 of 220 of the 1st; 1 has no scan):
- Both editions sit on one printed 37.5 x 50 km Bonne grid, and both carry one datum shift of about 480-514 m east.
- Two-thirds of that shift has a source: a 1902 origin longitude found 11.25" wrong in 1930-33 and never corrected.
- Blind ground tests, rules written first: median 201 m (2nd edition) and 190 m (1st), on sheets with findable features.
- The print exposed 11 filing faults of 37.5-78 km in the union catalogue, and two records tied to the wrong scan.

## Why it matters, for the introduction
- Libraries place series sheets from catalogue corners. Those corners inherit the datum of their time and the catalogue's
  filing errors, and nothing in the result shows it (the "blind by construction" problem at series scale).
- A placement claim needs an error with an interval, from a witness that could have disagreed.

## Sections
| § | Content | Evidence |
|---|---|---|
| 1 | Introduction: catalogue corners as a silent error; contribution = a placement read from the print, and blind tests of it | `record.md` §The question |
| 2 | Related work: series georeferencing from corners and graticules; Heitzler 2018 (Siegfried); historical datum work; map accuracy testing (random draws, blind witnesses) | lit notes (cite the papers); search log to write |
| 3 | Material: the two editions, the CartoMundi / Nakala deposit, what the margins print (km at corners, grades, source notes) | `place-61-325.md`, `terrain-coast-561.md` §grid; figure: one corner hook |
| 4 | Method: frame corners (finders, rules, hand clicks), the printed cell, the Bonne grid, one shift, thin-plate warp, join looks | `record.md` both "what was done" lists |
| 5 | Where the shift comes from: OSM rounds 1-2, heights, the Survey of India 1947 source, the unsourced 150-190 m | `osm-check-561.md`, `terrain-coast-561.md` |
| 6 | Results: the two blind tests (tables), left sheets counted both ways, edge check of the left sheets, faults found | `blind-test-561.md`, `grid-test-325.md` |
| 7 | What failed: the table in `record.md`; the withdrawn own-shift as the main lesson (a point test cannot fail at an edge) | `record.md` §Checks that failed |
| 8 | Limits: one reader; left sheets; north value open; south Laos and Kompong Som; L7014 unchecked; the witness (today's imagery) not itself checked | `record.md` §Open |
| 9 | Data and code: placements live at maparchive.vn; scripts and rule files in the repo; scans' licence (IGN, CC BY) | to write |

## Figures (made 7 Dec, data only, `figs_placement.py`; a scan crop of a corner hook would need a rights check)
1. A corner of one sheet: km hook and grade label.
2. Map of all sheets, coloured by blind-test miss; left sheets marked.
3. Shift from three witnesses (OSM, heights, source) on one axis.
4. The withdrawn own-shift: the join at Haute-Sé Kong (W) / Lao-Bao (W).

## Before drafting
- Claim ledger (`claim-ledger.md`): one row per number, with the command that reruns it.
- Rerun check: every number in `record.md` from its script, on this branch.
- Sheet counts: rows are not ground; some 2nd-edition cells hold a whole sheet and two halves. Count by cell as well.
