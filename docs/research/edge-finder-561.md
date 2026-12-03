# Series 561: how far off is the edge finder? (written before any click)

Committed with the draw. Nothing below changes after this commit.

**Question.** The series-561 placement takes its four frame corners from the edge finder (`indochine100k_georef.py`
`detect()`), then gives them the catalogue's grades. The preprint says "errors in finding the tick are not measured
here" (§9). How far is a detected corner from the true corner, in pixels and in metres?

**Why it matters.** A corner in the wrong place moves the sheet as much as a wrong read. The tick crops are also cut from
the detected frame.

## Witness

Tuệ clicks the four corners on 20 placed sheets, blind to the detection. The target is the corner of the thin inner frame
line, the line the tick marks stand on, not the thick outer border. Claude checked on one sheet outside the draw
(00270fcf, NW and SE) that this is the line `detect()` follows.

## Draw (`corner_clicks_561.py draw`, seed 20261203)

- **Pool: 207 sheets.** Placed (corners stored, empty verdict). Left out:
  - sheets ever reviewed by eye against the detection (`source_review`, `printed_quad_review`, `boundary_verified`);
  - both halves of Phu Diên Châu, Ban Khana and Kralanh (misplaced or suspect, `tick-sheet-gate.md`).
- **Drawn: 20 sheets, 4 corners each, plus 10 repeats.** That makes 90 windows, shuffled.
- **Each window is 480 px of the full scan.** Its centre is moved off the detected corner by up to 140 px on each axis,
  then clamped inside the scan. The corner lands 100–380 px from the window's edges.
- **Frozen.** The draw file (`corner-clicks-561-draw.json`) holds only the windows. The detections are read from the
  sheet JSONs at score time, and their sha256s are frozen in the draw file.
  - `corner_clicks_561.py` `0375cbf4…`
  - the draw file `beb84704…`
- **Fetch:** tiles.maparchive.vn only.

## Page

The page shows one window at 2× with the corner's name (NW, NE, SE, SW), and nothing else: no sheet, no window origin,
no detection. Tuệ clicks; Enter saves; `u` means the corner can't be found.

## Scoring, once (`corner_clicks_561.py score`)

- **Error per corner:** click minus detection, in px. In metres, each axis is multiplied by the sheet's `m_per_px`
  (about 8.5 m per px).
- **Reported:** median, p90 and max over the 80 first clicks; the worst sheet; unfound corners.
- **Click noise:** the distance between the two clicks on the 10 repeated corners.

## Rule

- **Pass, the finder is published as it is:** p90 ≤ 6 px (about 50 m), and no corner over 12 px (about 100 m).
- **Fail:** the edge finder is fixed before any placement claim. The reading paper can still report the measured error.
- **No result:** more than 5 of 80 corners unfound, or a click noise median over 3 px. The clicks are then too loose to
  judge the finder.

## Prediction, written first

Median 1–2 px (about 10–20 m), p90 under 5 px; one or two sheets may have a corner well off, because some sheets hold
only on gates with a relaxed rim. Verdict: likely pass.

## What this does not measure

- **Where the corner sits on the earth.** That comes from the catalogue grades and the calibration, and it is checked
  against OSM in the next step.
- **The edge finder on series 325.**
