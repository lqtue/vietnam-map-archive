# Georeferencing the Indochina 1:100,000 map series (1900-1959) from its printed Bonne grid: a datum offset and a blind assessment of geodetic accuracy

*Draft 3, 2026-12-08 (method maths, appendices, 1:25,000 test). Not for posting. Draft 1 is in git history (commit before this one). Every number has a row in
`claim-ledger.md`; literature claims rest on `lit-search/screen.md` and `writing-models.md`. **[CHECK]** = waits on a
source read in full or a page image; **[PENDING]** = waits on a run or a decision.*

Lê Quang Tuệ (Vietnam Map Archive)

## Abstract

Historical topographic series are now used to measure land-use and settlement change, and a misplaced sheet turns
into false change. Series are usually placed from the corner coordinates in a catalogue or on the sheet, and the
result is judged by residuals at the control points. That check measures how well a sheet fits its own frame
(planimetric accuracy); it cannot see an error that every sheet shares, such as a wrong survey origin, or a sheet filed
under the wrong number. We placed both editions of the Service Géographique de l'Indochine 1:100,000 map (580
catalogue rows, 1900-59) from what each sheet prints: a 37.5 x 50 km Bonne grid with its kilometre values at the frame
corners. Reading the print moved 11 sheets that the catalogue had filed 37.5-78 km away. Three checks that share no
input (features clicked on today's map, a fit to modern heights, and the survey's written record) put both editions about
500 m west of the ground, 5 mm on the paper; records of the time trace two-thirds to four-fifths of it to an
origin longitude found wrong in 1928-33 and left uncorrected on purpose. With one shift per edition fixed in advance, blind tests on randomly drawn sheets, pass
marks written before any point was clicked, gave median sheet errors of 201 m (95% interval 123-304; 27 sheets) and
190 m (135-260; 20 sheets), about 2 mm at map scale. Both tests pass on sheets with findable features and would fail if
the quarter of sheets without them counted as bad. The same shift, predicted from the 1:100,000 and fixed before the
draw, then passed a blind test on a different series, the 1:25,000 of Tonkin (10 random sheets: closer on 10 of 10,
median 534 to 77 m; fitted +505 m against +480 m predicted). We report the checks that failed, among them a per-sheet correction
that passed two point tests and broke the joins between sheets.

## 1 Introduction

Old topographic series are among the few sources that record a whole country's land at one date. They are now read at
scale: Barthelme et al. (2025) extracted land use from the US Army 1:50,000 sheets of Vietnam and Laos (1963-73) to
measure forest loss since the war. That use depends on where each sheet is placed. The authors note that remaining
georeferencing error "can lead to overestimates of change in pixel-level analysis", and for that reason held back
their pixel-to-pixel change statistics. Placement error sets what change can be claimed.

Series are placed in bulk from coordinates the sheets already carry. The US Geological Survey's collection of about
190,000 historical sheets is placed by software that finds the printed control marks, ties them to their stated
coordinates "in the original map datum", and accepts a sheet if every control point falls within one line width of
where the fit puts it (Allord et al. 2014). Library and archive portals do the same from catalogue corners (Meijers and
Schoonman 2024; Lê 2026a). The quality figure that results is a residual at the control points, the usual measure in
the field (Kaim et al. 2014).

Following Blakemore and Harley (1980), Jongepier et al. (2016) separate a map's *planimetric* accuracy (distances and
shapes within the map) from its *geodetic* accuracy (where the map sits in a global frame). A control-point residual
measures the first. It cannot measure the second, for two reasons. If the survey's origin was wrong, every sheet
carries the same error and the residuals do not move. And if the catalogue files a sheet under the wrong number, its
corners are still well-formed, and the sheet fits its wrong cell perfectly. In both cases the placement agrees with
itself and is wrong.

The first problem is known. Affek (2013) warns that leaving out the datum transformation "may be a shift of several
hundred meters between historical and contemporary map (which is very often blamed on inaccuracy of old maps)", and
work on the Habsburg and Hungarian surveys recovers the datum from archival records or fits its parameters (Timár
2023; Gede et al. 2022). How such a correction is judged is the weak point. Gede et al. chose the parameters that
"minimize the misplacement"; Lieskovský et al. (2025) validate by leaving out one control point at a time. Accuracy
standards ask for check points produced independently of the data tested (see Ruiz-Lendínez et al. 2019), and Janata
and Cajthaml (2020) held out about fifty points. In our search (§2) we found no historical series whose final
placement was tested on points drawn at random, with pass marks fixed before scoring.

This paper places both editions of the Indochina 1:100,000 map, a series with no published datum parameters, and
tests the result that way. It makes three claims:

1. **The print places the sheet.** Both editions are cut on one printed Bonne grid, and each sheet prints its cell at
   its corners. Reading the print, rather than the catalogue, places every sheet in its cell and exposed 11 filing
   faults of 37.5-78 km.
2. **The shift is real, shared and partly explained.** Three checks that share no input measure the same shift of
   about 16" of longitude (480-514 m). The survey's own account (SGI 1931) and the Survey of India's report for 1947 explain
two-thirds to four-fifths of it: the origin longitude was known to be wrong and was kept.
3. **The placement holds on random sheets, under rules set first.** Blind tests give median sheet errors near 200 m
   on both editions, and the failures, including a correction we withdrew, show where the claim stops.

Section 2 places the work in the literature; §3 describes the map and what is known of its datum; §4 the method; §5
the results by claim; §6 what failed; §7 discusses the results against earlier work; §8 states the limits.

## 2 Related work

The search behind this section is logged in `lit-search/` (OpenAlex, two rounds, rule written first). Series
georeferencing from content, corners, graticules and sheet numbers was reviewed in Lê (2026a) and is not repeated here.

**Placing series from their coordinates.** Most bulk methods find the frame or the printed graticule and attach the
coordinates the series defines: by sheet number and a layout table (Gede and Varga 2021; Gede et al. 2022), by
graticule intersections (Burt et al. 2019; Heitzler et al. 2018; Allord et al. 2014), or by neatline corners and a
sheet index (Meijers and Schoonman 2024). Content-based methods match symbols or keypoints to modern data (Luft and
Schiewe 2021; Vaienti et al. 2025). Multi-sheet adjustment uses the shared edges as constraints (Janata and Cajthaml
2020; Kuna et al. 2024). All of these place a sheet in the frame its makers used. Our tick-reader preprint (Lê 2026b)
measured how often a machine reader of printed coordinates accepts a wrong value; here the printed values are read
from crops and checked against the grid.

**Datums of historical series.** Where the native datum is known, a series is moved to a modern frame by a published
transformation; where it is not, the datum is reconstructed. Affek (2013) gives the steps for the Austrian surveys of
Galicia, notes that no transformation was published for that area, and names the prime-meridian conversion as a trap.
As summarised by Affek, Molnár and Timár (2009) find that independent astronomical networks of the Habsburg surveys
disagree by up to 250 m. Timár (2023) identifies the First Military Survey's
projection from the records of the survey itself. Gede et al. (2022) read the Hungarian 1951-53 datum from a 1952 paper
written under censorship and chose parameters that reduce the misfit. Barthelme et al. (2025) place the US 1:50,000
Vietnam sheets in the Indian 1960 datum. We found no published account of the datum of the Service Géographique de
l'Indochine's series; our one written source is a report by the Survey of India (1948).

**Judging a placement.** The common figure is the residual at control points (Kaim et al. 2014; Allord et al. 2014),
sometimes with leave-one-out (Lieskovský et al. 2025). Favretto (2012) proposes check points against the ground as
metadata for each georeferenced map. Point standards such as the US NSSDA ask for at least 20 check points that are
independent of the tested data; Ruiz-Lendínez et al. (2019) show that 20 is often too few. Lê (2026a) set out why a
check that shares the method's input cannot detect the method's error. In geography more widely, reproductions are
urged to test a study's internal validity, not only to rerun its code (Kedron et al. 2024). We
add a test of the final placement on randomly drawn sheets, with the rule committed before the data, and with the
sheets that could not be scored reported both ways.

## 3 Material

**The two editions.** The Service Géographique de l'Indochine (SGI) published the 1:100,000 map of Indochina in two
editions. The first (1900-47) and the second (1947-59) are catalogued in CartoMundi as series 325 and 561, with 220 and
360 rows. Most rows are half-sheets (west or east); some are whole sheets or odd sizes. The scans were made by IGN and
deposited in Nakala under CC BY 4.0. Vietnam Map Archive (VMA) holds a copy of each scan and its catalogue record.

**What a sheet prints.** Each frame prints grade lines (centesimal grades from Paris) and, at the corners, kilometre
values on a Bonne projection (Clarke 1880 ellipsoid, central meridian 115 grades east of Paris, standard parallel near
17.1°N). The kilometre values step by 37.5 km east-west and 50 km north-south: one sheet, one cell. Many sheets also
print the sources of their survey in the margin: ground survey, air-photo sketch, or photo mosaic.

**What is known of the datum.** No sheet names its datum, and we found no modern study of it (§2). Two sources of the
time describe it. The SGI's own account (SGI 1931, pp. 18-19 and 34) gives the frame: Clarke 1880 ellipsoid; origin
the Mirador (belvedere) of Hanoi, its latitude observed in 1903 and its longitude carried by triangulation from the old
Haiphong observatory, which had been tied to Hong Kong by telegraph in 1887; a Bonne projection whose Y axis is the
meridian 115 grades east of Paris "qui passe à Hanoi" and whose X axis is tangent to the parallel 19 grades (17.1°N);
and a kilometre grid whose rectangles "servent de limites aux coupures" of the sheets. It then states the error. Phu
Liên observatory, whose position was fixed "avec très grande précision" in 1928, shows that "la longitude du Mirador
devrait subir une correction la reportant vers l'Est de 0 seconde de temps 848, soit 400 mètres environ". To avoid
moving every meridian on maps already published, "on garde dans les calculs et pour la publication des cartes les
longitudes primitivement adoptées". 0.848 s of time is 12.72" of arc, or 367-386 m across the map's latitudes.

The Survey of India's
technical report for 1947 describes the French triangulation (Part III, Sec. I, para. 4, pp. 10-11; also p. 16).
It names the same origin and a longitude fixed in 1902 through a rapid triangulation from Haiphong, whose longitude came
by telegraph from Cape St Jacques and Singapore. Wireless time signals in 1930 and 1933 showed that longitude to be
11.25" in error, yet "all triangulation in Indo-China is, however,
based on the 1902 value". Later in the chapter the report says the French values "need increasing by 11″": the printed
longitudes are too small, so a sheet placed from them lands west of the ground, by 325-341 m. The report also notes that the network was never adjusted, being "good enough for mapping on 1/100,000
scale". It is a British account of French work, read from an OCR copy.

The two sources agree on the cause, the direction and the decision to leave the maps as drawn. They differ on the size
(12.72" against 11.25", about 45 m) and on how the 1902 longitude reached Hanoi (from Hong Kong, or from Singapore by
Cape St Jacques). The SGI figure rests on the 1928 Phu Liên observation, the Survey of India's on those of 1930 and
1933; we do not know which the SGI adopted later. A 1939 SGI review adds that the hurried survey work could not
"malheureusement" be given "partout la même valeur" (Solichon 1939, f. 4).

**A second series, for an out-of-sample test.** The SGI's 1:25,000 of Tonkin and Thanh Hóa (1903-43) is printed in
half-sheets of 0.10 x 0.125 grades, with the grade values of the frame printed at its corners and no kilometre grid.
VMA holds 143 public half-sheets; none had been placed. We found no source that states its geodetic basis; if it was
computed from the same triangulation, it should carry the same origin error, and §5.4 tests that.

**The placements before this work.** The second edition had been placed from the catalogue's grade values, each frame
drawn as a north-up box. Of the first edition, 159 sheets had been placed from their printed grade lines and 61 not at
all (faint lines, sea, notched frames).

## 4 Method

The method has five steps (Figure 1); Appendix A gives them as a pipeline with the gate that ends each step. Each test
in §5 has a rule file in the repository, committed before the data it judges: what is drawn, what is clicked, how it is
scored, and the pass marks. Where a rule was written after a result, we say so. One reader (the author) made every click.

**4.1 Coordinates.** The sheets print angles in centesimal grades east of Paris. A printed longitude $G_\lambda$ and
latitude $G_\varphi$ convert to degrees east of Greenwich as

$$\lambda = 0.9\,G_\lambda + \lambda_P, \qquad \varphi = 0.9\,G_\varphi, \qquad \lambda_P = 2.3372291667^\circ ,$$

where $\lambda_P$ is the longitude of the Paris meridian (2°20′14.025″). The kilometre values are coordinates on a Bonne
projection of the Clarke 1880 (IGN) ellipsoid ($a = 6\,378\,249.2$ m, $1/f = 293.4660213$, $e^2 = 2f - f^2$) with
central meridian $\lambda_0 = 115^\mathrm{g}$ east of Paris ($105.8372291667^\circ$ E) and standard parallel
$\varphi_1 = 19^\mathrm{g} = 17.1^\circ$ N. With $m(\varphi) = \cos\varphi / \sqrt{1 - e^2 \sin^2\varphi}$ and $M(\varphi)$
the meridian arc from the equator (Snyder 1987, pp. 138-140 **[CHECK]**),

$$\rho = \frac{a\,m(\varphi_1)}{\sin\varphi_1} + M(\varphi_1) - M(\varphi), \qquad
\theta = \frac{a\,m(\varphi)\,(\lambda - \lambda_0)}{\rho},$$
$$E = \rho \sin\theta, \qquad N = \frac{a\,m(\varphi_1)}{\sin\varphi_1} - \rho\cos\theta .$$

The printed values are $X = E + x_0$ and $Y = N + y_0$ with $x_0 = 700$ km and $y_0 = 1\,000$ km, the offsets under
which the second-edition corners fall on one lattice of $37.5 \times 50$ km cells (§5.1). The latitude and longitude
values are used as printed: the Clarke 1880 graticule of the time is read as if it were WGS 84, and the difference
between the two frames is left inside the measured shift (§4.5). The projection is computed with PROJ
(`+proj=bonne +lat_1=17.1 +lon_0=105.8372291667 +x_0=700000 +y_0=1000000 +ellps=clrk80ign`).

**4.2 Neatline corners.** A sheet's control points are the four corners $\mathbf{p}_k$ ($k$ = NW, NE, SE, SW, in scan
pixels) of its inner neatline. On the second edition a corner finder proposed them; it was tested twice on fresh sheets
(§6), refined, and then corrected by hand on 38 sheets (151 of 152 corners). On the first edition three finders were
built and tested on fresh sheets; the third, which may decline to answer, passed (it answered 9 of 15 test sheets, median
error 1.6 px, worst 3.3 px, no wrong answer), and each of its answers was checked by eye. All other corners were clicked. A finder is accepted only if
it passes a pixel bar on blind corner clicks; a refusal counts as no answer, never as an error.

**4.3 The printed cell.** Each sheet's cell $[X_W, X_E] \times [Y_S, Y_N]$ is read from the kilometre values printed at
its corners. A standard sheet satisfies $X_E - X_W = 37.5$ km and $Y_N - Y_S = 50$ km; odd frames, wider or taller than
one cell, are placed by the values at their own corners. The cell read from the print is checked against the
catalogue's cell and the neighbours' cells; a sheet whose printed cell differs from its catalogue cell is a filing fault
(Table 1), fixed only with the person's yes.

**4.4 From cell to ground.** For $(u, v) \in \{0, \tfrac14, \tfrac12, \tfrac34, 1\}^2$, the pixel point $\mathbf{p}(u,v)$
is the bilinear blend of the four $\mathbf{p}_k$, and the grid point $\mathbf{g}(u,v) = (X_W + u(X_E - X_W),\;
Y_N - v(Y_N - Y_S))$. Each grid point is taken through the inverse projection, $(\lambda, \varphi)(u,v) =
\mathrm{Bonne}^{-1}(\mathbf{g}(u,v) - (x_0, y_0))$, and the shift of §4.5 is added. The 25 pairs
$\mathbf{p}(u,v) \mapsto (\lambda, \varphi)(u,v)$ define the placement, stored as a thin-plate spline (Allmaps), with
the neatline as its mask. A rectangle on the Bonne grid is turned and sheared on the ground by an angle that grows
with $\lambda - \lambda_0$; that the grid placement should follow this, rather than a north-up box, was
tested before use: the hand points show the predicted turn (§5.1).

**4.5 One shift per edition.** Every sheet of an edition takes one horizontal translation $\boldsymbol{\delta} =
(\delta_e, \delta_n)$ in metres, applied after the inverse projection, $\lambda \mathrel{+}= \delta_e / (R_N \cos\varphi)$,
$\varphi \mathrel{+}= \delta_n / R_M$, with $R_N, R_M$ the prime-vertical and meridian radii. It was fixed before the
blind test: $\boldsymbol\delta = (+514, -27)$ m on the second edition (from the height fit, §4.6, §5.2) and
$(+480, -26)$ m on the first (from the second-edition map-feature clicks, both rounds pooled, 59 points, §5.2; the
first edition was not assumed to share it and was tested for it, §5.3). No point used in a test enters the placement.
A per-sheet translation or a three-parameter datum would fit better in-sample; each was tested against the flat shift
with a bar set first and rejected (§5.2, §6).

**4.6 The height witness.** For each hilly sheet the scan is reduced 3 times. A line field is built from the sheet's
colours: with $c = R - B$ (red minus blue) and $\tilde c$ its local median (15 px), $d = c - \tilde c$ and
$F = G_{2} * \max(d, 0) - G_{2} * \max(-d, 0)$, so brown relief lines are positive and blue drainage negative
($G_\sigma$ a Gaussian of $\sigma$ reduced pixels); $F$ is kept inside the neatline, inset by 25 reduced pixels. The modern
elevation $z$ (Copernicus GLO-30) is resampled into the sheet's pixel frame under its placement and band-passed,
$D = G_4 * z - G_{12} * z$ (ridges positive, valleys negative). The sheet's own offset is the translation
$\hat{\mathbf t} = \arg\max_{\|\mathbf t\|_\infty \le 80} \mathrm{NCC}(F, D_{\mathbf t})$, about $\pm 2$ km, converted to
metres east and north. The fit is accepted only if its peak beats every null: the same search with $D$ displaced by
6, 9 and 12 km in each of 8 directions (24 nulls; a null over sea or flat ground is skipped). The edition shift is the
median of the accepted sheets' offsets, with a 95% interval from 5,000 bootstrap resamples of sheets.

**4.7 The map-feature witness.** A reader clicks a feature on the sheet and the same feature on OpenStreetMap or
imagery; the offset of each pair is $\mathbf{x}_\mathrm{ground} - \mathbf{x}_\mathrm{placed}$ in local metres. The
written sources (§3) are the third witness. The three share no input: the first uses features and one reader, the
second heights and no reader, the third neither.

**4.8 Joins.** Before any sheet moved, its edges were shown beside its placed neighbours and looked at by eye. This
step was added after a correction failed at the edges (§6). A machine score for joins was built and failed its own
gate (Appendix A); joins stay a person's look.

**4.9 Blind tests.** Sheets are drawn at random, with a committed seed, from those with no earlier click. For each
sheet the reader clicks one feature in each of 3 randomly ordered quarters of the frame and the same feature on today's
imagery, which opens at an offset of 0.8-2.0 km in a random direction so it cannot show the placement. A sheet's error
is $e_s = \mathrm{median}_j \lVert \mathbf{x}_{sj}^\mathrm{ground} - \mathbf{x}_{sj}^\mathrm{placed} \rVert$ over its
points; a sheet with fewer than 2 points is left and replaced from a reserve, and every verdict is also stated with the
left sheets counted as failures. The test statistic is the median of $e_s$ over sheets, with a 95% interval from
10,000 bootstrap resamples of sheets (seeded); the pass marks are on that median, its upper bound, the share of sheets
over 600 m, and the share closer than the comparison placement. Repeat points, drawn from the reader's own earlier
clicks and shown again later, measure the reader's repeatability. Appendix B lists every statistic and its rule file.

![Figure 1](figures/fig1.png)

*Figure 1. The method on one sheet, Kralanh (W) of the first edition. (1) The four neatline corners. (2) The top-left
corner prints its place on the grid: 300 km west and 350 km south of the origin. (3) That is one 37.5 x 50 km cell; the
catalogue had placed the sheet 78 km east (dashed). (4) On the ground after the inverse projection and the one shift,
with the catalogue's box dashed; neighbouring sheets in grey, the scan drawn north-up for display. Scan: Service
Géographique de l'Indochine, digitised by IGN, Nakala, CC BY 4.0.*

## 5 Results

### 5.1 The print places each sheet

On the second edition, 291 standard sheets sit on one lattice of 37.5 x 50 km cells, their centres a median 15 m from
the lattice. The first edition turned out to be cut on the same cells: 188 clicked corners sit a median 32 m east and
30 m north of a grid line. We found this only after the reader pointed at the kilometre hooks at the corners; it is a
finding, not a test. The corner values read from crops on 140 first-edition sheets gave the expected cell on 139; the
one that did not was a filing fault.

The grid placement was tested against the old one before use (second edition, rules first). Hand points on 24 sheets
show the turn the Bonne projection predicts: the turn fitted to each sheet's points, against the turn predicted for
it, has a slope of 1.13 (95% interval 0.99-1.78, pass if it holds 1 and not 0), and 22 of 24 sheets turn the predicted way;
and the median point error fell from 266 m to 173 m, closer on 22 of 24 sheets, with the shift left one sheet out.
Fitted to modern heights, the spread of per-sheet shifts about their median fell from 103 m to 66 m.

Reading the print exposed sheets filed under the wrong cell (Table 1). Each sits in the catalogue at a well-formed
position one or two cells away, and would pass a control-point check there.

*Table 1. Filing faults found by reading the printed corner values.*

| Edition | Sheets | Off by |
|---|---|---|
| 2nd | Kralanh W and E, Banteai Srei W and E, Khong (W), Plei Ku (E) (filed as Ya Li (E)) | 75 km |
| 2nd | Ban Khana (W) | 37.5 km |
| 1st | Xieng-Khouang (W), Phu-Diên (W) (west and east halves swapped) | 37.9 km |
| 1st | Kralanh (W), Pnom Koulen (E) | 78 km |

Two first-edition records pointed at the wrong scan: "Cap St. Jacques (E)" held sheet 22 W, and "Ke-Bang (W)" held a
second copy of Ke-Bang (E). The deposit's own file names (`22W_24.jpg`, `114W_12.jpg`) show the error came with the
files. The tick reader of Lê (2026b) had refused to read three of the first-edition faults; the print confirmed them.

### 5.2 One shift, seen by three checks that share no input

*Map features.* In the first round, 41 features found both on the sheet and on OpenStreetMap, on 21 sheets, gave a
sheets 480 m west and 30 m north of the ground (rule first). A second round on 50 fresh sheets tested the frozen correction:
18 clicked points left medians of -43 m east and -22 m north, inside the pre-set ±150 m. A stricter claim, that the
correction is good to 50 m, failed: after correction the 90th percentile is about 1 km.

*Heights.* Each hilly sheet's drawn relief was matched against a modern elevation model (Copernicus GLO-30). 127 of 131
sheets beat all 24 null fits. Their pooled east shift is 471 m (455-498), or 16.0" of longitude (15.55-16.98), on the old placement; under the grid
placement the same fit gives +514 m east, -27 m north, the shift used in §4.5 (Figure 2). The
map-feature rounds gave 16.29" (14.95-17.15) and 17.66". Coastlines, a third check, failed their own rule (1 of 3
sheets) and were dropped.

*The written sources.* Before comparing, we wrote what would count: a source explains the shift if it gives 14-20"
in the measured direction, and is dropped if it gives under 5" or the opposite sign. The rule was written when only the
Survey of India report was in hand; we apply it unchanged to the SGI's own figure, found later. Both give the measured
direction. The Survey of India's 11.25" is about two-thirds of the measured 16.0-16.3" and leaves about 5" (150-190 m);
the SGI's 12.72" is about four-fifths and leaves about 3.3-3.6" (about 100 m). Both fall outside the window, below
it, so we call the shift partly explained. Candidates for the rest, none tested: the deflection of the vertical at the
origin (its latitude and azimuth were astronomical), the Paris-Greenwich value used, a bias in our clicks, or the
checks themselves.

*One shift, not one per sheet.* A three-parameter datum fitted to the heights lowered the leave-one-out error by 9%,
under the 10% bar set first, so the flat shift was kept. The north component is not settled: -27 m (heights), -26 m
(map features), +43 m (fitted on first-edition points, not used).

![Figure 2](figures/fig3.png)

*Figure 2. The east shift from three checks that share no input (95% intervals), against the part with a written
source: the origin longitude, 11.25" in error (Survey of India 1948) or 12.72" (SGI 1931). About 3-6" (100-190 m) has
no source.*

### 5.3 How good the placement is: blind tests on random sheets

Each test drew sheets at random from those with no earlier click, opened today's imagery (Esri World Imagery, with OpenStreetMap and OpenTopoMap as
alternative layers) at a hidden random offset of
0.8-2.0 km, and was scored once. The reader clicked 3 features per sheet, one in each of 3 random quarters, without
seeing the placement. A sheet's error is the median over its points. A sheet where fewer than 2 points could be found
was left and replaced from a reserve. Table 2 gives the results; Figure 3 shows where the scored and left sheets
lie, and Figure 4 each sheet before and after.

*Table 2. Blind tests. Pass marks were committed before any point was clicked.*

| | 2nd edition | 1st edition |
|---|---|---|
| Placement tested | as published, +514 / -27 m | grid placement, +480 / -26 m |
| Scored sheets (points) | 27 (80) | 20 (60) |
| Median sheet error (95% interval) | **201 m (123-304)** | **190 m (135-260)** |
| At map scale | 2.0 mm | 1.9 mm |
| Sheets over 600 m | 4 of 27 | 2 of 20 |
| Closer than the comparison | 25 of 27 (old placement, median 586 m) | 20 of 20 (no shift, median 562 m) |
| Pass marks | median ≤ 300 m, upper ≤ 400 m; ≤ 20% over 600 m; ≥ 80% closer | the same; ≥ 75% closer |
| Verdict | pass | pass |
| Sheets left | 8 of 35 tried | 8 of 28 tried |
| Over 600 m if the left count as bad | 12 of 35: **would fail** | 10 of 28: **would fail** |
| Reader repeat | not measured | median 60 m (8 points) |

A median of 200 m is 2 mm on the paper and about 0.4% of a sheet's 50 km height, the scale at which Gede et al. (2022)
and Vaienti et al. (2025) report their errors (under 1% of sheet size or map diagonal).

*The left sheets.* On the first edition the eight left sheets are four mostly sea and four remote hill sheets. A
separate check, rule first, asked whether six of them join their placed neighbours: where a river, road or coast
crosses the shared edge, the reader clicked its two ends. All six join, with median gaps of 32-101 m; the two open-sea
sheets give no reading. That checks neighbours, not the ground. The blind figures therefore hold for sheets with
findable features, and the remote sheets are the ones most likely to be worse.

*The four far-off sheets (second edition), looked at after scoring.* All four print that they have no ground survey:
two are air-photo sketches, two photo mosaics. Grouped by that margin note, the 11 ground-survey sheets have a median
error of 217 m and none over 321 m; the three mosaics have a median of 1,380 m. The grouping was made after seeing the
errors, so it is a lead for a fresh test, not a result.

*An earlier test of the shift on the first edition* (rule first, on its old grade-line placement): the shift made 18 of
20 sheets closer and cut the median from 512 to 177 m. The 90th percentile did not improve (995 vs 1,015 m). The fitted
shift on those points was +465, +43 m; the fixed +480, -26 was used so that the later test stayed blind.

![Figure 3](figures/fig2.png)

*Figure 3. Both editions as placed, with the blind-test sheets coloured by error, the left sheets (x) and the filing
faults (arrow from the catalogue's cell to the printed one). Sheet outlines drawn as boxes. Country outlines: Natural
Earth.*

![Figure 4](figures/fig4.png)

*Figure 4. Blind tests: each sheet's median error before and after (log scale). Two second-edition sheets were filed
about 75 km off before. Orange: further after. The 600 m line is the 'bad sheet' mark. Left sheets (8 per edition) are not
shown; counted as bad, both tests fail that mark.*

### 5.4 Out of sample: the same shift on the 1:25,000

If the shift is an error of the origin, it should appear on any series computed from it, not only on the series it was
measured on. The 1:25,000 is such a series: a different scale, printing and frame, never used to estimate the shift. A
rule committed before the draw (`docs/research/blind-test-25k.md`) set the test: 10 sheets drawn at random from the
143 public half-sheets (seed 20261208), each placed from its four printed corners (A), and again with the 1:100,000
first-edition shift of +480 / -26 m added (B). Pass: B closer than A on 8 or more of the 10 sheets, and a median sheet
error under B of 150 m or less. Kill: B closer on 5 or fewer.

Placing these sheets needed people where the 1:100,000 did not. Two automatic frame finders failed on the 1:25,000
frames (the neatline runs on past the corner into the margin, and the cut edge of a half-sheet has no border), so an
agent proposed each corner and the author answered yes or no, clicking the corner where the answer was no (64 corners,
19 clicked, 4.5 minutes). Six planted wrong items checked the answers: five wrong corner marks were all refused; one
planted wrong value was accepted, which changes nothing here because the corner values are taken from the sheet's
transcription, never from a yes. One sheet (Lach Truong) does not print its east longitude; it was taken from the
frame's own scale. The ground clicks then followed §5.3 exactly.

*Table 3. Blind test on the 1:25,000 (one reader).*

| | |
|---|---|
| Scored sheets (points) | 10 (30); one sheet left (Viet Tri (W), 1 point), replaced from the reserve |
| Median sheet error, print only (A) | 534 m |
| Median sheet error, with the shift (B) | **77 m** (95% interval 61-712) |
| B closer than A | **10 of 10** (10 of 11 if the left sheet counts against) |
| Shift fitted on these points (median) | +505 E, -16 N m; predicted +480, -26 |
| Reader repeat | median 53 m (8 points); two repeats 1.8 and 4.5 km from the first click |
| Verdict | pass |

The shift found blind on this series is within about 25 m of the one predicted from the other. The wide interval comes
from three sheets with a median error of 0.7-1.2 km; looked at after scoring, each has one or two points 0.7-3 km off
while its others are within about 100 m, in directions that do not agree. These are wrong matches on flat delta ground,
where villages look alike and canals have moved, as the two far repeats also show. They are a property of the reader on
this ground, not of the placement.

### 5.5 What is live

Both editions are placed on maparchive.vn: all 360 second-edition rows (348 by the method above; 12 odd sizes as hidden
drafts, frames matched to their prints, content unchecked) and 219 of 220 first-edition rows. On the first edition, 159
sheets moved (centre median 477 m, of which the shift is most; 50 m without it) and 59 were placed for the first time.
Every write was read back against its file.

## 6 What failed

Eight checks failed or were withdrawn (Table 4). We report them because a placement claim is worth only as much as the
checks that could have broken it.

*Table 4. Checks that failed or were withdrawn.*

| Check | Edition | Result |
|---|---|---|
| Corner finder, two rounds | 2nd | fail on the bar for the worst corner (round 2: 13.5 px against 12) |
| Printed coordinate ticks as a second placement | 2nd | fail: 86 of 112 sheet pairs agree, bar 80% |
| Coastlines as a check of the shift | 2nd | 1 of 3: dropped |
| Terrain peak-clarity rule | 2nd | 0 of 3 by the letter; the rule was badly scaled; kept as written |
| Own height shift per sheet, south Laos | 2nd | passed two point tests, then broke the joins: withdrawn |
| Bend Kompong Som (W) to its points | 2nd | fail |
| Corner finders v1 and v2 | 1st | fail (v1 median 8.1 px against 8; v2 missed whole sheets) |
| Ron (W) by grade crossings | 1st | fail: our click page asked for a line outside the frame |

**The withdrawn correction.** After the shared shift, the south Laos sheets of the second edition sit 1.0-1.4 km off.
We gave each its own shift from the heights. That passed two point tests, one on fresh points. The reader then looked
at an edge. Haute-Sé Kong (W) joins the ground-surveyed Lao-Bao (W), and on the scans two river crossings and a path
carry straight across. With the shared shift the sheets meet within 12-105 m. With its own shift the lower sheet lands
1.26-1.35 km east of the join (Figure 5). The error varies within the sheet, and a test made of points inside the sheet
cannot see that: the points sat where the correction had been fitted to be right. We withdrew every per-sheet shift and
since then have moved no sheet without looking at its joins. Lieskovský et al. (2025) check edges for the same reason,
on four adjacent sheets per area.

![Figure 5](figures/fig5.png)

*Figure 5. The withdrawn correction, as a schematic. With the shared shift, a river carries across the join of
Haute-Sé Kong (W) and the ground-surveyed Lao-Bao (W) within 12-105 m. With the sheet's own height shift, which had
passed two point tests inside the sheet, the lower sheet lands 1.26-1.35 km east and 540 m south.*

**Ron (W).** Its grade fit failed. We first blamed the drawing; the cause was our click page, which asked for crossings
with the 115.4 g meridian, a line outside this frame. Ron (W) was then placed from its neighbour's cell by a rule written
after the failure.

## 7 Discussion

**What the usual checks would have shown.** Every sheet in Table 1 fits its catalogue cell; every sheet, before the
shift, fits its printed grid. A residual gate of the USGS kind (Allord et al. 2014) would have passed all of them. The
faults were found by reading the print, and the shift by checks outside the map. This is the planimetric-geodetic split
of Jongepier et al. (2016) at series scale: the internal checks were good, and they were about the wrong thing.

**Fitting the datum versus testing it.** Gede et al. (2022) faced the same problem on the Hungarian series and chose
datum parameters that reduce the misfit. That is the right repair when the source is known, but the fit cannot then be
its own test. We took the shift from one check, compared it with two others that share no input, and then fixed it
before a blind test on fresh sheets. The written sources came last and agree on the cause and direction, and on two-thirds to four-fifths of
the size. The SGI knew of the error by 1928 and kept the old longitudes to spare itself work "sans intérêt pratique"; the
Survey of India judged the network "good enough for mapping on 1/100,000 scale" (p. 12). At the scale of today's change studies it is the largest single error in the placement. Affek's warning
that a datum shift is "very often blamed on inaccuracy of old maps" fits our case: about 500 m of the error that a user
of these sheets would see is not in the drawing at all.

**How the figures compare.** Our ~200 m is a median per sheet on random sheets, measured on features against today's
imagery. Luft and Schiewe (2021) report 101 m on the German 1:100,000 series, but measured at the corners against the
series layout, inside the assumed frame (Lê 2026a). On about fifty independent control points, Janata and Cajthaml (2020) found a median near 250 m for both their
adjusted mosaic and the Mapire layer, and say the points cannot separate the two; the series (First Military Survey)
has no geodetic basis. The figures measure different things,
and we do not rank them. What a user can take from ours: on sheets with findable features, half the sheets are within
about 2 mm of the ground at map scale. That supports change analysis at the scale of fields and villages, and not at
the pixel scale that Barthelme et al. (2025) also avoided.

**An origin error is a property of the survey, not of one series.** The 1:25,000 test is the strongest evidence for
the cause in §3: a different scale, frame and printing, never used to measure the shift, shows it blind to within about
25 m. It follows that the correction belongs to the triangulation, and is a prediction for any SGI series computed from
the Hanoi origin (the 1:50,000, for one), to be tested on each before it is applied. It does not follow that the drawing is equally
good everywhere. A later check, rule first (`docs/research/lineage-100k.md`), asked whether a second-edition sheet's own
offset, from its height fit, follows the source its margin prints. It was unclear on its pre-set test (air-photo and
mosaic sheets 84 m from the shared shift at the median, ground-survey sheets 64 m; ratio 1.31, p = 0.07), and the year
of the ground survey explains none of the spread. Looked at afterwards, the difference sits in the tail: 1 of 49
ground-survey sheets lies over 300 m from the shared shift, against 8 of 51 air-photo sketches and 2 of 4 mosaics, and
most of those are sketches from the RAF missions of 1950. One shift per series holds; the margin note says which sheets a
person should look at.

**A point test inside a sheet cannot fail at its edge.** The withdrawn correction passed the test it was built to pass.
The join between sheets is a check that can fail, and so is a point drawn at random. Both should be part of any
per-sheet correction.

## 8 Limits

*One reader.* The author made every click and saw the sheets while building the placement. Repeatability was measured
only on the first edition, by showing 8 points again: median 60 m in the blind test and 86 m in the earlier test. In the
earlier test two repeats landed 3.2 and 7.3 km from the first click, so on those points the reader picked a different
feature; we did not check which click was right. A second, unconnected reader repeating one blind test would settle how much of the 200 m is the reader.

*The 1:25,000 test* drew 10 sheets from the delta and its edge, with one reader, and is a test of the shift, not of
the series: none of its 143 half-sheets is placed on the site. Its survey-key transcriptions were checked by a
yes/no page on which the author accepted both planted wrong items, so they are not used as evidence.

*The left sheets.* About a quarter of the drawn sheets could not be scored, and counting them as bad fails both tests.
The figures therefore describe sheets with findable features. A test of the remote sheets needs a different check, for
example heights alone, with its own rule.

*The reference.* Today's imagery (Esri World Imagery) and OpenStreetMap are treated as true; their errors are inside our figures. On these
scales that is small next to 200 m, but it is not measured here.

*The north component* is not settled (-27, -26, +43 m). It is under 10% of the east shift and inside the blind
errors. The Survey of India report (p. 11) also says the 1902 astronomical latitude at the Thanh Hoa base was found 41
centesimal seconds (about 13", 410 m) wrong in 1924. It does not say whether that error reached the origin, and the
SGI (1931, p. 18) gives an origin latitude observed in 1903. We measure no north offset of that size. A test of the
north value would need sheets with long east-west features.

*Known bad ground.* South Laos air-photo sheets sit 0.5-1.7 km off within the sheet; Kompong Som (W) about 1 km, up to
4 km on its south-east coast. Warning notes are drafted, not yet shown on the site.

*Coverage.* One row has no scan (Ke-Bang (W)); a 1949 print exists in another collection (CC BY-NC-SA) and is not used.
Some second-edition cells hold a whole sheet and two halves of different printings, so rows are not ground. The
1:50,000 series studied in Lê (2026a) has no absolute check yet and is outside this paper.

*The sources.* The cause rests on two accounts of the time that disagree by 1.5" (about 45 m); both were read on their page
images. Neither says which value, if any, the SGI used
after 1931.

## 9 Data and code

- Placements: live on maparchive.vn, each sheet's annotation at `/api/maps/<id>/annotation`.
- Code and records: https://github.com/lqtue/vietnam-map-archive, at commit
  https://github.com/lqtue/vietnam-map-archive/tree/cf6b61aa5bd2b732700060c17cb1c1d104561a47 (the paths below are relative to it).
- Scripts: `scripts/indochine100k/`. Rules and results: `docs/research/osm-check-561.md`,
  `terrain-coast-561.md`, `edge-finder-561.md`, `blind-test-561.md`, `first-edition-325.md`, `place-61-325.md`,
  `grid-test-325.md`, `new12-561.md`.
- Every number: `docs/paper-placement/claim-ledger.md`, with the command that reruns it. Literature search:
  `docs/paper-placement/lit-search/`.
- Scans: IGN, deposited in Nakala, CC BY 4.0. Figures 1-5 are made by `scripts/indochine100k/figs_placement.py`; only
  Figure 1 shows scan pixels (one CC BY 4.0 sheet, credited in its caption).

## Use of AI

- **Assistance.** Claude (Anthropic; Claude Code, model Claude Opus 5.5, December 2026) wrote the placement, test-page and scoring
  code, ran the experiments, read the corner kilometre values and margin source notes from crops, ran the literature
  search and drafted this text. The author set the questions, approved every pass rule before it was committed, and
  approved every write to the live site.
- **No AI in the ground truth.** Every point in the blind tests, the map-feature rounds and the join checks was clicked
  by the author on pages that showed no placement outline and no error. Claude's reads of printed values are placement
  inputs, never test labels; the source-type grouping in §5.3 rests on Claude's reads and is marked exploratory.
- **Record.** The commit history keeps the order of rule, clicks and scores; each commit names the assisting model.

## References

- Affek, A. (2013). Georeferencing of historical maps using GIS, as exemplified by the Austrian Military Surveys of
  Galicia. *Geographia Polonica* 86(4): 375-390. https://doi.org/10.7163/GPol.2013.30
- Allmaps contributors (2026). Allmaps: curating, georeferencing and exploring digitised maps (IIIF Georeference
  Extension; transformation types incl. thin-plate spline). https://allmaps.org **[CHECK]** version used.
- Allord, G. J., Walter, J. L., Fishburn, K. A., Shea, G. A. (2014). *Specification for the U.S. Geological Survey
  Historical Topographic Map Collection*. USGS Techniques and Methods 11-B6. https://doi.org/10.3133/tm11b6
- Barthelme, P., Darbyshire, E., Spracklen, D. V., Watmough, G. R. (2025). Large-scale historical land use mapping in
  Vietnam and Laos using military topographic maps. *Environmental Research Letters* 20: 124014.
  https://doi.org/10.1088/1748-9326/ae1bbe
- Blakemore, M. J., Harley, J. B. (1980). Concepts in the history of cartography: a review and perspective.
  *Cartographica* 17(4), Monograph 26.
- Burt, J. E., White, J., Allord, G. J., Then, K. M., Zhu, A.-X. (2019). Automated and semi-automated map
  georeferencing. *Cartography and Geographic Information Science* 47(1): 46-66.
  https://doi.org/10.1080/15230406.2019.1604161
- Favretto, A. (2012). Georeferencing historical cartography: a quality-control method. *Cartographica* 47(3):
  161-167. https://doi.org/10.3138/carto.47.3.1147
- Gede, M., Kerkovits, K., Varga, L. (2022). Automatic georeferencing of the 1951-53 topographic map series of Hungary.
  *e-Perimetron* 17(4): 192-202.
- Gede, M., Varga, L. (2021). Automatic georeferencing of topographic map sheets using OpenCV and Tesseract.
  *Proc. ICA* 4: 38. https://doi.org/10.5194/ica-proc-4-38-2021
- Heitzler, M., Gkonos, C., Tsorlini, A., Hurni, L. (2018). A modular process to improve the georeferencing of the
  Siegfried map. *e-Perimetron* 13(2): 85-100.
- Janata, T., Cajthaml, J. (2020). Georeferencing of multi-sheet maps based on least squares with constraints: First
  Military Mapping Survey maps in the area of Czechia. *Applied Sciences* 11(1): 299. https://doi.org/10.3390/app11010299
- Jongepier, I., Soens, T., Temmerman, S., Missiaen, T. (2016). Assessing the planimetric accuracy of historical maps
  (sixteenth to nineteenth centuries): new methods and potential for coastal landscape reconstruction. *The
  Cartographic Journal* 53(2): 114-132. https://doi.org/10.1179/1743277414Y.0000000095
- Kaim, D., Kozak, J., Ostafin, K., Dobosz, M., Ostapowicz, K., Kolecka, N., Gimmi, U. (2014). Uncertainty in
  historical land-use reconstructions with topographic maps. *Quaestiones Geographicae* 33(3): 55-63.
  https://doi.org/10.2478/quageo-2014-0029
- Kedron, P., Bardin, S., Holler, J., Gilman, J., Grady, B., Seeley, M., Wang, X., Yang, W. (2024). A framework for
  moving beyond computational reproducibility: lessons from three reproductions of geographical analyses of COVID-19.
  *Geographical Analysis* 56(1): 163-184. https://doi.org/10.1111/gean.12370
- Kuna, J., Panecki, T., Zawadzki, M. (2024). Methodology of mosaicking and georeferencing for multi-sheet early maps
  with irregular cuts. *ISPRS IJGI* 13(7): 249. https://doi.org/10.3390/ijgi13070249
- Lê, Q. T. (2026a). Blind by construction: verifying a georeferenced map series when the check shares the error.
  Unpublished manuscript. https://github.com/lqtue/vietnam-map-archive/blob/main/docs/paper/draft.md
- Lê, Q. T. (2026b). Count the wrong accepts: a blind test of printed-graticule readers for map-series
  georeferencing. Unpublished manuscript.
  https://github.com/lqtue/vietnam-map-archive/blob/main/docs/paper-ticks/draft.md
- Lieskovský, T., Kotleba, T., Šperka, J., Ďuračiová, R. (2025). Airborne lidar refines georeferencing
  Austro-Hungarian maps from the First and Second Military Surveys. *ISPRS IJGI* 14: 274.
  https://doi.org/10.3390/ijgi14070274
- Luft, J., Schiewe, J. (2021). Automatic content-based georeferencing of historical topographic maps. *Transactions in
  GIS* 25(6): 2888-2906. https://doi.org/10.1111/tgis.12794
- Meijers, M., Schoonman, J. (2024). Mapping the edge: a novel approach to georeferencing historical map series. ICA
  Commission on Cartographic Heritage into the Digital, 18th conference, Bologna, pp. 268-280.
- Molnár, G., Timár, G. (2009). Mosaicking of the 1:75 000 sheets of the Third Military Survey of the Habsburg Empire.
  *Acta Geodaetica et Geophysica Hungarica* 44(1). https://doi.org/10.1556/ageod.44.2009.1.11 (cited as summarised by
  Affek 2013; not read)
- PROJ contributors (2026). PROJ coordinate transformation software library, `bonne` projection.
  https://proj.org **[CHECK]** version used.
- Ruiz-Lendínez, J. J., Ariza-López, F. J., Ureña-Cámara, M. A. (2019). Study of NSSDA variability by means of
  automatic positional accuracy assessment methods. *ISPRS IJGI* 8(12): 552. https://doi.org/10.3390/ijgi8120552
- Service Géographique de l'Indochine (1931). *Service géographique de l'Indochine: son organisation, ses méthodes, ses
  travaux*. Gouvernement général de l'Indochine, Hanoi. Gallica ark:/12148/bpt6k9744970m (pp. 18-19, 34 read on the
  page images).
- Snyder, J. P. (1987). *Map Projections: A Working Manual*. USGS Professional Paper 1395. Washington: US Government
  Printing Office. https://doi.org/10.3133/pp1395 **[CHECK]** pages for the ellipsoidal Bonne.
- Solichon (1939). Les travaux du Service géographique de l'Indochine depuis la guerre de 1914-1918. Typescript, Hanoi,
  20 November 1939. Gallica ark:/12148/btv1b108703022 (ff. 3-4 read).
- Survey of India (1948). *Technical Report 1947, Part III: Geodetic Work*. Dehra Dun: Geodetic Branch, Survey of
  India. Sec. I, para. 4, pp. 10-12, 16 (read on the page images).
- Timár, G. (2023). Possible projection of the First Military Survey of the Habsburg Empire in Lower Austria and
  Hungary (late 18th century). *ISPRS IJGI* 12(6): 220. https://doi.org/10.3390/ijgi12060220
- Vaienti, B., di Lenardo, I., Kaplan, F. (2025). Georeferencing historical maps using local feature matching and
  Delaunay consistency. *Cartography and Geographic Information Science*, 1-23. https://doi.org/10.1080/15230406.2025.2566789
### Data sources

- CartoMundi (2026). Indochine 1:100 000, series 325 (1900-47) and 561 (1947-59). Union catalogue of map series.
  https://www.cartomundi.fr (accessed November-December 2026).
- Esri (2026). World Imagery basemap (sources: Esri, Maxar, Earthstar Geographics and others). Used as viewed
  November-December 2026.
- European Space Agency (2021). Copernicus DEM GLO-30. https://doi.org/10.5270/ESA-c5d3d65; read from the AWS
  open-data copy (copernicus-dem-30m).
- IGN (n.d.). Scans of the Service Géographique de l'Indochine 1:100,000 sheets, deposited in Nakala, CC BY 4.0; one
  DOI per sheet (e.g. 10.34847/nkl.2decsq4u, 10.34847/nkl.c2e6722w), listed in each VMA record.
- OpenStreetMap contributors (2026). OpenStreetMap data, ODbL 1.0. https://www.openstreetmap.org (accessed
  December 2026).

## Appendix A: the method as a pipeline

The steps of §4 are being packaged as one program (`vma-place`, repository `work/placement/`), so that a series is run
by a configuration file and every number in a paper is rerun from a stored record. Each stage ends in a gate whose rule
is committed before it runs; a stage may refuse, and a refusal routes the sheet to a person instead of guessing.

| # | Stage | Automatic part | Gate (rule fixed first) | Person |
|---|---|---|---|---|
| 0 | Scout | a card per sheet: frame type, printed coordinates and their kind, survey note (lineage), edition, neighbours, oddities; route each group | cards against the person's reading on a random sample, with planted errors | one-field yes/no on doubtful fields; one-off sheets |
| 1 | Place from the print | corner finder (may refuse); corners → printed values → placement (§4.2-4.4) | blind corner clicks: answered corners within a pixel bar | clicks or yes/no where the finder refuses |
| 2 | Catalogue check | printed cell vs catalogue cell vs neighbours' cells | machine reads of printed values against blind typed labels | yes before any fault is fixed |
| 3 | Witnesses | features (§4.7), heights (§4.6), written sources | each witness has its own rule (heights: beat 24 nulls) | clicks; source reading |
| 4 | One correction | one shift per series (or per lineage group if stage 0 shows one) | joins on every shared edge before any sheet moves | look at the joins |
| 5 | Blind test | random draw, page, score, both-ways count of left sheets (§4.9) | pass marks committed before the draw | blind clicks |

**Publishing.** The writer refuses unless every gate passed, every input was made by a component version not older
than the last one that passed its gate, a rollback snapshot of the live rows is written first, and the person says
yes; after writing it reads back and compares.

**Pages for people.** Every yes/no page carries planted wrong items (about one in ten, seeded, never sent to the
browser), and a page whose plants were accepted is not used as evidence. This rule removed two pages from the record:
a catalogue-value page (5 of 36 plants accepted) and a 1:25,000 survey-key page that showed 8-11 lines per item (both
plants accepted; the answers checked only that a key was printed). Showing one field per item, boxed on the scan,
worked: 7 items in 49 s, the plant refused.

**Run record.** A run stores the code commit, the series configuration, the sha256 of every input and output, each
gate's verdict with its rule file, and the page answers. `vma-place verify <run>` reruns every scorer from the stored
inputs and fails if any number differs. One gate built for this package failed and is reported as such: a machine join
score (profile cross-correlation along each shared edge, 12 px strips, lag ±60 px) left 52 of 81 good joins unscored
and flagged 12 of the 29 it scored, against marks of at most 30% unscored and 10% false flags.

## Appendix B: statistics and their rules

| Quantity | Statistic | Interval or test | Rule file (committed before the data) |
|---|---|---|---|
| Edition shift from heights | median of accepted sheets' offsets | bootstrap, 5,000 resamples of sheets | `docs/research/terrain-coast-561.md` |
| Height fit accepted | peak NCC above all 24 nulls (6, 9, 12 km × 8 directions) | per sheet | same |
| Blind sheet error $e_s$ | median over the sheet's points | — | `blind-test-561.md`, `grid-test-325.md`, `blind-test-25k.md` |
| Blind test | median of $e_s$ over sheets | bootstrap, 10,000 resamples of sheets, seeded | same |
| Grid turn | slope of fitted against predicted turn | 95% interval; pass if it holds 1 and not 0 | `terrain-coast-561.md` ('Does the printed grid turn the sheets?') |
| Three-parameter datum | leave-one-out error against the flat shift | bar: at least 10% lower | `terrain-coast-561.md` |
| Lineage | residual of each sheet's offset from the edition shift | Mann-Whitney U, one-sided; pass $p < 0.05$ and median ratio ≥ 1.5 | `lineage-100k.md` |
| Survey campaign (exploratory) | between-group share of variance of offsets | 1,000 label shuffles | same |
| Reader repeatability | median distance between a click and its repeat | — | in each blind-test rule |

