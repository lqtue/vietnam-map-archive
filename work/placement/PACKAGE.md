# Packaging every stage into `vma_place` (plan, 12 Dec 2026)

Goal (Tuệ, 12 Dec: "prepare to package all"): one package that runs a French series from scans to placements and a list for a person. Today it does not. `vma-place run --series <name>` runs the routing and placement, but it **reads the cached output of separate scripts**. This file lists what is in the package, what is not, and the order for bringing each piece in. The design is in `ARCHITECTURE.md` and the work list in `COMPONENTS.md`.

## What the package holds now (13 Dec)
| Part | File | State |
|---|---|---|
| Command line, series list, profiles | `cli.py`, `series.py`, `profiles/*.json` | 2 profiles (1st and 2nd edition) |
| Stage interface, tile fetcher, OCR switch | `stage.py`, `trace.py`, `tiles.py`, `ocr.py`, `ocr_worker.py` | steps 1-3 done |
| Run record, `verify`, `verify --all` | `record.py`, `check_all.py` | every run reproduces its gates; both series pass |
| 2nd edition | `route_561.py`, `warnings_561.py`, `joins.py` | 12 stages from the grid trial to placement; 314 placed, 33 to a person; gate passes |
| 1st edition | `route_325.py`, `cell_325.py` | stages: corner finder v2, cell reader v11, the two typing scorers; 188 placed (150 automatic, 38 from a person's typed values), 30 to a person; gate = blind harm test, passes |
| Writer | `writer.py` | annotations to a folder; nothing to the site |

**Saved inputs that are not stages (by design):** the catalogue, the scans (tile cache), a person's answers (typing pages,
blind clicks), and the 2nd edition's margin reads (same content, different key order; Tuệ's call).
**Human steps** (a page, then a scorer stage): corner-value typing (`km_type_325.py`, `km_type_odd_325.py`), the
blind harm test (`harm_test_325.py`). Their rules are in `docs/research/type-cells-325.md`, `type-odd-325.md`,
`harm-test-325.md`.

**How to run a series:** `PYTHONPATH=work/placement:scripts/indochine100k python3 -m vma_place.cli run --series <name> <run dir>`,
then `... gate <gate> --run <run dir>`; `... verify --all` reruns both series and checks them against `references.json`.

## Done (12 Dec)
- **Step 1, one stage interface: passes.** `stage.py` runs each script under `trace.py`, which logs every file the script reads (data and its own code). The cache entry holds those reads and the outputs with their sha256; a rerun skips the script when nothing changed. Gate: the 2nd-edition run through stages gives routing and warnings byte-identical to `runs/indochine-100k/2026-12-12-profile-2nd`; the second run took both stages from the cache; gate route-561 passes and `verify` reproduces it (`runs/indochine-100k/2026-12-12-stage-2nd`, 25ee04fa).
- **Step 2, one tile fetcher: passes.** `vma_core.iiif` writes one line per crop, assembly, tile and info.json request when `VMA_TILE_LOG` is set, and reads one cache when `VMA_TILE_CACHE` is set; info.json is now kept on disk. `stage.py` sets both per stage and records the counts in the run record. `tiles.py` gives the summary, the union across stages and the dry run. Gate (54 corner crops of the GPU test, network blocked): the dry run planned exactly the 222 tiles the real run read, 0 requests; the real run made 27 requests, all info.json, now cached. The two checkouts' caches are joined by hard links (18,813 tiles added, no disk used, nothing deleted), so `.tile_cache/ocr` in vma-indochine is the one cache.

- **Step 4, 2nd edition: grid trial, corner refine and refined trial are now stages** in front of the flagger and placement. Each reproduced its file byte for byte (backed up first); the run (v0.3, `runs/indochine-100k/2026-12-12-stage-2nd-v3`) takes all five stages from the cache, routing and warnings are byte-identical, the gate passes, `verify` reproduces (f9d575ec). Still outside: the tick reader (reads `tick-v3-all/accepts.json`), the margin and diagram readers, the relief match (warnings read its files), and every 1st-edition stage (waiting on the cell-coverage work).
- **Step 6, writer to files: done.** `vma-place write <run> --published <folder>` writes one annotation per placed sheet to `<run>/annotations/` (thin-plate spline; image id and size from the published file), recorded as outputs of component `writer`. Test on a copy of the 2nd-edition run: 314 written, 0 point mismatches with the routing; 280 carry the same points as the published files, 34 differ (the published files carry the hand corrections). Nothing is loaded anywhere.
- **Step 7, one test command: done.** `vma-place verify --all [--series ...]` reruns every series in `references.json` into a scratch folder, compares routing and warnings byte for byte with the reference run, reruns the gate and verifies the reference record. Both series reproduce (2nd: pass; 1st: KILL under its old harm rule, which is known to be the wrong measure) (f89c5bd6).
- **Step 3, one OCR switch: built; CPU half checked.** `ocr.read(images, settings, device)` with `cpu` or `colab` runs one worker file (`ocr_worker.py`) with the frozen settings `corner-km-v1` (server models, x3, autocontrast + sharpen, 0/90/270). Texts are cached per image and per device. Check: the CPU path reproduced 8 of 8 saved texts of the v3 test exactly; a second call read the cache. **Colab half: passes (13 Dec):** 40 cell crops drawn at random (seed 7), read on a fresh T4 through `ocr.read(..., device='colab')`: 40 of 40 texts identical to `texts-gpu.json`; 9.5 min wall, most of it setup; the VM stopped itself.
- **Step 4, 1st edition: the corner model (finder v2) and the cell step (reader v10 on four corners) are stages.** The model's training labels moved from the scratchpad to `corner-audit-325/model-v2/train-data/` (git-ignored); stages can name their Python (the model runs in `.venv-train`). Run `runs/indochine-100k/2026-12-12-stage-1st`: corners, cells and routing byte-identical to run v0.6; first run 10 min on CPU (peak 0.95 GB), rerun 1.5 s from the cache; `verify` reproduces. Both series are now packaged from their first stage that reads a scan.
- **Step 4, 2nd edition upstream (done 13 Dec):** `tools/repro_561.py` rebuilt each producer the flagger reads from scratch and compared bytes (`repro-561.json`). Byte-identical and now stages in `route_561.run`: grid ruler, tick reader v3 (5,319 crops, 14.5 min), relief fit (2 shards, 22 min each), diagram box reader + split (one stage, `diagram_boxes_chain_561.py`, ~20 min), diagram fit, misfiling check 3. Run `runs/indochine-100k/2026-12-13-stage-2nd-v4`: routing and warnings identical to v3, gate passes (314 placed, 33 to a person), verify ok, a rerun takes all 12 stages from the cache; `verify --all` both ok. **Not a stage:** the margin reads (margin_read + diagram_read on 20 sheets + diagram_cells) reproduce in content but not in bytes (key order), so the flagger reads the saved file; making them a stage needs a content-equal check instead of a byte check (Tuệ's call).
- **1st edition, 13 Dec:** cell reader v11 (sibling half supplies the up value), typing of the unread corner values (20 sheets)
  and of the odd sheets' frames (18 sheets) as scorer stages; the gate now uses the blind harm test (Tuệ's yes). Run
  `runs/indochine-100k/2026-12-13-stage-1st-v10b`: 188 placed, 30 to a person; routing and typing scores reproduce byte for byte.
- Left: step 5 (Tonkin 1:25k profile); the margin reads (content check, Tuệ's call).

## Order of work (each step has a gate: same output as the cached file, byte for byte or to the stated tolerance)
1. **One stage interface.** Each stage is a function `(sheet, inputs, profile) -> output + record`. Its cache is keyed by a hash of its inputs and its version. Gate: the 2nd-edition run gives identical routing when the runners read through this interface.
2. **One tile fetcher.** Every stage asks for regions; the fetcher fetches the union once, caches tiles and logs requests per stage. Tile host only. Gate: a dry run counts tiles per stage and the union, fetching nothing (`ARCHITECTURE.md` §4).
3. **One OCR backend.** `ocr(images, settings, device)` with `cpu` or `colab`; the Colab path uploads crops, runs the frozen settings and brings back text only. Gate: the GPU texts of the 1st-edition cell crops reproduce `texts-gpu.json`.
4. **Bring the stages in, nearest first:** corner finders, tick reader, flagger, cell step, margin and diagram reader, relief match. Gate for each: its packaged output equals the cached file the runner reads now; then the runner switches to the stage.
5. **A third profile: Tonkin 1:25k.** Its own grid and frame; frozen cut-offs only. Gate: `run` and `verify` pass; no tuning on its labels.
6. **Writer to files.** Allmaps annotations for the placed sheets, written to a folder, never to the site. Loading them needs Tuệ's yes each time.
7. **One test command.** `vma-place verify --all` reruns every series and checks every gate.

## Stops (under the working rule)
- Loading annotations to Allmaps or the site, a push, and Colab spend beyond a few units each: ask first.
- Any step that changes a frozen cut-off or reader: it becomes a new version with its own test.

## Open, not packaging
- 1st edition: done 13 Dec (blind harm test, pass). The 38 typed sheets are not covered by it.
- 2nd edition: the join check fails its own test (warning only).
- Readers v5 and the flagger need their fresh test on the next series.
