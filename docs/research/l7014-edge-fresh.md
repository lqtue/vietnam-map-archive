# L7014 corner finders on fresh sheets: whole-edge finder against the centre-corner finder (rule, written before the draw)

Committed before any fresh sheet is drawn or downloaded. Nothing below changes after this commit, except the "Draw
record" and "Result" sections at the end, which are added later and hold only counts, hashes and scores.

**Bet.** Bet 2, measured gates. **Question.** The corner finder that reads the frame near each corner (the centre-corner
finder, `corners(..., centre=True)`, `docs/research/l7014-finder-centre.md`) answers about half the sheets. A finder that
reads the whole side of the frame (`frame_edges()`, new) can use every profile along it, so it should answer more sheets
and put the corner closer to the centre of the printed line. Is that true on sheets neither finder has seen, judged by
the owner's yes or no on the line centre?

**Kill (set now).** If the whole-edge finder is no better than the centre-corner finder on **both** coverage (sheets
answered) and wrong-accept sheets, stop the whole-edge line. "No better on both" = it answers no more sheets **and** has
no fewer wrong-accept sheets.

## The finders (frozen)

Both live in `scripts/l7014/l7014_neatline.py`. **Frozen at commit `cace88e4faaa9fd28a8a26c0ba837090331d22d6`, file sha256
`11ea2223a145834761a3132a0a4c54a67ae0368d30baeb7691d0d7c2975baef3`.** No constant or line of that file changes after this
commit; the run script checks the sha256 and refuses to run if it differs. Both read the raster only (nothing from the
PDF's georeference, XMP, NEATLINE, sheet name or any answer).

**Centre-corner finder** (unchanged since commit 545a5a8d): `corners(pdf, centre=True)` on the raster the PDF driver
renders by default (150 or 300 ppi, depending on the file). Its corners are scaled to the 300 ppi raster below by
`W300 / Wdefault` (pixel-edge convention). A corner is **answered** when its `ok` is true and both of its lines were
centred (`centred` all true); a sheet is **answered** when `quad_ok` is true and all four corners are answered.

**Whole-edge finder:** `frame_edges(pdf)` with its defaults. The raster is the PDF rendered at 300 ppi (the PDFs hold 300
ppi images; 4.233 m per pixel at 1:50,000). Steps, all constants in the file:
1. *Start lines.* The raster is max-pooled in 8 x 8 blocks; for each side, the outermost line that is dark along at least 70% of the side (12% to 88% of
   it) with paper outside (under 35% dark in 4 to 10 blocks outside it) and print inside (at least 40% dark in 4 to 24 blocks inside it). Of the candidate lines,
   the one with the most print inside wins; lines within 0.10 of it count as equals and the outermost of those is taken (a thin neatline inside a thick border;
   a legend or title box has less print inside than the map). The tilt comes from a RANSAC line through the first dark block per row.
2. *Profiles.* Every 20 px along the side (80 px left out at each end), a cross-profile of darkness, 12 px averaged along the line, 81 px wide.
   In each, the printed line's centre is found as `refine_centre()` finds it (the peak nearest the start line among peaks at least half as strong as the
   strongest, then the darkness-weighted mean within 4 px of the middle of the peak, weighted over the higher shoulder), with shoulders and window
   scaled to 300 ppi.
3. *Line.* A straight line through all centres by RANSAC (400 draws, tolerance 2 px, fixed seed), least squares on the inliers; repeated 3 times, each
   from the line just fitted. The corner is the crossing of two adjacent lines, in the pixel-edge convention.
4. *Refusals (no answer rather than a guess).* A side is refused if fewer than **60%** of its profiles are inliers or the inliers' RMS about the line is over
   **1.2 px**. The whole sheet is refused if opposite sides are more than **0.30 degrees** apart, adjacent sides are more than **0.50 degrees** off square,
   the frame height differs from 15' of latitude at 1:50,000 and 300 ppi (6,562 px) by more than **4%**, or width / height is outside **0.90 to 1.01**. A corner is **answered** when
   both its sides pass and the sheet is not refused; a sheet is **answered** when all four corners are.

Thresholds come from first principles and from the GeoPDF geometry of the 50 sheets already used (frame height, aspect and side
parallelism read from the NEATLINE of the sheets whose NEATLINE is sound), never from the owner's answers. The finder was built and debugged on those
50 sheets, so nothing it does there is a test.

**Description on the 50 used sheets** (`scripts/l7014_gates/run_edge_used.py`, then `... describe`; not a test):
whole-edge finder answers 49 of 50 (refuses L701464433: a side kept 8%); centre-corner finder 22 of 50 (every line centred;
26 of 50 without that condition). Against the GeoPDF NEATLINE (which sits on the outer edge of the printed line, so about 1 to 3 px
off a correct centre): whole-edge corners, 192 over 48 sheets (one sheet's NEATLINE is itself bad and is left out), median 11.9 m, p90 22.1 m, max 43.2 m, none over 50 m; centre-corner
corners on its 22 answered sheets (88 corners), median 10.6 m, p90 31.5 m, max 142.4 m, 2 over 50 m. Whole-edge against centre-corner on the same 88
corners: median 6.1 m, p90 13.5 m, max 129 m. Observed on those sheets: side kept share 0.62 to 1.00 (outside the one refusal), RMS up to 1.1 px, parallel
up to 0.17 degrees, off square up to 0.15 degrees, height within 0.9% of the expected, aspect 0.926 to 0.997.

## Population and draw

One unit = one L7014 sheet with a GeoPDF link in `work/l7014-gates/catalogue.json` (462 sheets; sha256 in `l7014-gates.md`, Draw record).
**Used sheets are out:** the first 68 of the earlier draw, `random.Random(20261212).sample(sorted_population, 80)[:68]`, which holds every sheet that was
downloaded, read for truth or used (ranks 1 to 67, and rank 68, L701466364, which was downloaded and has no XMP). That leaves 394 sheets.

**Departure from the note in `l7014-finder-centre.md`, stated now.** That note proposed to continue the same seeded draw from rank 68. Python's `sample`
changes algorithm at 86 sheets (`sample(pop, 85)` still starts with the same 80 as `sample(pop, 80)`; `sample(pop, 86)` does not), so ranks 69 to 118 cannot be
had from the same seed. Instead: `random.Random(20261222).sample(sorted(unused_codes), 60)`. The first 50 are the sample; the next 10 are the reserve, used in order
only to replace a sheet whose PDF cannot be downloaded or opened by GDAL as a raster at least 3,000 px wide at 300 ppi (never to replace a sheet a finder refuses).
Nothing about a sheet except its code enters the draw. Sheets with no GeoPDF truth are **not** skipped: the truth here is the owner's, and the GeoPDF georeference is not used.

**Download.** The sample's PDFs only (free, USGS), one at a time, 1 request per second, a browser User-Agent, no email or personal data; about 0.5 GB.
Both finders run once on each, output written to git-ignored `work/l7014-gates/edge-fresh/` before the page is built, and not rerun.

## Truth: the owner's yes or no on the line centre

A page copied from `corner_yn.py` (port 8819). For every sheet and every corner, the **shown corner** is the whole-edge finder's corner if it is
answered; otherwise the centre-corner finder's, if that is answered at that corner; otherwise there is **no item** (both refuse).

- **Window:** 480 x 480 px of the 300 ppi raster, centred on the shown corner moved by up to 140 px on each axis (seed 20261223), clamped inside the raster; shown at 2x with a red cross.
- **Keys:** **y** = the cross is on the centre of the frame-line corner (where the centres of the two frame lines cross); **n** = it is not: click the centre, Enter saves;
  **s** = can't tell; **z** undo. Answers are written at once. The browser gets the item number, corner name, cross position and whether answered; never the sheet, either finder, the plants or any score.
- **Plants:** about 10% of the items (round(0.10 x items)), each on a distinct corner, seed 20261224. The cross is moved off the shown corner in a random direction by `d` px drawn
  uniformly from `[60 m / mpp, 30 px]`, i.e. 60 to 127 m, beyond the 50 m bar. Plants are never scored against a finder.
- **House rule:** a sitting where any plant is accepted (y) is void: no verdict, numbers shown as description only. A plant marked s is counted as not caught. No repeats.
- **The accepted point is the truth for a corner:** y gives the shown point; n gives the clicked point. A corner marked s is unjudged, and its sheet is unjudged for both finders (counted).

## What is scored, once

Per finder, over its answered sheets (all four corners answered by that finder and judged):
- **Error of a corner** = distance, in px and in metres (px x 4.233 m), between the finder's corner and the accepted point. For the finder whose corner was shown, y gives 0 (a convention, not a measurement);
  for the other finder it is the distance from its own corner to the accepted point. Where a finder is not answered at a corner, it has no error there.
- **Sheets answered; wrong-accept sheets** (an answered sheet with any corner more than **50 m** from the accepted point; also reported at 25 m and 85 m); the exact one-sided 95% Clopper-Pearson upper bound
  on the wrong-accept rate over the 50 sheets; median and p90 corner error over the corners of its answered sheets; corner-level answer rate; sheets unjudged because of an s.
- **Pass per finder (each on its own):** at least **25 of 50** sheets answered **and** at most **1** wrong-accept sheet. The comparison of the two finders is descriptive; only the kill rule above uses it.
- A sheet that cannot be opened is replaced from the reserve; the number of replacements is reported.

## Prediction, written first

Whole-edge: 35 to 45 of 50 answered (49 of 50 on the sheets it was built on, so some loss is expected), 0 to 1 wrong-accept sheets, passes. Centre-corner: 15 to 25 answered, 0 to 2 wrong-accept
sheets, fails on coverage. The likeliest ways to be wrong: a sheet whose frame is only the edge of the colour with a faint line (the owner may judge the centre differently there), and a window
that holds a title or legend box line the whole-edge finder locked onto.

## What this cannot show

- **The yes/no anchors on the shown cross.** A corner a few tens of metres off may be accepted: the plants (60 m and up) bound what the eye catches, not the finer scale. The finder whose corner is shown is favoured
  (it gets 0 where accepted); the other finder is measured against that. Whole-edge is shown wherever it answers, so it is the favoured one on most items.
- One reader. No repeats, so no click-noise figure.
- 50 sheets bound a wrong-accept rate at 5.8% (0 of 50) or 9.1% (1 of 50), not 1%.
- Both finders were built on sheets from this series; the fresh sheets share its printing. Nothing here says they work on another series.
- The truth is the owner's reading of "centre of the line", which on a sheet with only a faint line or a colour edge is a judgement.

## Order of work

1. Commit this rule alone. 2. Draw, download, run both frozen finders, write outputs. 3. Build the items, plants, crops and the page (`edge_yn.py`), test with a dummy answer, delete it, leave it stopped.
4. The owner sits. 5. `edge_yn.py score` once; write the Result section.

## Draw record

(added after the draw: counts, hashes and the sample list only)

- Drawn and run 9 December 2026 at the rule commit `f335b268` (finder file sha256 unchanged, checked by the scripts). `scripts/l7014_gates/edge_fresh.py` (draw, download, run), `edge_yn.py` (items, crops, page, score).
- Population 462; used sheets out 68; unused 394 (sorted code list sha256 `2070e76239ed860c5cd85c9feec12c9bf3eda7ae0c722faac2d4fbf854d8f3d9`; catalogue sha256 `6811461f6b45437d395d81d35c4ef8ff71c119faabb1aa81ad452ce7f3e3d801`). Seed 20261222, sample of 60 from the unused list.
- Sample (50, in draw order): L701464294, L701460472, L701458542, L701464401, L701460512, L701463514, L701464421, L701465304, L701460264, L701466351, L701462501, L701459261, L701466382, L701460283, L701462291, L701465414, L701460282, L701466373, L701463521, L701460534, L701467353, L701458543, L701457504, L701463302, L701459271, L701460532, L701465514, L701460294, L701459483, L701468323, L701460273, L701466363, L701468352, L701466353, L701463512, L701468342, L701461532, L701461452, L701468334, L701459291, L701458474, L701466323, L701456524, L701465343, L701468384, L701454542, L701456533, L701455534, L701464312, L701459473.
- Reserve (not used: every sample PDF downloaded and opened): L701465352, L701459501, L701458512, L701465324, L701464324, L701463502, L701463292, L701467362, L701460531, L701462494. Replacements: 0. Downloaded 50 PDFs, 457 MB, 1 request per second.
- Finders run once on the raster only. Whole-edge finder answers **48 of 50** sheets (refuses L701464421: a side kept 4%, aspect 0.72; L701459291: a side kept 39%). Centre-corner finder answers **15 of 50** sheets (all four corners, quad ok, every line centred). Not scored: only the owner's yes/no sitting is truth. Output sha256: `finder-edge.json` `9e5c350c15429e7e9ba519b6388d80113a0833a7b8315ecc7c51f5059fdac973`, `finder-centre.json` `0835906edbc9bc2aa2ab482708bd22b2e84fbe68c8b319eac2dd30a8adb054c3`.
- Items (seed 20261223 windows, 20261224 plants): **213 items = 194 real corners (all shown from the whole-edge finder; the centre-corner finder is never the only answer on this draw) + 19 plants** (60 m to 127 m off; offsets 68 to 121 m). `items.json` sha256 `c52ad0ef3ee82d19bc47b02d26d146c5acf2338a24906d16c2079fc1fe318e64`. Page tested with dummy answers, which were deleted; no real answer exists. Start: `python3 -I scripts/l7014_gates/edge_yn.py page 8819`, then http://localhost:8819 .

## Result

(added after the sitting)
