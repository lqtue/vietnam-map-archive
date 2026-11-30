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
| Edge by pair of peaks (MapEdge-style) vs current Tonkin detector | branch `tonkin-pair-rank` (af4c8494, local): `work/tonkin-1950/pair_rank.py`, `pair_score.py`, notes `pair-rank-notes.md`; scans fetched at 2900 px, not kept | Kill line held: identical to the old detector on all 10 hand-edited sheets (both 9 of 10 within 15 px; 5 of 6 unseen). No three-line band in these scans: one thin neatline 1.4–3.5 px wide; a 32 px bar sits 28–39 px outside it on 4 sheets, which the old test already skips. Settings rest on 2 bar sightings |
| Production audit | `node --env-file=.env scripts/geo_audit.mjs` | 2026-11-30: 1,594 maps, 97 fail, 130 warn (not broken down); 10 sheets under 4 control points, 2 image mismatches (PR #134) |
| Printed-tick census, 11 sheets, 150 m | `work/indochine-100k/printed-audit.json` (local output, untracked) via `indochine100k_georef.py audit` on branch `indochine-printed-audit` / `audit-main` | 9 fail, 2 pass, worst about 970 m. Small; 4 of 11 were calibration sheets; one calibration sheet failed against its written prediction |
| Local tick reader on hand-labelled crops | `scripts/indochine100k/tick_reader.py`, `work/indochine-100k/tick-labels.json` (branch `audit-main`, crops are not committed) | 24 of 27 right, 1 wrong, 2 empty; 3 false reads on 21 non-label crops. Tuned on the same crops: optimistic |
| Tick reader, four blind hand-labelled samples (Indochine 1:100k only) | branch `audit-main` (local, `108c948b`): `scripts/indochine100k/false_accept.py <tick-harvest dir> reads.json` (score, false-accept test), `score_sample.py`; labels `work/indochine-100k/tick-labels-sample60{,b,c,d}.json`; crops not committed, from `work/indochine-100k/tick-harvest/` | 2026-11-30, 207 labelled crops (11 cut-off skipped): 162 correct, 20 read but wrong, 25 empty; old reader 119 / 14 / 73. False accepts (a wrong read that passes against a neighbour tick ±0.2 / any other label value on the axis): 2 / 11 crops, old reader 2 / 6. 22 no-label crops, 0 accepted. Crops are random, not whole held-out sheets; one series, one typeface. Label #24 was corrected after review (was "no label"; the crop shows 114ᵍ) |
| Sheet-level tick coverage, replay of the harvest (lower bound) | `scripts/indochine100k/sheet_coverage.py <tick-harvest dir> reads.json` (`audit-main`, `5c565c21`) | 2026-11-30, 360 sheets, new reader on the old harvest crops: longitude pair on one side 239, latitude 87, both axes 87. Lower bound only: the harvest stopped at the first failed tick per pair and never tried latitude on 131 sheets where longitude failed, so ticks the new reader might read were never cropped. A fresh harvest needs tile fetches |
| Trained tick reader, smoke run on 652 old crops (Indochine 1:100k) | branch `audit-main` (local, `20cb51f5`): `scripts/indochine100k/train_tick_nn.py <out> <harvest dir>`; scorer `false_accept.py` with `READER=nn NN_WEIGHTS=...` (work/ocr/.venv-train); the smoke weights were in a scratch folder and are not kept | 2026-11-30, gate above: **fails**. On the 207 test crops: 95 correct, 106 read but wrong, 6 empty; false accepts neighbour 11 / other value 81; no-label crops accepted 7. With Tesseract as a required second reader (accept only when both pass): 82 correct, 0 false accepts of either kind, 0 no-label accepts, but coverage below Tesseract alone (162). 572 train crops (126 sheets), validation exact match 41% on 80 crops: far too little data, not a verdict on the method. Retrain on the all-tick harvest |
| Trained tick reader, full run (Indochine 1:100k), 2026-12-01 | `audit-main` (local, `c02dec9b`); trained on 2,731 crops, 150 sheets (old + all-tick harvest, hand-label sheets held out); weights `work/indochine-100k/tick-nn/weights.pt` and `calibration.json` (untracked); seed 20261201 | **Gate fails on one condition.** Lexicon scoring, tau 0.8 / floor -30 picked on validation (353 crops, 19 sheets: coverage 66%, 3 false-accept crops, 95% upper 2.2%). On the 207 test crops: 170 correct (baseline 162), neighbour false accepts 0 (limit 2), other-value 2 (limit 11), but 1 of 22 no-label crops accepted (limit 0): #85, read 115g40, accepted only against the pool value 115.4. Free-read NN: 177 correct, other-value 12, no-label 8, fails. With Tesseract as a required second reader: 141 correct (lexicon) or 144 (free read), 0 false accepts, 0 no-label accepts, fails on coverage. Not tuned on the test set; the floor ended at -30 (no guard) because validation has no no-label negatives |

## Not measured

- Interior accuracy of the 639 four-point sheets (needs the printed-tick audit on a random sample).
- A random-sample printed-tick result with an interval (the draw is seed 20261130, ids in a scratch file; run blocked, see below).
- The local tick reader on real audit crops end to end (4 of 5 test sheets returned nothing on the first tick).
- Seams for 561, 325, Tonkin 1:25k (mask corners are the control points, so the check cannot fail; needs border-crossing content).
- Any error rate with an interval for human marks, and seconds per item for placement.
- Whether L7014 is in Allmaps under another image URL; corner-level visuals for 561 and Tonkin 1:25k; drafts and unplaced sheets.

## Gates fixed before the run

**Trained tick reader (written 2026-11-30, before any training).** Test set: the 207 labelled crops on the 179 sheets with hand labels (`tick-labels-sample60{,b,c,d}.json`); train only on crops from the other 181 sheets. Baseline to beat, Tesseract reader `108c948b`: 162 correct, 20 read but wrong, 25 empty; other-value false-accept crops 11, neighbour 2; no-label crops accepted 0 of 22. **Kill:** correct accepts do not rise above 162, or other-value false accepts rise above 11, or neighbour false accepts rise above 2, or any no-label crop is accepted. Also reported: accuracy on test values never seen in training; the trained reader alone, with Tesseract as a veto, and Tesseract alone (a combination of two readers counts as one reader). Weights path and commit go in the ledger row when it runs.

**Trained reader, scoring and threshold (written 2026-11-30, before any calibration run).** The reader scores every legal label on the axis with the CTC forward pass (`tick_nn.read_lex`) and accepts the expected tick when P(expected | crop) among all legal labels is at least tau and log p(expected) is at least a floor (a guard for crops with no label). tau and the floor are chosen only on validation sheets (`calibrate_nn.py`): among grid points (8 tau values, 7 floors) whose observed false-accept rate on the validation crops is at most 1%, take the most coverage. Validation sheets are never the hand-labelled test sheets and never trained on. The 95% Clopper-Pearson upper bound is reported with it, because 56 grid points were tried. The kill line above applies unchanged to the 207 test crops. Ideas from the lit answers (`knowledge/lit/edge-read-lit-answers-2026-11-30.md`): constrained scoring (Strauß et al. 2016), threshold from a labelled calibration set (Geifman & El-Yaniv 2017; Learn-then-Test, Angelopoulos et al. 2021).

## Blocked or unfinished

- `work/tonkin-1950/score.py` reads the hand-edit corners in file order and reports 12,886 px for Hải Phòng; the order must be sorted first (`pair_score.py` does).
- A harvest that tries every interior tick on both axes (fetches tiles; do after 07:00 local with `VMA_TILES_R2=1`, ask first). Needed for a real sheet-level coverage number and for training crops.
- Gemini keys were exhausted on 2026-11-30; the printed-tick audit cannot finish a sample until they reset or the local reader is proven.
- PR #134 (guards) and PR #135 (seam tool) await review.
- The 11 re-recorded Tonkin 1950 version rows carry a `method_ref` at an unmerged commit and a local `derived_from`; rows are append-only.
- Undecided: store a seam result per sheet or as a pair record bound to both placements; the `map_pipeline_status` migration waits on that.
- About 1,000 sheets are not in Allmaps and 34 sit there on the source image. Pushing is permanent, so nothing is pushed until "verified in Allmaps" is a stored fact.
