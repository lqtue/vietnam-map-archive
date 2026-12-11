# Peer Review Report

## Manuscript Information
- **Title**: External evidence finds, blind tests measure: positional error in the georeferenced Indochina 1:100,000 series
- **Manuscript ID**: draft 9.2 (`docs/paper-placement/draft.md`)
- **Review Date**: 12 December 2026
- **Review Round**: Round 4

---

## Reviewer Information

### Reviewer Role
Peer Reviewer 2 (Domain)

### Reviewer Identity
Historical cartographer of colonial surveys and datums (Service Géographique de l'Indochine, Bonne projection, Paris meridian, Clarke 1880) and of historical GIS.

### Review Focus
Whether the geodetic account of the ~500 m offset is right and stated with due caution: the survey records, the 12.72" correction, the deflection-of-the-vertical estimate, and Clarke 1880 read as WGS 84. Also the series description (editions, grid, sheet numbering, assembly diagram and printed ticks as catalogue witnesses) and the 1:25,000 transfer.

Sources opened: draft, supplement, claim ledger, `docs/research/osm-check-561.md` (the author's notes on SGI 1931, Survey of India 1947/48 and the 1909 history), `docs/research/review-analyses-2026-12-10.md` (deflection run). No web requests. No earlier review folder read. Where I rely on memory, I say so.

---

## Overall Assessment

### Recommendation
- [x] **Major Revision**

### Confidence Score
4. The geodesy and the history of the Indochina survey are core to this seat. I am less sure of some details of the post-1945 publishers and of which sheets took part in the international longitude campaigns. I mark those points.

### Summary Assessment
The paper georeferences both editions of the SGI 1:100,000 map of Indochina from their printed Bonne coordinates. It measures a common ~17.6" westward offset with relief matching and hand features, and traces most of it to a known error in the origin longitude that the survey kept. Then it blind-tests the corrected sheets. The archival work is a real contribution for the history of the SGI. A page-cited quote from SGI 1931 shows the survey knew of a 0.848 s (12.72") error and kept it. That turns a residual into a documented datum fault, and few HGIS papers manage that.

The weak point is the step added in this round: the deflection-of-the-vertical estimate. The author's own source notes say the 1902 origin's longitude was never observed at Hanoi. It was carried by triangulation from Haiphong (telegraph, 1874). The correction came from a radio time fix at Phù Liễn, tied to the origin by triangulation. So the deflection that belongs in the longitude sum is the one at Phù Liễn, not at the Mirador. The Mirador deflection belongs in the latitude, which was observed there, and the paper declines to use it there. The "87-96%" in the abstract rests on the wrong station. The paper also leaves out the Survey of India's statement that the network was never adjusted, with 30" azimuth and 1/6,000 scale misclosures at chain junctions. That evidence speaks directly to the rotation and scale terms that §7 calls unexplained. Both are fixable with one rerun and a paragraph. Neither touches the blind-test verdicts. Hence major revision, not reject.

---

## Strengths

### S1: The cause of the offset is documented from the survey's own record
SGI 1931 is quoted on the page with the figure in the survey's own unit ("0 seconde de temps 848, soit 400 mètres environ"), and the conversion is correct (0.848 s × 15 = 12.72"). The decision to keep the old longitudes is shown from the source. For a historical cartographer this is the most valuable result in the paper: it moves the 500 m from "unexplained residual" to "known datum fault".
**Evidence Anchor**: `text: §3 "la longitude du Mirador devrait subir une correction la reportant vers l'Est de 0 seconde de temps 848"`

### S2: Geodetic origin and projection origin are kept apart
Many papers on French colonial series conflate the triangulation origin with the projection's central meridian. This one does not, and the supplement gives a full PROJ string. The adopted origin longitude (114.997608 gr) and the Bonne meridian (115 gr) are close but not the same, and the text respects this.
**Evidence Anchor**: `text: §3 "This origin is distinct from the origin of the Bonne projection (Supplement S1)."`

### S3: The source test was fixed before the sources were read, and its result is reported as partial
The 14-20" range was written before either record was read (ledger row 222), and the paper reports honestly that both records fall below it.
**Evidence Anchor**: `text: §5.2 "Both values lie below the range set in advance (14-20"). By that rule, the records explain the offset only in part."`

### S4: Catalogue errors found from the print
Using the printed kilometre values to correct CartoMundi's cell assignments (Table 3) is sound cartographic practice. It shows the value of reading the sheet rather than trusting the index. The finding that two records point to the wrong scan "came with the files" is useful to the holding institutions.
**Evidence Anchor**: `table: Table 3`

### S5: Due caution on what the records do not say
The paper states plainly that "Neither source states which longitude the SGI used after 1931". It treats the Thanh Hoa latitude error as reported but not carried by the sheets. These are the right cautions.
**Evidence Anchor**: `text: §7 "Neither source states which longitude the SGI used after 1931."`

---

## Weaknesses

### W1: The deflection of the vertical is taken at the wrong station for longitude, and left out where it belongs (latitude)
**Problem**: §5.2 says both corrections "fix the astronomic longitude of the origin" and adds the EGM2008 deflection at the Mirador (-4.2"). The author's own notes on the Survey of India text (`osm-check-561.md`, l. 385-392) say something else. In 1902 only the latitude and azimuth were observed at Hanoi. The longitude was "rough", carried by an 1886-87 triangulation from Haiphong, whose longitude was fixed in 1874 by telegraph from Cape St Jacques and Singapore. The 1930/1933 radio fix was made at Phù Liễn, "tied to the origin by triangulation". The quantity the records give is therefore c = Λ(Phù Liễn, radio) − λ(Phù Liễn, network). The WGS 84 longitude at Phù Liễn is Λ − η·sec φ, taken at Phù Liễn. So the total east offset is c − η(Phù Liễn)·sec φ. The Mirador's η does not enter, because no longitude was ever observed there.

Latitude is the reverse case. The origin latitude was observed astronomically at Hanoi in 1902, so ξ at the Mirador (+2.4") does enter the latitude directly: sheets should lie about 75 m north. The paper sets this aside ("cannot be treated the same way without more sources"), but its own source is that source. The measured 27-43 m north sits between zero and the predicted 75 m. That is a partial agreement worth reporting, with the Clarke-as-WGS84 term as the other part.
**Evidence Anchor**: `text: §5.2 "They fix the astronomic longitude of the origin, which differs from its geodetic longitude by the deflection of the vertical."`
**Why it matters**: The "87-96%" appears in the abstract, §1 contribution 2 and the conclusion. Phù Liễn (Kiến An hills, about 90 km ESE of Hanoi) may have a similar η, and then the figure would survive. But that is a guess until it is computed. As written, a geodesist would reject the reasoning, whatever the number.
**Suggestion**: Rerun `deflection_mirador.py` at the Phù Liễn pillar (the notes give the OSM station at 106.62997° E). Restate the longitude sum as c − η(PL)·sec φ. Apply ξ at the Mirador to the latitude and report it beside the measured north offset. Note EGM2008's weaker terrestrial gravity coverage over Indochina: 1-2" deflection error is plausible there (my estimate, not checked). Keep the post hoc label. If the Phù Liễn value differs a lot, change the abstract.
**Severity**: Critical
**Confidence**: 4 (core expertise: astro-geodetic origins; the station history is taken from the author's own notes on the Survey of India text)

### W2: The survey's own statement that the network was never adjusted is left out, yet it bears on the "unexplained" spatial pattern
**Problem**: The author's notes (`osm-check-561.md` l. 397) record the Survey of India: the network "was never adjusted", "good enough for mapping on 1/100,000 scale", with misclosures "up to 1/6,000 in scale and 30″ in azimuth" at chain junctions. The 1909 history adds that the 1902-05 chains started from several bases (Son Tay, Thanh Hoa, Cap Saint-Jacques) and were joined later. §7 reports a rotation of 27" and a radial scale term of about −81 m at 1,067 km (about 1/13,000), then concludes "An origin error alone therefore does not account for the pattern". It offers only Clarke-as-WGS84 as a candidate.
**Evidence Anchor**: `text: §7 "the sheets appear rotated by 27" (about 140 m at 1,000 km)"`
**Why it matters**: An unadjusted network of chains with 30" azimuth and 1/6,000 scale misclosures predicts rotations and scale errors of exactly this order. It also predicts that they grow away from the origin and jump at chain junctions. That is the most natural historical explanation of the §7 pattern, and it is already in the author's sources. Without it the reader may think the origin story has failed, when the record predicts the residual pattern.
**Suggestion**: Add the quote and the base list to §3. In §7, set the measured rotation and scale beside the reported misclosures, as a candidate and not a fit. If the chain layout can be found (SGI 1931 should show it), check whether the 13 far sheets fall beyond a chain junction.
**Severity**: Major
**Confidence**: 4 (core expertise; quotes taken from the author's notes, page images not seen by me)

### W3: A direct witness of the total offset at the origin is available and unused
**Problem**: The Survey of India gives the adopted origin coordinates: latitude 21°01′58.414″, longitude 114.997608 gr E of Paris (105°50′06.1″ E of Greenwich as printed). The supplement places the Mirador at the Flag Tower (21.0325 N, 105.8397 E). As a reviewer's quick check, not a result: 105.8397° − 105.83508° = 16.6" east (about 480 m), and the latitude differs by 1.4" (about 43 m, adopted north of modern). These are the size and direction the paper measures.
**Evidence Anchor**: `absence: §3 and §5.2 — expected a comparison of the origin's published coordinates with the monument's modern position; checked §3, §5.2, §7, Supplement S1 and S6`
**Why it matters**: This one point summarises everything (origin longitude error, deflection, and any constant of ours) with no relief matching and no clicking. It would be a third line of evidence, independent of the other two. Two caveats: it depends on identifying the "Belvedere"/"Mirador" with the Flag Tower and on knowing where on the tower the station stood. The 4-decimal coordinate is good only to about ±5 m.
**Suggestion**: Find a surveyed modern position of the Flag Tower (Cột cờ Hà Nội). State the Belvedere = Mirador = Flag Tower identification as an assumption with its source. Report the difference as a check, labelled post hoc.
**Severity**: Major
**Confidence**: 3 (geodesy certain; the Flag Tower identification is my belief, widely used but not checked here)

### W4: The 1:25,000 transfer is not independent of the 1:100,000 in the way §1 and §5.4 imply
**Problem**: Contribution 3 and §5.4 present the 1:25,000 as "a second series that was not used to estimate it". All 1:25,000 sheets lie in the Tonkin and Thanh Hóa delta, within about 150 km of the origin. They rest on the same triangulation. As far as I know, the delta sheets of the 1:100,000 were compiled from these 1:25,000 field surveys, so the two share lineage (I am fairly but not fully sure; SGI 1931 should say). The paper's pipeline also treats both with the same Paris constant and the same Clarke-as-WGS84 reading.
**Evidence Anchor**: `text: §1 "The same correction also improves a second series that was not used to estimate it. This result is consistent with a common origin error."`
**Why it matters**: Near the origin, every candidate cause predicts the same shift on the 1:25,000: an origin error, a constant of ours, or the network's own offset. The test therefore confirms that the shift lives in the network near Hanoi. It cannot tell causes apart, and it says nothing about the south, where the pattern problems are. §6 says part of this ("consistent with... but it does not establish one"). The front matter oversells it. Note also that the fitted 505 m at 20.5°N is 17.5", the same angle as the 1:100,000. That agreement is better stated in arc-seconds.
**Suggestion**: State the shared network and probable shared lineage in §3 and §5.4. Recast contribution 3 as "the offset carries to another series on the same network near the origin". Name a stronger transfer for future work: a southern series on the same network, or a series with a known modern datum note.
**Severity**: Major
**Confidence**: 3 (lineage of delta 1:100,000 from 1:25,000 levés is from memory)

### W5: Modern datum literature is missing: Indian 1960 and the US Army Map Service sheets
**Problem**: §1 says "We found no published transformation between the survey network of this series and a modern datum". In the 1950s-60s the US Army Map Service and later NIMA/NGA treated the Indochina triangulation as the basis of the "Indian 1960" (and "Indian 1954") datums on the Everest ellipsoid. NIMA TR8350.2 gives shift parameters for them (Vietnam near 16°N; Con Son). These are not the SGI's Clarke 1880 Hanoi coordinates, and I am not sure of the exact lineage. But they are the obvious modern literature, and the AMS sheets in VMA's own holdings may print datum notes or French grid ticks.
**Evidence Anchor**: `text: §1 "We found no published transformation between the survey network of this series and a modern datum."`
**Why it matters**: A specialist reader will ask at once how the 17.6" relates to the Indian 1960 shifts. If an AMS sheet prints Bonne ticks beside UTM on a stated datum, that is a published transformation of the kind the paper says does not exist.
**Suggestion**: Cite TR8350.2 (Indian 1954/1960) and say what it does and does not cover. Look at the margins of the L7014 / L701 sheets already in VMA for "Indochina Bonne grid" ticks or a datum note. Narrow the "no published transformation" sentence to the SGI's own Clarke 1880 Hanoi coordinates.
**Severity**: Major
**Confidence**: 3 (the datums exist; how directly they derive from the SGI network is from memory)

### W6: The correction is applied as constant metres, but an origin longitude error is constant in arc-seconds
**Problem**: Step 4 shifts every sheet by 514 m (or 480 m) east, and S1 converts metres to longitude at each sheet's latitude. An origin longitude error is a constant angle. Across 9-23°N, 17.6" spans about 500-537 m, so a constant-metre shift misplaces the north and south ends by about ±18 m in opposite directions.
**Evidence Anchor**: `text: Supplement S1 "The correction is applied after the inverse projection: λ += δ_e / (R_N cos φ)"`
**Why it matters**: The size is small next to 200 m. But it does not match the paper's own causal story, and it slightly confounds the §7 latitude trend test (M2).
**Suggestion**: State the correction in arc-seconds (about 17.6" east, about 0.9" south), or justify metres. A rerun of the blind scores is optional. Report all offsets in both units throughout (§5.2 already mixes them).
**Severity**: Minor
**Confidence**: 5 (core expertise)

### W7: The two written records are presented as two accounts; they may be one
**Problem**: §3 calls the Survey of India "A second account" that "reached a similar conclusion". The Survey of India gives the error in centesimal seconds (34.72"), the French unit, so it is most likely compiled from French reports, not measured by itself. The dates also differ. SGI 1931 has Phù Liễn's position "fixed in 1928"; the Survey of India has radio fixes in 1930 and 1933. That suggests two or three determinations, which could explain the 1.5" gap.
**Evidence Anchor**: `text: §3 "The two sources agree on the cause, the direction and the decision to keep the error."`
**Why it matters**: Agreement between a source and its copy is not corroboration. Different dates would turn the 1.5" gap into a measure of how the determinations scatter.
**Suggestion**: Say the Survey of India probably relays French data. Give both dates. Look for the primary report: the French national reports to the International Association of Geodesy, and the results of the 1926 and 1933 international longitude campaigns. Whether an Indochina station took part I do not know; it is worth checking. Also verify the Survey of India quotes on the page image before posting; ledger row 24 marks this as still open.
**Severity**: Minor
**Confidence**: 3

### W8: Series and sheet description needs tightening
**Problem**: Several points a cartographic historian would stumble on:
(a) "Edition" is CartoMundi's series split (325 / 561). French sheets also carry their own "Édition" dates, so "first/second edition" for whole series can mislead. Define the term once.
(b) The paper says each "standard sheet occupies one grid cell" of 37.5 × 50 km, and also that most records are half-sheets. If the 37.5 km cell is the half-sheet, say so, and give the full-sheet size. The "west and east halves exchanged" entry in Table 3 at 37.9 km, rather than 37.5 km, needs a word.
(c) The first edition is dated 1900-47, but the origin dates from 1902 and the chains were joined after 1905. The earliest sheets may rest on provisional coordinates (Haiphong 1874 or Saigon 1869 fixes) and been re-gridded later. Say whether any sampled sheet predates the network.
(d) SGI 1931 is the publisher for the pre-war sheets. For 1947-59 the imprint may differ: post-war reorganisations, an IGN section, a national service from the mid-1950s. I am unsure of the exact names. Quote the imprint the sheets print rather than assign all to the SGI.
(e) The sheet numbering scheme, which the assembly-diagram witness relies on, and the W/E naming (Ouest/Est on the print?) are not described.
(f) "Haiphong observatory" (the 1874 station) and Phù Liễn (founded 1902, near Haiphong) are easily confused. Name them apart.
(g) The motive "so as not to move the meridians of maps already published" should be quoted or marked as the author's reading. The quote in the notes is "dans les calculs et pour la publication des cartes".
**Evidence Anchor**: `text: §3 "The Service Géographique de l'Indochine (SGI) published the 1:100,000 map of Indochina in two editions."`
**Why it matters**: Precision in the series description is what this readership checks first.
**Suggestion**: One short paragraph in §3 covering (a)-(f); fix (g) in place.
**Severity**: Minor
**Confidence**: 3 (b, c, e, f, g certain as gaps; d from memory)

### W9: The assembly diagram and printed ticks are two witnesses from one plate
**Problem**: §5.1 calls the printed ticks and the margin assembly diagram "two further witnesses". They are independent of the catalogue, which is what matters for finding misfiling. They are not independent of each other or of the corner values: all three are on the same plate, drawn by the same office. Assembly diagrams are also sometimes reprinted from older plates and can show outdated neighbours or numbering after a re-sheeting.
**Evidence Anchor**: `text: §5.1 "two further witnesses flagged misfiled sheets without the operator"`
**Why it matters**: The 97% on planted catalogue errors is a fair measure against the catalogue. It does not cover a drafting error on the plate, nor a diagram left stale between editions.
**Suggestion**: Say the witnesses are independent of the catalogue, not of each other. Report any sheet where diagram and ticks disagree, which is a sign of a stale diagram. Check whether second-edition sheets print a second graticule in degrees east of Greenwich; that would show directly which longitude was used after 1931.
**Severity**: Minor
**Confidence**: 4

### W10: The sign convention for the north offset is hard to follow
**Problem**: §5.2 gives "480 m west and 30 m north of the ground" (where the sheet lies), a correction of "27 m south" (how far it moves), and residuals "43 m west and 22 m south". §7 says "our estimates range from 27 m south to 43 m north" without saying of what.
**Evidence Anchor**: `text: §7 "our estimates range from 27 m south to 43 m north"`
**Why it matters**: The latitude argument in W1 depends on this sign.
**Suggestion**: Use one convention throughout ("the sheet lies X of the ground") and add it to the S1 definitions.
**Severity**: Minor
**Confidence**: 5

---

## Detailed Comments

### Title & Abstract
The abstract's "With the deflection of the vertical at the origin, estimated afterwards from a gravity model, they explain 87-96%" should change to the station-correct form (W1). Until it is recomputed, drop the figure or give it as a range with its station. "The survey knew that its origin longitude was wrong and retained it" is well supported by SGI 1931.

### Introduction
"It can still lie 500 m from the ground it depicts. The cause was partly known to its makers" is accurate and well judged. Contribution 3 oversells the 1:25,000 (W4).

### Related Work / Datums
§2 *Datums* is sound on Affek, Timár and Gede. It lacks the Indochina-specific modern datum literature (W5) and any primary geodetic report of the SGI (IAG national reports; W7). Jenny and Hurni's "can often be neglected" is fairly countered by the observation that a systematic modern survey is the exception.

### Section 3
Add: the origin's longitude history (Haiphong 1874 telegraph via Cape St Jacques and Singapore; carried by triangulation 1886-87); latitude and azimuth observed at Hanoi in 1902; the several bases and the unadjusted network with its misclosures (W2); the Belvedere/Mirador/Flag Tower identification (W3). This turns §3 into a proper geodetic history in one extra paragraph. The Clarke 1880 IGN parameters match PROJ `clrk80ign`. The ledger still marks them [CHECK]; cite a historical source for the SGI's adopted figure if one exists.

### Section 5.2
The relief and feature evidence is convincing for the size and direction. The records paragraph is correct. The deflection paragraph needs W1. The three-parameter datum test is reasonable. With W1 corrected, consider a two-term origin model (Δλ, Δφ at the origin, plus the Clarke→WGS 84 substitution) as the physically meaningful alternative to a free 3-parameter shift.

### Section 5.4
See W4. In arc-seconds, 505 m at 20.5°N is about 17.5", which agrees with the 1:100,000 to within the noise. Say it that way.

### Section 7
"Other possible causes of the remainder are the assumed longitude of Paris and measurement bias." Add: the error of the 1928/1930/1933 radio determinations themselves (a few hundredths of a second of time, about 0.3-0.7" in my experience); the Phù Liễn-to-Mirador triangulation tie in an unadjusted network; and EGM2008 error. Do not add the 5.3" (about 102 m) between the Airy meridian and the IERS meridian. Longitudes from time signals referred to Greenwich are astronomic, and that offset is already inside the local deflection term. A reader may raise it, so a sentence saying why it does not apply would help.

### Section 6, Section 8
The conclusion "The survey had recorded about two-thirds of this error and kept it" is correct and well judged. "The deflection of the vertical at its origin may account for most of the rest" must follow W1.

---

## Severity-ranked list

| # | Severity | Finding |
|---|---|---|
| W1 | CRITICAL | Deflection taken at the Mirador for longitude; by the author's own sources it belongs at Phù Liễn (longitude) and at the Mirador only for latitude. The 87-96% in the abstract rests on this. |
| W2 | MAJOR | The survey's own record of an unadjusted network (30" azimuth, 1/6,000 scale misclosures, several bases) is left out, yet it fits the §7 rotation and scale terms. |
| W3 | MAJOR | The origin's published coordinates against the Flag Tower's modern position give a direct, independent check (quick check: about 16.6" E, 1.4" N), unused. |
| W4 | MAJOR | The 1:25,000 transfer shares network, region and probably lineage with the 1:100,000; it cannot tell causes apart; the front matter oversells it. |
| W5 | MAJOR | Indian 1954/1960 (NIMA TR8350.2) and AMS sheet datum notes are not discussed; "no published transformation" needs narrowing. |
| W6 | MINOR | Correction in constant metres, not constant arc-seconds (±18 m across the range). |
| W7 | MINOR | The Survey of India likely relays French data; the dates differ (1928 vs 1930/33); look for the IAG and longitude-campaign primary reports; check the page images. |
| W8 | MINOR | Series description: "edition", half-sheet vs cell, pre-1902 sheets, post-war imprint, numbering, Haiphong vs Phù Liễn, motive quote. |
| W9 | MINOR | Assembly diagram and ticks are independent of the catalogue, not of each other; diagrams can be stale. |
| W10 | MINOR | North-offset sign convention unclear. |

None of these changes a blind-test verdict. W1-W3 change how §3, §5.2 and §7 explain the offset, and W1 changes a number in the abstract.
