# Peer Reviewer 2 (Domain): historical cartography, colonial geodesy, HGIS

Manuscript: "Can a placed map check itself? AI-assisted georeferencing of the Indochina 1:100,000 series, with blind human checks" (draft of 10 Dec 2026). Read in full with supplement S1-S7, the claim ledger rows on the datum, and `lit-search/screen.md`.

**Role and focus.** Literature coverage (automated georeferencing, series datums, French colonial geodesy of Indochina, accuracy assessment); accuracy of how cited works are described; the geodetic argument in §3, §5.2 and §7; the claim that no datum parameters are published; the size of the contribution.

## Recommendation and confidence

**Major revision.** Confidence 4 of 5 (strong on the geodesy and the HGIS literature; I did not rerun the code or open the Survey of India scan).

## Summary

The paper georeferences both SGI editions of the 1:100,000 Indochina map from printed Bonne kilometre values, finds 11 catalogue errors, measures a series-wide offset of about 16-17" of longitude (about 500 m west) by relief matching against GLO-30, traces most of it to an origin-longitude error that the SGI itself recorded in 1931 and kept, and tests the corrected sheets blind on random samples (median about 200 m on both editions; 77 m on a 1:25,000 transfer test). The method and the blind-testing protocol are careful, and the archival find is real and useful. My concerns are in the geodesy. The paper treats the offset as "origin longitude error plus an unexplained remainder", but the remainder and the north trend have obvious standard candidates that the paper does not compute: deflection of the vertical at the astronomic origin, and the ellipsoid substitution (Clarke 1880 coordinates read as WGS 84). The SGI's own annual reports, which would say which longitude was used after 1931, were not read. The claim "no published datum parameters" is defensible only in a narrow form and should engage with Indian 1960 and Hanoi 1972, both of which have published transformations and both of which descend, at least in part, from the French network. Literature on colonial survey history is almost absent.

## Strengths

1. **The archival explanation is a real contribution.** §3, "la longitude du Mirador devrait subir une correction la reportant vers l'Est de 0 seconde de temps 848 ... ", with the decision to keep "les longitudes primitivement adoptées", is a rare case where a historical datum offset is traced to the survey's own written decision. The second, independent witness (Survey of India 1948) agreeing on cause, direction and policy strengthens it.
2. **Direction and size were tested against a range fixed in advance** (§4 step 3, "14-20" in the measured direction"; ledger row 222). Honest reporting that both sources fall below that range (§5.2, "by that rule the records explain the offset only in part") is exactly right.
3. **The 1:25,000 transfer test (§5.4)** is the right kind of geodetic test: an origin error should travel to every series computed from that origin. 10 of 10 sheets improved.
4. **Catalogue errors exposed by printed coordinates (§5.1, Table 3)** are a useful, concrete warning for anyone using CartoMundi records.
5. **Clear separation of planimetric and geodetic accuracy** (§1, after Jongepier et al. 2016 and Blakemore and Harley) frames the paper's question well.

## Weaknesses

**W1 (CRITICAL). The ellipsoid substitution is folded into the "offset" and never modelled, yet it plausibly explains the north trend.** S1: "The Clarke 1880 graticule of the time is read as if it were WGS 84; any part of the offset that comes from this is not separated." §7 and S6: "Among the 112, the north offset rises 0.40" per 100 km ... An origin error is therefore not the whole explanation." A local astro-geodetic network computed on Clarke 1880 (IGN: a = 6,378,249.2 m, 1/f = 293.466) and read as WGS 84 coordinates acquires a position-dependent shift. A rough check: at 16°N the Clarke 1880 meridian radius is about 80 ppm shorter than the WGS 84 one, so ground distances south of Hanoi turn into latitude differences that are too large by about 8 m per 100 km. That has the same order and form as the 12 m per 100 km north trend in S6. The east-west effect through the prime-vertical radius is about 20 ppm, small enough to fit the "constant east offset" result. **Fix:** compute the predicted field directly. Transform the Bonne grid with the origin (Mirador) held at its astronomic coordinates on Clarke 1880, project to WGS 84 at the origin, and compare the predicted east/north field with the 112-sheet relief offsets. Report the residual trend. Check the sign against the data before claiming it. Then restate §7 so that the remainder is explained, or not, after this term. The "three-parameter datum transformation" (§5.2) should be described exactly: geocentric dx, dy, dz with an ellipsoid change, or a plane translation? Only the former includes this effect.

**W2 (MAJOR). Deflection of the vertical at the origin is named but not estimated.** §7: "Possible causes are the deflection of the vertical at the origin, the assumed longitude of Paris and measurement bias." The SGI fixed its origin astronomically (SGI 1931; the network was built from astronomic stations linked by triangle chains). A modern geodetic longitude differs from an astronomic one by η sec φ. A 3.3-4.9" remainder (about 95-145 m) is well within the range of deflections in northern Vietnam, near mountains. This is computable: EGM2008 (or a newer model, such as XGM2019) gives ξ and η at the Mirador and at Phu Liên. The Paris term is negligible by comparison: the Paris-Greenwich difference adopted in 1911 (9 min 20.91 s) differs from older determinations by hundredths of a second of time, a fraction of an arcsecond. **Fix:** report ξ, η at the origin from a global gravity model with its uncertainty; subtract η sec φ from the remainder; drop or quantify the Paris term. The same ξ predicts a north offset at the origin, which bears on W4.

**W3 (MAJOR). The primary sources that would close the account were not read.** §7: "Neither source states which longitude the SGI used after 1931." The SGI's *Compte rendu annuel des travaux* series (e.g. 1924, on BnF's France-Vietnam heritage site; others in the Bibliothèque numérique de la Défense and on Gallica) and Solichon (1939), which is listed in `lit-search/screen.md` but not cited, are the obvious places for later redeterminations. The second edition (1947-59) was made after the SGI was reconstituted and the AMS took up the French data. If the later survey changed its longitude, the second edition should differ from the first by up to 12.72". The paper's own numbers allow this test: the second edition gives 514 m east, the first 480 m east, from different evidence. **Fix:** read the annual reports after 1928 for the origin and Phu Liên longitudes; state whether the second edition reused the 1902 value; compare the edition offsets with matched evidence (relief on both).

**W4 (MAJOR). The latitude evidence is left unreconciled.** §7: "The Survey of India reports a latitude error of about 410 m at the Thanh Hoa base in 1924, which we did not examine." A 410 m (about 13") latitude discrepancy in the same report that supplies the 11.25" longitude figure cannot be set aside while the longitude figure is used as a witness. The measured north component is small (27 m south to 43 m north). Either the Thanh Hoa figure concerns a separate, later-joined network, or it is a deflection effect at an astronomic station, or the SGI corrected latitude but not longitude. Each reading changes how the longitude story should be told. **Fix:** read and quote the passage, say what network it refers to, and explain why it does not appear in the maps (or does, in the north trend).

**W5 (MAJOR). "No published datum parameters" needs a narrower wording and engagement with Indian 1960 and Hanoi 1972.** §1: "We found no published datum parameters for this series." This is probably true of the SGI's own Hanoi-origin system. However, EPSG lists Indian 1960 (EPSG:4131, Everest 1830, for Vietnam and Cambodia) with geocentric translations from DMA TR 8350.2 (1993), and Hanoi 1972 (EPSG:4147, Krassowsky) with translations that EPSG says were derived in the Vung Tau area, accurate to 25 m per axis. Both exist (verified on epsg.io). The US L7014 1:50,000 sheets on Indian 1960 were compiled in part from SGI sheets; some L7014 sheets credit the SGI (e.g. a Nha Trang sheet "Service Géographique de l'Indochine 1931; reissued 1953", printed by AMS 1963). The paper must say why these do not apply. Better, it can use them: L7014 GeoPDFs on Indian 1960 are freely available, and a sheet-by-sheet comparison of L7014 with SGI sheets over the same ground would be a fourth, independent witness on how the AMS handled the French origin. Also cite DMA TM 8358.1 (*Datums, Ellipsoids, Grids and Grid Reference Systems*) for the Indochina Bonne grid, if it lists one. I have not checked this. **Fix:** "We found no published transformation between the SGI's Hanoi-origin coordinates and WGS 84; later datums for the region (Indian 1960, Hanoi 1972) have published parameters but are different systems (refs)."

**W6 (MAJOR). "Origin" is ambiguous between the geodetic origin and the projection origin.** §3 places "the origin at the Mirador of Hanoi"; S1 gives the Bonne central meridian as 115 gr east of Paris and the standard parallel as 19 gr (17.1°N), which is not Hanoi. Readers in this field will ask which one the 1931 correction moves. Only the geodetic origin carries the 12.72" into every computed longitude. A projection-origin change would move the grid, not the features. **Fix:** one sentence separating the two. State where the 115 gr / 19 gr values come from (a sheet margin, an SGI text, or IGN documentation) and cite it. Margins "name the ellipsoid but no datum or origin" (§3), so the projection parameters need a source.

**W7 (MAJOR). Percentages of the offset "explained" are presented with more precision than the evidence allows.** Abstract: "Survey records account for 64-80% of this offset." The denominator mixes 16.0" (relief, against earlier rectangular positions, §5.2), 17.5" (S6, 112 sheets), and 17.7" (feature round 2, "with a wide interval"). The numerator mixes the SGI value with the Survey of India value. After W1 and W2 the remainder may shrink or change sign. **Fix:** give one denominator with its interval (the relief pool used for the correction), state the explained fraction as a range with that interval, and move "64-80%" out of the abstract until W1-W2 are done.

**W8 (MINOR to MAJOR). The literature on colonial survey and on historical datums is thin.** §2 "Datums of historical series" rests on Affek (2013), Timár (2023) and Gede et al. (2022), all Habsburg or Hungarian. Molnár and Timár (2009) is named in the screen but not cited. There is no work on French colonial mapping of Indochina at all. The paper's claim that the SGI "knew that its origin longitude was wrong and retained it" is a history-of-survey claim and needs that context. See the reference list below.

## Missing or misdescribed references

Verified to exist (web check, this review):
- **EPSG:4131 Indian 1960** and its DMA TR 8350.2 (1993) translations; **EPSG:4147 Hanoi 1972**, with a TOWGS84 of -17.51, -108.32, -62.39 m, derived near Vung Tau, 25 m per axis. Needed for W5.
- **SGI, *Compte rendu annuel des travaux exécutés*** (e.g. 1924, BnF heritage "France-Vietnam"; other years in Défense and Gallica). Needed for W3.
- **Thongchai Winichakul (1994), *Siam Mapped*.** The standard work on survey and boundary-making on the Siam-Indochina frontier, relevant to the Laos and Cambodia sheets with the largest errors.
- **1906 decree fixing the Phu Liên meridian as the legal time standard** (discussed in tz database sources; I did not verify the primary text). This relates to the Phu Liên/Haiphong longitude chain in §3.

Suggested, not verified by me:
- Molnár, G. and Timár, G. (2009) on the astronomic local networks of the Habsburg surveys. This is the closest analogue: an astronomic origin and network offsets of up to 250 m. The authors' screen marks it "get before citing".
- Leyk, Boesch and Weibel (2005) and Kaim et al. (2014) on uncertainty in historical maps. Kaim is in the screen but not cited.
- Jenny (2006) *MapAnalyst* and Jenny and Hurni (2011) read in the original. The latter is now "quoted in Jongepier et al. 2016", a second-hand quote. Read and cite the source directly.
- Chiang, Duan, Leyk, Uhl and Knoblock (2020), *Using Historical Maps in Scientific Studies* (Springer), and Uhl and Duan's work on large map archives. Both are standard for series-scale HGIS.
- A gravity-model citation for W2 (Pavlis et al. 2012, EGM2008).
- DMA TM 8358.1 and NIMA TR 8350.2 as the sources for old grids and datums.
- Secondary histories of the SGI and the Bureau topographique (from 1886). The SGI and Solichon (1939) are primary sources, but a reviewer will look for one modern historical account.

Possibly misdescribed:
- **Blakemore and Harley (1980).** The screen notes that Jongepier cites it as 1982, and the lit-search file marks the year "[CHECK]". The draft gives 1980 without resolving this.
- **Burt et al. (2019)** is listed as *CaGIS* 47(1). That issue is dated 2020, so cite it as 2020, published online 2019.
- **Cheng et al. (2026)** carries "(abstract read)" in the reference list. A claim that "all of them sometimes replaced the printed text" should rest on the full text, or the sentence should be softened.
- **Survey of India (1948).** Ledger row 24 says the page image is "still to look at before posting". The quotation "need increasing by 11″" must be checked against the image, because OCR often corrupts primes.

## Questions to the author

1. Does the second edition reuse the SGI's 1902 longitudes, or the post-war network? Who computed it: the SGI, the IGN, or the AMS?
2. Was the 1931 correction of 0.848 s of time ever applied to any SGI product, for example the 1:25,000 or the 1:500,000?
3. What does EGM2008 give for η and ξ at the Mirador?
4. If you apply the Clarke-to-WGS 84 ellipsoid change at a fixed origin, does the north trend on the 112 sheets disappear?
5. Did you compare L7014 (Indian 1960) sheets with SGI sheets on common ground?
6. Is the southern Laos and central highlands cluster (11 of 119 sheets more than 250 m off, §5.2) a separate network block joined late, as the air-photo sources suggest (S4, S5)? If so, the "single offset" is a property of the Tonkin-Annam triangulation, not of the series.

## Minor points

- §3: "367-386 m across the map area". State the latitudes used, as for 505 m at 20.5°N in Figure 2.
- §5.2 states the relief offset (16.0") against the "earlier rectangular positions", but the correction comes from a different pool (514 m). Give the correction in arcseconds as well, so readers can compare it with 12.72" and 11.25".
- Figure 2 should show the predicted ellipsoid and deflection terms once they are computed.
- §6: "Both series also share the assumed longitude of Paris and the treatment of Clarke 1880 coordinates as WGS 84". This is a fair caveat, but it also means the 1:25,000 transfer cannot separate the origin error from the ellipsoid term. Say so.
- §2: "Others adjust the parameters until the sheets fit (Gede et al. 2022)". Gede et al. read the datum from a 1952 paper first and then tuned it. Describe this fairly, since §6 sets the paper against them.
- The title term "AI-assisted" overlaps with W1-W7 in no way. The domain contribution is the geodetic diagnosis, and the title could say so.
