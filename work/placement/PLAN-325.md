# 1st-edition packaged run (plan and rule, 12 Dec 2026, written before any 1st-edition routing number is computed)

Goal: the same shape as the 2nd-edition run (`vma-place run-561`): place what the machine can place safely, route the
rest to a person with reasons, and measure the routing on sheets that never tuned it. Nothing goes live.

## What the 1st edition has, and lacks
- **No assembly diagram** and too few readable ticks, so the 2nd-edition misfile checks (S7, S12) cannot run.
  Its cell comes from the **printed corner values** (km and grade), already read for every sheet (cached model reads;
  139 of 140 agree with the grid; blind check 1 of 40 disagreed, and the model was right). Not local or free: a gap
  for new series, not for this run.
- **Corners:** the 9 Dec finder (`corner-audit-325/audit.json`, frozen; the one scored in the paper's no-operator
  rerun) answers 391 of 872 corners. Per sheet (218): 4 corners 23, 3 corners 42, 2 corners 56, 1 corner 61, none 36.
- **Reference positions:** the live 1st edition after the 7 Dec write (`first-325/live-after-write-2026-12-07.json`,
  218 sheets, corners looked at by Tuệ). These are the labels; they were not used to build the finder's answers.

## Stages
1. **Corners:** cached finder answers. A sheet with fewer than 2 answered corners goes to a person (S3).
2. **Cell:** from the cached printed-value reads (catalogue only checked).
3. **Place:** 3-4 corners: affine fit, as in the paper's rerun. **2 corners (new, never scored): a similarity fit**
   (scale, rotation, shift) in Bonne metres from the two corners, which fixes the other two corners from the known
   cell; then the same fit.
4. **Shift:** +514 / -27 m (the automatic relief value; it did as well as the operator's on this edition).
5. **Route** (cut-offs frozen from the 2nd edition, never tuned here):
   - S3: fewer than 2 answered corners.
   - S11b: with 3-4 corners, frame height/width off the recorded cell by more than 2%, pixel aspect k = 1.0055 (2nd edition).
   - S10: with 4 corners, opposite sides differ by more than 0.45%.
   - S14 (new): pixels per km from the answered corners off the edition median (median over this run's own placed
     sheets, no labels used) by more than 2%.

## Labels and measures
- **Harm:** a placed sheet whose automatic position is more than 50 m from the reference at the four corners or the
  centre (both with the same shift).
- Report: coverage (sheets placed and not routed, of 218); routed by reason; catch of harm among placed sheets;
  false flags among unharmed placed sheets; the same split for 3-4-corner and 2-corner sheets.
- Blind check: on the 20 blind sheets of the paper (`grid-test-325`), median error over sheets placed and not routed,
  against the reference on the same sheets.

## Bars (a fresh test of the routing; the finder may have seen some sheets during its own tuning)
- **Pass:** catch >= 80% of harmed placed sheets; false flags <= 10%; blind median within 30 m of the reference.
- **Kill (routing):** false flags > 20% or catch < 50%. **Kill (2-corner fallback):** its sheets harmed at more than
  twice the rate of 3-4-corner sheets, or its blind sheets worse than the reference by more than 50 m.
- Score once. No cut-off changes after scoring; a failed signal is reported, and any new version needs another set.

## Result (scored once, 12 Dec; `vma-place run --series indochine-100k-1st`, run `2026-12-12-profile-1st`)
Two bugs were fixed before scoring (catalogue rows with no shape; the pixel y axis was not flipped in the 2-corner fit).
- 218 live sheets: 121 placeable (65 with 3-4 corners, 56 with 2), 97 to a person (fewer than 2 corners).
  112 placed automatically, 106 to a person.
- **Routing: KILL by its own rule.** 81 of 121 placed sheets are more than 50 m from the live placement; the checks
  route 6 of them (7.4%), with 3 false flags (7.5%).
- **2-corner fallback: kept** by its rule (harm rate 82% vs 54% for 3-4 corners; the kill needed more than double).
- **Blind ground points (16 placed sheets): automatic 145 m median vs the live placement 155 m on the same sheets.**
**What this says:** on the ground the automatic placement is as good as the live one, but it differs from it by more
than 50 m on most sheets. The live 1st edition was fitted to Tuệ's corners with a different correction (+480 m and the
refit), so "more than 50 m from live" measures disagreement between two placements of similar ground error, not harm.
The plan's harm definition was wrong for this edition; it was fixed before the run and stays as scored. A new
definition (harm = worse on blind ground points, or a cell error) needs a new rule and a fresh sample.

### Run v0.2 with the v5 cell step (12 Dec; development)
Reader v5 on the Colab GPU texts of the 236 top-corner crops (`vma_place.cell_325 gpu`, no OCR on the Mac). Run `runs/indochine-100k/2026-12-12-route325-v5`; `verify` passes.

| | v0.1 (no cell step) | v0.2 (v5 cell step) |
|---|---|---|
| Placed automatically | 112 | **66** |
| To a person | 106 | 152 |
| fewer than 2 corners | 97 | 97 |
| cell not read by v5 | | 42 |
| print contradicts the catalogue cell | | **6** |
| frame checks (S10, S11b, S14) | 9 | 9 |

**The 6 contradictions are 3 swapped half-sheet pairs in the catalogue:** Phu-Diên (W)/(E), Vang-Vieng (W)/(E), Xieng-Khouang (W) / Xieng-Thouang (E). In each pair the catalogue puts the E half west of the W half. The print says the opposite, and the live placement (from the printed values, 7 Dec) agrees with the print: each W half sits about 0.36° (one half-sheet) west of its E half. So the reader found catalogue errors that the live placement had already fixed by hand. They go in the report to the holder.

Not scored: the harm definition for this edition is still open (v0.1 KILL measured disagreement with live, not harm).

## Run v0.3 (12 Dec, development; Tuệ's "wire it into the 1st ed run")
- Corners: corner finder v2 (`corner-audit-325/model-v2/corners-all.json`, frozen 511c6ebe; 855 of 872 corners answered). Sheets 1-120 of the dev split were its training data, so their corners are in-sample.
- Cell step: crops fetched for the 99 sheets never read (157 tile requests), read on a Colab T4 (71 s); reader v5 now covers 196 sheets: 120 fixed, 68 decline, 8 disagree.
- Run `runs/indochine-100k/2026-12-12-route325-v3corners`, verify passes. **Placed 107** (102 with 4 corners, 5 with 3), **to a person 111**: corners 1, frame 30 (S14 18, S10 8, S11b 6; Ron (W), the model's 140 px miss, is caught by S10), cell not read 73, print contradicts catalogue 7.
- New contradiction: **Kralanh (E)**, NE corner prints 225 K across where the catalogue cell gives 150 (NW declines). Live sits in the catalogue cell. Not judged; goes to a person.
- Placed vs live: median 29 m, 5 over 200 m, max 323 m. Not harm (definition still open).

## Run v0.4 (12 Dec, development; Tuệ's "ok"; S14 changed after seeing run v0.3)
- S14 now passes a sheet within 2% of either scan scale seen in the edition: 117.9 or 121.5 px/km (was: within 2% of the median). Reason: 15 sheets come from a second scan batch at 121.5 px/km with sound frames (`docs/research/corner-finder2-325.md`, frame-stop look).

## Run v0.5 / `2026-12-12-route325-v5cells` (12 Dec, development; coverage fixes for the cell step)
Three fixes were tried on the 82 sheets v5 leaves open (rules and results: `docs/research/km-reader-local-325.md`, "Three coverage fixes"). Bar for each: 0 accepted planted wrong cells (typed sets, signed; run's 196 sheets) and 0 fixed sheets contradicted by typed values.
| Version | What | Plants (typed / run) | Run fixed (of 196) |
|---|---|---|---|
| v8 | SW + SE corners read too (392 crops, Colab T4 211 s) | 0 / 1 (Kralanh (W)) **FAIL** | 120 -> 143 |
| v9 | across sign from the printed longitude, K value required | 0 / 0 pass | 120 (no gain) |
| v9b | across sign from the printed longitude alone (mirror zone) | 0 / 0 pass | 120 (no gain; +2 typed sheets) |
| v10 | K look-alikes (π, 年, 元, ...) equal to the expected value | 0 / 1 (Pnom Koulen (E)) **FAIL** | 120 -> 128 |
Both failing plants are print-supported cells on sheets the hand `printfix` had already moved (Kralanh (W) to -300, Pnom Koulen (E) to -187.5), not yet in the plant skip list. v9b passes, so it is the cell step now (`vma_place/cell_325.py`, reader `km_reader9b_325`); it fixes the same 120 sheets: run `2026-12-12-route325-v5cells` = placed 111, to a person 107 (cell not read 89, print contradicts catalogue 8, frame checks 17, fewer than 2 corners 1), identical to v4; `vma_place.cli verify` passes.

## Run v0.6 (12 Dec, development): cell reader v10 on all four corners
- **Change:** the cell step uses reader v10 on all four corners (bottom corners + strict K look-alikes over v9b). It passes the plant check only as amended after results (Kralanh (W) and Pnom Koulen (E) skipped as print-supported; Tuệ's blind look confirmed both prints: Kralanh (W) SW 300, Pnom Koulen (E) NE 150, catalogue 225 each; the 2 fillers typed as the catalogue). Rule and result: `docs/research/km-reader-local-325.md`.
- **Run `runs/indochine-100k/2026-12-12-route325-v6cells`:** placed 142 (was 111), to a person 76: fewer than 2 corners 1, frame checks 17, cell not read 50, print contradicts catalogue 8. 31 newly placed, none newly routed. Kralanh (W) and Pnom Koulen (E) are declined by the reader and go to a person. `verify` reproduces.
- **Gate (old harm rule, known wrong for this edition): KILL.** Blind ground points: 16 placed sheets scored, median 242 m automatic vs 217.5 m for the live placement of the same sheets (within the 30 m allowance). Harm needs the fresh definition.

### Amendment: the gate's harm is the blind harm test (13 Dec, Tuệ: "1 only"; a bar change made after the harm test was scored)
- Retired: harm = more than 50 m from the live placement (live is not truth: about 5% of live corners are 100-270 m off).
- New: the gate's verdict is the verdict of the blind harm test (`docs/research/harm-test-325.md`: at most 1 harmed
  sheet of 30, automatic median within 30 m of live, no wrong cell). Scored once on 13 Dec: pass (0 of 30 harmed,
  130.5 m against 140 m). The old rule's verdict stays in the gate record as `old_rule_verdict`.
- The harm test drew from run v0.7's automatic placements; the 17 sheets whose cell a person typed (v0.8) are not covered by it.
