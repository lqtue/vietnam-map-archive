# L7014 (1:50,000): two automatic placement steps scored against a known answer (rule, written before the draw)

Committed before the sample is drawn and before any PDF is downloaded. Nothing below changes after this commit, except
the "Draw record" and "Result" sections at the end, which are added later and hold only counts, hashes and scores.

**Bet.** Bet 2, measured gates. **Question.** Two steps of the placement pipeline have only been scored by a person's
clicks and typing (1:100k, 1:25k). Here the answer is known without a person: each USGS/NGA GeoPDF of the L7014 series
carries its own georeference. Run the two steps on the GeoPDF's raster alone, then score them against that georeference.

**Steps (each scored on its own, on the same 50 sheets).**
- **(a) Corner finder:** finds the four neatline corners in pixels.
- **(b) Value reader:** a model reads the printed graticule values (degrees and minutes of latitude and longitude) at
  each corner, blind.

**Kill (set now, from the idea gate).** If neither step answers at least half of the sheets (25 of 50) with at most 1
wrong accept among the 50, stop: keep people in the loop for this series. Pass (a step "passes") = both parts hold for
that step. The run passes if at least one step passes; the other step is then reported as it stands.

## Population

One unit = one sheet = one USGS Store product at scale 1:50,000 whose product page gives a series code starting
`L7014` and a link to a `_geo.pdf`. Listed by `scripts/l7014_gates/catalogue.py` (the store's `filter-products?country=VN`
listing, 43 pages, then each 1:50,000 product page; 1 request per second, a browser User-Agent, no personal data). The
store holds one edition per sheet. The count and the sha256 of the sorted sheet-code list are in the Draw record.
The earlier list (`work/usgs/vietnam-products.json`, 6 Oct 2026: 496 L7014 products, 463 flagged georeferenced) is not used
for the draw; it is compared with the new list in the Draw record.

**Not tested here:** the 43 L7014 sheets with no GeoPDF link (they have no truth); sheets of other series; the L7014
sheets VMA already placed by hand (not excluded: the GeoPDF is the truth either way).

## Truth, and exactly how it is read

All truth comes from the GeoPDF's own georeference, read with GDAL (`gdalinfo --version` 3.13.3 on the working machine):

1. **Raster.** `gdal.Open(<pdf>)` with the PDF driver's default render (`DPI` open option not set). All pixel
   coordinates in this test are in that raster. The finder is given that raster and nothing else.
2. **Pixel truth for (a): the NEATLINE.** The sheet's `NEATLINE` metadata item (a polygon in map coordinates) is
   converted to raster pixels with the inverse of the geotransform fitted to the GeoPDF's own control points
   (`gdal.GCPsToGeoTransform`, or `GetGeoTransform` if present), the way `truth()` in `scripts/l7014/l7014_neatline.py`
   does. Its four extreme vertices are the NW, NE, SE, SW truth corners. The conversion is between pixels and the
   sheet's own map coordinates, so the datum plays no part in it.
3. **Value truth for (b): the printed graticule corner values.** The XMP block of the GeoPDF gives `ll_lat`, `ll_long`,
   `ur_lat`, `ur_long` (the sheet's graticule corners, in the sheet's own datum, which is the datum the print uses).
   The NW corner is (ur_lat, ll_long), NE (ur_lat, ur_long), SE (ll_lat, ur_long), SW (ll_lat, ll_long). They are
   compared with what the print says, in the sheet's own datum. **No Indian 1960 shift is applied anywhere in this
   test**: the shift (+198, +881, +317 m Helmert, `docs/guides/pipelines.md` L7014 trap 1 and
   `scripts/l7014/README.md`) matters when a printed value is turned into a position on the WGS84 earth, which is a
   later stage. A GeoPDF that says WGS84 for printed Indian 1960 values is the known trap; it does not touch a value
   read from the print compared with the value in the print's own datum.
4. **Metres per pixel** for the error in metres: from the same fitted geotransform (its pixel size in the sheet's UTM
   metres), not from a dpi guess. 1 px is about 8.5 m at 150 dpi and 4.2 m at 300 dpi at 1:50,000.
5. **A sheet has "no truth"** if the NEATLINE has fewer than 4 distinct vertices, the control points do not give a
   geotransform, or the XMP corners are missing or differ from the control-point corners (converted to the same datum
   by comparing in the sheet's own map coordinates) by more than 0.01 arc-minute. A no-truth sheet is dropped from the
   sample **before any finder or reader runs** and replaced by the next sheet in the reserve list (below). The count of
   replacements is reported.

**Check of the witness, before scoring (a).** For 10 sheets (`random.Random(20261217)` over the final 50), a 3x crop of
each of the four truth corners (marked with a cross) is looked at by eye (Claude, then Tuệ on a sample of 10 crops).
If the NEATLINE truth is more than 3 px off the printed neatline corner in more than 1 of the 40 crops, the NEATLINE is
not a good enough witness: (a) is then **void** (reported, not scored) and the run rests on (b) alone.

## The draw

- Sort the population by sheet code; `random.Random(20261212).sample(sorted_population, 60)` (`scripts/l7014_gates/draw.py`).
  The first 50 are the sample; the next 10 are the reserve, used in order only to replace no-truth sheets.
- Nothing about a sheet other than its code enters the draw.

## Step (a): the corner finder

- **What is tested:** `corners()` in `scripts/l7014/l7014_neatline.py`, at the commit that holds this rule, with its
  default `GATE` and `expect=None`. (The earlier use passed `expect` from the GeoPDF's own XMP; that leaks the answer
  and is not allowed here.) It reads the raster only. Nothing else (no XMP, no NEATLINE, no control points, no sheet
  name) is passed to it.
- **Answered corner:** the finder returns that corner with `ok` true. **Answered sheet:** all four corners `ok`
  and `quad_ok` true. Anything else is a **refusal**.
- **Error:** distance in pixels between the corner and its truth corner, on the full-resolution raster; and in metres
  (px times metres per pixel).
- **Wrong accept (sheet level):** an answered sheet with any corner more than **50 m** from truth on the ground
  (about 6 px at 150 dpi: the same bar as the 1:100k finder test, and twice the series' own stated 25 m drafting
  accuracy). Also reported, not part of the verdict: wrong accepts at 25 m and at 85 m (10 px at 150 dpi).
- **Reported:** sheets answered; refusals; per-corner median, p90, max in px and m over answered sheets; corner-level
  answer rate; the exact one-sided 95% Clopper-Pearson upper bound on the wrong-accept rate over the 50 sheets.
- **Exposure, said plainly:** the finder's gate was tuned on 60 GeoPDFs of this same series (`l7014_neatline.py` GATE
  comment: 232 edges, "median 1.7 px, p95 6.8, worst 10.1"). The sample here is a fresh random draw from the same
  series, so some sheets may be among those 60. This test does not show the finder works on another series.

## Step (b): the value reader

- **Crops:** for each of the 4 corners of each sampled sheet, an 800 x 800 px window of the raster centred on the truth
  corner moved by a random offset of up to 150 px on each axis (`random.Random(20261213)`), so the corner is 250 to 550 px
  from the window edges. The truth corner fixes only where the window sits (a position, not a value); the labels sit
  well inside any 800 px window. Corner crops from the finder's own corner are not used: a 20 px finder error is small
  against the window, and cutting at the truth keeps (b) apart from (a).
- **Controls:** 10 more crops of the same size, cut from the interior of 10 sampled sheets at least 600 px from every
  neatline side (`random.Random(20261214)`), where no corner label can appear. The right answer is "none".
- **The reader:** the Anthropic API, `claude-sonnet-5-5`, one call per crop (`scripts/l7014_gates/read_corners.py`,
  written after this commit and committed before the sitting). The call carries **only the crop image** and a fixed
  prompt (committed in that script). No expected value, no sheet name, no corner name, no neighbouring value, no country,
  no file name beyond an opaque id. It has no tools and no files, so it cannot look anything up. The prompt asks for two
  printed labels at the frame corner: `across` = the label printed above or below the frame (it names a vertical line),
  and `side` = the label printed to the left or right of the frame (it names a horizontal line), each as degrees and
  minutes (and seconds if printed), exactly as printed; or `unreadable`; or `none` if no such label is in the crop.
  Temperature, top_p and top_k are not set (the model does not take them). One call per crop, no retries on a wrong
  answer; a retry only on an HTTP error, same crop, same prompt.
- **Conversion:** `across` is read as longitude and `side` as latitude, so the reader is never told which is which in
  the sense of degrees; a swap (a label put on the wrong axis) is a wrong value.
- **Corner read:** both labels read. **Sheet answered:** all four corners read **and** the four corners form a
  rectangle: the two top corners give the same `side`, the two bottom the same `side`, the two left the same `across`,
  the two right the same `across`, the top `side` is north of the bottom, the right `across` is east of the left.
  Anything else is a **refusal** (the lattice check is part of the step, as in the 1:100k work).
- **Wrong accept (sheet level):** an answered sheet where any of its 8 values differs from truth by more than 0.01
  arc-minute (after converting the read degrees, minutes, seconds to minutes).
- **Reported:** sheets answered; refusals; corner-level reads and wrong reads; a count of refusals split into reader
  said unreadable / lattice failed; the controls (a control crop that returns a label is a **fabrication**); the exact
  one-sided 95% bound on the wrong-accept rate over the 50 sheets; tokens and cost.
- **Void rule:** 3 or more fabrications among the 10 controls means this reader makes values up from nothing; (b) is
  then void for the verdict (still reported). Planted wrongs are not used (nothing is shown to the reader to anchor on).

## Pass marks (set now)

For each step, **both** must hold, with the 50 sheets as the denominator:
1. **At least 25 answered** sheets.
2. **At most 1 wrong accept.** Bounds, exact one-sided 95%: 0 of 50 gives 5.8%; 1 of 50 gives 9.1%; 2 of 50 gives
   12.1% (fail).

**Run verdict:** PASS if (a) or (b) passes (a void step does not pass). **KILL** if neither passes, a void step
counting as not passing; then people stay in the loop for L7014 and the report says which part failed. A pass on one
step does not say the other can be skipped.

## Prediction, written first

(a) fails on coverage: the gate accepted 46% of edges on the earlier 60 sheets, and a sheet needs all four corners; I
expect 10 to 25 of 50 answered, 0 to 2 wrong accepts. (b) passes: 35 to 45 sheets answered, 0 to 1 wrong accepts; the
likeliest misses are a minute written as 15' read as 45', a faint label at a ragged scan edge, and a label shifted
by the fold of the page. A control that returns a plausible value is the likeliest way (b) fails the void rule.
Run verdict: PASS through (b).

## What happens at a disagreement

For each wrong accept in (a) or (b), the crop is looked at by eye, unblind, **after** scoring, to say why (finder took a
grid line, truth wrong, label misread, label misprinted, XMP wrong). **The count does not change.** A wrong accept caused
by a wrong truth is reported as such beside the count.

## Cost

- **USGS downloads:** free. Size is estimated in the Draw record from 5 HEAD requests. Only the 50 sampled PDFs (plus
  the reserve if used) are downloaded, one at a time, 1 request per second, after the person says yes.
- **Model calls (b):** 4 x 50 + 10 = 210 crops, one call each, `claude-sonnet-5-5` at $2 per million input and $10 per
  million output tokens (price table cached 3 Nov 2026, to be checked against the pricing page before the run). About
  1,300 input tokens per crop (800 x 800 image plus prompt) and under 100 output tokens: about 0.3 M input and 0.02 M output
  tokens, **about $1 in all, under $2 with a rerun of any HTTP errors**. No paid call is made before the person says yes.
- **Local compute:** the finder runs on one PDF at a time; minutes.

## What this cannot show

- It shows nothing about maps with no georeferenced twin; the answer here is known because NGA made these files.
- The NEATLINE truth is NGA's own drawing, not an independent person's click; the witness check above covers it.
- The printed value truth is the XMP value, not a typed reading of the print; a wrong accept can be a wrong XMP value.
  That is why each one gets a look.
- 50 sheets bound a wrong-accept rate at 5.8% (0 of 50) to 9.1% (1 of 50), not 1%.
- The reader is one model on one prompt; no second reader.
- The finder is tuned on the same series (exposure above).
- (b) is scored on crops cut at the true corner, so it does not include the finder's error; joining (a) and (b) end to end
  is a later test.

## Order of work (stage 2, waits on the person's yes)

1. Download the 50 PDFs (free); read truth; replace no-truth sheets from the reserve. 2. Witness check on 10 sheets.
3. Run the finder; write its output before opening truth. 4. Cut crops; commit `read_corners.py` and its prompt; run the
reader (needs a yes for the model calls). 5. Score once with `score.py`; write the Result section.

## Draw record

(added after the draw: counts, hashes and the sample list only)

- Drawn 9 December 2026 with `scripts/l7014_gates/draw.py` at the rule commit `dc198044`; nothing downloaded except
  headers; no model called; the draw was run once.
- Population 462 (`catalogue.json` sha256 `6811461f6b45437d395d81d35c4ef8ff71c119faabb1aa81ad452ce7f3e3d801`; sorted sheet-code list sha256
  `ddf712ea899326390270151ed1ecc63d8cfcba47b66c6f439030f33d52bbcc37`). Against the 6 Oct list: 20 codes added, 11 dropped (the store changed or the old
  parse missed them); not used.
- Seed 20261212: sample of 50 (in draw order):
  L701460541, L701461294, L701461272, L701458524, L701468383, L701468353, L701459522, L701465384, L701465322, L701463291, L701465311, L701463503, L701464504, L701466392, L701455533, L701458483, L701459472, L701461523, L701466334, L701462523, L701460484, L701466333, L701467394, L701463294, L701467352, L701461534, L701461283, L701464313, L701463314, L701462454, L701463513, L701466383, L701463293, L701465341, L701460533, L701467404, L701461481, L701461441, L701464304, L701458522, L701458514, L701466403, L701465351, L701463524, L701466371, L701466304, L701466331, L701465331, L701460263, L701457524.
- Reserve, used in this order only to replace a no-truth sheet:
  L701461493, L701464523, L701459471, L701459502, L701467354, L701464512, L701464322, L701460494, L701455521, L701458533.
- Size: 5 HEAD requests (seed 20261216) gave L701458471 8.6 MB, L701462492 10.4 MB, L701460294 9.2 MB, L701466344 8.8 MB, L701463514 9.6 MB; mean 9.4 MB. **50 sheets about 0.47 GB;
  with all 10 reserves about 0.56 GB;** the whole series about 4.3 GB. Free.
- Tools on the working machine: GDAL 3.13.3 with Python bindings (`osgeo`), `pdfinfo`/`pdftoppm` (poppler); no `mutool`,
  no `qpdf`, no PyMuPDF. The existing finder `scripts/l7014/l7014_neatline.py` runs on numpy/scipy/GDAL.
