# 1st edition (series 325): whole-side frame finder (amendment to the corner audit)

Written 9 December 2026, before the held-out read and before the run over all sheets. Code:
`scripts/indochine100k/side_finder_325.py`. Local only: nothing is written to Allmaps, Supabase or the site. A fresh live
read is needed before any write: the snapshot used is `work/indochine-100k/first-325/live-after-write-2026-12-07.json`.
Rule for the corner audit it extends: `docs/research/corner-audit-325.md`.

## Why

The corner-window finder (the audit) answers 391 of 872 corners and refuses the rest, mostly where sea or blank ground sits at
the corner. It also gave two wrong answers it did not refuse (Tu - Lê (W) NW, Oudong (W) NE). A side is 4,400 to 5,900 px long:
a corner may be blank while the rest of the side is not. So fit each side as one line from many places along it, and take the
corner where two fitted sides cross.

## The true corner (as in the audit; Tuệ agreed)

The crossing of the **centres** of the map's own edge lines. Not a grid line that runs on into the margin, not an outer border line.
**Line-choice rule (new, set on the development set):** where the frame has several parallel lines close together, the map's own
edge is the **innermost** line of the frame group (the neat line). The wash (sea tint) may run out to an outer line, or stop short of
the inner one; Tuệ's hand corners on both kinds of sheet sit on the innermost line, so that is the rule.

## Data and fetch

- Sheets: the 218 live 1st-edition sheets that have an annotation. Corners: the mask polygon points (NW, NE, SE, SW).
- Pieces per side: **4 strips** of 600 px along x 200 px across, centred on the live side line, at 1/8, 3/8, 5/8, 7/8 of the span
  that lies 300 px or more from either corner; plus the **two corner-window pieces** of the audit (40 to 280 px along the side from
  each end, 200 px across), cut from the 600 px windows already fetched.
- Strips fetched with `vma_core.iiif.fetch_crop_level0` and `VMA_TILES_R2=1` (tile host only; the Worker region endpoint is never
  called). Cached under `work/indochine-100k/side-strips-325/strips/` (git-ignored), never fetched twice. Budget approved: about
  3,500 crops; the plan needs 218 x 16 = 3,488.

## Finder (all lengths in px; parameters are `P` in the script)

1. **Ink, rules, tint.** Ink = Lab L below 65. Not counted (valid = 0): rows that are rules parallel to the side (ink over 70% of
   the row, or over 35% and 0.25 above the median of the 13 rows round it, which catches dashed lines; 2 px pad either side) and
   columns that are rules across the side (ink runs of 41 px across after closing 7 px gaps; 4 px fringe). Map = ink grown by 2 px,
   or flat colour: more than 5 Lab units from the paper just outside the line (median colour of the non-rule pixels 6 to 26 px
   outside it; Lab smoothed 3 x 3).
2. **Lines per piece.** Cross-profiles every 10 px along, 10 px wide, within 80 px of the live side line. Peaks of the median profile
   at least 8 darkness units over its median and 35% of the strongest. For each: per-profile centres (darkness-weighted over 7 px,
   within 4 px of the peak), and the map share 4 to 40 px inside the line (si) and 4 to 12 px outside it (so; and ink only, soi),
   over valid pixels, each needing 25% of its band valid, else "not judged".
3. **Lines along the side.** Over all pieces, repeatedly take the straight line (slope within 0.015 of the live side's) that the
   most pieces' lines sit on (within 2.5 px; at least 3 pieces; lines at least 200 px apart along the side); remove its lines; go on.
   Each such line is a family.
4. **Which family.** A family is eligible when, averaged over its judged pieces (at least 2), si minus so is at least 0.05 and so is
   at most 0.15 (map inside, none outside). The family with most contrast starts the **frame group**: it, and every family up to
   22 px further inside whose outside ink share is at most 0.15 or not judged (the band is all rules). The map's edge is the
   **innermost** of the group.
5. **Fit.** Per-profile centres of the chosen family's pieces; least squares with 1.5 px trimming, three rounds.
6. **Corners.** The crossing of the fitted top or bottom line with the fitted left or right line.

### Refusals
A side is refused when: no family of 3 pieces; no eligible family; fewer than 12 centres after trimming; its pieces reach over less
than 35% of the side; fit residual above 1.0 px. A corner is refused when either side is refused, or a frame check fails, or the
corner is more than 90 px from the live corner. **Frame checks:** opposite sides parallel within 0.006 in slope; adjacent sides
square within 0.006 (a failing pair refuses the corners that use either side); when all four corners answer, frame width and height
within 2.5% of the live frame.
No answer is inferred for a refused side (no copy from the opposite side). A side of blank ground stays refused.

### Fixed parameters
`P` in the script, plus `INK_L`, `LONG`, `EXCL`, `CLOSE` taken from the audit. Set on the development set. Not changed after the
freeze commit; a change after the held-out read starts a new version, named as such and run again on everything.

## Development set and held-out set

- **Development (tuned on):** the 32 sheets: the 23 of the audit (the Hai-Phong examples and neighbours, the 17 first-clicked
  sheets) plus the 12 worst-moved sheets of the audit picture (3 overlap). Tuệ's clicks serve as truth where they exist.
- **Held out:** the 34 sheets of `corner-test.json` and `corner-test2.json` minus the one that is also a worst-12 sheet (so **33
  sheets, 132 corners**). Their strips are fetched only after this document is committed.
- Development result (not a test; coverage and clicks): 128 corners, 105 answered (82%); against Tuệ's clicks on 55 answered
  corners: median 3.4 px, 90th percentile 5.4, worst 7.7. Examples the audit got wrong now right: Oudong (W) NE within 0.2 px of the
  live corner; Hai -Phong (W/E) NE and Pho Bình Gia (W) NE/SE moved 33-40 px as in the audit. Cao - Bang and Muong - May (W) left
  sides first took an outer thin line 17 px out; fixed by the frame-group rule.

## Held-out bars (declared before the read)
On the held-out corners the finder answers, against Tuệ's clicks: **median at most 2 px, none above 6 px**; and **at least 80%
of the held-out corners answered**. Tuệ's clicks were made on half-size pictures and are good to about 3-5 px (audit); a median of 2 px
is at the clicks' own noise, so a fail on the median may say as much about the clicks. It is reported as a fail all the same.
If a bar fails, the finder's corners are a "look here" list: they go to Tuệ's page and nothing moves without his answers.

## The run over all sheets
All 218 sheets, 872 corners. Reported: answered and refused; |new - live| in px and m (about 8.5 m per px; per sheet from its control
points as in the audit); the corner-window finder's answers (audit.json) against the new ones where both answer; seam estimate before
and after. **Seams:** pairs of corners on one ground point (control points within 50 m), the estimated gap = the difference of the two
corners' errors (new minus live, metres, north-up approximation), as in the audit, now over every pair where the new finder answers on
both. "After" is zero at the corner by construction when both corners are moved to the new finder's points (both then sit on the
grid corner); it is not an independent measure. Reported as "gap that moving would close", plus the number of pairs with one side only.

## The page for Tuệ (port 8823)
Same page as the audit's (`corner_yn_325.py`, y / n then click / s / z, arrows), cross on the **new finder's corner**. Items: corners
where the new corner is more than 6 px from the live corner, plus corners where the two finders (audit and new) differ by more than
3 px, plus about 10% plants (6 to 15 px off). A plant answered `y` voids the sitting. Smoke-tested on another port and stopped; not
started on 8823.

## Proposal file
`proposed-corrections.json` (sheet id, corner, live px, new px, distance px): proposal only. Nothing is written without Tuệ's page
answers and his yes, and a fresh live read first.

## Departures
To be listed in the Result section below.

## Result

### Held-out check (9 December, run once after the freeze commit b95c3e8d)
33 sheets, 132 corners, truth = Tuệ's clicks. Answered 77 (**58%**), refused 55. On the 77 answers: median **2.92 px**, 90th percentile
5.85 px, worst **26.8 px**, six above 6 px. Bars: median at most 2 px **fail**; none above 6 px **fail**; coverage at least 80%
**fail**. All three bars fail. Per the rule the finder's corners are a "look here" list only: nothing moves because of them.
The six above 6 px (px against the click): Lai-Châu (E) NW 26.8 (the finder sits 26 px inside the map corner, on a line well inside
the thick edge; a wrong answer it did not refuse); Vientiane Ban Keun NW 15.8 and NE 11.3 (thick black outer band plus a thin
inner line; Tuệ's click is on the thin inner line, the finder on the band's inner edge, about 11 px out); Bong - Son (W) SE 7.9;
Phan - Rang (E) SW 7.1; Luc- An - Chau (W) SW 6.7. Looked at after the score; nothing changed.
Coverage fell from 82% on the development set to 58%: most refusals are sides with blank ground or sea without wash along the
whole side ("no line has map inside and none outside"), and the held-out sheets are more coastal and mountain-edge than the
development ones. The finder was tuned for coverage on the development sheets; this is the honest held-out figure.
The median (2.9 px) is also what the development set gave (3.4 px against the same kind of clicks): it sits at the clicks' own
noise, so the 2 px bar was tight for this truth.


### Run over all live sheets (9 December)
Strips: 3,488 fetched (218 sheets x 16), tile host only, no Worker call; the fetch was one process, cached files skipped. Finder frozen
(parameters unchanged since the freeze commit b95c3e8d); development check re-run first and reproduces the written figures (105 of 128, median
3.4 px against clicks). `side_finder_325.py run` (3 workers, 1 min 46 s), then `report`, `overlay`, `propose`, `look`. Files (git-ignored):
`work/indochine-100k/side-strips-325/{run.json,report.txt,moved12.png,proposed-corrections.json}`.

| | side finder | corner-window finder (audit) |
|---|---|---|
| Corners answered / refused (of 872) | **627 (72%)** / 245 | 391 (45%) / 481 |
| Sheets with all 4 corners answered / none | 115 / 9 | not counted |
| New minus live, answered: median, p90, p99, max (px) | 2.8, 9.9, 35.6, 80.8 | 2.6, 11.0, 35.6, 49.6 |
| In metres: median, p90, max | 24, 84, 684 | 22, 92, 709 |
| Moved over 3 / 6 / 10 / 20 px | 290 / 123 / 62 / 21 | 167 / 80 / 48 / 10 |
| Sheets with a corner moved over 6 px | 62 | 50 |
| Shared-point pairs with both corners answered | 559 of 844 (217 with one side only) | 310 |
| Estimated gap before moving, m: median / p90 / max | 42 / 144 / 637 | 37 / 148 / 665 |
| Pairs over 50 / 100 / 200 m | 240 / 93 / 28 | 128 / 59 / 19 |
| Gap after moving both corners to the finder's points | 0 by construction | 0 by construction |

"After" is not an independent measure (both corners then sit on one grid corner); it says what moving would close, and only where the
finder answered on both sides. Refusals (245 corners): 266 side-readings "no line has map inside and none outside", 10 "no line seen in 3
pieces", 6 side-readings from a failed squareness check (adjacent sides 0.0066-0.0069 against the 0.006 limit); none from the 90 px or frame-size
checks. Where both finders answer (352 corners) they differ by a median of 1.2 px, p90 3.3, max 49.8; over 3 px on 43, over 6 px on 20. The side
finder answers 275 corners the audit refused; it refuses 39 the audit answered.
By eye on `moved12.png` (12 random corners moved over 6 px, live red, side finder green): in 7 of 12 the green cross is clearly on the
crossing of the map's own edge lines and the red one is off it; in 5 (Thanh-Hoa (E) SW, Phat-Diêm (W) NE, Phat-Diêm (E) NW, Thanh-Hoa (W) NE,
Nam-Dinh (E) SW) the two crosses sit on different lines of a double or washed frame and I make no call. Two of the top answers move 74-81 px (Pa-Kha (E) NE 80.8 px, Pha-Lane (W) NW
73.5 px); these are not looked at yet and may be wrong answers that were not refused, as Lai-Châu (E) NW (27 px, wrong on the held-out set) is
again in the list. The side finder's p99 and max are larger than the audit's: its corner needs a person.

### The look page for Tuệ (port 8823, not started)
`python3 scripts/indochine100k/side_finder_325.py look` writes `corner-audit-325/union.json`; `corner_yn_325.py draw` makes the items.
Union of (a) corners where either finder moves the live corner by more than 6 px (143), (b) corners where the two finders differ by more than
3 px (43), (c) both corners of every audit seam pair with an estimated gap over 100 m (59 pairs; 93 corners); with overlaps **208 corners on 107
sheets**, under the 250 aim. Shown: side finder's corner (198), else the audit's (10), else the live corner (0). Plants: 21 (10%, 6 to 15 px off,
each inserted 8 to 40 places after its source item); **229 items**. Order: seam size, largest first (a corner's worst pair gap by either finder
or its own largest move, in m), so the corners that matter most come first. Keys as on the audit page: `y` cross on the centre of the map's
own edge-line crossing; `n` then click the right spot and Enter; `s` can't tell; `z` undo; an accepted plant (`y`) voids the sitting. Time per
item is logged in ms. Estimate 15 to 25 minutes (y/n about 1.4 s, clicks about 9 s; if 40% are `n`, about 18 minutes).
Start: `CORNER_AUDIT_NAME=union CORNER_YN_PORT=8823 python3 scripts/indochine100k/corner_yn_325.py page` (items already drawn in
`corner-audit-325/yn-union/`; run `score` after). Smoke-tested on port 8899 with a copy of the draw (answers, a refused "n" without a click, undo,
a plant answered `y` voiding the score, ms logged) and stopped; its files were deleted. Nothing proposed moves without his answers and a yes.

### Departures
- Finder logic and parameters unchanged. No bug in `run`, `report`, `overlay` or `propose` stopped the run.
- Added after the freeze (not finder logic): the `look` command and `seam_pairs` helper in `side_finder_325.py`; in `corner_yn_325.py` an
  ordering by seam size with plants spread after their source item (only when the rows carry `prio`), a `kind` field for the score, and time
  logged in ms in place of seconds to one decimal. The audit page's own draw (`yn/`, 713 items) is unchanged and was not started.
- Seam pairs: as in the audit, 844 pairs are not 844 seams (a four-way junction gives six).
- Fetch: one background process, 3,488 crops in all (dev and held-out sets fetched earlier by the same command, nothing fetched twice).
