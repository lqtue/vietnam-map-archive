# The 1st-edition worker, frozen, tested on the 2nd edition (rule, 13 Dec 2026, written before the worker runs on any 2nd-edition sheet)

Tuệ, 13 Dec: "ok build the combined worker and test it". Why: every 1st-edition sheet was used to build or tune the
worker, so its 1st-edition results are development evidence. The 2nd edition has labels the worker never saw, made
3-8 Dec before any of its parts existed: blind corner clicks, cells checked by printed ticks and misfile checks, and
blind ground points. Running the frozen worker on them is a held-out test of the method.

## The worker (frozen; nothing changes after this commit)
- Corners: corner finder v2, `corner-audit-325/model-v2/model.pt` (sha256 4eb1496b8ea58627...),
  `corner_model_325.predict` on a 600 px full-resolution window, flipped per corner as in `corner_model_test_325.py`;
  answers when the 4 cuts agree within 3 px.
- Corner values: OCR settings `corner-km-v1` (`vma_place/ocr.py`), crops cut with the cell step's boxes
  (top: NW (-280,-180,800,260), NE (-520,-180,800,280); bottom: SW (-300,-100,840,300), SE (-540,-100,840,300)),
  read at half size; reader v11 (`km_reader11_325.sheet`) with the sibling half.
- Frame checks with the 1st-edition cut-offs (`profiles/indochine-100k-1st.json` checks): S3 at least 2 corners,
  S10 opposite sides 0.45%, S11b shape vs record 2.0% (pixel aspect 1.0055), S14 scale within 2% of 117.9 or 121.5 px/km.
- Placement: answered corners (3-4: affine; 2: similarity) to the cell's frame in Bonne metres, plus a shift.

## What the 2nd edition supplies (facts of the series, fixed now, not tuned)
- Convention: the 2nd edition prints all values from the false origin (across = 700 + x, up = 1000 + y, km), as its
  grid trial records them (`rect_km`). Expected values per corner come from the catalogue cell in that convention.
- Catalogue cell: `grid-trial-561-hand.4f8a9adeaf0d.json` `rect_km`, except the 7 misfiled sheets, which take their
  "stored record" cell from `grid-faults-561.json` (Ban Khana (W), Kralanh (W), Kralanh (E), Khong (W), Banteai Srei (W),
  Banteai Srei (E), Plei Ku (E) filed as Ya Li (E)). Truth cell: `rect_km` for all.
- Shift: the 2nd edition's own 514 m E, 27 m S (relief, fixed 3 Dec); the live 2nd edition uses the same, so the
  comparison is matched.
- Format look before this rule: four 2nd-edition corner crops viewed to see the label style (not scored).

## Test sets and bars (each scored once)
**T1 corners.** The 40 sheets of the two blind corner-click rounds (`corner-clicks-561{,-r2}`), first-pass clicks only
(155 corners clicked). Window centred on the click window's centre (itself placed up to 140 px off the old detector's
corner by a seeded jitter), so no live or clicked position enters. Error = distance to the blind click.
Bars as the 1st-edition rule: answered >= 80%; answers more than 12 px from the click <= 2% of answered (one-sided 95%
bound reported); median <= 4 px.

**T2 cells.** Sheets: the 40 above, the 30 sheets of the 2nd-edition blind test (`blind-561/draw.json`) and the 7
misfiled sheets. Corner-value crops at the worker's corners (unanswered corners predicted from the answered ones; a
sheet with fewer than 2 corners is not read). Bars: (a) none of the 7 misfiled sheets "fixed" at its catalogue cell;
(b) planted cells: the 12 shifts of `km_plant10_325.SHIFTS` on every read sheet, plus the W/E swap on every pair:
0 accepted. Reported: sheets fixed at their true cell (coverage), declines, disagreements.

**T3 ground.** The 30 blind-test sheets, scored where the worker places the sheet (all checks pass, cell fixed) and the
sheet has at least 2 blind points. Harm: worker error minus live error over 50 m, or worker error over 5 km. Pass: at
most 1 harmed sheet and median(worker) - median(live) <= 30 m; Kill: 4 or more harmed or any wrong cell; else FAIL.
Reported: how many of the 30 the worker places (coverage), paired median difference.

**Overall:** the worker transfers if T1, T2 and T3 all pass. Any failure is reported as such; no retuning on the 2nd
edition. Fetch: about 290 tile requests plus 68 info.json, tile host only. OCR on Colab (approved for reader work).

## Result (13 Dec, scored once; `work/indochine-100k/transfer-561/result.json`)

**Does not transfer.** The 1st-edition worker, frozen, run once on the 2nd edition.

| Test | Result | Bar | Verdict |
|---|---|---|---|
| T1 corners (155 clicked) | 108 answered (70%); 19 more than 12 px off (bound 24.7%); median 2.7 px, p90 17.6, max 259 | ≥80%; ≤2%; ≤4 px | **FAIL** |
| T2 cells (73 sheets) | 11 fixed, 51 declined, 3 disagree, 8 not read; 0 of 720 plants accepted; 0 of 7 misfiled fixed at the catalogue cell | 0 plants; 0 misfiled | pass, but fixes only 15% |
| T3 ground | 1 sheet placed and scorable (of 23); worker 313 m vs live 321 m | ≤1 harmed, ≤30 m | pass on n = 1 (no evidence) |

Notes, not changes to the rule:
- Porting fix before scoring: the 2-corner fit did not flip y (code error, not a setting).
- Windows clamped to the image; non-T1 sheets centred on the stored corner with seeded ±140 px jitter.
- OCR on Colab T4 (first try cut off when the session ended; rerun, same settings).

What it shows:
- **The corner finder does not carry over.** Median is fine (2.7 px) but 18% of answers are more than 12 px off. The 2nd-edition frame corner looks different (other line weights, km ticks at the corner).
- **The cell reader stays safe but rarely fires.** It never accepted a wrong cell, but read a "NNN K" label on only 50 of 260 crops: 2nd-edition corners print false-origin values such as "112970" without a K.
- So the 1st-edition worker's safety (abstain, plants) transfers; its coverage does not. Each series needs its own corner model and label parser, tested fresh.
