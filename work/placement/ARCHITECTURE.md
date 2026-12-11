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
| Corners, 1st edition | `corner_audit_325.py` | about 45% answered | weak |
| Frame size from grid | `scripts/placement/grid_ruler_561.py` | measures 3 to 4 of 348 sheets | fails: few plates print a km grid |
| Printed values | tick reader v3 (`tick_v3.py` and siblings) | 0 of 299 wrong, bound 1.0% | works |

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

## 4. Where it stands

```mermaid
flowchart LR
  L1["1 Read - works, limits"]
  L2["2 Place - works"]
  L3["3 Check - partial"]
  L4["4 Route - fails"]
  L5["5 Measure - works"]
  L6["6 Publish - works, not wired to the router"]
  L1 --> L2
  L2 --> L3
  L3 --> L4
  L4 --> L5
  L5 --> L6
  classDef ok fill:#d9ead3,stroke:#38761d
  classDef part fill:#fff2cc,stroke:#b08900
  classDef bad fill:#fde2e1,stroke:#b03a2e
  class L2,L5,L6 ok
  class L1,L3 part
  class L4 bad
```

The weak point is the router. Placement and measurement work; what is missing is a reliable way to say which sheets
need a person. Most of the pieces exist as separate scripts and are not yet connected to it.

**Next, in order:**
1. Read the "b" and whole sheets in the assembly diagram, so the printed number identifies a sheet uniquely.
2. Feed the diagram reader and the cell check into the router, and rerun it on the 2nd edition (development).
3. Measure frame size from the border ticks, so the frame check works on plates without a km grid.
4. Add the scan-cut check.
5. Freeze the router and test it once on the 1st edition.
6. Transfer test on a new French series (Sénégal 1:100,000).
