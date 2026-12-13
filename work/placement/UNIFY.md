# Plan: one runner for every series (13 Dec 2026)

**Goal.** Today one package (`vma_place`) and one command (`vma-place run --series …`) run two separate runners,
`route_561.py` (2nd edition) and `route_325.py` (1st edition). Replace them with one runner that has one fixed stage
order. Each series profile only says which parts are on and which cell rule to use. A third series (Tonkin 1:25k,
Sénégal) then needs a profile, not a new runner.

**Hard rule for the whole job: nothing about the results may change.** Both editions must reproduce their reference
runs (listed in `vma_place/references.json`). Phases A and C must be byte-identical. Phase B changes the wording of
reasons only, and is checked sheet by sheet.

**For the agent doing this:**
- Work in `~/Work/Projects/vma-indochine` (branch `tick-publish`). Commit after each phase. Do not push.
- Do not edit anything under `scripts/`. Do not fetch tiles, call Colab, or run OCR. Every stage is cached, so a full
  run of either edition takes seconds; if a stage starts recomputing (minutes, CPU busy), **stop and report**: it
  means a tracked input or code file changed.
- Run commands from the repo root with `PYTHONPATH=work/placement:scripts/indochine100k`.
- If any check below fails and the fix is not obvious within two tries, stop, leave the branch as it was at the last
  commit, and write what failed at the end of this file.

## The fixed stage order

Every series runs these stages in this order. A profile can switch a stage off; it cannot reorder them.

| # | Stage | 2nd edition (now in `route_561.py`) | 1st edition (now in `route_325.py`) |
|---|---|---|---|
| 1 | inputs | record the five cached inputs | record the six cached inputs |
| 2 | corners | `grid_trial_561.py`, `corners_all_561.py refine`, `corners_all_561.py trial` | `corner_model_test_325.py` (train venv) |
| 3 | witnesses | grid ruler, ticks, relief ×2, diagram boxes, diagram fit, margin cell3 | off |
| 4 | cell | off (the flagger does it) | `cell_325.py gpu` |
| 5 | typed | off | `km_type_score_325.py`, `km_type_odd_325.py score` |
| 6 | route | `flag7_561.py`, then routing from its `per_sheet` | `checks()` per sheet, then routing |
| 7 | place | `automatic_rerun_561.py` | (inside route: `place()`/`fit()`) |
| 8 | warnings | `warnings_561.run` (join, relief) | off |

## Phase A: one skeleton, stages declared in the profile (byte-identical)

1. **`vma_place/paths.py` (new):** `REPO`, `MAIN` (the main checkout, `Path.home()/"Work/Projects/vietnam-map-archive"`),
   `W = REPO/"work/indochine-100k"`, `MW = MAIN/"work/indochine-100k"`, and the three Python paths (train venv,
   local-vlm venv, `sys.executable`). Replace the copies in both runners, including the hard-coded
   `/Users/airm1/...` in `route_325.py`.
2. **Profile `stages` block:** add to each profile JSON a list of stage entries, one per `stage.script(...)` call now in
   the runner, in the same order, with the same arguments:
   `{"stage": "corners", "name": "grid-trial", "version": "grid-trial-561", "script": "scripts/indochine100k/grid_trial_561.py",
   "cwd": "MAIN", "outputs": ["W/grid-trial-561.json", "W/grid-trial-test-561.json"], "args": [], "python": null, "env": {}}`.
   Paths use the names from `paths.py` as prefixes (`REPO/`, `MAIN/`, `W/`, `MW/`). Also move the list of recorded
   inputs (`R.add_input` calls) into an `inputs` block: `[{"path": "W/...", "role": "..."}]`.
3. **`vma_place/pipeline.py` (new):** `run(root, profile)`:
   - make `Run(root)`, add the inputs from the profile;
   - for each entry in `stages`, resolve the path prefixes and call `stage.script(...)` exactly as the runner does now
     (same `roots` list per series: 2nd `[REPO, MAIN]`; 1st `[REPO, MAIN]` for model and cell, `[REPO]` for the typed
     scorers; put `roots` in the entry);
   - then call the series' decision function, named in the profile as `"route": "vma_place.route_561:route"` /
     `"vma_place.route_325:route"`. That function does only what comes after the last `stage.script` call today
     (2nd: read `flag7-561.json`, write `routing.json`, then warnings; 1st: load typed scores, `sheets()`, `checks()`,
     write `routing.json`) and records its outputs with the same component names and versions as now.
4. **Runners shrink:** `route_561.run` and `route_325.run` become one-line wrappers that call `pipeline.run` with
   their profile, so `vma-place run-561` and old code still work. Keep `gate()` and `blind()` where they are.
5. **Profile `runner`:** set both to `"vma_place.pipeline:run"`. `series.run` passes the profile to it.

**Check A (all must hold):**
- Run each edition into a fresh folder:
  `python3 -m vma_place.cli run --series indochine-100k-2nd work/placement/runs/indochine-100k/unify-a-2nd` and the same
  for `-1st`.
- `cmp` its `routing.json` (and `warnings.json` for the 2nd) with the reference run named in `references.json`.
  Byte-identical.
- In the new `manifest.json`, every stage shows cache `hit`; the list of stage names and versions equals the
  reference manifest's.
- `python3 -m vma_place.cli verify --all` passes both editions.
- Commit: "vma_place: one pipeline runner; stages declared in each profile (byte-identical)".

## Phase B: one vocabulary for reasons (same sheets, new wording)

Today the 2nd edition writes reasons such as `S7 …`, `S12 …`, `S10 …` and the 1st writes `S3`, `S10`, `S11b`, `S14`,
`S15 …`. Add one mapping, used by both decision functions when they write `routing.json`:

| Common stage | Signals |
|---|---|
| `catalogue size` | the 2nd edition's draft / odd catalogue size stop |
| `corner check` | S3 |
| `frame checks` | S6, S10, S11b, S14 |
| `cell checks` | S7, S12, S13, S15 |

- Each `to_person` entry becomes `{"stage": "<first stopping stage in the order above>", "signals": [<old strings, unchanged>]}`.
- `placed` entries gain `"how": "automatic" | "twin cell" | "typed cell" | "typed frame"` (the 1st edition's existing
  `cell` field decides it: "twin confirms" -> twin cell; the 2nd edition is always `automatic`). Keep the `cell` field.
- Update `route_561.gate` and `route_325.gate` to read the new shape (they only count keys and signals).
- Bump both route `VERSION`s (2nd `0.4.0`, 1st `0.4.0`; the 1st is already at `0.3.0` since run v0.11, the twin witness).

**Check B:**
- Run both editions into `unify-b-*`. For each edition, the set of placed names and the set of to-person names equal
  the reference run's exactly; every old signal string is still present under `signals`.
- Counts by stage must be: 2nd edition: corner check 1, frame checks 17, cell checks 15 (plus 12 drafts if the run
  records them); 1st edition: corner check 1, frame checks 17, cell checks 12. If not, stop and report.
- Gate verdicts unchanged (`pass` for both).
- Point `references.json` at the two `unify-b-*` runs; `verify --all` passes.
- Commit: "vma_place: one vocabulary for routing reasons (same sheets routed)".

## Phase C: tidy (byte-identical to phase B)

- `cli.py`: keep `run-561` as an alias for `run --series indochine-100k-2nd`.
- Remove dead code left in the two route modules after phase A (anything no longer called).
- Update `ARCHITECTURE.md` §3.1 and §6 (one runner done).
- Rerun both editions; `cmp` against the phase-B runs: byte-identical. `verify --all` passes.
- Commit: "vma_place: tidy after unifying runners".

## What this does not do

- It does not change any reader, check, cut-off or script, so no result changes and no test needs re-running.
- It does not make the 2nd edition use typing or the 1st edition use ticks; a profile only switches on what exists.
- Margin reads stay a saved input (Tuệ's open call).

## Report back

At the end, append to this file: the commits, the four `cmp` results, the `verify --all` output, and anything that
did not go to plan.

## Done (13 Dec 2026, Sonnet agent)

All three phases done; nothing pushed. Commits: A `b831913a`, B `7483aded`, C (see `git log`, "tidy after unifying runners").

**What changed**
- New: `vma_place/paths.py` (REPO, MAIN, W, MW, venv pythons, prefix resolver), `pipeline.py` (one runner, fixed stage
  order, out-of-order stage is an error), `reasons.py` (common stage names, `how`).
- Profiles: the `inputs`, `stages`, `runner` and `route` blocks sit in `profiles/pipeline/<series>.json`, merged into
  the profile by `series.load`. **Deviation from the plan:** not put into `profiles/<series>.json` itself, because the
  cached `typed-cells` stage reads that file; editing it would have forced a recompute and broken the reference
  manifests' input hashes. The profile's `runner` is now `vma_place.pipeline:run` (set in the side file; the old key in
  the main file is overridden, the file is untouched).
- `route_561.run` / `route_325.run` are wrappers; `route()` in each is the decision function. `vma-place run-561` is an
  alias for `run --series indochine-100k-2nd`. The hard-coded `/Users/airm1/...` path in `route_325.py` is gone.
- Route versions: 2nd `0.4.0` (was 0.3.0), 1st `0.4.0` (was 0.3.0). `to_person` entries are
  `{"stage", "signals"}`; placed entries carry `how`. `references.json` points at `unify-b-2nd` and `unify-b-1st`.
- Dead code removed in `route_561.py` (`_sh`, unused imports). `ARCHITECTURE.md` §3.1 and §6 updated.

**Runs** (under `runs/indochine-100k/`): `unify-a-{2nd,1st}`, `unify-b-{2nd,1st}`, `unify-c-{2nd,1st}`.

**Checks**
- A: `cmp` routing.json (both) and warnings.json (2nd) against `2026-12-13-stage-2nd-v5` / `-1st-v11twin`:
  byte-identical. All stages `hit` (2nd 12, 1st 4); stage names, order, versions and inputs equal the reference
  manifests. Outputs differ only by the run-folder path.
- B: placed and to-person name sets equal the references (2nd 314 / 33; 1st 188 / 30); every old signal kept under
  `signals`; counts by stage: 2nd corner check 1, frame checks 17, cell checks 15; 1st corner check 1, frame checks 17,
  cell checks 12. `how`: 2nd 314 automatic; 1st 150 automatic, 18 typed frame, 16 typed cell, 4 twin cell. Gates pass
  (route-561 pass; route-325 pass, 188 placed, 30 to person).
- C: routing.json and warnings.json byte-identical to phase B; all stages `hit`.
- `verify --all`: `indochine-100k-2nd | pass | ok`, `indochine-100k-1st | pass | ok` (after A, B and C).

**Notes**
- No 2nd-edition `catalogue size` stops appear in routing (drafts are refused upstream), so that stage has no count.
- Scripts under `scripts/` that read older run routing.json files (e.g. `harm_test_325.py`) still point at the old
  runs, which keep the old shape; untouched by rule.
