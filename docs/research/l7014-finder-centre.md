# L7014 corner finder: line-centre version (9 Dec 2026)

**Question.** The finder puts the corner where the printed frame line starts. The owner asked for the centre of the line, where the centres of the two frame lines cross. Does a centre reading move the corners, and by how much?

**Answer (description only).** It moves them outward, a few pixels. Accuracy of the new version is **not measured here**; see the fresh-sheet rule below.

## What changed

- `scripts/l7014/l7014_neatline.py`: new `refine_centre()`, called by `corners(..., centre=True)`. The default (`centre=False`) is unchanged: same code path, same output, and `finder.json` is still reproducible (checked on one sheet, corners equal to the last bit). With `centre=True` each corner keeps its old position as `px_edge` and gains `centred` (which of its two lines were found).
- `scripts/l7014_gates/run_finder_centre.py`: runs the 50 final sheets with `centre=True`, raster only, into `work/l7014-gates/finder-centre.json` (git-ignored). `finder.json`, the draw, the crops and the plants are not touched.

Method, the same as the 1:100k refine (`refine_corner_561.py`, step 3), with no free number fitted to the sitting:
1. For each of a corner's two lines, a darkness profile across the line is averaged over a strip 30 to 230 px inward of the corner, sheared to follow the fitted slope, at offsets of -12 to +12 px from the finder's line.
2. The line is the peak nearest the finder's line (within 8 px) among peaks at least half as strong as the strongest. The finder locks on the outermost line, so on a double border (thin inner neatline, thick outer border) the outer one is taken and the inner one is passed over. A flat-topped peak is taken at the middle of its top.
3. The line's centre is the darkness-weighted mean within +-3 px of the peak, weighted by the excess over the higher of the two shoulders (so a tinted field beside the line adds nothing).
4. The corner is the crossing of the two centred lines, with the slopes of the finder's long fits. A line with no peak keeps the finder's position for that line. A corner whose finder edge left the raster is left alone.
5. Positions are in the pixel-edge convention (pixel i spans [i, i+1)), the one the GeoPDF truth uses.

Constants: strip 30 to 230 px, reach 12, pick 8, half-width 3, prominence 8 grey levels, strength 0.5. They are the 1:100k values or round numbers set from one look at crops of three sheets before the run, not searched against anything.

## Why

Claude's look at the 16 "no" answers of the running yes/no sitting (not re-derived here): the old corner sits 2 to 4 px inside the line centre on almost every corner, always toward the sheet interior (15 to 35 m); the GeoPDF NEATLINE truth sits on the outer edge. The crossing walk stops at the first pixel that is not margin, which is an edge of the line, not its middle.

## Descriptive numbers (50 final sheets, `finder-centre.json`)

Corners where the old finder passed its edge gate and both lines were found: 116 of 200. Of 292 gated lines, 9 had no peak (kept at the old position). 48 other corners belong to sheets whose edges failed; they are not refined and not counted.

- Shift from the old corner: median 2.6 px (16.5 m), p90 5.4 px (33 m), max 8.0 px. Mean pixel size on these sheets is 6.8 m.
- Mean shift per corner (x, y in pixels, y down):

| Corner | n | mean dx | mean dy | median size |
|---|---|---|---|---|
| NW | 29 | +0.5 | -0.8 | 2.0 px |
| NE | 30 | +1.6 | +0.7 | 2.9 px |
| SE | 28 | +1.0 | +2.5 | 3.1 px |
| SW | 29 | -0.6 | +2.0 | 2.6 px |

  Most of the movement points away from the sheet centre (NE right, SE down and right, SW down and left), which fits the finder having read the inside of the line.
- Distance to the GeoPDF NEATLINE truth, same 116 corners: old finder median 3.3 px (18.8 m), p90 6.8 px (39.8 m); centre finder median 1.8 px (10.4 m), p90 3.7 px (30.5 m). **This is not an accuracy claim.** The truth sits on the outer edge of the line, so a correct centre should still differ from it by about half a line width (1 to 3 px). The numbers are not compared with the owner's answers.

Known leftover: the old code converts its 1400 px working scale to full scale as `x * sc`, which drops half a working pixel (about 1 px at full scale). The refinement reads the full-resolution raster, so it does not inherit this.

## Status, and how to measure it

The refined finder was built **after** seeing the sitting's pattern on these same 50 sheets. Anything it scores on them is tuned-on, whatever the constants. Its accuracy must be measured on **fresh sheets**. Proposed rule, to be committed before any sheet is downloaded or run:

1. **Sheets.** 50 new sheets from the same seeded draw (`random.Random(20261212).sample(sorted_population, N)`, with N raised so that 50 usable sheets are left; extend with the `extend_reserve.py` check that ranks 1 to 80 equal the earlier draw), taken **in order from rank 68** (the last rank used is 67; 68, L701466364, was downloaded and has no XMP, so it stays out). Sheets without truth by the Truth item 5 rule are skipped in order, as before. None of the 50 final sheets repeats.
2. **Code frozen first.** The commit of `l7014_neatline.py` with `centre=True` is named in the rule; no constant changes after the draw. The run is `run_finder_centre.py` unchanged, raster only, before any look.
3. **Truth.** The owner's yes/no on the **line centre** (the same page, the same wording: y means the crosshair is where the centres of the two frame lines cross), on the refined corners of the sheets that pass the finder's gates, with the same planting: about 10% planted wrong marks 60 to 127 m off, 10 repeats, the same house rule (any plant accepted voids the sitting), the same 50 m bar and the same pass marks as Amendment 3 (at most 1 wrong-accept sheet among those answered; bound reported).
4. **Reported:** coverage (sheets answered), yes rate per corner, the clicked distances on no, and the shift from `px_edge`. The NEATLINE truth is reported only as description, with its half-line-width offset.
5. **Kill.** If a wrong-accept sheet count above the mark appears, the finder is not accepted for placement and the corner step stays with the owner's clicks.

The running sitting scores the **old** finder output and is not changed by this note.
