# French map series of Indochina: index of the placement work

One page for every record on placing the SGI series (Service Géographique de l'Indochine). Start here; each line
points to the file that holds the detail. Branch `tick-publish` holds all of it (the 1:25,000 and pipeline branches
were merged in on 9 Dec 2026). Updated 2026-12-09.

Names: **1st edition** = the 1:100,000 of 1900-47 (catalogue series 325); **2nd edition** = the 1:100,000 of 1947-59
(series 561); **1:25,000** = the Tonkin and Thanh Hóa half-sheets.

## State in one table

| Series | Placed | How checked | Main record |
|---|---|---|---|
| 2nd edition, 1:100,000 | 348 live (337 public, 11 draft) + 12 hidden drafts | blind random test: median 201 m (123-304), 27 sheets | `blind-test-561.md` |
| 1st edition, 1:100,000 | 219 of 220 live (Ke-Bang (W) has no scan) | blind random test on the grade-line sheets: median 190 m (135-260), 20 sheets; km reads: blind typing, 1 of 40 disagree (bound 11%) | `grid-test-325.md`, `km-read-blind-325.md` |
| 1:25,000 Tonkin | none live (143 public half-sheets) | blind test of the shift: median 534 → 77 m, closer on 10 of 10 | `blind-test-25k.md` |

## Papers
- **Placement paper** (draft 5.2): `../paper-placement/draft.md`, `supplement.md`, `claim-ledger.md`; build with
  `build_pdf.py`. Mock review and its decision: `../paper-placement/review-2026-12-08/`. Older outlines
  (`outline.md`, `outline-v3.md`) and `record.md` are history.
- **Tick-reader paper** ("count the wrong accepts"): `../paper-ticks/draft.md`; merged to main as PR #141.

## The shift and its cause
- `terrain-coast-561.md`: the height fit (127 of 131 accepted against 24 displaced copies) and the shared shift.
- `origin-pattern-561.md`: does the shift behave like an origin error? Killed by its rule (13 far sheets); the main
  body is flat in the east (17.5").
- `edition-frames.md`: the two editions share a frame.
- `lineage-100k.md`: does a sheet's offset follow its survey source? Unclear (exploratory tail only).
- `osm-check-561.md`: where placed sheets sit on the ground (pre-blind look).

## 2nd edition (561)
- `edge-finder-561.md`: corner finders and their bars (the refined finder failed its bar).
- `blind-test-561.md`: the blind random test (pass; reserves 6-8 never shown, a stated departure).
- `new12-561.md`: the 12 odd-size drafts.
- `repeat-561.md`: reader repeatability rule and page; **not run** (dropped 9 Dec, one reader stays a limit).

## 1st edition (325)
- `first-edition-325.md`: the first ground check of the shift (pass).
- `place-61-325.md`: placing the unplaced sheets; corner finders v1-v3; the state table of every sheet.
- `grid-test-325.md`: blind test of the sheets placed on the km grid (pass).
- `km-read-blind-325.md`: blind typing check of the model-read corner km (pass).

## 1:25,000
- `blind-test-25k.md`: rule, sample and result of the shift test.

## Tick reader (printed grade labels)
Gates in order: `tick-blind-gate.md`, `-2`, `-3` (v3 passes), `-325` (safe, low coverage), `-325b`, `-325c` (closed
before any read). Support: `tick-reader-report.md`, `tick-v3-all-sheets.md`, `tick-v4-stack-join.md`,
`tick-whole-guard.md`, `tick-edge-window.md`, `tick-frame-325.md`, `tick-nn5-325.md`, `tick-local-models-325.md`,
`tick-sheet-gate.md`, `tick-325-*.md`, `tick-325c-candidate.md`, `tick-label-dataset.md`; literature:
`tick-what-to-try-lit.md`, `tick-few-label-evaluation.md`, `tick-sheet-verify-lit.md`. Series 325 stopped 3 Dec 2026
as a coverage limit.

## Code
- `scripts/indochine100k/`: every scorer, the figure script (`figs_placement.py`), the blind pages.
- `work/placement/vma_place/`: the pipeline package (design, run record, joins, refusing writer). Its join-score gate
  failed (coverage 29 of 81, 12 of 29 flags false).
- Local data (not in git: third-party scans, clicks, crops): `work/indochine-100k/`, `work/indochine-25k/` crops.

## Open
- Placement paper: author's read, commit hash in §9, then posting (needs the author's yes).
- 1:25,000: not yet placed live.
- Pipeline: join gate to fix; next test on a series with a known answer (L7014 GeoPDFs, branch `l7014-gates`).
- Neighbour series not started: L7014 (stated limit in the paper), Cochinchina plates (4 of 11 placed by river match).
