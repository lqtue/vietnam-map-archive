# vma-place: system and workflow

Updated 13 December 2026. **The one design document for placing a printed map series.** It merges the earlier
`DESIGN.md` (the contract), `COMPONENTS.md` (bars per part) and `PACKAGE.md` (packaging state); those files now point
here. Rules and every result, kept as written: `PLAN-100k.md` (2nd edition), `PLAN-325.md` (1st edition),
`gates/*.md`, `docs/research/*.md`. One runner for every series (`UNIFY.md`, done 13 Dec).

## 1. What the system does

For each sheet of a printed map series it answers two questions:

1. **Where does this sheet lie on the ground?** From the sheet alone: its frame, its printed coordinates, its margin.
2. **How sure can a reader be?** From evidence the placement did not use: the catalogue, relief, neighbouring sheets,
   twin sheets of the other edition, and a blind test on random sheets.

| Rule | What it means in the system |
|---|---|
| **The sheet places itself** | Placement uses only what the sheet prints. The catalogue is a witness: a mismatch goes to the holder report, never into the placement. |
| **Every automatic step may abstain** | A step reports three numbers together: how often it answers, how often an accepted answer is wrong (count and one-sided 95% bound), and the error of its answers. Declining is not wrong. |
| **People handle the odd sheets** | Odd, disputed and misfiled sheets go to a person with the reason. The machine's job is to find them, not to place them. |
| **Checks could have failed** | Every check has a rule committed before it runs, tested with planted wrong items. No cut-off is chosen on the sheets it is scored on. The final error comes from a blind test on random sheets. |
| **Every number reruns** | A run leaves a record (code commit, input hashes, gate verdicts); `vma-place verify` reruns it and fails if any number differs. Papers quote only numbers that verify. |

## 2. One corpus: cells, sheets, styles

Both editions of the Indochina 1:100,000 use one grid (Bonne, Clarke 1880, cells 37.5 by 50 km, W and E halves).
So the corpus is **one grid of cells with any number of sheets per cell** (1st edition, 2nd edition, reprints).
The edition is a property of a sheet; what decides how a sheet is processed is its **style**: what its frame and
margin print.

| Style | Printed values | Margin and diagram | Sheets |
|---|---|---|---|
| 2nd edition | km ticks along the frame, false-origin values without a K (e.g. "112970") | sheet number, assembly diagram, lineage notes | 347 + 12 drafts |
| 1st edition | km labels with a K at the outer corners only (a W half prints them on its west edge, an E half on its east); false-origin values on 4 sheets; graded longitude | no usable number or diagram reader yet | 218 |

**Twins** (`work/indochine-100k/twins-325-561.json`, linked by frame overlap, name as a second witness): 173 of 218
1st-edition sheets share a cell with a 2nd-edition sheet (128 with the same name, 45 renamed or spelt differently),
17 overlap partly, 28 have none. A twin is a witness independent of the 1st edition's own print and catalogue;
the twin check is running (`docs/research/twin-check-325.md`).

**Transfer test (13 Dec, `docs/research/worker-transfer-561.md`):** the 1st-edition parts, frozen, do not carry to the
2nd-edition style. Corners fail (70% answered, 19 of 108 more than 12 px off); the cell reader stays safe (0 of 720
planted cells) but reads only 15%. The method carries over; trained parts are per style.

## 3. Workflow

**One corpus run (14 Dec, `CORPUS.md`).** `vma-place run --corpus indochine-100k <dir>` runs the 2nd edition, then the
corpus stages (scans, twin links, twin fit), then the 1st edition, then the reverse twin fit, and writes one row per
sheet of both editions (`corpus-sheets.json`). Reference `runs/indochine-100k/2026-12-14-corpus-b`; `verify --all`
reruns it byte for byte. Each corpus run also writes a triage card per sheet (`triage-cards.json`: style, shape,
own-print witnesses, twin verdict, lineage, which parts apply); v1 reproduces the run (`CORPUS.md` "Triage").

### 3.1 The stage order

Every series runs the same stages in the same order. A profile switches stages on or off for a style; it cannot
reorder them. One runner does this (`vma_place/pipeline.py`, built 13 Dec by `UNIFY.md`): it reads the profile's
`inputs` and `stages` (`profiles/pipeline/<series>.json`), runs each stage through `stage.py` in the fixed order
(corners, witnesses, cell, typed, route, place, warnings; a stage out of order is an error), then calls the series'
decision function (`route` in the profile). Stopped sheets carry one vocabulary in both editions: `{"stage":
catalogue size | corner check | frame checks | cell checks, "signals": [...]}`; placed sheets carry `how`
(automatic, twin cell, typed cell, typed frame).

| # | Stage | What it does | Unit | Person | 2nd edition | 1st edition |
|---|---|---|---|---|---|---|
| 0 | scout | one card per sheet: number, half, edition, lineage, oddities | sheet | y/n on cards (with plants) | margin reads + scout cards (stages since 14 Dec) | off |
| 1 | corners | find the four frame corners; may decline | sheet | clicks where it declines | refined finder | finder v2 (U-Net) |
| 2 | witnesses | readings the cell check will use | sheet | | ticks, grid ruler, diagram fit, relief fit, misfile check | off |
| 3 | cell | decide the sheet's cell from the print | sheet | typing page where unread | catalogue **unless contradicted** | print **must confirm** (reader v11) |
| 4 | typed | score a person's typed values by their rule | sheet | type corner or frame values blind, with fillers | off | on |
| 5 | route | frame and cell checks; send stopped sheets to a person | sheet | places the stopped sheets | flagger run 7 | S3, S10, S11b, S14, S15 |
| 6 | place | corners to cell, Bonne to lat/lon, shared shift, control points | sheet | | on | on |
| 7 | warnings | join and relief checks; write a warning, never stop | series | looks at flagged joins | on | off |
| 8 | measure | blind test on random sheets, rule and pass marks fixed first | series | blind clicks (under an hour) | 201 m, pass | harm test, pass |
| 9 | publish | write annotations; refuses unless every gate passed, a rollback exists and Tuệ says yes | series | the yes | files only | files only |

Three stages are **series barriers** (they need many placed sheets): the shared shift, the join check and the blind
test. Everything else runs sheet by sheet, in parallel. The corner finder is the critical path: most readers wait for
it. The margin and diagram readers need no corners, so they can scout a new series before any placement work. The
catalogue enters only at the cell stage, as a witness.

### 3.2 Each step and its check

Both editions use the same step names. Numbers are sheets stopped at that check; each sheet counts at the first
check that stops it.

**2nd edition** (reference run `2026-12-14-ref-2nd`, route-561 0.5.0)

```mermaid
flowchart LR
  A0["Sheets in the run: 360"] --> C0{"Catalogue size sensible?"}
  C0 -->|yes| A1["Find the corners"]
  C0 -->|"no: 12"| P(["To a person: 49"])
  A1 --> C1{"Corner check"}
  C1 -->|pass| A2["Measure the frame"]
  C1 -->|"stop: 1"| P
  A2 --> C2{"Frame checks"}
  C2 -->|pass| A3["Read the cell"]
  C2 -->|"stop: 21 (4 hand-list frames the record does not confirm)"| P
  A3 --> C3{"Cell checks"}
  C3 -->|pass| A4["Place the sheet"]
  C3 -->|"stop: 15"| P
  A4 --> W{{"Join and relief warnings"}}
  W --> OK(["Placed automatically: 311"])
  classDef step fill:#dbe8f6,stroke:#3c6e9f
  classDef chk fill:#fff2cc,stroke:#b08900
  classDef warn fill:#ead1dc,stroke:#a64d79
  classDef out fill:#d9ead3,stroke:#38761d
  classDef per fill:#fce5cd,stroke:#e69138
  class A0,A1,A2,A3,A4 step
  class C0,C1,C2,C3 chk
  class W warn
  class OK out
  class P per
```

**1st edition** (reference run `2026-12-14-corpus-c`, route-325 0.6.0, development)

```mermaid
flowchart LR
  B0["Sheets in the run: 218"] --> B1["Find the corners"]
  B1 --> D1{"Corner check"}
  D1 -->|pass| B2["Measure the frame"]
  D1 -->|"stop: 1"| Q(["To a person: 30"])
  B2 --> D2{"Frame checks"}
  D2 -->|pass| B3["Read the cell"]
  D2 -->|"stop: 16"| Q
  B3 --> D3{"Cell checks"}
  D3 -->|pass| B4["Place the sheet"]
  D3 -->|"print contradicts: 1"| Q
  D3 -->|"print silent, twin confirms: 15"| B4
  D3 -->|"cell not read: 35"| T["Typing page"]
  T --> D4{"Cell checks on typed values"}
  D4 -->|"pass: 23"| B5["Place the sheet"]
  D4 -->|"stop: 12"| Q
  B4 --> OK1(["Placed automatically: 165"])
  B5 --> OK2(["Placed from typed values: 23"])
  classDef step fill:#dbe8f6,stroke:#3c6e9f
  classDef chk fill:#fff2cc,stroke:#b08900
  classDef out fill:#d9ead3,stroke:#38761d
  classDef per fill:#fce5cd,stroke:#e69138
  class B0,B1,B2,B3,B4,B5,T step
  class D1,D2,D3,D4 chk
  class OK1,OK2 out
  class Q per
```

The 1st edition has no catalogue-size check, no join or relief warnings, and its relief cell check failed its test
(not used). The 2nd edition has no typing page: its cell rule trusts the catalogue unless a witness contradicts it.

**Where the 1st edition's frame comes from (route-325 0.5.0, 14 Dec; `docs/research/frame-own-325.md`).** The frame (ground
km of the four corners) is computed by the run, not copied from the live placement: the catalogue cell where the print,
the twin or a typed value confirms the cell; for an odd sheet, the values a person typed at its corners (axes from the
corner pairs, signs from the order of the two edge values); otherwise no frame, and the sheet goes to a person with
`S17 no frame of its own`. The live placement is read only to compare (`rect_live`) and as the basis the twin file was
fitted around. Run `2026-12-14-frame-own-1st`: same 188 placed, same 30 to a person.

### 3.3 How sheets flow through it

Same names in both charts.

**2nd edition** (reference run `2026-12-14-ref-2nd`)

```mermaid
sankey-beta
Sheets in the run,Placed automatically,311
Sheets in the run,Stopped: catalogue size,12
Sheets in the run,Stopped: corner check,1
Sheets in the run,Stopped: frame checks,21
Sheets in the run,Stopped: cell checks,15
Stopped: catalogue size,To a person,12
Stopped: corner check,To a person,1
Stopped: frame checks,To a person,21
Stopped: cell checks,To a person,15
```

**1st edition** (reference run `2026-12-14-corpus-c`, development)

```mermaid
sankey-beta
Sheets in the run,Placed automatically,165
Sheets in the run,Typing page,35
Sheets in the run,Stopped: corner check,1
Sheets in the run,Stopped: frame checks,16
Sheets in the run,Stopped: cell checks,1
Typing page,Placed from typed values,23
Typing page,Stopped: cell checks,12
Stopped: corner check,To a person,1
Stopped: frame checks,To a person,16
Stopped: cell checks,To a person,13
```

**2nd edition:** of 360 sheets in the run, 311 are placed automatically and 49 go to a person: 12 at the catalogue-size
check (drafts), 1 at the corner check, 21 at the frame checks (17 + 4 hand-list frames) and 15 at the cell checks. The
router's score: of the 21 sheets it is scored on, 7 are misfiled (known errors) and 14 are sheets whose automatic placement
lies more than 50 m from the operator's (disagreement, not known error); in sample it flags all 21 with 4.0% false flags,
held out 19 of 21 (95% interval 70-99%) with 3.7%.

**Hand lists (14 Dec, now the reference run `2026-12-14-ref-2nd`).** 19 placed sheets had frames from hand lists in
`grid_trial_561.py`. A stage `handfree` keeps such a sheet only if the catalogue record's rectangle gives the same frame
within 0.5 km (`docs/research/hand-lists-561.md`): 15 kept, 4 to a person (Tourakom (W), Söng Cau (E), Keng Kabao, Kompong
Som (W)). Routing is keyed by sheet id since route-561 0.5.0: two sheets are titled "Phnom Penh (W)"; the one at
625-662.5 km (2b6b8fad) sits between Phnom Penh (E) and Prey Veng (E), so it is Prey Veng (W) with a wrong title (its cell
is confirmed; a title error for the holder). 311 placed, 37 to a person, 348 in all (plus 12 drafts = 360).

**1st edition** (reference run `2026-12-14-corpus-c`, development): of 218 sheets in the run, 165 are placed automatically (150 by the print,
15 where the 2nd-edition twin confirms a cell the print could not read) and 23 from typed values (5 cells, 18 frames of
odd sheets); 30 go to a person: 1 at the corner check, 16 at the frame checks, 1 at the cell checks
(Oudong (E): its print contradicts the catalogue) and 12 at the cell checks on typed values (11 contradict the catalogue or the frame, 1 prints no labels). The 11: 3 half-sheet pairs
exchanged in the catalogue, Kralanh (E), Kralanh (W), Pnom Koulen (E) (catalogue errors, in
`docs/research/holder-report-indochine-100k.md`), Battambang (E) (a false-origin label) and Thakhek (a misprint).
No would-be-wrong count: the 1st edition's harm test drew from the automatic sheets only. Every placed frame equals the
published one, so the run reaches the published frames on its own but has not yet shown a case where it corrects one.

The charts are Mermaid code in this file; change the numbers here.

## 4. Components

Each part is measured on its own before it joins the run. Three numbers always together (coverage, wrong among
answered with bound, error); fixed splits (dev to tune, test scored once per version); a looked-at test set becomes dev.

| Part | Code | Measured now | Bar | State |
|---|---|---|---|---|
| Scout card | `scout_card_561.py`, `margin_read_561.py` | number read on 329 of 347 margins; cards unmeasured | frame type and coordinate kind right on >= 95% of a blind sample | works, limits; not measured |
| Assembly diagram | `diagram_boxes.py`, `diagram_box_ocr_561.py`, `diagram_fit_561.py` | own number 26 right, 14 abstain, 0 wrong of 40 | | works, limits (2nd edition only) |
| Corners, 2nd edition | `refine_corner_561.py`, `corners_all_561.py` | 77 of 77 answered, 1 wrong (12 px bar) | >= 90% answered, wrong bound <= 3%, median <= 2 px | works |
| Corners, 1st edition | finder v2, `corner_model_325.py` | 97.4% answered, 7 of 382 wrong after blind clicks (bound 3.4%) | same | works; does not transfer to the 2nd edition |
| Tick reader, 2nd edition | `tick_v3.py`, `run_v3_all.py` | 0 of 299 wrong (bound 1.0%) | | works; closed on the 1st edition (coverage) |
| Corner-value reader, 1st edition | `km_reader11_325.py`, `vma_place/cell_325.py` | 0 planted wrong cells incl. W/E swaps; 157 of 196 run sheets fixed | | works, development (no fresh 1st-edition sheets left) |
| Typing pages | `km_type_325.py`, `km_type_odd_325.py` + scorers | fillers 18 of 18; 20 cells and 18 odd frames typed | all fillers right | works; typed sheets have no ground test yet |
| Frame checks | in the router | fresh: 1:25k 16 of 16 bad frames caught; L7014 0 of 38 good frames flagged | | works |
| Cell and misfile checks, 2nd edition | `flag7_561.py`, `margin_cell3_561.py` | held out: 19 of 21 harm sheets caught, 3.7% false flags | catch every harm sheet, <= 10% false flags | passes held-out; no fresh series yet |
| Relief cell check, 1st edition | `relief_cell_325.py` | 1 of 658 planted cells through, 64% confirmed | 0 planted | **failed, not used** |
| Twin check, 1st edition | `twin_check_325.py` | as registered KILL (threshold went negative); corrected (delta 0): dev 0 of 567 planted, 77% confirmed; **fresh on typed sheets: 15 of 18 confirmed, 0 contradicted, 0 of 97 planted** | 0 planted, >= 70% confirmed | passes fresh test (small) |
| Corners on the 1:25k | finder v2 frozen | 40 of 64 answered, median 118 px off: marks the outer border, not the neatline | as corners | **fails; does not transfer** |
| Shared shift and relief warning | `grid_terrain_561.py` | automatic shift as good as the person's (186 vs 190 m); 18 relief warnings | shift stable within 50 m | works, 2nd edition |
| Join check | `vma_place/joins.py` | 26% false warnings | <= 10% | **fails**; warning only |
| Blind test | `blind_561.py`, `harm_test_325.py` | 2nd 201 m; 1st harm test 0 of 30 harmed (matched shift: auto 146.5 vs live 140.1 m); 1:25k 77 m | rule first | works |

## 5. A person's steps

- **Pages** carry planted wrong items (about 1 in 10, seeded, list committed before the page starts, never sent to the
  browser); a page whose plants get through is not evidence. Typing pages carry fillers with known values instead.
- **Clicks** where a wrong yes costs more than a click (corners, blind ground points). Answers carry time and are saved at once.
- **What stays human:** the odd and stopped sheets, typed values the reader cannot read, the blind test, any catalogue
  fix, and every publish.
- **Contributor lane** (parked 10 Dec): the same small tasks served to outside people, with plants to measure each one.

## 6. The package

| Part | File | State |
|---|---|---|
| Command line, profiles | `cli.py`, `series.py`, `profiles/*.json` | `vma-place run --series <name> <dir>`; 2 profiles |
| Runner | `pipeline.py`, `paths.py`, `reasons.py`; `route_561.py`, `route_325.py` (decision functions, gates) | one runner for every series (13 Dec); a series adds a profile in `profiles/` + `profiles/pipeline/`, not a runner |
| Stage interface | `stage.py`, `trace.py` | each script runs under a tracer that logs every file it reads; a rerun skips it when nothing changed |
| Tile fetcher | `tiles.py` + `vma_core.iiif` | tile host only; per-stage log; one shared cache; dry run counts requests offline |
| OCR switch | `ocr.py`, `ocr_worker.py` | `cpu` or `colab`, frozen settings `corner-km-v1`; both halves reproduce saved texts |
| Run record, verify | `record.py`, `check_all.py` | manifest of code commit, input and output hashes, gates; `verify --all` reruns both editions against `references.json` |
| Writer | `writer.py` | annotations to a folder; nothing to the site without Tuệ's yes |

**Saved inputs that are not stages (by design):** the catalogue, the scans (tile cache), a person's answers, and the
2nd edition's margin reads (same content, different key order; Tuệ's call).

**Run a series:** from `vma-indochine`, `PYTHONPATH=work/placement:scripts/indochine100k python3 -m vma_place.cli run
--series indochine-100k-2nd <dir>`; then `... gate <gate> --run <dir>`; `... verify --all`.

**Publish** refuses unless every gate passed, every input comes from a component version that passed its gate, a
rollback snapshot of the live rows is written, and Tuệ says yes; it reads back after writing.

## 7. Tile load and compute

| Step | Tile requests | Per sheet |
|---|---|---|
| Margins (scout), 2nd edition | 3,439 | ~10 |
| Assembly diagram | 1,535 | ~4 (inside the margin area: fetched twice) |
| Corner windows | ~7,000 (estimate) | ~20 |
| 1st edition corner-value crops | ~800 | 2-4 |
| 1st edition whole scans at 1/16 | ~950 | ~5 |
| 2nd edition scans at 1/16 (twin check) | up to ~1,000 | ~5 |
| Join check, new design | 0 | reuses corner windows |

Every image comes from the tile host, never the Worker. OCR (PaddleOCR PP-OCRv5 server, crop x3, three angles) takes
about 10 s a crop on the Mac and 0.5 s on a Colab T4; only crops go up and only text comes back; the VM stops after
each job. Colab sometimes fails on this network (IPv6 broken): fetches and Colab calls run IPv4 only.

## 8. Where it stands (14 Dec)

| Edition | Reference run | Placed | To a person | Gate | Evidence |
|---|---|---|---|---|---|
| 2nd | `2026-12-14-ref-2nd` | 311 automatically | 37 + 12 drafts | pass | tested parts: tick reader (fresh), diagram reader, corner detector; router and run are development (cut-offs by nested CV; "harm" is mostly disagreement with the operator) |
| 1st | `2026-12-14-corpus-c` | 165 automatically + 23 from typed values | 30 | pass | development: every sheet was used to build something; harm test fixed first but can only judge corners; frames all equal the published ones |

**What is and is not tested on the ground.** The earlier blind ground tests (about 200 m median per sheet) scored the
published placements. Two fresh tests on 14 Dec scored the current run's own placements (below); they say nothing about
what is live on VMA until the two are compared. Review round 6 (`docs/paper-placement/review-2026-12-14-r6/`) also asks
for a second person.

**The current run on the blind points (14 Dec, development; `docs/research/blind-pipeline-output.md`).** Machine-placed
sheets: 2nd edition 199 m median (25 sheets), 1st 153 m (46); counting the sheets the reader could not score as over
600 m, both miss the 20% mark. Bad sheets are placed with no flag. A fresh test of the typed and twin-placed
1st-edition sheets passed (14 Dec: 190 m median on 32 sheets, 3 over 600 m); the test of the printed source note as a
flag was stopped before scoring for low power (`docs/research/blind-test-source-and-typed.md`). A fresh test of 30
sheets drawn from those placed from the print alone passed too (173 m median, 2 over 600 m, no warning on either;
`docs/research/blind-test-print.md`).

Catalogue errors for the holder: 17 (7 2nd-edition misfiles; 1 2nd-edition title error, Prey Veng (W) catalogued as Phnom
Penh (W); 3 exchanged 1st-edition half pairs; Kralanh (E) and (W), Pnom Koulen (E)) plus 1 misprint (Thakhek). Draft:
`docs/research/holder-report-indochine-100k.md`, not sent.

**Next, in dependency order:**
1. Compare what is live on VMA with the run's placements, sheet by sheet: the blind tests score the run, not the site.
2. A second person on a small blind sample with plants (the self-validation gap).
3. Twin offsets measured against the run's own frame, not the live basis; the cell step and twin fit made to run on
   sheets with no frame (`cell_325.targets()`, `twin_check_325.py fit`).
4. Margin reads: accept on content (Tuệ's call) or keep as a saved input; key them by sheet id, not name.
5. Per-style parts: corner model trained on both styles, a no-K label parser; then a third style (Tonkin 1:25k) with
   frozen cut-offs only.
6. A join check that passes.
7. Transfer series outside Vietnam (Sénégal 1:100,000) with a person's labels: the fresh test of readers and router.
8. Parked: the same-artifact check (same place, plate, copy, file; `~/Work/knowledge/leads-parked-2026-12-11.md`),
   the contributor lane.
