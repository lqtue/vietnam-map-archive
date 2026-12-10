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

## Result (2026-12-03, scored once)

Tuệ clicked 88 of 90 windows and marked 2 unfound. `corner_clicks_561.py score` gives `corner-clicks-561-score.json`.

| | px | m |
|---|---|---|
| Median, 78 corners | 3.6 | 31 |
| p90 | 8.0 | 68 |
| Max | 31.2 | 268 |
| Click noise, 10 repeats (median / max) | 0.9 / 2.5 | |

**Verdict: fail.** p90 is 8.0 px against a limit of 6, and one corner is 31 px off against 12. Click noise is small, and
only 2 corners are unfound, so this is a result, not a no-result.

**Why, looked at after scoring (exploratory):**
- **One sheet carries the worst error: 559ba082, detector v39.** Its frame has an extra kilometre band (`1500ᴷ`,
  `887ᴷ,5`) between the thick border and the map. Checked by eye on window 24:
  - Tuệ's click sits on the map's own corner;
  - the detection sits about 30 px away, inside the band.

  This is a detector fault. Two of its windows were too ambiguous to click (`u`), and two are 29–31 px off. On that
  sheet the placement is off by about 250 m.
- **Without that sheet the rule still fails:** 76 corners, median 3.6 px (31 m), p90 7.6 px (64 m), max 9.9 px (85 m);
  18 corners over 6 px.
- **The error is spread, not one-sided.** Median inward offsets are −0.05 px (x) and −1.8 px (y), so there is no single
  bias to subtract.

**So what.** The reading paper can report the edge finder as measured: median about 30 m, p90 about 65 m, one sheet about
250 m off. It can't claim the finder is good to 50 m. Before any placement claim:
- fix the finder on sheets with a kilometre band;
- then measure again, on fresh sheets.

## Round 2: a fixed finder, measured again on fresh sheets (written before the fix is built)

**Development set.** The 20 round-1 sheets and Tuệ's clicks on them. The fix is built and tuned only there.

**Fix to try** (`refine_corner`, new code; the detector itself is not changed):
- **Choose the right line.** Near each detected corner, the true inner frame line is the one that borders the map's
  colour. Margin bands, such as the kilometre band on 559ba082, are plain paper.
- **Find its centre.** Locate the line's centre locally from the ink profile on both sides of the corner, and intersect
  the two. This targets the 2 px inward bias on the top and bottom edges, and the twist along each side.

**Test set.** `CORNER_ROUND=2 corner_clicks_561.py draw`, seed 20261206, from the 187 eligible sheets that remain (the
round-1 sheets are left out): 20 sheets, 90 windows (10 repeats), centred off the stored corner as in round 1. Tile and
info.json reads go to tiles.maparchive.vn only.
- `corner_clicks_561.py` `5e08c365…`
- the round-2 draw `68c5fe6f…`

**Order:**
1. The fix is built and frozen first. Its corners for the 20 test sheets are written to `corner-refined-561.json`, and
   that file and the code's sha256 are committed.
2. **Only then** does Tuệ click the round-2 windows.
3. The score runs once and reports both the stored corners and the refined ones, against the same clicks.

**Rule (the same as round 1):** the refined finder passes when p90 ≤ 6 px and no corner is over 12 px, with fewer than 6
unfound and click noise below 3 px. The stored corners on the same windows are reported beside it. MapEdge (the October
config, private) is also scored on these clicks if it is run and committed before the clicks; otherwise it is left out.

**Prediction, written first:** refined p90 4–6 px; stored p90 about 8 px, as in round 1. Verdict: about even odds.

### Round 2: the fix, frozen (2026-12-03, before any round-2 click)

`refine_corner_561.py` `a4ac196e…`; its corners for the 20 test sheets are in `corner-refined-561.json` `fe579497…`.

**What it does, per corner:** reads a 600 px window around the stored corner. Candidate lines are the strong peaks (at
least half the strongest) in a darkness profile taken inward of the corner. Each candidate is scored by "content" just
inside it minus just outside it, over 10 px. Content is the tint (chroma distance from the paper) plus 15 × ink (L < 60).
A candidate is taken when it scores at least 3 and leads the next by 3; otherwise the line nearest the stored one is
taken. Each line's centre is the darkness-weighted mean within ±3 px.

**Development (the round-1 sheets and clicks, so not a claim):**

| | Median | p90 | Max |
|---|---|---|---|
| Stored | 3.6 px | 8.0 px | 31.2 px |
| Refined | 1.1 px | 2.5 px | 3.2 px |

**How it was tuned:**
- Colour alone left 559ba082 SW (black hachures, no tint) and d53fd730 SE (a dashed boundary 8 px inside the frame).
  Adding ink fixed both.
- Ink weight: 10 and 20 give the same result; 15 is taken, and 40 breaks a joint variant.
- A joint corner choice was tried and dropped, since it added nothing.

**On the test sheets, before clicks:** refined minus stored has a median of 3.2 px and a max of 16.8 px; 5 corners move
more than 12 px. Clicks will say which is right.

### Round 2: result (2026-12-03, scored once)

Tuệ clicked 87 of 90 windows. The 3 unfound are all on sheet 6bdd9ab8. Click noise: median 0.9 px, max 1.8 px.

| | Median | p90 | Max | Sheets over 100 m |
|---|---|---|---|---|
| Stored (old finder) | 3.4 px (29 m) | 11.1 px (96 m) | 17.2 px (148 m) | 3 |
| **Refined** | **1.0 px (9 m)** | **2.2 px (19 m)** | **13.5 px (112 m)** | 1 |

**Verdict: fail, on the max alone.** p90 is 2.2 px against a limit of 6, but one corner is 13.5 px off against 12. The old
finder on the same windows fails on both counts. The refined finder cuts the typical error by about 3×, and the p90 by
about 5×.

**The one corner, looked at after scoring: a14c47f9 SE.**
- A dashed boundary runs 12 px inside the solid frame line, and the map tint stops at the dashes.
- The content score preferred the solid line, 8.6 against 6.2, but by less than the 3-point gap needed. So the finder
  fell back to the line nearest the stored one, which is the dashed line.
- This is the same case as round-1 d53fd730 SE. Ink fixed that one, but not this one.

**So what.** On fresh sheets the refined finder is good to about 10 m typical and 20 m at p90. One corner in 77 is about
110 m off, on a sheet where a boundary line hugs the frame. A rule for "prefer the solid line over a dashed one" would be
the next fix, and it would need a third round on fresh sheets (167 left).

## MapEdge on the round-2 sheets: rule (written 10 December 2026, before MapEdge was run on them)
**Question:** on the 20 fresh 2nd-edition sheets of round 2, how does MapEdge (Meijers and Schoonman 2024, code `f8a367d`) compare with our refined finder, against the same blind clicks (77 corners)?

**Fixed:** MapEdge's detection code untouched; only its two image fetches are routed to our tiles host. Settings are the October file, written before any click on these sheets; no tuning, one run.
Inner rim corners, RANSAC limit 10 px (its own). Ours: `corner-refined-561.json`, already scored on 3 December (median 1.0, p90 2.2, max 13.5 px), so only MapEdge's side is unknown.

**Reported:**
1. Coverage: sheets with four inner corners; sheets that also pass the checks its paper describes. The paper gives no limits for those, so the limits are ours (October), and the pass count is shown with and without the point-count limit (8 per side).
2. Error against the clicks: median, p90, max, where MapEdge answers; ours on exactly the same corners.
3. Wrong accepts: corners over 12 px among the accepted ones, for both.
4. Difference in accuracy: per corner, MapEdge's error minus ours; the median, with a 95% interval from 5,000 resamples of sheets (seed 20261210). "Ours is closer" only if the interval is above 0; "MapEdge is closer" only if below; else "no difference shown".

**Not equal, stated with any result:** our finder was developed on this series and starts from a rough corner found by an older detector (median 3.4 px off here), while MapEdge starts from nothing; the MapEdge settings are ours, not its authors'.
One sheet, Kampot (E), was in October's MapEdge sample (no corners then); results are also given without it. One reader made all clicks.

## MapEdge on the round-2 sheets: result (10 December 2026)
One run, no tuning, scored once against the 77 blind clicks (`score_r2.py` -> `out/score_r2.json`, kept beside the MapEdge checkout, outside this repo).
MapEdge took 183 s per sheet (median), 57 min in all. Kampot (E) gave no corners, so every figure is the same without it.

| | MapEdge | Ours (refined finder), same corners |
|---|---|---|
| Sheets with four corners | 13 of 20 | 20 of 20 |
| Accepted by the checks, with the point limit | 4 of 20 (16 clicked corners) | - |
| Accepted by the checks, without the point limit | 10 of 20 (40 clicked corners) | - |
| All answered corners (49): median / p90 / max | 2.1 / 68 / 2,595 px | 0.95 / 1.8 / 13.5 px |
| Accepted, without the limit (40): median / p90 / max | 2.0 / 3.9 / 6.5 px | 0.9 / 1.6 / 13.5 px |
| Wrong accepts (over 12 px) among accepted | **0** (with or without the limit) | 1 (the known 13.5 px corner) |
| Difference, MapEdge minus ours, accepted without the limit | median +1.0 px (95% interval +0.7 to +1.6): **ours is closer** | |

The same verdict holds on all answered corners (+1.35 px, +0.75 to +2.12) and on those accepted with the limit (+1.09, +0.83 to +1.83).

**What it means.** Ours is about 1 px (about 8.5 m) closer where both answer, and it answers on every sheet. MapEdge answers less often, but its own
checks rejected every one of its 6 corners over 12 px, so nothing it accepted was wrong. Ours accepted one corner at 13.5 px. On this sample, MapEdge
behind its checks is the safer finder and ours is the more accurate and more complete one. With 0 wrong in 40, the one-sided 95% upper bound on
MapEdge's wrong-accept rate per corner is 7.2% (corners on one sheet are not independent, so the bound per sheet, 0 of 10, is 26%).

**Not equal (as stated in the rule).** Ours was developed on this series and starts from a rough corner (median 3.4 px off here); MapEdge starts from
nothing, with our settings, not its authors'. The size check and the straightness check are our reconstruction of the paper's checks. One reader made all clicks.
