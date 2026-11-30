# Placement pipeline: measured, not measured, blocked

Started 2026-11-30. One list for the georef pipeline paper to start from. A number counts only when
the **Rerun** column names a file in this repo that produces it. "Scratch" means the run was made
in a session scratchpad and is not yet reproducible from the repo: do not cite it until it is.

## Measured

| Number | Rerun | Status |
|---|---|---|
| Tonkin 1950: 11 sheets, public mask vs printed edge | `work/tonkin-1950/masks.json` (machine edge) and `annotations-live/` (hand edits); public masks were the old `annotations/` files | Old public masks: worst corner 71–323 px (about 0.3–1.8 km at about 5.7 m/px), mean 49–192 px. Hand edits: 5–19 px. Republished 2026-11-30. Comparison script is scratch |
| Tonkin 1950: machine edge vs hand edits | `work/tonkin-1950/score.py` | 9 of 10 within 15 px; 4 of the 10 were tuned on, 6 unseen |
| Tonkin 1950 seams (hand-edited masks) | `python3 scripts/series/seams.py work/tonkin-1950/annotations-live work/tonkin-1950/lattice.json` (PR #135) | Gaps 0–560 m, one 1.7 km (Bùi Chu / Vĩnh Bắc Việt) |
| Four-point sheets: mask vertices equal the control points | scratch | 639 of 639 (337 series 325, 159 series 561, 143 Tonkin 1:25k). A seam from mask corners reads 0 m by construction on these |
| Tonkin 1:25k: neighbours share ground corners | scratch | 572 control points, 205 distinct ground points, 165 shared |
| Production audit | `node --env-file=.env scripts/geo_audit.mjs` | 2026-11-30: 1,594 maps, 97 fail, 130 warn (not broken down); 10 sheets under 4 control points, 2 image mismatches (PR #134) |
| Printed-tick census, 11 sheets, 150 m | `work/indochine-100k/printed-audit.json` (local output, untracked) via `indochine100k_georef.py audit` on branch `indochine-printed-audit` / `audit-main` | 9 fail, 2 pass, worst about 970 m. Small; 4 of 11 were calibration sheets; one calibration sheet failed against its written prediction |
| Local tick reader on hand-labelled crops | `scripts/indochine100k/tick_reader.py`, `work/indochine-100k/tick-labels.json` (branch `audit-main`, crops are not committed) | 24 of 27 right, 1 wrong, 2 empty; 3 false reads on 21 non-label crops. Tuned on the same crops: optimistic |

## Not measured

- Interior accuracy of the 639 four-point sheets (needs the printed-tick audit on a random sample).
- A random-sample printed-tick result with an interval (the draw is seed 20261130, ids in a scratch file; run blocked, see below).
- The local tick reader on real audit crops end to end (4 of 5 test sheets returned nothing on the first tick).
- Edge ranking by pair of peaks against the current Tonkin detector (agent run on branch `tonkin-pair-rank`, not reported yet).
- Seams for 561, 325, Tonkin 1:25k (mask corners are the control points, so the check cannot fail; needs border-crossing content).
- Any error rate with an interval for human marks, and seconds per item for placement.
- Whether L7014 is in Allmaps under another image URL; corner-level visuals for 561 and Tonkin 1:25k; drafts and unplaced sheets.

## Blocked or unfinished

- Gemini keys were exhausted on 2026-11-30; the printed-tick audit cannot finish a sample until they reset or the local reader is proven.
- PR #134 (guards) and PR #135 (seam tool) await review.
- The 11 re-recorded Tonkin 1950 version rows carry a `method_ref` at an unmerged commit and a local `derived_from`; rows are append-only.
- Undecided: store a seam result per sheet or as a pair record bound to both placements; the `map_pipeline_status` migration waits on that.
- About 1,000 sheets are not in Allmaps and 34 sit there on the source image. Pushing is permanent, so nothing is pushed until "verified in Allmaps" is a stored fact.
