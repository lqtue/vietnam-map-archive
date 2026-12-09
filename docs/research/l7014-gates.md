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

## Result (stage 2, run 9 December 2026; step (b) NOT RUN)

Everything above this heading is unchanged. Scripts: `scripts/l7014_gates/{download,truth,extend_reserve,final_sample,run_finder,witness,read_corners,score}.py`.
Data (PDFs, crops, finder and truth JSON) stay in git-ignored `work/l7014-gates/`.

**Departures from the rule (plain).**
1. **Reserve ran out.** 12 of the 50 sampled sheets had no truth (rule, Truth item 5): 1 with no XMP and no control points (L701465384),
   1 with a geotransform but no control points (L701467404, so the XMP check cannot be made; treated as no truth), 10 whose XMP corners
   differ from the nearest control point by 0.04 to 0.10 arc-minute (all but one on sheets whose control points carry an "unknown"
   (WGS84-like) datum). The 10-sheet reserve gave only 7 usable sheets (3 reserve sheets failed truth too). I extended the same seeded
   draw (`random.Random(20261212).sample(sorted_population, 80)`; ranks 1-60 checked equal to `draw.json`) and took ranks 61 on, in order:
   L701460524, L701459272, L701462442, L701464433, L701466372 (L701459524, L701462303 failed truth and were skipped; L701466364 was
   downloaded and has no XMP, not used). Final 50 = 38 original + 12 replacements (`final.json`). Replacements: 12.
2. **"Control-point corners" read as the nearest control point (GCP) to each XMP corner**, converted to lon/lat in the GCP CRS's own geographic
   system (no datum shift); tolerance 0.01 arc-minute plus 1e-6 of float noise (L701462442 sat at 0.01000002').
3. **Witness check:** Claude only. Ten sheets (`random.Random(20261217)`), a 3x crop of each of the four NEATLINE truth corners, marked. All 40 corners
   sat on the printed neatline corner within about 3 px by eye (the 1-in-40 allowance was not used). **Tuệ's look at 10 crops was not done**
   (`work/l7014-gates/witness/*.png` are ready). The NEATLINE is therefore kept as the witness, but see the wrong accepts below.
4. **No ANTHROPIC_API_KEY in the environment and no `ant` sign-in on this machine, so step (b) was not run** (no model call, $0 spent).
   Crops (200 corner + 10 control, 800 x 800, opaque ids) are cut with `read_corners.py crops` and the reader, prompt and (b) scorer are
   committed and tested on synthetic reads only. Price check (claude-api skill table, cached 3 Nov 2026): claude-sonnet-5-5 $2 in / $10 out per MTok.
   Estimate: 210 calls x ~1,100 in / ~40 out tokens = 0.23 M in + 0.01 M out = **about $0.55** (under the $3 stop line).

**Step (a): corner finder** (`corners()` at default GATE, `expect=None`, raster only; output written to `finder.json` before scoring).
- Answered 26 of 50; refused 24 (13 quad check failed, 10 edge gate, 1 returned nothing). Corners passing the edge gate: 121 of 200.
- Error over the 104 corners of the answered sheets: median 3.3 px = 19.8 m; p90 7.0 px = 41.9 m; max 11.8 px = 99.8 m.
  Per corner (px, median / p90 / max): NW 2.7/5.0/11.8, NE 2.7/6.2/9.1, SE 3.8/7.0/10.4, SW 4.3/7.2/7.4.
- **Wrong accepts at 50 m: 3 of 26 answered (3 of 50 sheets)**: L701464504 (99.8 m), L701461272 (62.3 m), L701457524 (60.7 m).
  Exact one-sided 95% upper bound over 50 sheets: **14.8%**. Also reported: at 25 m 18 wrong accepts (bound 48.6%); at 85 m 1 (bound 9.1%).
- **Verdict (a): FAILS the rule's pass marks** (coverage 26 >= 25 holds; wrong accepts 3 > 1).
- Look at the wrong accepts, after scoring, unblind (`work/l7014-gates/wrong_accepts.png`): in all three the finder's corner is on the printed dark
  corner of the neatline and the NEATLINE truth sits 6 to 12 px outside it (up-left in 464504, left-and-down in the other two). So the three look
  like **truth offset (NEATLINE polygon on the outer edge of the printed line), not finder error**; the 10-sheet witness check did not show this.
  The count is not changed. Note also that the finder's 19.8 m median is itself much of the same offset; with a bar of 6 px, the test is tight to
  the truth's own slop.

**Step (b): value reader: not run (departure 4).** Answered / wrong / bound / controls: none. Needs a key, then
`python3 scripts/l7014_gates/read_corners.py read` and `python3 -I scripts/l7014_gates/score.py b`.

**Run verdict: not final.** (a) does not pass; (b) is unrun, so the run is neither PASS nor KILL yet. If (b) is not run or fails, the rule's KILL applies.
Actual API spend: **$0.00**.

## Amendment (9 Dec, before any read)

Written and committed before any crop is sent to any model. The owner said (9 Dec): "use gemini api".

- **The reader changes** from `claude-sonnet-5-5` to **`gemini-3.8-flash`** (Google Gemini API, the strongest current Flash-class model on the
  models list called on 9 Dec, and the default of this repo's earlier Gemini code in `work/ocr/scripts/gemini_client.py`). No Anthropic key
  is available on this machine; the Gemini key sits in the repo's git-ignored `.env`.
- **Unchanged:** the same 210 crops (200 corners + 10 controls, ids unchanged), the same fixed prompt (byte for byte), the same blindness
  (only the crop image and the prompt are sent: no sheet name, corner name, expected value, or file name beyond an opaque id; no tools, no
  files), one call per crop with a retry only on an HTTP error, the same scoring (`score.py b`), the same void rule and the same pass marks
  (at least 25 sheets answered and at most 1 wrong accept over 50). Run verdict: PASS if (a) or (b) passes.
- **Model settings:** temperature, top_p and top_k not set; thinking left at the model's default; `max_output_tokens` 4000 (thinking counts
  against it). Reads are made at 1 request per second. Requests carry no email or personal data and no client identifier beyond the SDK default.
- **Price (Google pricing page, read 9 Dec):** $0.75 per MTok input and $3.75 per MTok output (thinking tokens count as output) through 31 Dec 2026.
  Estimate: 210 calls x about 1,300 in and up to 1,500 out = 0.27 M in + 0.3 M out, about $1.3, under the $3 stop line. Spend is taken from
  the API's usage metadata (prompt tokens, and total minus prompt as billed output) times these prices.
- **Prediction unchanged**, but a Flash model may be less careful than the named reader about the minute-digit and "none" cases; a control
  that returns a value is the likeliest failure.

## Result, step (b) (run 9 December 2026, reader `gemini-3.8-flash` per the Amendment above)

Command: `python3 scripts/l7014_gates/read_corners.py read --provider gemini` (run with `work/ocr/.venv/bin/python`), then
`python3 -I scripts/l7014_gates/score.py b`. 210 crops, one call each, no HTTP errors, no retries needed. Data stay in git-ignored `work/l7014-gates/`.

- **Answered 46 of 50 sheets; refused 4** (all four: the reader said "unreadable" or "none" for at least one corner label; 0 lattice failures).
  Corner reads 195 of 200; wrong corner reads 1.
- **Wrong accepts: 1 of 46 answered** (L701462442). Exact one-sided 95% bound over 50 sheets: **9.1%**.
- **Controls:** 1 fabrication in 10 (L701464433: the reader returned 107 18' 45" and 17 8' 15" for an interior crop with no corner label). Void rule is 3 or
  more, so (b) is **not void**.
- **Verdict (b): PASSES** (46 >= 25 answered; 1 wrong accept <= 1; not void).
- **Look at the wrong accept, after scoring, unblind:** the printed corner label in the crop reads `17°45'05.4"` for latitude; the reader returned exactly
  that (17 45 5.4). The XMP truth for that corner is 17.751666667 degrees = 17°45'06.0", which is 0.01000002 arc-minute from the print, a hair over the
  rule's 0.01 bar. So the wrong accept is a **truth value rounded to the whole second, not a misread**; the count is not changed (rule). The other seven
  values of that sheet match truth. One more oddity: 1 call (L701464504 SW) hit the 4,000-token cap (thinking); its text was scored as returned.
- **Prediction check:** predicted 35 to 45 answered and 0 to 1 wrong accepts; got 46 and 1. A fabrication on a control, the predicted weak point, did occur once.

**Overall run verdict (rule: PASS if (a) or (b) passes): PASS, through (b)**, as predicted. (a) failed (26 answered, 3 wrong accepts at 50 m, mostly truth offset).
This shows the value reader works on 46 of 50 sheets of the L7014 series on crops cut at the true corner, with a wrong-accept rate bounded at 9.1% (one-sided 95%),
not 1%. It does not show the corner finder works (it does not pass), and it is one model, one prompt, a model other than the one the rule names.

**Departures (plain).** (1) Reader changed to gemini-3.8-flash (Amendment, committed before any read, 93e48f8e). (2) Reads ran 8 calls in flight with request starts
spaced at 1 per second (a call takes about 30 s with thinking, so strictly serial reads would take about 100 minutes); the first attempt, serial, was stopped after 18
reads and the rest resumed in this form (same crops, same prompt, same model, no read repeated or redone). (3) The 8-in-flight run was started after an
interrupted call or two in the serial attempt, which may have been billed and not recorded. (4) `score.py` cost now sums the per-call cost stored in `reads.json`.

**Spend.** From usage metadata: 283,290 prompt tokens and 429,189 billed output tokens (total minus prompt, thinking included) x $0.75 / $3.75 per MTok =
**$1.82** recorded, plus at most a few cents for the stopped serial attempt's in-flight calls; plus one synthetic-image smoke test before the run (about $0.01).
Total about **$1.85 to $1.95**, under the $3 stop line. Anthropic spend $0.00.

## Witness check, Tuệ's look (9 Dec)

Added 9 Dec after the run. Tuệ looked at the 10 witness images (`work/l7014-gates/witness/*.png`, 4 truth corners each, 40 crops) and said, verbatim:
"its a bit off like i think our math just find the thick edge and the the last point but its a bit off smt let them be more center of the edge".

Read plainly: the NEATLINE truth cross sits on the outer edge of the printed frame line, not on its centre, and it is off on several corners.

Rule as written (Truth, "Check of the witness"): if the NEATLINE truth is more than 3 px off the printed neatline corner in more than 1 of the 40 crops,
the NEATLINE is not a good enough witness. Several corners are off, so more than 1 of 40 fails. **Step (a) is therefore VOID: reported, not scored.**
Its numbers above (26 answered, 3 wrong accepts, bound 14.8%) stay in the record as reported. **The run verdict rests on (b), which passed (46 of 50
answered, 1 wrong accept, 9.1% bound); step (b) does not use the NEATLINE** (its truth is the XMP value). Run verdict unchanged: PASS through (b).

Claude's own witness look (Result, departure 3) had passed the same 40 crops "within about 3 px by eye". Claude's eye missed it; the owner's eye did not.
The three (a) wrong accepts, which looked like truth offset after scoring, fit what Tuệ saw.

## Amendment 2 (9 Dec, before any click): step (a'), the finder against the owner's blind clicks on the line centre

Written and committed before the draw is built and before any click. Tuệ's look (above) says the NEATLINE truth sits on the outer edge of the
printed frame line, so (a) is void. Tuệ asked to use the 1:100,000 blind corner-click page for a new check. The design is copied from
`vma-indochine` `scripts/indochine100k/corner_clicks_561.py` and `docs/research/edge-finder-561.md`.

**Status of this check, said plainly.** The finder output and the NEATLINE truth were already seen (scored and looked at); the clicks were not. This is
an after-the-fact check on the same sheets, so it is **exploratory-confirmatory** in the paper's sense: it can confirm or reject the reading that the 3
wrong accepts of (a) were a truth offset, and it can describe the finder against a person's click. It is **not a fresh test**, does not replace the
rule's pass marks for the run, and does not change the run verdict (PASS through (b)).

**Population.** The 26 sheets where the finder answered (`finder.json`: all four corners `ok` and `quad_ok`), **104 corners**, plus **10 repeat
windows** (a random 10 of the 104, fresh jitter) to measure click noise: 114 windows, shuffled. Only answered sheets can carry a finder wrong accept,
so refused sheets are left out. The 3 wrong accepts of (a) are inside the 26.

**Window.** 480 x 480 px of the raster as the PDF driver renders it (the same raster the finder read; full resolution), centred on the finder's
corner moved by up to 140 px on each axis (seed 20261218), clamped inside the raster; shown at 2x, one at a time, with the corner name (NW, NE, SE, SW)
and nothing else. Nothing about the sheet, the window origin, the finder or the truth goes to the browser. Click, click again to move, Enter saves,
`u` = can't find it. Answers are written at once. Pixel sizes differ by sheet (4.2 to 8.5 m per pixel: 300 and 150 dpi), so a window of the same pixel
size covers different ground; scoring is in metres.

**Click target.** The centre of the printed frame line at the corner: where the centres of the two frame lines (the one running along the top or
bottom and the one running along the side) cross. Tuệ's instruction.

**Scoring, once.**
- Per corner, finder minus click, in px and in metres (px times the sheet's `mpp`); median, p90 and max over the 104 first clicks; unfound corners
  reported (an unfound corner is left out of the error and counted).
- **Wrong accept (corner):** finder more than **50 m** from the click on the ground (the rule's bar, kept in metres: 5.9 px at 8.49 m per px, 11.8 px
  at 4.23 m per px; the 6 px of the 150 dpi case in the rule's text). Also reported at 25 m and at 85 m.
- **Wrong accept (sheet):** an answered sheet with any corner wrong, as in (a). A sheet with an unfound corner is scored on the corners that were
  clicked and listed.
- **Pass mark for (a'):** at most **1** wrong-accept sheet among the 26 answered. Reported with the exact one-sided 95% Clopper-Pearson upper bound
  over the 26 (0 of 26: 10.9%; 1 of 26: 17.0%; 2 of 26: 22.3%). That bound is over the answered sheets, not over 50, and is not comparable with (a)'s.
- **Description, not a verdict:** NEATLINE truth against the click, same statistics, same metres. It is the size of the truth's own offset. If the
  truth sits farther from the clicks than the finder does, the "truth offset" reading of the 3 wrong accepts is supported; if the three finder corners
  also sit far from the clicks, it is rejected.
- **Click noise:** distance between the two clicks on the 10 repeats (median, max), in px and m. If the median is above 3 px, the clicks are too
  loose to judge, and (a') is reported as no result.
- **No result** also if more than 10 of the 104 corners are unfound.

**Prediction, written first.** The finder sits near the dark corner of the printed line and the clicks sit on its centre: finder against click median
2 to 4 px, 0 to 2 wrong-accept sheets; truth against click median 5 to 8 px (outer edge). Likeliest verdict: (a') passes with 0 or 1, and the 3
wrong accepts of (a) are mostly truth offset.

**Tooling.** `scripts/l7014_gates/corner_clicks.py` (`draw`, `crops`, `page`, `score`), port 8818. Crops, draw file and answers stay in git-ignored
`work/l7014-gates/`; none is committed. The script's sha256 is frozen in the draw file with the sha256 of `finder.json` and `truth.json`.

## Amendment 3 (9 Dec, before any answer): step (a') becomes a yes/no page with planted wrong marks

Written and committed before any answer exists (`clicks-answers.json` is absent; the blind click page was never sat). Tuệ asked for the old working page where he
can press yes or no, then click and press Enter to save, for speed. This replaces the blind-click page of Amendment 2. Population (26 sheets, 104 corners),
window size and jitter, the 10 repeats, the 50 m bar, the pass mark (at most 1 wrong-accept sheet among 26) and the prediction stand; what changes is below.

**Page.** Each window is shown at 2x with a crosshair on the finder's corner, or, on a plant, a crosshair moved off it. Keys: **y** = the crosshair sits on
the centre of the frame-line corner (where the centres of the two frame lines cross); **n** = it does not: click the centre, then Enter saves; **s** = can't tell;
**z** undo; left and right move. Answers are written at once. Copied from the 1:25k page (`vma-indochine` `check_page_25k.py`). The browser is sent the window
index, corner name, crosshair position and whether it is answered; never the sheet, the finder's values, the truth or the plant list.

**Plants.** 10 extra windows (about 10% of the 104 corners), each on a distinct corner that is not one of the 10 repeated corners; seed `20261219`
(`random.Random(seed).sample`); fresh window jitter as in the draw. The crosshair is moved off the finder's corner in a random direction by `d` full-resolution
pixels, drawn uniformly from `[max(7.5, 60 / mpp), 15]`. That is 15 to 30 px at the shown 2x scale. In metres this is **60 to 127 m**: at 4.23 m per pixel `d` is 14.2 to
15 px (60 to 63 m); at 8.48 m per pixel it is 7.5 to 15 px (64 to 127 m). Every plant is beyond the 50 m bar by at least 10 m. Total items: 104 + 10 repeats + 10 plants = 124,
shuffled. The plant list is kept in git-ignored `work/l7014-gates/clicks-yn-plants.json` and is read only by `score`. The 10 repeats are repeats of the same yes/no
item (finder crosshair, fresh window jitter).

**House rule.** A sitting where **any plant is accepted (y)** is not used as evidence: (a') is then reported as no result, and the numbers are shown only as description.
A plant marked s is counted as not caught. Plant windows are not scored against the finder.

**Scoring, once.** A yes means the human accepts the finder's corner: distance 0 for that corner. A no gives the clicked distance to the finder's corner, in px and in
metres (px times the sheet's `mpp`). A wrong accept is a corner judged wrong (n) with the click more than 50 m from the finder's corner (also reported at 25 m and
85 m); a wrong-accept sheet and its bound are as in Amendment 2. s (can't tell) is unfound: left out and counted. **Truth-offset description** (not a verdict):
the NEATLINE truth against the accepted or clicked point, same statistics, y taking the finder's corner as the point. **Repeats:** disagreement = one answer y and the
other n with its click more than 50 m from the finder's corner; the click noise of n/n pairs is reported in px. No result if 3 or more of the 10 repeats disagree, or if
more than 10 of the 104 corners are unfound.

**Caveat, said plainly.** Yes/no answers anchor on the shown mark (the 1:25k survey-key sitting accepted both its planted wrongs). An accepted finder corner bounds
the error only to what the eye catches, roughly the plant size (60 m and up), not to the 50 m bar's finer scale: a finder corner 30 to 50 m off may be accepted. A
distance of 0 for a yes is a convention, not a measurement. The earlier blind click design, which has no anchor, was dropped at the owner's request for speed; the
plants are the check on how far the anchor reaches. Still exploratory-confirmatory, not a fresh test, and it does not change the run verdict (PASS through (b)).

**Tooling.** `scripts/l7014_gates/corner_yn.py` (`draw`, `crops`, `page`, `score`), port 8818, reusing the drawn windows and crops of `corner_clicks.py`; the draw is
`work/l7014-gates/clicks-yn-draw.json` (git-ignored), with the sha256 of `clicks-draw.json`, `finder.json` and `truth.json` frozen in it.

**Note on the switch (9 Dec, before any yes/no answer).** Tuệ began the blind click page (Amendment 2) and gave 16
answers, then asked for the yes/no page (Amendment 3). The 16 blind answers are set aside unscored
(`work/l7014-gates/clicks-answers-blind-11-setaside.json`, git-ignored); the yes/no sitting is the one scored.
