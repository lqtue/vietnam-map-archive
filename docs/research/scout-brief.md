# Scout step: brief from the edge-read stream (2026-11-30)

Written for the orchestrator. Facts only; "n/m" marks what is not measured. Nothing here is pushed.

## 1. Placement contract today
- **Inputs:** a sheet image (IIIF, `iiif.maparchive.vn`, level-0 static tiles; same tiles at `tiles.maparchive.vn`) and its series row.
- **Outputs:** a georef (control points) plus a mask (neatline polygon). Records: `pipeline_jobs`, `review_events` (insert-only), `georef_versions` (append-only), `map_pipeline_status` (migration waits on the seam-record decision).
- **Gates:** a placement counts only if a check that could have failed passed. Indochine 100k: printed grade read beside a tick must equal the expected tick value within 0.015 grade, else the read is rejected. Evaluation rule: whole-sheet holdout, at least 95% correct, zero confident wrong values, fixed before the run.
- **Ledger:** `docs/research/placement-ledger.md` (branch `placement-ledger`, local). Measured / not measured / blocked. PR #134 = `scripts/geo_audit.mjs` guards; PR #135 = `scripts/series/seams.py`. Both await review; the ledger is in neither.

## 2. Edge read, where it stands
- Hand-labelled crops, blind to reader and target: 3 samples of 60 (seed 20261201, -02, -03), files `work/indochine-100k/tick-labels-sample60{,b,c}.json` on `audit-main` (local). Score with `scripts/indochine100k/score_sample.py <tick-harvest dir>`.
- Tesseract reader (`tick_reader.py`, with whole-grade fallback) on all three samples: 154 labelled crops, 97 correct (63%), 11 wrong (7%), 46 empty (30%), 1 false read on 18 no-label crops; 8 cut-off crops skipped. All 11 wrong reads differ from the expected tick by 0.1 grade or more, so the audit's 0.015 check rejects them. The whole-grade fallback is the one place a confident wrong could pass (a whole-grade target read from a partial label); not yet measured. Commit `audit-main` (local).
- Harvest of 2,063 tick attempts (`work/indochine-100k/tick-harvest/attempts-merged.csv`, not committed): the first run read 0 of 868 latitude labels (parser built for longitude only). After the fix, replay on saved crops: longitude 562 of 969, latitude 439 of 819. Caveat: the Workers daily quota may have cut the run, so some "no tick found" and skipped rows may be fetch failures.
- Labels: 166 crops of the 300 or more needed to train.
- Not done: training a model, a held-out evaluation, the end-to-end sheet-level accuracy on the full corpus.

## 3. What the scout must decide (what I know)
- Classes seen: Indochine 1:100k (printed ticks, 561 and 325 series with edge detection), Tonkin 1950 / 1:25k (four-point sheets; mask corners equal control points, so a seam from them reads 0 m), Cochinchina 1889 plates (no graticule; river-match), 1971 provincial maps (grid), 1882 plans.
- Failures from a wrong route: tick reading on sheets whose ticks sit on other sides; 4 of 5 early test sheets returned nothing on the first tick; the label crop cut the label off on 8 of 166 crops (window now wider); labels printed as whole grade only (`114ᵍ`) were unreadable.
- Existing code: `DETECT_VERSION` (39) and per-sheet holds in `indochine100k_georef.py`; `locate_tick`; `scripts/series/seams.py`; `work/tonkin-1950/`; the scout queue in `docs/plans/corpus-plan.md`.
- Papers read (first four pages only): Lee et al. 2020 (box detector, COCO format, 63.4% mAP) is the training recipe; Mahowald and Lee 2024 (CLIP on 562,842 LOC map images) could sort map type.

## 4. Constraints I would put on the design
Local only, no Gemini (keys exhausted, and it hides failure). Every run reproducible from a repo file. Prediction and kill line written before each run. Whole-sheet holdout. One-sentence "not measured" list kept with the numbers. Ask before any fetch above a few thousand requests or any data leaving the machine.
