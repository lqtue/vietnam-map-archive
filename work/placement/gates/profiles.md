# One package, one profile per series (rule, 12 Dec 2026, written before the refactor is run)

`vma_place` holds the shared code (stages, checks, run record, gates, verify). Each series has a profile in
`vma_place/profiles/<series>.json`: its grid, projection and false origin, which readers apply, the frozen cut-offs
of each check (with the commit that froze them), the runner and its gate, and its status (tested / development).

**Gate for the refactor:** the 2nd edition run from its profile writes a `routing.json` and `warnings.json` whose
content equals the run made before the refactor (`runs/indochine-100k/2026-12-12-route561`), and `verify` passes.
Any difference fails the refactor; it is fixed before anything else is added.

**1st edition profile:** the runner follows `PLAN-325.md` (rule committed 0469b709) with its frozen cut-offs. Its
cell step still uses the printed-value reads made by Claude; the local reader replaces it only after a reader version
passes its fresh blind test. Its first run is scored once against `PLAN-325.md`'s bars.
