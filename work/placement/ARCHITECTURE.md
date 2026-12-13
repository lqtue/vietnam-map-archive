# vma-place: system design

11 December 2026. This describes the system as built for the Indochina 1:100,000 series (2nd edition as the
development series), checked against the code. Companion files: `DESIGN.md` (the contract), `COMPONENTS.md` (bars per
part), `PLAN-100k.md` (rules and every result).

## 1. What the system does

For each sheet of a printed map series, the system answers two questions:

1. **Where does this sheet lie on the ground?**
2. **How sure can a reader be of that answer?**

It answers the first from the sheet alone: its frame, its printed coordinates and its margin. It answers the second
with evidence the placement did not use: relief, the catalogue, neighbouring sheets and a blind test on random sheets.

Four rules shape the design:

| Rule | What it means in the system |
|---|---|
| **The sheet places itself** | Placement uses only what the sheet prints. The catalogue is a witness: a mismatch is reported to the holder, never used to place. |
| **Every automatic step may abstain** | A step that is unsure says so. Its quality is two numbers: how often it answers, and how often an accepted answer is wrong (with an upper bound). |
| **People handle the odd sheets** | Odd sheets (whole sheets, cut scans, misfiled sheets) go to a person. The machine's job is to find them reliably, not to place them. |
| **Checks could have failed** | Every check has a rule written before it runs. The final error comes from a blind test on randomly drawn sheets. |

## 2. The system at a glance

```mermaid
flowchart LR
  SCAN["Scan of one sheet"]
  READ["1 Read the sheet - margin, corners, printed values"]
  PLACE["2 Place from the print - cell, projection, control points"]
  CHECK["3 Check against witnesses - catalogue, relief, neighbours"]
  ROUTE{"4 Route - odd or disputed?"}
  PERSON["Person places the sheet"]
  MEASURE["5 Measure - blind test on random sheets"]
  PUB["6 Publish with its record"]
  HOLDER["Report to the catalogue holder"]

  SCAN --> READ
  READ --> PLACE
  PLACE --> CHECK
  CHECK --> ROUTE
  ROUTE -- "odd" --> PERSON
  ROUTE -- "normal" --> MEASURE
  PERSON --> MEASURE
  MEASURE --> PUB
  CHECK -- "catalogue mismatch" --> HOLDER

  classDef auto fill:#e8f0fe,stroke:#4a6fa5
  classDef human fill:#fff2cc,stroke:#b08900
  classDef out fill:#eeeeee,stroke:#777
  class READ,PLACE,CHECK,ROUTE auto
  class PERSON,MEASURE human
  class PUB,HOLDER out
```

Blue steps run without a person. Yellow steps need one: the odd sheets, and the blind test (under an hour per series).

## 2b. Order of work: what needs what

Each component needs some inputs before it can run. Components in the same wave need nothing from each other, so they
run in parallel, sheet by sheet. Three steps are **barriers**: they need many placed sheets at once (the shared shift,
the join check, the blind test), so they wait for the whole series.

```mermaid
flowchart TB
  subgraph W0["Wave 0 - inputs"]
    IMG["Scan and image size"]
    CAT["Catalogue record - witness only"]
  end
  subgraph W1["Wave 1 - read the image, in parallel"]
    MARGIN["Margin reader - number, half, edition, lineage"]
    DIAG["Diagram reader - neighbours, own box"]
    CORN["Corner finder - frame corners"]
  end
  subgraph W2["Wave 2 - needs the corners, in parallel"]
    TICK["Tick reader - printed grades along the edges"]
    KM["Corner-value reader - km at the corners"]
    FRAME["Frame checks - declined corner, opposite sides"]
  end
  subgraph W3["Wave 3 - decide the cell"]
    CELL["Cell from the print - number, diagram, ticks, corner values"]
    MIS["Misfile and misprint checks - print against catalogue, print against itself"]
    SHAPE["Shape against the cell's size"]
  end
  subgraph W4["Wave 4 - place one sheet"]
    PLACE["Place - projection, control points"]
    ROUTE{"Route - odd or disputed?"}
  end
  subgraph W5["Wave 5 - series barriers"]
    SHIFT["Shared shift from relief - all hilly sheets"]
    JOIN["Join check - neighbours placed"]
    BLIND["Blind test - random sample, a person"]
  end
  PUB["Publish with the card and the measured error"]
  HOLDER["Report to the holder - catalogue errors, misprints"]
  PERSON["Person places the odd sheet"]

  IMG --> MARGIN
  IMG --> DIAG
  IMG --> CORN
  CORN --> TICK
  CORN --> KM
  CORN --> FRAME
  MARGIN --> CELL
  DIAG --> CELL
  TICK --> CELL
  KM --> CELL
  CAT --> MIS
  CELL --> MIS
  CELL --> SHAPE
  CORN --> SHAPE
  CELL --> PLACE
  CORN --> PLACE
  FRAME --> ROUTE
  MIS --> ROUTE
  SHAPE --> ROUTE
  PLACE --> ROUTE
  ROUTE -- "odd" --> PERSON
  ROUTE -- "normal" --> SHIFT
  PERSON --> SHIFT
  SHIFT --> JOIN
  JOIN --> BLIND
  BLIND --> PUB
  MIS --> HOLDER

  classDef auto fill:#e8f0fe,stroke:#4a6fa5
  classDef human fill:#fff2cc,stroke:#b08900
  classDef barrier fill:#ead1dc,stroke:#741b47
  class MARGIN,DIAG,CORN,TICK,KM,FRAME,CELL,MIS,SHAPE,PLACE,ROUTE auto
  class PERSON,BLIND human
  class SHIFT,JOIN barrier
```

| Component | Needs | Runs in parallel with | Per sheet or series | State |
|---|---|---|---|---|
| Margin reader | scan | diagram reader, corner finder | per sheet | number read on 329 of 347; lineage not measured |
| Diagram reader (2nd edition only) | scan | margin reader, corner finder | per sheet | own number 26 of 40 right, 0 wrong |
| Corner finder | scan | margin and diagram readers | per sheet | 2nd edition good; 1st edition: finder v2 answers 97% of corners (7 of 382 wrong, bound 3.4%) |
| Tick reader | corners | corner-value reader, frame checks | per sheet | 2nd edition 0 of 299 wrong; 1st edition closed (coverage) |
| Corner-value reader (1st edition) | corners | tick reader, frame checks | per sheet | in the run: v11 = v10 on all four corners + the sibling half supplies the up value (13 Dec, development): 0 planted wrong cells incl. W/E swaps, 157 of 196 run sheets fixed. v10: 149. Earlier: v5 0 of 2,676, 61%; v3 passed its fresh blind test but accepts about 0.4% of planted wrong cells. Reads on Colab GPU or CPU |
| Relief cell check (1st edition) | placed sheet, height model | other per-sheet checks | per sheet | **FAIL 13 Dec, not in the run**: 1 of 658 planted cells through held-out, 64% of true cells confirmed; weak at 1/16 scan size (`docs/research/relief-cell-325.md`) |
| Frame checks | corners | tick and corner-value readers | per sheet | fresh: 1:25k 16 of 16 bad frames caught; L7014 0 of 38 good frames flagged |
| Cell and misfile checks | all readers; catalogue as witness | shape check | per sheet | held-out 19 of 21 harm sheets caught, 3.7% false flags (2nd edition) |
| Place | cell, corners | other sheets | per sheet | built |
| Shared shift and relief check | many placed hilly sheets | none | **series barrier** | automatic shift as good as the person's; relief check wired as a warning: 18 far-off sheets |
| Join check | neighbours placed | none | **series barrier** | rebuilt from cached corner windows (0 tile requests); wired as a warning; fails its test (26% false warnings, limit 10%) |
| Blind test | placed series | none | **series barrier**, a person | under an hour per series |

**What the order means in practice:**
- **The corner finder is the critical path.** Half the readers wait for it. On the 1st edition it was the main reason
  sheets went to a person until corner finder v2 (12 Dec): a small U-Net, trained on 100 sheets, that answers 97% of
  corners (test: 7 of 382 wrong after Tuệ's blind clicks, bound 3.4%; `docs/research/corner-finder2-325.md`).
- **The margin and diagram readers need no corners.** They can run first on a new series as the scout, before any
  placement work, and tell us what kind of sheets we have.
- **The catalogue enters only at wave 3, as a witness.** Nothing upstream reads it, so a wrong record cannot steer a reading.
- **A misprint shows as the print disagreeing with itself** (one label against the opposite edge, the neighbours or the
  relief). It goes to the holder report, kept apart from catalogue errors.

### Each step and its check

Every processing step has a check (a gate) right after it. Sheets that pass go on to the next step; sheets a check
stops go to a person, with the reason. Purple checks write a warning on the sheet's record and do not stop it. Dashed
checks are built but not yet in the run.

**2nd edition** (packaged run v4; numbers are sheets stopped at each check)

```mermaid
flowchart LR
  A1["Take in the record"] --> C1{"Catalogue size sensible?"}
  C1 -->|yes| A2["Find the corners"]
  C1 -->|"no: 12 drafts"| P1(["To a person"])
  A2 --> C2{"All four found? S3"}
  C2 -->|yes| A3["Measure the frame"]
  C2 -->|"no: 1"| P1
  A3 --> C3{"Sides match, shape fits? S10 S11b S6"}
  C3 -->|yes| A4["Read the cell"]
  C3 -->|"no: 17 (13 would be wrong)"| P1
  A4 --> C4{"Print matches catalogue? S7 S12"}
  C4 -->|yes| A5["Place the sheet"]
  C4 -->|"no: 15 (8 would be wrong)"| P1
  A5 --> W1{{"Neighbours join? relief agrees?"}}
  W1 -->|"warnings only"| OK(["Placed: 314"])
  classDef step fill:#dbe8f6,stroke:#3c6e9f
  classDef chk fill:#fff2cc,stroke:#b08900
  classDef warn fill:#ead1dc,stroke:#a64d79
  classDef out fill:#d9ead3,stroke:#38761d
  classDef per fill:#fce5cd,stroke:#e69138
  class A1,A2,A3,A4,A5 step
  class C1,C2,C3,C4 chk
  class W1 warn
  class OK out
  class P1 per
```

**1st edition** (packaged run v0.10, development)

```mermaid
flowchart LR
  B1["Find the corners: finder v2"] --> D1{"At least 2 corners? S3"}
  D1 -->|yes| B2["Measure the frame"]
  D1 -->|"no: 1"| Q1(["To a person"])
  B2 --> D2{"Sides, shape, scale fit? S10 S11b S14"}
  D2 -->|yes| B3["Read the cell: reader v11"]
  D2 -->|"no: 17"| Q1
  B3 --> D3{"Print fixes the catalogue cell? S15"}
  D3 -->|"yes: 150"| OK1(["Placed automatically: 150"])
  D3 -->|"not read: 50"| B4["A person types the corner values"]
  B4 --> D4{"Typed values agree with cell or frame?"}
  D4 -->|"yes: 38"| OK2(["Placed from typed values: 38"])
  D4 -->|"no: 12 (11 contradict, 1 no label)"| Q1
  B5["Relief cell check"] -.->|"failed its test, not used"| B3
  classDef step fill:#dbe8f6,stroke:#3c6e9f
  classDef chk fill:#fff2cc,stroke:#b08900
  classDef out fill:#d9ead3,stroke:#38761d
  classDef per fill:#fce5cd,stroke:#e69138
  classDef off fill:#eeeeee,stroke:#999999,stroke-dasharray:4 3
  class B1,B2,B3,B4 step
  class D1,D2,D3,D4 chk
  class OK1,OK2 out
  class Q1 per
  class B5 off
```

### How sheets flow through it

**2nd edition**

```mermaid
sankey-beta
In the catalogue,Read by the pipeline,347
In the catalogue,Drafts to a person,12
Read by the pipeline,Placed automatically,314
Read by the pipeline,Frame checks,17
Read by the pipeline,Cell checks,15
Read by the pipeline,Corners declined,1
Frame checks,Would be wrong,13
Frame checks,False flag,4
Cell checks,Would be wrong,8
Cell checks,False flag,7
Corners declined,False flag,1
```

**1st edition** (run v0.10, development)

```mermaid
sankey-beta
Live sheets,3 or 4 corners,215
Live sheets,2 corners,2
Live sheets,0 or 1 corner,1
3 or 4 corners,Placed automatically,150
3 or 4 corners,Placed from typed values,37
2 corners,Placed from typed values,1
3 or 4 corners,Frame checks to a person,16
2 corners,Frame checks to a person,1
3 or 4 corners,Contradicts catalogue or frame,11
3 or 4 corners,No label to a person,1
0 or 1 corner,Too few corners,1
```

2nd edition: of 359 catalogue records, 12 drafts stop before any reading (odd catalogue size) and go to a person. Of
the 347 read, 314 are placed automatically; 1 goes to a person at the corners, 17 at the frame checks and 15 at the
cell checks. Of those 33, 21 would have been placed wrong (13 caught by the frame checks, 8 by the cell checks) and 12
are false flags. Each sheet counts at the first stage that stops it; the counts are in-sample (held out: 19 of 21
caught, 3.7% false flags). 1st edition (packaged run v0.10, 13 Dec, development): of 218 sheets, 188 are placed, 150 automatically and 38 from a
person's typed corner values (20 cells, 18 frames of odd sheets), and 30 go to a person: 1 has fewer than 2 corners, 17 fail
the frame checks, 11 contradict the catalogue or the frame, and 1 prints no labels. The 11: 3 half-sheet pairs exchanged
in the catalogue, Kralanh (E), Kralanh (W), Pnom Koulen (E) (catalogue errors, in `docs/research/holder-report-indochine-100k.md`),
Battambang (E) (a false-origin label the reader cannot read) and Thakhek (a misprint). Gate: blind harm test, pass. Both charts
show this run. The cell reader is now the main stop. The charts are Mermaid code in this file; change the numbers here. (The old PNG scripts in `figures/` are no longer used.)

### Why the 1st edition needed a person's typing (86% placed against 90%)

| | 2nd edition | 1st edition |
|---|---|---|
| Rule for the cell | catalogue cell **unless a witness contradicts it** (S7, S12, S6) | cell **must be confirmed by the print**, or the sheet stops (S15) |
| Witnesses that can contradict the catalogue | printed km ticks (tick reader v3), sheet number in the margin, assembly diagram, grid ruler | km labels at the four corners only (no tick, margin or diagram reader) |
| Sheet layout | an almost regular grid of W and E half sheets | about 20 odd whole sheets (coast, border, islands) with no standard catalogue cell |
| Known catalogue errors | 7 misfiled sheets | 3 swapped half pairs, Kralanh (W) and (E), Pnom Koulen (E), more suspected |
| Stopped at the cell | about 15 to 20 | 50 the reader leaves unread go to a typing page; 12 stop after it (11 contradict, 1 no label) |
| Stopped at the frame and corners | 18 | 18 |

The 1st edition cannot use the 2nd edition's rule, because nothing could raise the contradiction: "no contradiction"
would mean "nobody looked". To close the gap it needs a witness that can say *this cell is wrong*: the printed grade
ticks along the frame (the tick reader was closed on this edition for coverage, but a wrong cell is 37.5 km off, a
large disagreement), or relief at a finer scan size used as a contradiction check. Either needs a fresh test with
planted wrong cells before the rule could change. **Half sheets carry half the labels** (13 Dec, Tuệ): the km values sit at the whole sheet's outer corners, so a W half
prints them only on its west edge and an E half only on its east edge. Reader v11 takes the up value from the sibling half
(the across value must stay the sheet's own, since it alone tells W from E): +8 sheets, 0 planted cells through.
Most remaining 'not read' sheets print their values but the OCR misses the K (22) or sit in the sign zone (7); see
`work/indochine-100k/cell-review-325/` (local). A relief check used as a *confirmation* failed on 13 Dec
(1 of 658 planted cells through; the true cell loses to a neighbour on 22 of 89 scored sheets at 1/16 size).

## 3. Layers in detail

### 3.1 Read the sheet

The first layer turns pixels into facts. It reads three things, each with its own check.

```mermaid
flowchart TB
  SCAN["Scan, through the R2 tile host only"]
  subgraph MARGIN["Margin"]
    M1["Title line - sheet number, edition"]
    M2["Assembly diagram - neighbours, sheet shape"]
    M3["Notes - surveys, years, aerial missions"]
  end
  subgraph FRAME["Frame"]
    F1["Four corners of the map frame"]
    F2["Frame size in km - from the printed grid"]
  end
  subgraph VALUES["Printed values"]
    V1["Border ticks and km labels"]
  end
  CARD["Scout card - number, half, bis, edition, lineage, triage class"]

  SCAN --> M1
  SCAN --> M2
  SCAN --> M3
  SCAN --> F1
  F1 --> F2
  SCAN --> V1
  M1 --> CARD
  M2 --> CARD
  M3 --> CARD
```

| Part | Code | Result so far | State |
|---|---|---|---|
| Title line | `scripts/placement/margin_read_561.py` (local PaddleOCR) | number read on 329 of 347 margins | works, limits |
| Assembly diagram | `diagram_boxes.py`, `diagram_box_ocr_561.py`, `diagram_fit_561.py` | 40 test sheets: own number 26 right, 14 abstain, 0 wrong; 58% of boxes read | works, limits; does not yet read the "b" |
| Notes and scout card | `scout_card_561.py` | cards for 347 sheets | unmeasured |
| Corners, 2nd edition | `scripts/indochine100k/refine_corner_561.py`, `corners_all_561.py` | 77 of 77 corners answered, 1 wrong | works, limits |
| Corners, 1st edition | corner finder v2, a small U-Net (`corner_model_325.py`, `corner_model_test_325.py`) | test: 97.4% of corners answered, 7 of 382 wrong after blind clicks (bound 3.4%) | works |
| Frame size from grid | `scripts/placement/grid_ruler_561.py` | measures 3 to 4 of 348 sheets | fails: few plates print a km grid |
| Printed values, 2nd edition | tick reader v3 (`tick_v3.py` and siblings) | 0 of 299 wrong, bound 1.0% | works |
| Printed values, 1st edition | corner-km reader v10 on four corners (`km_reader10_325.py`), cell step `vma_place/cell_325.py` | 0 planted wrong cells (plant check amended after results); 149 of 196 run sheets fixed (development) | works, limits: no fresh test left on this edition |

### 3.2 Place from the print

The second layer is pure geometry, with no judgement in it.

```mermaid
flowchart LR
  C["Frame corners, in scan pixels"]
  K["Cell in Bonne km - 37.5 by 50 km"]
  A["Affine fit, corners to km"]
  P["Bonne to latitude and longitude - Clarke 1880"]
  S["Shared correction - pooled shift"]
  G["9 control points"]
  T["Thin-plate spline annotation"]
  C --> A
  K --> A
  A --> P
  P --> S
  S --> G
  G --> T
```

- **Code:** `scripts/indochine100k/grid_place_561.py` (mapping, projection), `grid_trial_561.py` (rules, points), `publish_561.py` (annotation).
- **Shared correction:** +514 m east, −27 m north for the 2nd edition, fitted to relief (`grid_terrain_561.py`). A sheet with its own trusted relief fit uses its own shift.
- **Transform:** the trial file uses an order-2 polynomial. The published annotation uses a thin-plate spline, because the site reads "polynomial" as first order.
- **The scan is never changed.** Placement is a IIIF Georeference Annotation, so one correction re-places a whole edition.
- **Where people still enter:** `grid_trial_561.py` holds hand lists for the sheets a person fixed (ON_FRAME, SCAN_SIZE, CORNER_ERROR, PRINTED_X, MOVED). The goal of layers 3 and 4 is to find these sheets without the lists.

### 3.3 Check against witnesses

Each witness is independent of the placement. Each one can disagree.

| Witness | What it catches | Code | State |
|---|---|---|---|
| Catalogue | sheet filed in the wrong cell (7 on the 2nd edition) | `margin_cell_561.py`, `margin_cell2_561.py` | run 1: 3 of 7 found, 6% false alarms; run 2: no false alarms, few verdicts |
| Relief | a sheet far from where its hills are | `grid_terrain_561.py` | works; flat sheets have no witness |
| Neighbours | edges that do not meet | `work/placement/vma_place/joins.py` | fails its gate (verdict on 29 of 81 joins) |

### 3.4 Route

The router decides which sheets a person must see. It is the part that lets the rest run alone.

```mermaid
flowchart TB
  S0["Margin says whole, long or bis sheet"]
  S1["Corner finder abstained"]
  S2["Frame size disagrees with the printed grid"]
  S3["Printed number disagrees with the catalogue"]
  S4["Scan cut by the image edge"]
  S5["Relief disagrees"]
  R{"Any stop signal?"}
  PERSON["Person places it"]
  AUTO["Automatic placement stands"]
  WARN["Published with a warning"]

  S0 --> R
  S1 --> R
  S2 --> R
  S3 --> R
  S4 --> R
  R -- "yes" --> PERSON
  R -- "no" --> AUTO
  S5 --> WARN

  classDef weak fill:#fde2e1,stroke:#b03a2e
  class S2,S4 weak
```

Red signals are not working yet. Relief is a warning, not a stop: a sheet can be placed correctly from its print and
still disagree with relief, and the reader should see both.

Its bars: catch every sheet a person had to fix, flag at most 10% of normal sheets, and leave no unflagged sheet more
than 50 m from its published position. **Run 1 (`scripts/placement/flag_561.py`) failed all three**: it missed the 6
misfiled sheets and flagged 15% of normal sheets.

### 3.5 Measure

A person clicks the same feature on the old sheet and on imagery, for points on randomly drawn sheets. The imagery
view is shifted by a hidden amount, so the person cannot follow the tested placement. Rules and pass marks are
committed before the draw (`scripts/indochine100k/blind_561.py`).

| Series | Typical error of a sheet |
|---|---|
| 2nd edition | 201 m |
| 1st edition | 190 m |
| 1:25,000 | 77 m |

### 3.6 Publish with a record

```mermaid
flowchart LR
  RUN["Run record - code version, input hashes, gate verdicts"]
  PKG["Publish package - ready and held sheets"]
  W{"Refusing writer"}
  LIVE["Live site and Allmaps"]
  STOP["Refused, with the reason"]
  RUN --> W
  PKG --> W
  W -- "all gates passed, rollback saved, person says yes" --> LIVE
  W -- "otherwise" --> STOP
```

`work/placement/vma_place/` holds `record.py` (run record), `writer.py` (refuses unless every gate passed and a
rollback snapshot exists) and `cli.py` (`vma-place verify`, `gate`, `check-publish`). The writer writes nothing live
yet. Nothing reaches the site without Tuệ's yes.

## 4. Tile load

Every image the pipeline reads comes from the tile host (never the Worker). Requests per step, 2nd edition:

| Step | Tile requests | Per sheet | Note |
|---|---|---|---|
| Margins (scout) | 3,439 | ~10 | logged |
| Assembly diagram | 1,535 | ~4.4 | inside the margin area: the same tiles fetched twice |
| Corner windows (4 x 600 px) | about 7,000 (estimate) | ~20 | not logged |
| Tick crops, relief | not logged | ? | |
| Join check, old design | ~50,000 (never run) | ~145 | replaced |
| Join check, new design | 0 | 0 | reuses the corner windows |
| 1st edition corner-km crops (three fresh tests) | 428 | 4 | v2 40, v3 40, GPU 27 sheets, both top corners |
| 1st edition cell step | 236 + 157 + bottom corners | 2-4 | all four corners of the sheets that can be placed |
| 1st edition relief cell check | about 950 | ~5 | whole scan at 1/16 size, 218 sheets (13 Dec); IPv6 to the tile host hung, fetch forced to IPv4 |

**Where the OCR runs.** The frozen OCR (PaddleOCR PP-OCRv5 server models, crop x3, three angles) takes about 10 s per
crop on the Mac (one core, half the memory). On a Colab T4 it takes about 0.5 s (54 crops in 25 s). GPU text is not
identical to CPU text, but on every typed crop it made no wrong read. Only crops go up and only text comes back; the VM
is stopped after each job. Cost: about 4 compute units on 12 Dec. Setup: `paddlepaddle-gpu` 3.3.1 (cu126), torch
removed, modelscope kept.

**Done (PACKAGE step 2):** each stage logs its tile requests; the two checkouts share one tile cache; a dry run
counts what a run would fetch without the network (222 of 222 planned on the 2nd edition).

## 5. Proposed: a contributor lane

The "to a person" lane can be served to outside contributors as small tasks (a corner to click, a value to type),
with planted items to measure each person's accuracy, as the blind tests already do. Results would be written to
VMA's own IIIF and Allmaps records, each load only after Tuệ's yes. Parked on 10 Dec for lack of people; kept here as
a design option, not built.

## 6. Where it stands (13 Dec, night)

```mermaid
flowchart LR
  L1["1 Read - works, limits"]
  L2["2 Place - works"]
  L3["3 Check - works on the 2nd edition"]
  L4["4 Route - passes held-out, 2nd edition"]
  L5["5 Measure - works"]
  L6["6 Publish - packaged, writes annotation files, not the site"]
  L1 --> L2
  L2 --> L3
  L3 --> L4
  L4 --> L5
  L5 --> L6
  classDef ok fill:#d9ead3,stroke:#38761d
  classDef part fill:#fff2cc,stroke:#b08900
  class L2,L4,L5 ok
  class L1,L3,L6 part
```

- **2nd edition:** `vma-place run-561` places 314 sheets, sends 33 to a person, and writes warnings (join, relief);
  its gate passes and reproduces. Held-out score of the router: 19 of 21 harm sheets caught, 3.7% false flags.
- **Known gaps:** misfiles with too few readable ticks (Kralanh (E) type); corner slips under about 30 px; the
  misfile checks have no fresh-series test; the join check fails its own test.
- **1st edition:** runs from the same package (`vma-place run --series indochine-100k-1st`). Run v0.7 (13 Dec) places 150 and
  routes 68, with corner finder v2 and corner-value reader v11 (v10 on all four corners, plus the sibling half's up value; run v0.6 with v10: 142) (bottom corners and strict K
  look-alikes added; passes the plant check amended after results; development). It found 3 pairs of half sheets swapped in the
  catalogue, which the live site already has right, and flags Kralanh (E) (NE prints 225 K, catalogue says 150). The run
  is development: the harm definition is still open, and the cell reader is now the main limit. Corner finder v2 also
  shows that about 5% of live 1st-edition corners sit 12-33 px (100-270 m) from the map corner.
- **Corner-value reader history** (`docs/research/km-reader-local-325.md`): v1 failed on coverage; v2 failed on an odd
  frame (Ya Li); v3 passed its fresh test after Tuệ's third look; the GPU test failed on a planted cell, and the
  exhaustive plant check showed v3 accepts 9 real wrong cells and 12 mirror cells; v4 and then v5 removed them.
  Every 1st-edition sheet is now used, so v5's fresh test is the next series.
- **One package, one profile per series** (`series.py`, `profiles/*.json`); the plan to bring every stage in is
  `PACKAGE.md`. Done: steps 1 (stage interface: traced reads, cache), 2 (one tile fetcher), 3 (one OCR switch: CPU 8 of 8,
  Colab 40 of 40 identical), 6 (writer to annotation files) and 7 (`vma-place verify --all`). Step 4: both editions run
  as stages from the first step that reads a scan, byte-identical to their last runs; on the 2nd edition the grid
  ruler, tick reader, relief fit, diagram boxes, diagram fit and misfile check were rebuilt from scratch and match byte
  for byte (13 Dec, run `2026-12-13-stage-2nd-v4`). The margin reads match in content only (key order), so they stay a
  saved input until Tuệ decides.
- **Relief cell check, 1st edition** (13 Dec): FAIL, not used.
- **1st edition, 13 Dec:** reader v11 (sibling half), typing of unread corner values and of odd-sheet frames (fillers 18
  of 18), blind harm test (0 of 30 automatic sheets harmed; the gate now uses it). Packaged run v0.10: 188 placed, 30
  to a person. Holder report drafted (not sent).

- **Transfer test, 13 Dec** (`docs/research/worker-transfer-561.md`): the 1st-edition worker, frozen, run once on the
  2nd edition. **Does not transfer.** Corners FAIL (70% answered, 19 of 108 answers more than 12 px off); the cell
  reader stays safe (0 of 720 planted cells, 0 of 7 misfiles through) but fixes only 15%, because 2nd-edition corners
  print false-origin values without a K; ground error has n = 1. So the method (abstain, plants, blind ground test)
  carries over, its trained parts do not: each series needs its own corner model and label parser, tested fresh.

**Next, in dependency order:**
1. Margin reads: accept on content (a bar change, Tuệ's call) or keep as a saved input.
2. PACKAGE step 5: a third profile, Tonkin 1:25k, with frozen cut-offs only.
3. 1st edition coverage: a witness that can contradict the catalogue cell (grade ticks, or relief at 1/8 as a
   contradiction check), tested with planted wrong cells; then the 2nd edition's cell rule could apply to half sheets.
4. 1st edition: the 38 typed sheets are outside the harm test's draw; a second draw would cover them.
5. Cataloguer: one card per sheet, with a misprint field and the report back to the holder (7 misfiled 2nd-edition
   sheets; 3 swapped 1st-edition pairs, Kralanh (W) and (E), Pnom Koulen (E)).
6. A join check that passes.
7. Train the corner model on both editions and add a no-K label parser; test on a third series.
8. Transfer test on a new French series (Sénégal 1:100,000), with a person's labels: the fresh test of the readers and
   the flagger.
