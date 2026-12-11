# vma-place: technical design as built (11 Dec 2026)

What runs today for the Indochina 1:100,000 series, which file does what, and where it stands. Contract: `DESIGN.md`.
Work list and bars: `COMPONENTS.md`. Plan and every result: `PLAN-100k.md`. Paths: scripts under `scripts/`, data under
`work/indochine-100k/` of this worktree (`~/Work/Projects/vma-indochine`, branch `tick-publish`) unless marked `main:`
(= `~/Work/Projects/vietnam-map-archive`, where the cached third-party pictures live, never committed).

Status marks: **[ok]** measured and passes · **[part]** works with stated limits · **[fail]** fails its own gate or not
built · **[person]** a person by design.

## 1. Data flow (solid = wired today; dotted = built but not yet wired in)

```mermaid
flowchart LR
  subgraph SRC["Sources (read only)"]
    IIIF["Scans: IIIF via the R2 tile host only - tiles.maparchive.vn - vma_core.iiif.fetch_crop_level0"]
    CAT["Catalogue record per sheet - CartoMundi - main: work/indochine-100k/ID.json"]
    DEM["Copernicus GLO-30 DEM - dem-glo30/"]
    IMG["Esri World Imagery - (blind and measure pages)"]
  end

  subgraph S0["0 Scout and triage (part)"]
    MF["margin_fetch_561.py - main: margins-561/"] --> MR["margin_read_561.py (PP-OCRv5, local) - margin-reads-561.json"]
    MR --> CARD["scout_card_561.py - scout-cards-561.json"]
    DF["diagram_fetch_561.py - main: diagrams-561/"]
    DB["diagram_boxes.py"]
    DO["diagram_box_ocr_561.py - diagram-box-reads-561.json"]
    FIT["diagram_fit_561.py - diagram-fit-561.json"]
    DF --> DB
    DB --> DO
    DO --> FIT
  end

  subgraph S1["1 Frame corners (part)"]
    RC["refine_corner_561.py, corners_all_561.py - corners-refined-all-561.json"]
    GR["grid_ruler_561.py - grid-ruler-561.json (fail, few plates)"]
  end

  subgraph S3["3 Cell check (part)"]
    GC["grid_cells_561.py - grid-cells-561.json"]
    MC["margin_cell_561.py, margin_cell2_561.py - margin-cell2-561.json"]
  end

  subgraph S4["4 Shared correction (ok)"]
    TG["grid_terrain_561.py (relief fit) - terrain-grid-561.partK.json - pooled +514 / -27 m"]
  end

  subgraph S6["6 Placement and package (ok)"]
    GT["grid_trial_561.py - grid-trial-561-refined.json"]
    PB["publish_561.py - publish-561/ready, held"]
    WR["vma_place/writer.py - refusing writer"]
  end

  JS["5 Join gate: vma_place/joins.py (fail)"]
  FL["flag_561.py: flagger (fail) - flag-561.json"]
  BT["blind_561.py + measure page (person)"]
  P1["Person: odd sheets (person)"]
  LIVE["Live site + Allmaps annotation - only with yes from Tue"]

  IIIF --> MF
  IIIF --> DF
  IIIF --> RC
  CAT --> GC
  GC --> GT
  RC --> GT
  RC --> GR
  DEM --> TG
  TG -- shift --> GT
  MR --> MC
  GC --> MC
  GT --> FL
  RC --> FL
  TG --> FL
  FL -- flagged --> P1
  GT --> PB
  PB --> WR
  WR -.-> LIVE
  GT --> BT
  IMG --> BT
  FIT -.-> MC
  GR -.-> FL
  MC -.-> FL
  CARD -.-> FL
  GT -.-> JS
```

Not drawn: the 2nd-edition tick reader (`tick_v3.py` and siblings, 0 of 299 wrong) read the printed values that
built the cell table; the 1st edition runs its own chain (`corner_audit_325.py`, `printkm_325.py`, `place_61_325.py`).

## 2. The 2nd-edition placement, step by step (`grid_trial_561.py`, `grid_place_561.py`, `publish_561.py`)

```mermaid
flowchart TD
  A["Refined corners NW NE SE SW, scan px - corners-refined-all-561.json"] --> L{"Which rule - rectangle"}
  L -- "ON_FRAME" --> R1["hand corners on the printed frame"]
  L -- "SCAN_SIZE" --> R2["whole cell"]
  L -- "CORNER_ERROR" --> R3["scale kept, one side held"]
  L -- "PRINTED_X" --> R4["printed kilometres"]
  L -- "Qui Nhon (E)" --> R5["printed ticks"]
  L -- "frame within 2.5 pct of 37.5 x 50 km" --> R6["catalogue cell, or the MOVED cell - (moved to its printed cell)"]
  L -- "frame off by more than 2.5 pct" --> R7["long frame: side from the stored record"]
  M["mapping - affine fit, 4 corners to Bonne km"]
  R1 --> M
  R2 --> M
  R3 --> M
  R4 --> M
  R5 --> M
  R6 --> M
  R7 --> M
  M --> P["Bonne km to lon/lat, ellps=clrk80ign (pyproj)"]
  P --> S["Add shift: OWN_SHIFT for the sheet, else pooled +514 m E, -27 m N"]
  S --> N["9 control points on a 3 x 3 grid"]
  N --> T1["trial file: polynomial order 2 - (order-2 gap checked by warp_gap)"]
  N --> T2["publish_561.py: thinPlateSpline - (the site reads polynomial as order 1)"]
  T2 --> I["IIIF Georeference Annotation - scan never resampled"]
```

ON_FRAME and OWN_SHIFT are empty in `grid_trial_561.py`; `publish_561.py` fills them from the trial file it
serves (`on_frame`, and per-sheet relief shifts). The hand lists (ON_FRAME, SCAN_SIZE, CORNER_ERROR, PRINTED_X, MOVED, Qui Nhon (E)) are the person's work; the flagger's
job is to find these sheets without the lists.

## 3. The flagger: signals, gates and who decides

```mermaid
flowchart LR
  subgraph SIG["Signals (all automatic)"]
    s0["S0 margin: whole sheet, bis, - provisional edition (part)"]
    s1["S1 frame size off by more than 2.5 pct - (dropped: false alarms)"]
    s2["S2 skew over 12 px - (dropped: false alarms)"]
    s3["S3 corner declined by the finder"]
    s5["S5 relief disagrees: - a warning, not a stop"]
    s6["S6 frame ruler in km (fail, few plates) - next: border ticks"]
    s7["printed number + b + half vs catalogue (part) - own number: 26 right, 14 none, 0 wrong of 40"]
    s8["scan cut by the image edge (not built)"]
  end
  F{"flag?"}
  s0 --> F
  s3 --> F
  s6 --> F
  s7 --> F
  s8 --> F
  F -- yes --> P["Person places it - (odd sheets stay human)"]
  F -- no --> A["Automatic placement"]
  s5 --> W["Published with a warning"]
  s7 -- mismatch --> H["Report to the holder - (catalogue never used to place)"]
  A --> B["Blind test on random sheets - rules fixed first"]
```

## 4. The package skeleton (`work/placement/vma_place`)

```mermaid
flowchart LR
  CLI["cli.py - vma-place gate join-score - vma-place verify RUN - vma-place check-publish"] --> REC["record.py - run manifest, sha256 of inputs and outputs"]
  CLI --> JO["joins.py - join score (gate run 1: FAIL)"]
  CLI --> WRI["writer.py - refusing writer, writes nothing live"]
  REC --> RUN["runs/indochine-100k/2026-12-08"]
  CLI -. "not yet wrapped" .-> STG["stages 0-3 and 6 still run as scripts - in scripts/indochine100k and scripts/placement"]
```

## 5. Where each part stands (numbers from `PLAN-100k.md` and `COMPONENTS.md`)

| Part | Code | Measured | Status |
|---|---|---|---|
| Margin read | `margin_read_561.py` | number parsed on 329 of 347 margins | part |
| Diagram reader | `diagram_boxes.py`, `diagram_box_ocr_561.py`, `diagram_fit_561.py` | 40 test sheets: own number 26 right, 14 abstain, 0 wrong; boxes 58% read, 2 of 200 wrong; does not read the "b" | part |
| Scout card | `scout_card_561.py` | fields unmeasured | part |
| Corners, 2nd ed. | `refine_corner_561.py`, `corners_all_561.py` | 77 of 77 answered, 1 wrong (12 px bar) | part |
| Corners, 1st ed. | `corner_audit_325.py` | about 45% of corners answered | part |
| Frame ruler | `grid_ruler_561.py` | measures 3-4 of 348 sheets | fail |
| Tick reader v3 | `tick_v3.py` and siblings | 0 of 299 wrong (bound 1.0%), 2nd edition | ok |
| Cell check | `margin_cell_561.py`, `margin_cell2_561.py` | run 1: 3 of 7 misfiled found, 19 of 316 false alarms; run 2: 0 of 43 false alarms, 44 verdicts | part |
| Relief correction | `grid_terrain_561.py` | +514 / -27 m; automatic shift as good as the person's (186 vs 190 m, 1st ed.) | ok |
| Join gate | `vma_place/joins.py` | run 1: verdict on 29 of 81, 12 false flags | fail |
| Flagger | `flag_561.py` | run 1: missed 6 misfiled, 15% false flags | fail |
| Placement | `grid_trial_561.py`, `publish_561.py` | 348 sheets; automatic rerun = published blind score (201 m) | ok |
| Blind test | `blind_561.py` | 2nd ed. 201 m, 1st ed. 190 m (typical sheet error) | person |
