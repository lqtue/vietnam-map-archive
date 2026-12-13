# 1st edition: blind harm test of the automatic placement (rule, 13 Dec, written before the draw; Tuệ: "ok set up ... harm test")

## Why
The 1st-edition gate measures harm as distance from the live placement, but about 5% of live corners are 100-270 m
off, so live is not truth. Blind ground points decide.

## Sample
- Population: the 150 sheets run v0.7 places automatically, minus the sheets of the earlier blind test
  (`grid-test-325/draw.json`, drawn or reserve within its first 28). Seed "325:harm-test", 30 sheets.
- 3 points per sheet (the blind_561 page: a quarter of the sheet and the modern map; features that still exist), plus
  8 repeats of earlier clicks as the check on the clicker (as in the 2nd-edition blind test). The modern view is
  centred with the live placement, which can only pull clicks toward live and so inflates harm (conservative).
- Pictures: half-size scans from the tile host only (estimate 1,500 requests).

## Measures (per sheet, median over its points; metres)
- e_auto: the automatic placement (corner finder v2 corners -> cell, shift 514 E, -27 N) at the clicked pixels, against the modern point.
- e_live: the live placement (shift removed and the same shift added, as in `route_325.blind`).
- **Harm on a sheet:** e_auto - e_live > 50 m, or e_auto > 5 km (wrong cell).

## Bars
- **Pass:** at most 1 harmed sheet of 30 and median(e_auto) - median(e_live) <= 30 m.
- **Kill:** 4 or more harmed sheets, or a wrong cell.
- Otherwise FAIL. Repeats: median repeat distance reported; over 2 of 8 repeats more than 500 m apart voids the sitting.

## Added during the sitting (13 Dec, after 5 points on 2 sheets; Tuệ: "can you track what kind of feature that user click")
- The page (a copy, `blind_harm_325.py` + `blind_page_harm_325.html`) asks for the kind of feature after the click on
  the old sheet: crossroads, bridge, temple/church/building, stream fork, hill top, other. Stored as `feature` on each
  point. The first 5 points (Phu-Tinh-Gia (W), Long-Xuyên (E)) have none. Reported by kind; not part of the verdict.
- Also fixed: a sheet with every slot clicked or given up is marked done (the page crashed on Long-Xuyên (E)).

## Result (13 Dec, scored once; `work/indochine-100k/harm-test-325/score.json`)
- **PASS.** 30 sheets scored (2 or 3 points each; Phat-Diêm (E) and Dong-Hoi (E) got 1 point, so the reserve took their
  places), 89 points in all.
- Harmed sheets: **0 of 30** (one-sided 95% bound 9.5%). No wrong cell.
- Median error: automatic 130.5 m, live 140.0 m: the automatic placement is 9.5 m better (bar: at most 30 m worse).
  Largest auto - live: Hué (E) +30 m, Kon-tum (W) +22 m, Phnom-Penh (E) +21 m.
- Repeats: 8 of 8, 12 to 90 m apart (none over 500 m): the sitting stands.
- What it supports: on the 1st edition, the automatically placed sheets (development run v0.7, frozen before the draw)
  are not worse than the live placement on blind ground points. It does not cover the sheets typed by a person (v0.8).

## Later (Tuệ, 13 Dec: "note 2 for later")
- Infer the kind of each clicked feature without asking the person: OpenStreetMap within ~30 m of the modern click
  (road junction, bridge=yes, place of worship, waterway confluence) and a local maximum on GLO-30 (hill top); the
  rest "other", checked on the old-sheet crop. Needs the Geofabrik extracts for Vietnam, Laos and Cambodia (~300-400 MB,
  ask first). Then report error by kind. 89 points, none tagged by key.

## Rescore with the same shift on both sides (13 Dec; round-5 review, CRITICAL 1; `scripts/indochine100k/harm_matched_325.py`, `work/indochine-100k/harm-test-325/score-matched.json`)

The registered score placed the automatic sheets with the 514 E / −27 N shift and kept the live sheets on their own
480 E / −26 N, so part of the "automatic is better" margin was the shift, not the placement. With both on 480 / −26:

| | Sheets | Harmed | Median auto | Median live | Paired median (auto − live) | Largest |
|---|---|---|---|---|---|---|
| All | 30 | 0 | 146.5 m | 140.1 m | −5.9 m | Trang-Bang (W) +44.4 m |
| Corner finder never trained on the sheet | 13 | 0 | 135.9 m | 135.9 m | −4.3 m | Mon-Cay (W) +22.4 m |
| Finder trained or validated on it | 17 | 0 | 164.1 m | 169.9 m | −7.8 m | Trang-Bang (W) +44.4 m |

**This replaces "auto 130.5 m vs live 140 m" as the headline.** The verdict is unchanged (pass: 0 harmed; difference of
medians +6.4 m, under the 30 m bar). The automatic placement is about as good as live, not better. On the 13 sheets the
finder never saw it is level with live; that subset is small (13 sheets, 95% bound on harm 21%).
