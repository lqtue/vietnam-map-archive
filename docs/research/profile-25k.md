# 1:25,000 Tonkin as the third style: the frozen 1st-edition parts on a new series (rule)

Written 13 Dec 2026, before any part was run on a 1:25k sheet in this test (Tuệ: "lets do the 1:25k as it may share
more style"). Results go under "Results" below.

## Why this series

The 1:25,000 half-sheets come from the same service and survey as the 1:100,000 1st edition: grades of Paris printed
at the frame corners (e.g. "114G,40"), the same origin, and the 1st edition's shift carries to them (blind test,
8 Dec: median 77 m with the shift, 534 m without; `blind-test-25k.md`). No 1:25k sheet was used to build or tune any
1st-edition part, so its labels are a fresh test of those parts.

## What runs, frozen (no setting changed for this series)

1. **Corners: 1st-edition finder v2** (U-Net, model sha256 4eb1496b8ea58627; `corner_model_325.predict`, 4 cuts at
   ±25 px, answers when the spread is <= 3 px). Input: the cached 480 px windows of the 8 Dec test
   (`work/indochine-25k/corner-windows.json`, placed from the scan's own size, not from any placement), centre = window
   centre, flipped per corner as for the 1st edition.
2. **Values: corner-km-v1 OCR** (the frozen PaddleOCR settings) on the same windows, then a **grade parser** frozen
   now: a token matching `NNN G [,.] dd` (optionally `'5`) gives grades; longitude labels lie in 100-120 G, latitude
   labels in 15-30 G. A corner answers when it reads one value of each kind.
3. **Value checks** (frozen now, from the series' own design, not tuned): the four corners agree pairwise (west pair
   same longitude, north pair same latitude, ...); width = 0.100 G and height = 0.125 G within 0.001 G; west
   longitude a multiple of 0.05 G and south latitude a multiple of 0.125 G. A sheet whose values fail goes to a person.
4. **Frame checks: the 1st edition's cut-offs** (S3 at least 2 corners; S10 opposite sides within 0.45%; S11b shape
   within 2% of 0.100 x 0.125 G at the sheet's latitude, pixel aspect 1.0055; S14 scale within 2% of the run's median).
5. **Place:** corners to the grade box, grades of Paris to degrees (Paris 2.3372291667° E, 0.9° per grade), then the
   1st edition's shift, exactly as placement B of the 8 Dec test (`scripts/indochine25k/blind_25k.py place`).

## Truth (all existing, none made for this test)

- **Corners:** the 64 corners of the 16 sheets checked on 8 Dec (`frames-checked.json`: 19 clicked by Tuệ, 45
  proposals Tuệ said yes to, 5 of 5 planted crosshairs caught).
- **Values:** the 16 cards' `values_grades` (read by Claude on 8 Dec, checked by frame shape; the blind test then
  passed on them). They are a reference, not a blind typed set; a disagreement is looked at, not assumed wrong.
- **Ground:** Tuệ's blind points on the 10 scored sheets (`points.json`).

## Bars

- **T1 corners:** answered >= 80% of the 64; answers more than 12 px off (about 50 m at 4.25 m/px) <= 2%, with the
  bound reported; median <= 4 px. Pass needs all three.
- **T2 values:** 0 wrong values accepted (a value accepted that differs from the card); answered sheets reported.
- **T3 ground:** on the scored sheets the automatic chain places, worker minus placement B (clicked corners) per sheet
  median; harm = more than 50 m worse. Pass: 0 harmed and median difference <= 30 m. With at most 10 sheets this is
  weak evidence and is reported as such.
- **Overall:** the parts transfer to the 1:25k if T1, T2 and T3 pass. If T1 fails, T2 and T3 are run on the checked
  corners instead and reported apart (the reader and the frame checks can transfer without the finder).

## Cost

Local CPU for the finder (64 windows); the OCR on Colab (64 crops, one T4 session, stopped after) or, if Colab fails,
ask before the Mac CPU run. No tile requests: the windows are cached.

## Not in this test

The other 127 sheets: if the test passes, a run on them is the next step (about 2,500 tile requests for windows, so
it needs a yes) and only then a placement proposal for the site (another yes).

## Results

(none yet)

### T1 corners (13 Dec, scored once; `work/indochine-25k/profile/t1.json`): **FAIL**

40 of 64 corners answered (62.5%); 34 of the 40 more than 12 px off; median 118 px. Not a code fault: the finder marks
the corner of the thick outer border line, while the 1:25k map corner is the inner neatline, about 83 px (350 m) in on
each axis (checked on Viet Tri (W)). The 1:100k 1st-edition corner has no such wide border. So the finder does not
transfer to this frame style. Per the rule, T2 and T3 run on the checked corners next.
