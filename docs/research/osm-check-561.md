# Series 561: where do placed sheets sit on the ground? (written before any click)

Committed with the draw and the items. Nothing below changes after this commit.

**Question.** The placement takes the printed Paris grades straight to WGS84 (`lon × 0.9 + 2.337°`, `lat × 0.9`), with
no datum shift, and fits the four corners with an order-1 polynomial. How far is a placed sheet from the ground, and is
there a shared shift (a datum)?

**Why.** The corner check (`edge-finder-561.md`) measures pixels only. This is the first check of series-561 placement
against a witness the placement never used.

## Witness

OSM features that should have lasted since the 1950s:
- **river confluences:** OSM nodes shared by two `waterway=river` ways with different names;
- **main-road junctions:** nodes shared by two `trunk`/`primary`/`secondary` ways with different names or refs.

Tuệ clicks the same feature on the old sheet, so the old position is read by a person, not by Claude.

## Draw (`osm_check_561.py`, seed 20261207)

- **Pool:** the 333 placed sheets (stored corners, empty verdict), less both halves of Phu Diên Châu, Ban Khana and
  Kralanh.
- **Sheets:** sorted by latitude and cut into 15 bands, two sheets drawn per band (30 sheets), so a north–south trend
  can show. The first draw took one sheet per band and gave only 38 items: two southern sheets had no named confluence
  or junction in OSM. So a second sheet per band was added from the same seed before any crop was fetched or clicked.
  The first 15 sheets are unchanged.
- **Items:** up to 4 features per sheet, at least 3 km in from the sheet edge and at least 5 km apart, alternating
  confluence and junction where both exist. The order is shuffled.
- **Windows:** each crop is 600 px (about 5 km), centred where the placement puts the feature, moved by up to 150 px.

## Page

- **Left:** today's Esri imagery (or OSM, key `s`) with a red cross on the feature, and its kind.
- **Right:** the old-sheet crop.
- Tuệ clicks the feature on the old sheet; `n` means gone or changed, `u` means can't tell.
- **Hidden:** the sheet, its name, the window origin and the predicted position.

## Scoring, once (`osm_check_561.py score`)

- **Per item:** the click goes through the live placement to a lon/lat, minus the OSM node, in metres east and north.
- **Shared shift:** the median east and median north.
- **Direction agreement:** the share of items whose offset lies within 45° of that shift.
- **Spread:** median, p90 and max, both raw and after the shared shift is removed.

## Rules

- **A datum shift is found** if the shift is over 50 m **and** at least 70% of items point within 45° of it.
- **The placement is good to 50 m once the shift is removed** if the p90 after removing it is ≤ 50 m.
- **No result** if fewer than 30 items are clicked (the rest gone or unsure).

## Prediction, written first

- A shared shift of 100–500 m, the same way on most sheets: datum found.
- After removing it: p90 30–80 m, because rivers move, OSM is rough in rural Laos and Cambodia, and corners are off by
  about 30 m (round 1).
- Even odds on "good to 50 m".

## Limits

- **One reader:** Tuệ. Claude chose no positions: OSM gives the modern point, and the old point is Tuệ's click.
- **Anchoring:** the crop centre is the placement's guess, moved at random. A reader may lean toward the centre; the
  modern picture and `n` are there to resist that.
- **Rivers move** and OSM nodes in rural areas can be tens of metres off. Junctions in towns are firmer.
- **The live placement uses the stored corners**, not the refined ones. The refined corners change positions by about
  10–30 m (median 3.2 px), well under the shift this check looks for.

## Frozen (2026-12-03, before any click)

- 30 sheets, 77 items: 52 road junctions and 25 river confluences. Five sheets gave no item.
- `osm_check_561.py` `9c159ebf…`; draw `404a74ba…`; items `4dd11a6d…`.
- Crops: 77 of 77 fetched from tiles.maparchive.vn, none clamped. The crop files stay untracked (`work/indochine-100k/osm-check-561/crops/`).
- OSM features were read with Overpass (maps.mail.ru mirror; overpass-api.de was over capacity). The answers are cached
  locally, untracked.

## Result (2026-12-03, scored once)

Tuệ answered all 77 items: 41 clicked, 36 can't tell, 0 gone. The median time was 9.3 s per item. 41 clicked is over the
30 needed, so this is a result. `osm_check_561.py score` gives `osm-check-561-score.json`.

| | Value |
|---|---|
| Shared shift (placement minus OSM) | **480 m west**, 30 m north (median east −480.2 m, north +30.0 m) |
| Items within 45° of it | 87.8% (36 of 41) |
| Raw offset, median / p90 / max | 488 / 778 / 2,288 m |
| After removing the shift, median / p90 / max | 209 / 708 / 2,046 m |

**Verdicts:**
- **Datum shift: found.** 481 m, with 88% of items pointing within 45° of it. Predicted 100–500 m: right, near the top.
- **Good to 50 m after the shift: no.** p90 is 708 m. Predicted 30–80 m: wrong by an order of magnitude.

**Looked at after scoring (exploratory):**
- **The shift is on nearly every sheet.** 20 of 21 sheets with a click have a median offset 170–1,100 m west.
  - The only exception is Quan-Ba (23.0° N, two items, −37 m).
  - The shift barely changes with latitude: slope +34 m per degree, r = 0.43.
  - This looks like one constant offset in longitude, about 0.0045° (16″), not a projection error that grows across the
    series. The cause isn't known. The Paris constant used (2.337229°) is the modern Paris–Greenwich difference; the
    shift could sit in the series' own longitude origin.
- **The spread is too big to be the corners.** Corner error is about 30 m (`edge-finder-561.md`), and items on one sheet
  share the same corners.
  - Spread within a sheet runs from 32 m (Lao-Bao) to about 1,000 m (Krau Chmar).
  - So most of the 708 m p90 is the witness itself: the wrong junction or confluence picked, roads rebuilt, rivers moved
    since the 1950s.
  - 36 of 77 items were "can't tell", so the features were often hard to match.
  - This check can find a shift of hundreds of metres. It can't judge placement to 50 m.

**So what:**
- **Series 561 is placed about 480 m too far west.** The placement puts each old feature about 480 m west of its OSM
  position, so the sheets need to move east. Every sheet is affected, so the published preprint
  placement claims must state it, or apply the shift.
- **A shift found on this draw and applied to the same items isn't tested.** A fixed shift (−480 m E, +30 m N) needs a
  fresh draw to confirm, with a firmer witness: town junctions, or Tuệ's block-drag method.

## Round 2: does a fixed eastward correction hold? (written before the round-2 items are seen)

**Question.** Round 1 found the placement about 480 m west of OSM. If that is one fixed error, the same correction
(−480.2 m east, +30.0 m north, frozen from round 1) should cancel it on sheets round 1 never saw.

**Draw** (`OSM_ROUND=2 osm_check_561.py`, seed 20261208):
- **Pool:** the 303 placed sheets not drawn in round 1, sorted by latitude and cut into 10 bands, 5 sheets per band
  (50 sheets). The first draw took 2 per band (20 sheets) and found only 14 town junctions, under the 15-click minimum.
  So 3 more sheets per band were added from the same seed, and up to 3 junctions per sheet allowed (was 2). This was
  done before any crop was fetched or clicked, and the first 20 sheets are unchanged.
- **Witness:** town road junctions only, which are firmer than river confluences or rural roads. That means OSM nodes
  shared by two differently named or numbered roads (tertiary and up), within 1.5 km of a `place=town|city` node, at
  least 3 km in from the sheet edge. Up to 2 per sheet, at least 3 km apart.
- **Crops:** 600 px, centred on the live (uncorrected) prediction as in round 1, moved by up to 150 px. A reader's pull
  toward the centre therefore works against the correction. Same page, same keys.

**Scoring, once:**
- raw offsets, as in round 1;
- then the round-1 shift subtracted, unchanged.

**Rule:** the correction is **confirmed** if all of these hold:
- at least 15 items are clicked;
- the corrected median east and median north are each within ±150 m of zero;
- the corrected median distance is below the raw median distance.

Otherwise it is **not confirmed**, and the sheets are not shifted.

**Prediction, written first:** raw median about 450–500 m west again; corrected medians within ±100 m; corrected median
distance 100–250 m. Verdict: likely confirmed.

## Round 1 shift: a possible cause (hypothesis, read after scoring)

- **The old value.** An Indochina decree of 9 June 1906 (Official Gazette, 18 June 1906) fixed legal time on the meridian
  of the Phù Liễn observatory, "104°17'17" east of Paris". Source: the tz database discussion, 4 Oct 2014
  (mm.icann.org/pipermail/tz/2014-October/021668.html), quoting a translation of the decree. Adding Paris at
  2°20'14.025" gives 106°37'31.0" E (106.6253°).
- **The modern position.** OSM has the Phù Liễn weather station (way, `monitoring_station`) at 20.8058° N,
  106.6300° E. That is 0.0047° (about 17") east of the decree's value, about **490 m** at that latitude. The tz
  discussion noted the same: "the observatory is a bit east of both values".
- **Why it fits:**
  - the measured shift is 480 m, with the placement west of OSM;
  - it barely changes from north to south.

  Both are what one wrong origin longitude, carried through the whole survey, would give.
- **Not shown:**
  - that the Service géographique de l'Indochine took its map longitudes from Phù Liễn's value;
  - that the 1906 station and today's station are the same spot;
  - how much deflection of the vertical (several arc-seconds is common) adds.

  Needed: an SGI geodesy source (the origin of the Indochina triangulation) and a better fix on the 1906 pier.
- Round 2 tests the size of the shift, not this cause.

### Round 2 frozen (2026-12-03, before any round-2 click)

- 50 sheets drawn, 28 with a town junction: 46 items. Crops 46 of 46 from tiles.maparchive.vn. The round-1 shift is frozen
  at (−480.2 m E, +30.0 m N) in the script.
- `osm_check_561.py` `9e0cfda0…`; round-2 draw `5a2b4e30…`; items `15a35497…`.

### Round 2 result (2026-12-03, scored once)

Tuệ answered all 46 items: 18 clicked, 28 can't tell, 0 gone. 18 is over the 15 needed. `OSM_ROUND=2 osm_check_561.py score`
gives `osm-check-561-r2-score.json`.

| | Value |
|---|---|
| Raw shift (placement minus OSM) | **523 m west**, 8 m north; 78% of items within 45° of it |
| Raw offset, median / p90 / max | 582 / 1,475 / 1,493 m |
| After the frozen round-1 correction (−480.2 E, +30.0 N): median east / north | **−43 m / −22 m** |
| After the correction, distance median / p90 / max | 305 / 1,050 / 1,972 m |
| Share of items west of OSM | 94% (17 of 18) |

**Verdict: the correction is confirmed** by the rule fixed beforehand: at least 15 clicks (18), both corrected medians
within ±150 m (−43, −22), and the corrected median distance below the raw one (305 against 582). Predicted: raw median
450–500 m west, corrected medians within ±100 m, corrected median distance 100–250 m. The first two were right; the third
was wrong (305 m).

**What this does and doesn't say:**
- **The direction and size hold on 50 fresh sheets.** Round 1 gave 480 m west, round 2 gives 523 m west, and the two
  differ by 43 m, less than either run's noise.
- **Not shown:** that corrected sheets are good to 50 m. The spread after correction is still large (p90 about 1 km). With
  18 clicks and 28 "can't tell", most of the spread is more likely the witness (wrong junction, changed roads) than the
  placement, but this check cannot tell the two apart.
- **A correction is not yet applied to any sheet.** Applying it to the 303 placed sheets would be a production change
  (re-placing sheets) and needs Tuệ's yes.

## The cause, looked at again (2026-12-03, after round 2)

**Read:** a history of the Service géographique de l'Indochine (La Dépêche coloniale, 1909, in
`entreprises-coloniales.fr/inde-indochine/Service_geographique_Indochine.pdf`; the 1926 annual report note in BEFEO says
nothing on origin or longitude).

**It says:**
- Saigon's longitude was fixed in 1869 by Hatt from lunar culminations.
- Haiphong's longitude was fixed in 1873 by the naval hydrographers Héraud and Douillet, who began the Tonkin
  triangulation.
- The 1902–1905 chains were built from several bases (Son Tay, Thanh Hoa, Cap Saint-Jacques) and joined later.
- The Cochinchina cadastre mapped separately from the rest of Indochina.

**What it does to the Phù Liễn idea:**
- **Weakened, not killed.** The 1906 decree fixed *legal time* on Phù Liễn. Nothing read says the survey took its map
  longitude from there. The network's longitudes came from separate astronomical fixes (Saigon 1869, Haiphong 1873),
  so one wrong origin would not obviously give the same 480–520 m everywhere.
- **The offset is flat from the north (Hanoi) to Cambodia in the south** (slope +34 m per degree, r = 0.43; round 2: 523 m).
  That fits a single constant used for every sheet better than the history of the survey. A constant of ours is
  therefore also a candidate.

**Checked: the Paris–Greenwich constant.** The placement uses 2°20′14.025″ (2.337229°). A 1:500,000 sheet notice gives
Paris as 2°20′ east of Greenwich. That difference is 0.0039°, about 400–420 m at these latitudes, **but in the wrong
direction**: using 2°20′ would move sheets *west*, and the placement is already too far west. So it does not explain
the shift. (Not shown: that no other constant, for example a different grade conversion, does.)

**State:** a fixed offset of about 480–520 m is confirmed (round 2). Its cause is open. Next, if it matters: a
printed coordinate on a sheet that is also printed in a source with a known longitude (a triangulation point or
an astronomical station), or a published Indochina datum paper.

### Datum check (2026-12-03, computed, no clicks)

The L7014 fault (US Army sheets in Indian 1960 read as WGS84, 395–528 m, median 455 m) had a similar size, so I asked
whether 561 shows the same family. With the PROJ string `scripts/l7014/l7014_mosaic.py` uses
(`+a=6377276.345 +rf=300.8017 +towgs84=198,881,317`), true minus naive reading, in metres east / north:

| Place | Indian 1960 | Hanoi 1972 (EPSG:4147) |
|---|---|---|
| 105.8°E 21.0°N | −430 / +134 | +46 / −21 |
| 108.2°E 16.0°N | −463 / +188 | |
| 106.7°E 10.8°N | −443 / +231 | +48 / −42 |

Measured on 561, truth minus placement: **+480 / −30** (round 1) and **+523 / −8** (round 2).

**Result: no match.** Indian 1960 has about the right size in east but the **opposite sign** (it would move sheets
further west), and it adds 130–230 m north that 561 does not show. Hanoi 1972 gives only about 50 m. So neither
standard datum explains the 480–520 m east shift. The cause stays open; the fixed empirical correction
(+480 m E, −30 m N) remains the only supported fix, and only as an empirical one.

### Second opinion on the cause (2026-12-03, advisor review after the datum check)

**Correction to the entries above.** "Neither standard datum explains it" only excludes Indian 1960 (US, 1960s) and Hanoi
1972 (Soviet-era). They are later systems than the French survey. The French survey's own system was **not tested**:
no parameters were found. The Paris–Greenwich check stands only for the one alternative it tested.

**The Phù Liễn idea is back as the leading candidate.**
- **Numbers (arc-seconds of longitude):**

  | Quantity | Value |
  |---|---|
  | Decree longitude (104°17′17″ E of Paris, plus 2°20′14.025″) against the OSM station (106.62997° E) | 16.9″ |
  | Measured shift, round 1 (41 clicks) | 16.3″ |
  | Measured shift, round 2 (18 clicks) | 17.7″ |

  Same sign: the placement is west of OSM, so the sheets put the origin about 17″ too far west. A fixed angle is about
  490 m at 21°N and about 510 m at 11°N, which matches a shift that is flat from north to south.
- **The earlier "weakened" argument was wrong.** The 1869 Saigon and 1873 Haiphong fixes came before the 1902–05
  chains, which the 1909 text calls "un tout parfaitement homogène". A joined network has one longitude origin, so one
  wrong origin gives a constant shift in longitude.
- **Still unshown:**
  - that the survey took its longitude origin from Phù Liễn;
  - that the 1906 observatory and today's station are on the same spot;
  - that a longitude fix of about 1.1 seconds of time in error is plausible for c. 1900. This last one is a guess.

**Checked, no help:**
- The calibration is not the cause. The placement sits on the printed frame (fit residual about 76 m). The uncalibrated
  catalogue box is still 323 m west and 130 m north of OSM, with a median distance of 408 m (live: 510 m; live plus
  the 480 m shift: 227 m).
- The bottom margin of one sheet (Muong Het W, 1955) prints only grade labels ("E. Paris"), the publisher and the scale.
  No origin point, projection or ellipsoid. Other sheets' margins were not read.

**Kill rule for Phù Liễn:** a source that names a different origin, or a redetermination of Phù Liễn that is not about
+17″, drops it.

**Next checks, in order:**
1. A targeted search: the Service géographique "point fondamental" and its adopted longitude, and any later redetermination
   of Phù Liễn (the 1920s–30s radio longitude campaigns).
2. A second series: the Tonkin 1950 public sheets. If they converted their printed grades the same naive way, they are
   a ready-made second series for the same OSM check. (Series 325 has no placed sheets with corners, so it first needs
   placement work.)

### Source search for the origin (2026-12-03, option A, web, no clicks)

Three searches (French, English, Vietnamese) and one paper read. **Nothing decisive either way.**

| Looked for | Found |
|---|---|
| The Service géographique's "point fondamental" and its longitude | Nothing. No source names the survey's longitude origin. |
| A later redetermination of Phù Liễn's longitude (1926 and 1933 world campaigns, radio) | Nothing. The 1926 and 1933 campaigns exist (Hidayat et al., Bosscha, Java); no source ties them to Phù Liễn. |
| The French system's parameters in Vietnamese sources | Only HN-72 and VN-2000 (later systems). |
| Phù Liễn Observatory history (Nguyen Thi Hoai Phuong, *JAHH*, 2023, pp. 80 ff.) | No longitude, no geodetic role, no move of the pier. It does show a time service: a time ball on the hill from 1888, a transit telescope, radio time signals by 1937. That makes it plausible as a longitude station but proves nothing about the survey. |
| The 1906 decree value (104°17′17″ E of Paris) | Only on a tz mailing-list post; the tz list itself says the figure had no citation. **The 16.9″ gap rests on a second-hand figure.** |

**Status:** Phù Liễn stays the leading candidate. It is not confirmed, and not killed by the kill rule, because no source names another origin.
The sources that could settle it are not on the open web: *Bulletin* or *Annales* of the Service géographique de l'Indochine,
the Service's triangulation catalogue, and the 1906 *Journal officiel* itself (Gallica, ANOM).

### What the sheets print about their own system (2026-12-04, margins read)

Top and bottom margins of three sheets read by eye: Pursat (W) no. 187 W, Qui Nhon (E) no. 166 E, Muong Het (W) (bottom only).
Margin images are not committed (third-party scans); they are in the session scratchpad.

| Item | What is printed |
|---|---|
| Projection and ellipsoid | **"Les amorces chiffrées en noir correspondent aux méridiens et parallèles de la projection de Bonne · Ellipsoïde de Clarke"** (Pursat, Qui Nhon; top right) |
| Longitude reference | "E. Paris", in grades (e.g. 112°80′, 113°00′) |
| Scale | Échelle 1:100.000, with a bar in km |
| Contours and heights | Altitudes in metres; contour interval 25 m (Pursat) |
| Survey history | Pursat: "levé au 80.000e en 1943–44", part updated 1952 from air photos. Qui Nhon: 1:20,000 in 1908–09 and 1:80,000 in 1923, updated 1952. Publisher: Service Géographique de l'Indochine, 1949–55 |
| Legend | Standard French colonial legend (roads, rail, forest, marsh, boundaries, geodetic points) |
| **Datum name, origin point ("point fondamental"), Greenwich offset** | **Not printed on any of the three** |

**What this does for the cause:**
- The sheets name an ellipsoid (Clarke) but no datum. A Clarke ellipsoid on a local origin is the usual setup for a constant
  offset against WGS 84, so it fits a flat shift. It does not give the offset, and does not say which origin.
- The code converts grades with `GRADE = 0.9` and `PARIS = 2.3372291667°` (2°20′14.025″, today's value), see
  `indochine100k_georef.py:66`. Nothing printed gives a different Paris–Greenwich figure.
- The sheets are Bonne projections. We fit an affine to four corners. Over half a degree that costs metres, not 500 m
  (not measured here).
- Sheets of different survey years (1908, 1923, 1943–44) carry the same note. I did not test whether the shift differs by
  survey year; the check has too few clicks per sheet for that.

### Source search, option B (2026-12-04): a lead, not yet read

**Where it came from:** a web-search summary of *Survey of India Technical Report 1947, Part III, Geodetic Work*
(pahar.in). **I have not read the text.** The site returns 403 to scripts and to the fetch agent; I did not work around it.
Treat every line below as unverified until someone reads the PDF.

What the summary said the report states about the French Indo-China triangulation:
- Origin: Hanoi (Belvedere or citadel mirador), latitude and azimuth observed astronomically in 1902 (a French source
  says Capt. Massenet, September 1902).
- Longitude: first obtained roughly, from rapid triangulation of 1886–87 linking Hanoi to Haiphong, "whose longitude had
  been fixed in 1874".
- **Phù Liễn observatory longitude observed with wireless time signals in 1930.**
- Primary triangulation on the Clarke 1880 spheroid. Bonne projection, origin 115 grades east of Paris (also on the
  sheet records at Nakala and ANU).

**What this does to the Phù Liễn idea:**
- It names a **different origin** (Hanoi, with a rough longitude carried from Haiphong 1874). Under the kill rule this
  kills "the network took its longitude from the 1906 Phù Liễn decree value". It does **not** kill the broader shape:
  a rough network longitude, later compared with a 1930 radio fix at Phù Liễn, which the printed sheets may not have
  absorbed.
- New form of the hypothesis (unproven): the printed longitudes carry the early rough longitude. The 1930 radio fix would
  show the size of the error. If that error is about +16–18″ (west on the sheets), it explains the shift.
- The 1906 decree figure (104°17′17″ E of Paris) is unaffected as a number, but is no longer the leading explanation.

**Test (decisive, cheap once the text is in hand):** the 1930 value for Phù Liễn and what it was compared with.
The shift is explained if (1930 radio longitude − network longitude) is within 14–20″ east (placement is west of OSM).
It is dropped if the difference is under 5″ or has the opposite sign.

Other leads from the same search: *BEFEO* carries the Service géographique's annual reports on Persée (1925: vol. 26,
pp. 385–389; 1926: vol. 27, pp. 299–300). The 1930 and 1931 volumes are the likeliest place for the radio longitude.
Not read.

### Source search, option B result (2026-12-04): decree confirmed, survey link still not

- **The decree figure is now in a period source.** *L'Avenir du Tonkin*, 21 June 1906 (reprinted in the
  `Observatoire_meteorologique_Phu-Lien.pdf` file on entreprises-coloniales.fr): from 1 July 1906 the official time for
  all Indochina is "celle du méridien de l'observatoire central de Phu-Liên (104°,17'17 E. de Paris)". The observatory
  was to phone the time "à une demi minute près" to the Hanoi telegraph office.
  **That is a legal-time meridian, set by a time service good to half a minute. It is not a survey origin.**
- **The tz thread (Parenti, Eggert, 2014)** adds: Paris at 2°20′14″ gives 106°37′31″ E, UT+7:06:30. Eggert, using a map,
  puts the observatory "a bit east of both values, at roughly 07:06:31", about 1 second of time = 15″ of arc east of
  the decree. This agrees in size with our 16.9″ gap, but it is the same comparison (decree against today's position),
  not an independent one.
- **Not found:** the Service géographique's own longitude for Phù Liễn, any 1930 or 1933 radio value, or any statement
  that the triangulation used Phù Liễn. The 1930 radio fix remains only in the unread Survey of India summary.
  The 1930–31 *BEFEO* volumes on Persée show no Service géographique report in the search snippets.
- **Status:** unresolved. A 1906 time meridian that sits about 15–17″ west of the station's true position is a fair
  hint that Indochina's early longitudes ran west. Whether the survey sheets inherit that is untested.

### Source found (2026-12-04): the survey's own longitude error — explains about two-thirds of the shift

**This supersedes the Phù Liễn-decree idea above.** The 1906 decree was a time meridian, not the survey origin.

**Source (read in full from a local download, not committed):** Survey of India, *Technical Report 1947, Part III, Geodetic
Work*, ch. II §4 "French Indo-China Triangulation" (pp. 11–14). What it says:
- The primary network is on Clarke 1880. **The origin is Hanoi Belvedere**, latitude 21°01′58.414″ and azimuth observed in
  1902; longitude 114.997608 grades (E of Paris) = 105°50′06.1″ E of Greenwich as printed.
- The longitude was **rough**: carried by a rapid 1886–87 triangulation from Haiphong, whose longitude was fixed in 1874 by
  telegraph from Cape St Jacques, which came from Singapore.
- **1930, repeated 1933:** Phù Liễn's longitude was observed with wireless time signals. The pillar was tied to the origin by
  triangulation. "It was discovered that the longitude adopted for Hanoi Belvedere in 1902 was in error by 34.72 seconds
  (centesimal) = 11″.25. All triangulation in Indo-China is, however, based on the 1902 value of the longitude of the
  datum; consequently all map meridians have to be shifted to the west by 11″.25."
- Later in the same chapter: "the F.I.C. values are in terms of a rough value of longitude at Hanoi Belvedere which needs
  **increasing by 11″**." (This second line fixes the sign: the printed longitudes are too small, so a sheet placed from
  them lands west of the truth. That is the sign we measure.)
- The network was never adjusted. "Good enough for mapping on 1/100,000 scale." Discrepancies of up to 1/6,000 in scale and
  30″ in azimuth remain at chain junctions. This is a British report, a secondary source on the French work; the OCR text
  of the digits agrees with itself (34.72 cs × 0.324 = 11.25″).

**Comparison with our measurements** (`scripts/indochine100k/origin_shift_561.py` → `work/indochine-100k/origin-shift-561.json`;
spherical approximation for metres per arc-second):

| | Median east error (arc-seconds, + = east of OSM) | 95% interval (bootstrap, 5,000, seed 20261204) | Left after the source's +11.25″ |
|---|---|---|---|
| Round 1 (n = 41) | −16.29 | −17.15 to −14.95 | −5.04 (about 150 m) |
| Round 2 (n = 18) | −17.66 | −25.26 to −12.58 | −6.41 (about 190 m) |

- The source's correction is about 325–341 m (11.25″ at 21°N to 11°N). That is roughly two-thirds of the measured 480–520 m.
  The sign is right and the size is the right order. The size does not match: 11.25″ lies outside both intervals.
- **Pre-set test** (written above: explained if 14–20″, dropped if under 5″ or opposite sign): the source gives 11.25″.
  That is outside the window, but far from the drop zone. Verdict: **partly explained, about 5–6″ (150–190 m) left over.**
- The leftover is unexplained. Candidates (none tested): the origin's deflection of the vertical (the origin was set
  to astronomical values, which puts that error into the whole datum); the Paris–Greenwich value the surveyors used; our own
  click bias; the OSM witness. Each is a guess.

**What this means:**
- The cause is now a documented one: a rough 1902 longitude at the origin, found wrong by 11.25″ in 1930–33 and never put
  into the sheets. The shift is a datum offset of the French network, not a fault of our reader or our placement.
- A source-based correction (+11.25″, about +330 m east) leaves about 150–190 m. The empirical +480 m leaves about 40 m
  at the median but cannot say why. Both are for Tuệ to choose; neither is applied.
- The same report says the origin is Hanoi, so the shift should hold wherever the French network was used (Indochina-wide).
  This agrees with the flat shift we measured from 10°N to 24°N and across Vietnam, Cambodia and Laos.
- Next test that could fail: Tonkin 1950 sheets or any other series printed from the same network should show the same
  west shift, if their graticule came from the same coordinates.

### Option C chosen (2026-12-04, Tuệ): sourced part plus a measured residual

Parameters (`scripts/indochine100k/origin_shift_561.py` → `work/indochine-100k/origin-shift-561.json`, both rounds pooled, n = 59):

| Part | Value | Basis |
|---|---|---|
| Sourced | **+11.25″ of longitude east** (about +325 m at 21°N, +341 m at 11°N) | Survey of India 1947, Part III, ch. II §4 |
| Residual, east | **+153 m** (the clicks say −152.6 m left; 95% interval 121–182 m) | **Measured, not sourced** |
| Residual, north | **−26 m** (clicks say +25.7 m) | Measured, not sourced; no sourced latitude correction is used |

The source also says the 1902 astronomical latitude at the Thanh Hoa base was in error by 41 centesimal seconds (about 13″)
and was redone in 1924. It does not say this moved the network origin, so I used no sourced latitude correction.

| Median / p90 distance to OSM (m) | Raw | Sourced only | Sourced + residual |
|---|---|---|---|
| Median | 510 | 240 | 232 |
| p90 | 1,378 | 1,130 | 1,026 |

- **In-sample.** The residual is fitted on the clicks it is scored on. No held-out number exists yet.
- **The residual barely moves the distance.** The median distance falls from 240 to 232 m. What is left (about 230 m
  median, about 1 km at p90) looks like witness noise (wrong junction, changed roads), which this check cannot separate from placement
  error. So the 153 m residual is real on the east axis (its interval excludes 0) but small beside the noise.
- **Correction to an earlier line:** "empirical +480 m leaves about 40 m" meant the per-axis medians. The median distance is
  about 230 m whichever correction is used.
- **Not applied anywhere.** Applying it to the live sheets is a production change and needs Tuệ's separate yes.

### Look at five corrected placements (2026-12-04, one reader, not blind)

`scripts/indochine100k/overlay_561_c.py` draws OSM roads and rivers over a 600 px crop of the old sheet at the live placement
(red) and the option-C placement (green). Images stay local (third-party scans):
`work/indochine-100k/correction-561-c-overlays/` in the main checkout, untracked.

**Choice rule, fixed before viewing:** per latitude band, the scored item whose raw error was closest to the median
(−480 m east): r1:76 Chhuk W (11.2°N), r2:2 Mimot E (12.1°N), r1:44 Saravane E (15.5°N), r1:29 Dong-Hoi W (17.5°N),
r2:32 Hanoi W (21.0°N).

What I saw (my reading, no measurement):
- **Chhuk, Mimot, Saravane:** green lies on the printed road and river, red is clearly off to one side. Clear gain.
- **Dong-Hoi:** green follows the shore and river better than red; the town streets are cluttered. Moderate gain.
- **Hanoi (W):** dense lines; green sits on the road and rail junction, red is beside it. Gain, harder to judge.
- No case where red looked better. Five cases are a look, not a test. These items were also used to fit the residual.

## Second source, 7 Dec 2026 (after the pre-set test)
The SGI's own account, *Service géographique de l'Indochine: son organisation, ses méthodes, ses travaux* (1931, Gallica
bpt6k9744970m), p. 19, read on the page image: Phu Liên's position, fixed in 1928, shows that "la longitude du Mirador
devrait subir une correction la reportant vers l'Est de 0 seconde de temps 848, soit 400 mètres environ"; the original
longitudes are kept "dans les calculs et pour la publication des cartes". 0.848 s of time = 12.72" (367-386 m). Same
direction as measured; 1.47" more than the Survey of India's 11.25". The pre-set window (14-20") was written for the
first source; applied unchanged, 12.72" is still below it: partly explained, about 3.3-3.6" (about 100 m) left.
P. 34 confirms the grid: Bonne, Y axis the meridian 115 g E of Paris through Hanoi, X axis tangent to 19 g N, the km
grid's rectangles bound the sheets.
