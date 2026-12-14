# One corpus: both Indochina 1:100,000 editions in one run (14 Dec 2026)

**Command.** `PYTHONPATH=work/placement:scripts/indochine100k python3 -m vma_place.cli run --corpus indochine-100k <dir>`
(from the vma-indochine root). Profile: `vma_place/profiles/corpus/indochine-100k.json`; runner: `vma_place/corpus.py`.
`vma-place verify --all` reruns both series and the corpus and compares them byte for byte with the references.

## Order (the 1st edition needs the 2nd edition's placed sheets for its twin)

| # | Step | Kind | What it writes |
|---|---|---|---|
| 1 | 2nd edition (`indochine-100k-2nd`) | series | scout (margin reads, scout cards) -> corners -> witnesses -> route -> place |
| 2 | `scans-1st` | corpus stage | 1st-edition scans at 1/8 size for the twin (fetches only missing ones, tile host) |
| 3 | `scans-2nd` | corpus stage | 2nd-edition scans at 1/16 size for the mosaic (same) |
| 4 | `twin-links` | corpus stage | `twins-325-561.json`: each 1st-edition sheet's twin by frame overlap, name agreement |
| 5 | `twin-fit-1st` | corpus stage | `twin-check-325.json`: each 1st-edition sheet scored on its cell and 8 neighbours against the 2nd-edition mosaic |
| 6 | 1st edition (`indochine-100k-1st`) | series | corners -> cell (print, twin with the score floor) -> typed -> route |
| 7 | `twin-fit-2nd` | corpus stage | `twin-check-561.json`: the reverse check (diagnostic; not used in decisions) |
| 8 | corpus record | record | `corpus-sheets.json`: one row per sheet of both editions: outcome, how placed or why stopped, twin, twin verdict |

**Reference:** `runs/indochine-100k/2026-12-14-corpus-b` (route-561 0.5.0, route-325 0.6.0). 2nd edition 311 placed, 37 to a
person, 12 drafts; 1st edition 150 automatic, 15 twin cell, 5 typed cell, 18 typed frame, 30 to a person. Both gates pass.
The 2nd edition's routing equals `2026-12-14-ref-2nd` byte for byte; the 1st edition's equals `2026-12-14-twin-floor-1st`.
Against the previous 1st-edition reference (`frame-own-1st`) one gate row changed: Ron (W) now has a twin-confirmed
cell and so a frame; the frame check (S10) still stops it.

**Packaged 14 Dec without changing any result:** the scout pass of the 2nd edition (margin reads were a saved input; the
rerun writes the same bytes), the twin links (new script `scripts/indochine100k/twins_link.py`, reproduces the saved file
byte for byte), both scan fetches, both twin fits.

## Still loose (each changes results, so each needs its own check)
1. **Twin fit around the operator's frame.** `twin_check_325.py` scores candidates around `rect_live`; the run converts
   back to its own frame. Fit around the run's own frame instead.
2. **Twin mosaic from old files.** The 2nd-edition mosaic comes from the refined trial and `flag7-561.json` keyed by
   name (the two "Phnom Penh (W)" collide) plus a hand list of misfiles; it should come from the 2nd edition's run in the
   same corpus run, by sheet id. The reverse fit reads the 1st-edition run v0.10.
3. **Scan fetches have no outputs.** The fetch stages rerun only when their code changes; the fits trace the scans
   they read, so a changed scan still reruns the fit.
4. **No scout pass on the 1st edition.** Its margins print no number or diagram the readers can use; a scout there would
   record lineage only, for the cards.
5. **Corpus record by name.** Rows join the twin file by name; move to sheet ids with item 2.

## Triage: the scout and the twin sort every sheet before the parts run (design, 14 Dec)

Today each edition has its own fixed chain. In one corpus the sheet, not the edition, should decide which parts run.
A triage card per sheet (both editions) records what the sheet is and which parts apply:

| Field | Values | From |
|---|---|---|
| style | `ticks` (frame km ticks, values without K) / `k-labels` (km labels with K at the outer corners) / `unknown` | scout: what the margin and frame print (today: the catalogue series, a stand-in) |
| shape | `half W` / `half E` / `whole` / `odd size` / `no catalogue cell` / `draft` | catalogue record size, scout (half, provisional edition), corner frame shape |
| own-print witnesses | ticks, diagram number, K labels, none | scout and readers |
| twin | `same cell, placed` / `same cell, not placed` / `partial` / `none`; verdict confirm / contradict / silent | twin links + twin fit |
| lineage | survey kind, scale, years, missions | scout card |
| parts | corner finder (refined / U-Net), cell rule (trust unless contradicted / must be confirmed), typing page (cell / frame), straight to a person | rule table below |

**Rule table (v1 = what the two chains do now, written as rules on the card):**
1. `draft` -> a person (2nd edition's 12 drafts).
2. style `ticks` -> refined corner finder, witnesses (ticks, ruler, diagram, misfile checks), cell rule "trust unless
   contradicted".
3. style `k-labels` -> U-Net corner finder, corner-value reader, cell rule "must be confirmed" (print or twin with a
   placed twin above the floor).
4. shape `no catalogue cell` or `odd size` -> typing page for the frame (1st edition) / a person (2nd edition).
5. Cell not confirmed and twin silent -> typing page for the cell.

**v1 built 14 Dec (`vma_place/triage.py`, written by every corpus run as `triage-cards.json` + `triage-check.json`).**
566 cards (348 2nd edition, 218 1st). The 1st edition's typing decisions reproduce the run exactly: 11 sheets rest on
the cell page, 23 on the frame page, 1 goes to a person before typing (Haut-Donnaï: corner check first), 0 mismatches.
16 sheets were typed before the twin existed and the twin now decides them (typing kept as a second witness).
The 2nd edition's cards are descriptive in v1 (one chain for all; 124 provisional editions, 82 twin-confirmed,
10 with neither a printed nor a diagram number); style still comes from the catalogue series, not the scout.

**Check for v1:** the cards' parts must reproduce today's corpus run exactly (same parts per sheet, same outcome).
Only then may a rule change, one at a time, each with its own test. Candidates already in view: a `k-labels` sheet
whose placed twin confirms its cell above the floor could use the "trust" rule; a `ticks` sheet stopped only on S12
whose twin confirms could be cleared (needs the harm check in `cell-rule-corpus.md`); scouting the 1st edition's
margins would replace the catalogue series as the style source.
