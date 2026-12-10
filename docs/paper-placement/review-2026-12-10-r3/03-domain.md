# Peer Reviewer 2 (Domain): historical cartography, colonial survey and datums

**Focus:** literature coverage and how cited works are described; the historical-geodetic argument in §3, §5.2 and §7 (origin longitude; Clarke 1880 read as WGS 84; deflection of the vertical; Paris longitude); the claim about published datums; the incremental contribution.

**Recommendation:** Major revision. **Confidence:** 4/5. I am confident on the geodesy and the georeferencing literature. I am less sure about the archival record of SGI and US Army Map Service datum work, which I could not reach online.

## Summary

The manuscript georeferences both editions of the SGI 1:100,000 map of Indochina from printed Bonne coordinates. It finds 11 catalogue errors and a series-wide offset of about 17.5" east. It traces 64-73% of that offset to an origin-longitude error that SGI (1931) and the Survey of India (1948) both record, and it tests the corrected positions blind on random sheets. The archival part is the paper's most original domain contribution. The SGI 1931 passage ("0 seconde de temps 848, soit 400 mètres environ", kept on purpose) is an excellent find. The geodetic reasoning around it, though, is thinner than the empirical work. (1) Deflection of the vertical is a necessary term, not an optional "possible cause". An astronomically correct origin still differs from a WGS 84 geodetic origin by about η sec φ. (2) The new claim that the ellipsoid model "explains" the north trend depends on the model. A geodesic-development model gives a slope below the measured interval. (3) The claim that the published datums "belong to later networks" is asserted without a source. It may be wrong for Indian 1954/1960, which US agencies built partly on French control. (4) The first-edition correction is borrowed from the second edition, although SGI recomputed latitudes in 1924. The contribution over Affek (2013) and Gede et al. (2022) is real but narrow: an archival cause plus a blind test. The paper should frame it that way throughout.

## Strengths

- §3 "The survey's own account": a primary source, quoted in French with page numbers, giving cause, direction, size and the decision to keep the error. A second, independent account (Survey of India 1948) agrees on direction and differs by 1.5". Few datum studies of colonial series get this close to the producer's own reasoning.
- §3 pre-registers a records range (14-20") before either source was read (ledger row 222). §5.2 then honestly reports that both values fall below it ("the records explain the offset only in part").
- §5.2 "A single translation": the three-parameter alternative is rejected by a pre-set 10% rule rather than adopted because it fits better. This is the right discipline, and it contrasts well with Gede et al. (2022).
- §6 "Testing a correction differs from fitting it" makes a clear, useful distinction for the datum literature.
- §5.1 Table 3 shows concretely that equal-size cells make catalogue errors invisible to residuals.

## Weaknesses

**W1 (MAJOR): Deflection of the vertical is treated as an optional cause when it is a required term.** §7 "Cause of the offset": "Possible causes are the deflection of the vertical at the origin, the assumed longitude of Paris and measurement bias." Supplement S6: "Deflection of the vertical was not computed." The SGI correction of 12.72" comes from an astronomic longitude (Phu Liên observatory). If that longitude were perfect, the geodetic longitude of the Mirador on a geocentric ellipsoid would still differ by η sec φ, where η is the prime-vertical deflection at the station(s) where longitude was observed (Haiphong, then Phu Liên). The expected offset is therefore 12.72" + η sec φ (with the right sign convention), not 12.72". Until this term is computed, "explains 64-73%" has no defined baseline. *Fix:* compute ξ, η at Haiphong, Phu Liên and the Flag Tower from EGM2008 (for example with the GeographicLib gravity model) and add η sec φ to the predicted offset. Report whether the 4.8-5.0" remainder falls inside it. If the authors cannot do this, replace "explain 64-73%" with "the recorded correction alone accounts for 64-73%; the deflection term has not been computed".

**W2 (MAJOR): The "ellipsoid explains the north trend" result depends on the model.** §7: "With a datum fixed at the Mirador, the change of ellipsoid alone gives 0.32" per 100 km in the north… The north trend therefore follows from the method." The model in S6 is a geocentric translation solved at the origin. That assumes parallel axes, which is the projective-type relation. An SGI network computed by development carries geodesic distances and azimuths from the origin on Clarke 1880. I recomputed the "read as WGS 84" error as a geodesic development: inverse geodesic on `clrk80ign` from the Flag Tower, direct geodesic on WGS 84 with the same distance and azimuth (pyproj Geod). This gives 0.20-0.26" per 100 km, for example +79 m north at 12°N / 107°E (1,007 km). That lies just *below* the measured interval 0.27-0.52, where the translation model gives 0.32. The term is also a function of signed Δφ, not of distance: it is about 0 for a sheet due west of Hanoi (my run: +0.2 m at 243 km west). Regressing on "distance from Hanoi" is therefore the wrong predictor. *Fix:* state which model represents a developed triangulation and why. Regress on Δφ, not distance. Report both models. Soften "Our method predicts this trend" to "is consistent with" unless the development model also falls inside the interval. Separately, §7 quotes 0.39" per 100 km and S6 quotes 0.40" (0.27-0.52); use one.

**W3 (MAJOR): The claim about published datums is unsourced and may be wrong.** §1: "The datums published for the region, Indian 1960 and Hanoi 1972, belong to later networks." The claim ledger (row 250) grades this C, "from general knowledge". Hanoi 1972 (EPSG:4147, Krassowsky) is a later network; I checked this on epsg.io. Indian 1954/1960 in Indochina, however, were defined by US agencies in the 1950s-60s, and US AMS sheets of Indochina were compiled in part from French control. If AMS re-computed SGI triangulation on Everest, the SGI-to-Indian relation is recoverable in effect, and "no published transformation" needs qualifying. *Fix:* read the datum notes in the margins of the AMS L7014/L7011 sheets the archive already holds. Also check NIMA TR8350.2 (Indian 1960 parameters for Vietnam near 16°N and Con Son) and Mugnier's PE&RS "Grids & Datums" columns on Vietnam, Laos and Cambodia, which typically give exactly this lineage. Then cite them, or state what they say and do not say.

**W4 (MAJOR): The first-edition correction ignores the 1924 latitude recomputation.** §7 "Reference data": "the 1902 latitude of the Thanh Hoa base was about 13" (410 m) in error and was redone in 1924. Our north offsets are small, so the sheets do not carry an error of that size." Those small north offsets come from the *second* edition (relief) and from feature rounds *on the second edition* (§4 step 4: the first-edition value comes "from the two feature rounds on the second edition"). The first edition runs 1900-47, and the 1:25,000 series 1903-43. Sheets computed before 1924, and possibly before 1931, may carry a different latitude and longitude basis. *Fix:* report the mean east and north residual of the first-edition and 1:25,000 blind points split by survey or print date (before or after 1924). At minimum, restrict the §7 sentence to the second edition.

**W5 (MAJOR): The Paris longitude is listed as a cause without being bounded.** §7 lists "the assumed longitude of Paris" among causes of a 4.8-5.0" remainder. S1 uses 2°20′14.025″. Historical values of Paris-Greenwich in use from about 1900 to 1950 differ from it by well under 1" (about 30 m). *Fix:* state which value SGI used (or the plausible range, with a source) and remove the term from the candidate list if its bound is under 1".

**W6 (MAJOR): The contribution is framed more broadly than the literature allows.** Abstract and contribution 2: "Independent evidence reveals a systematic offset that residuals cannot show." §2 correctly concedes that datum offsets of hundreds of metres are "well documented" (Affek 2013), and the literature screen itself concludes "Draft 1 must not read as if the shift itself is the finding". Contribution 2 and the Conclusion ("A map georeferenced from its printed coordinates cannot check its own position") still read as a general discovery. *Fix:* narrow contribution 2 to "an archival cause, quantified, for a series with no published transformation". Move the generic point that residuals cannot reveal a datum error into §2 as known (Jongepier et al. 2016; Affek 2013).

**W7 (MINOR): The origin identification is unsourced.** S6: "the Mirador (taken as the Flag Tower of Hanoi, 21.0325 N, 105.8397 E)". The model depends on this point. *Fix:* cite a source that the SGI Mirador is the Cột cờ (SGI 1931 or Solichon 1939, if they say so). State that the model is insensitive at the km level, which is likely true but should be stated.

**W8 (MINOR): The 1:25,000 test is weak evidence for a common origin.** §5.4 already admits that "B is closer than A whenever a sheet's error has an eastward component above about 240 m". Given that, 10 of 10 carries little weight for the *origin* hypothesis. The fitted 505 m east is the informative number, and it has no interval. *Fix:* give a bootstrap interval for the fitted offset. Frame the 1:25k result in §1 contribution 3 as "consistent with", as §6 already does.

## Missing or misdescribed references

| Item | Problem | Verification |
|---|---|---|
| Vaienti et al. 2025a vs 2025b | Table 1 gives the keypoint study as **2025b**; Supplement S7 gives it as **2025a**. 2025a is the deformation/genealogy paper | Internal inconsistency, checked in the files |
| Jenny and Hurni 2011 | Cited only "via Jongepier et al. 2016". A CaGIS paper should read and cite the original for a quoted claim | Original exists (Computers & Graphics 35(2)); quote not checked |
| Janata and Cajthaml 2020 | *Applied Sciences* 11(1) is the 2021 volume (published online late Dec 2020). Give the year as the volume does | Volume-year mapping from my knowledge; check DOI landing page |
| Molnár and Timár 2009 | In the screen (inner error of astronomically fixed networks 35-40 m, between networks up to 250 m), but not in the paper. It is the closest analogue for the size of the remainder | Second-hand only (via Affek); obtain before citing |
| Mugnier, PE&RS "Grids & Datums" (Vietnam, Laos, Cambodia) | Missing; likely the standard English summary of SGI datum lineage | **Suggested, not verified**: the ASPRS archive refused automated fetch (403) |
| NIMA TR8350.2 (2000), Indian 1960 Vietnam parameters | Missing; needed for W3 | Existence known; content for Vietnam not re-checked |
| Solichon 1939 (Gallica) | Read by the author (screen), but not cited; may give the post-1931 practice §7 says is unknown ("Neither source states which longitude the SGI used after 1931") | In the author's screen; not seen by me |
| Chiang, Duan, Leyk, Uhl, Knoblock (2020), *Using Historical Maps in Scientific Studies* (Springer) | Standard reference for automated map processing and georeferencing; absent from §2 | Suggested; existence known |
| Survey of India 1948 | Ledger row 24 still marks the page image unchecked; the quote "need increasing by 11″" is load-bearing | Not verified by me |
| Liu and Yang 2026; Cheng et al. 2026; Wu et al. 2026 | Not checked by me; Cheng is cited as "abstract read" for a quantitative claim (15 models) | Not verified |

Verified by web or local check: EPSG:4147 Hanoi 1972 (Krassowsky 1940). Affek 2013, Heitzler et al. 2018, Burt et al. 2020, Milleville et al. 2022 and Luft and Schiewe 2021 exist as cited, from my knowledge and the screen records. Their quoted content was not re-read.

## Questions

1. Which station's astronomic longitude was the 1902 value, and where was the 1928 Phu Liên value observed? The deflection term (W1) depends on it.
2. Did SGI use the clrk80ign parameters (a = 6,378,249.2, 1/f = 293.4660213), or another Clarke 1880? The difference is negligible but should be sourced.
3. Did any first-edition sheets print a revised longitude after 1931? Margins of late first-edition and early second-edition sheets could answer this.
4. Do the 11 southern-Laos/highland outliers share a separate triangulation chain or a connection to the Thai or Indian network? That would turn §7 "Known large errors" into a datum finding.

## Minor points

- §3: "367-386 m across the map area" uses a spherical 30.92 m per arc-second. State the ellipsoidal value or say "about".
- §3 "A second account": "They differ by about 1.5" (45 m) on its size". Since the SGI figure is in seconds of time (0.848 s), say that 11.25" is 0.75 s of time, so the reader sees that the two sources reported different observations, not a rounding difference.
- §5.2: the 16.0" (rectangle) and 17.5" (grid) values both appear. Figure 2 should state clearly which is the estimand.
- §2 "Datums of historical series": "A systematic modern survey may be an exception" is vague; say "a series with a geodetic basis".
- Table 1: "Threshold set in advance: yes" for Allord et al. 2014 is a fair reading of a specification, but it is not a pre-registered test. Footnote the difference.
