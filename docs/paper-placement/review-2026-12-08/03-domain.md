# Peer Review Report

## Manuscript Information
- **Title**: Automated georeferencing of the Indochina 1:100,000 map series using printed coordinates and blind checks
- **Manuscript ID**: draft 4.1 (2026-12-08), with `supplement.md` (S1-S5) and `claim-ledger.md`
- **Review Date**: 2026-12-08
- **Review Round**: Round 1

---

## Reviewer Information

### Reviewer Role
Peer Reviewer 2 (Domain)

### Reviewer Identity
Researcher in computational historical cartography at a Time Machine lab (georeferencing propagation, planimetric
distortion, map genealogy), with working knowledge of survey geodesy (Card #3, `00-field-analysis.md`).

### Review Focus
Whether the paper places itself correctly against DHLAB / Time Machine map work (Vaienti 2024, 2025; Petitpierre),
SoDUCo-style Paris work and the European series literature; whether the SGI datum reading and the leftover 3-5" are
argued as a geodesist would argue them; whether the 1:25,000 test shows what §6 says it shows.

---

## Overall Assessment

### Recommendation
- [ ] Accept
- [ ] Minor Revision
- [x] **Major Revision** — the domain fixes need some new analysis (one geodetic test, one source check) and a
  rewrite of two claims, but no new field work.
- [ ] Reject

### Confidence Score
**4.** Mostly within my area: historical map georeferencing, distortion and genealogy, survey datums. Adjacent: I have
not read the SGI 1931 or Survey of India pages myself; I rely on the quotations in §3 and the ledger.

Confidence is an uncertainty/scope disclosure only; it never changes consensus counts, severity, decision bearing, or arbitration.

### Calibration Status
`NOT_CALIBRATED`

### Summary Assessment
The paper places both SGI editions of the Indochina 1:100,000 (580 catalogue rows) from the printed Bonne cell, finds
a shift of about 500 m east shared by every sheet with a relief-to-elevation fit tested against 24 displaced fits,
links two-thirds to four-fifths of it to an origin longitude the SGI knew was wrong and kept, and tests the result on
random sheets with pass marks set first (medians 201 m and 190 m), then on the 1:25,000 of Tonkin (534 to 77 m).

From a historical-cartography view this is a real contribution. Reading the agency's own account of its origin error
(SGI 1931) and testing it against a witness that shares no input is rare and well done. The filing faults found by
reading the print are a useful finding for cartobibliography. The checks that failed are reported in full.

The weak points are domain points. The paper argues for an origin error but never tests the pattern an origin error
should leave across a network: constant in arc-seconds, not metres, with no growth away from Hanoi. It calls the
1:25,000 result "the strongest evidence for the cause" without saying whether the 1:100,000 of Tonkin was drawn from
that same 1:25,000. If it was, the match shows the shift was handed down, not where it came from. The arc-second
shares are worked out against the old-placement shift, not the one in use. The planimetric half of the
planimetric/geodetic split the paper borrows is hardly touched, and the DHLAB distortion and genealogy work that deals
with it is not cited. Each can be fixed. Major revision.

---

## Strengths

### S1: The agency's own account of its error is found and used with discipline
The paper quotes the SGI saying the Mirador longitude "devrait subir une correction la reportant vers l'Est de 0
seconde de temps 848" and that the old longitudes were kept on purpose (§3). It then puts this next to a second,
unconnected source (Survey of India 1948) and judges both against a window written before they were read. Both fall
short of the window, so the paper says "partly explained" rather than claiming a fit. Few georeferencing papers reach
the primary geodetic record. I found no modern study of the SGI's geodesy on OpenAlex (three searches, in French and
English), so the reading itself adds to what is known.
**Evidence Anchor**: text: §5.2 "Both fall below the pre-set window, so the shift is partly explained."

### S2: Reading the print catches catalogue faults that self-agreement cannot
Table 3's eleven sheets filed 37.5-78 km away, each of which "would pass a control-point check there", show why the
printed cell is the right control for a gridded series. The two records that point to the wrong scan are traced to the
deposit's own file names. This matters to anyone who uses CartoMundi or Nakala holdings.
**Evidence Anchor**: table: Table 3, all rows; §5.1 "would pass a control-point check there"

### S3: Heights used as a witness, not as control
The contrast with Lieskovský et al. (2025), who take control points from lidar, is the right one. The 24 displaced
fits give the height check a built-in null, which most terrain-based registration does not have.
**Evidence Anchor**: text: §6 "Lieskovský et al. (2025) use lidar heights as control; used as a witness instead, heights test the placement."

### S4: The torn join is a lesson for multi-sheet work
A per-sheet correction that passed two point tests inside the sheet but tore rivers 1.26-1.35 km apart at the
Haute-Sé Kong / Lao-Bao join (Figure 6, Table 6) shows that a series must be judged at its edges. Reporting it, and
changing the method because of it, is good practice.
**Evidence Anchor**: figure: Figure 6, the withdrawn per-sheet correction

---

## Weaknesses

### W1: The 1:25,000 test is called evidence of cause without settling how the two series are related
**Problem**: §6 says the 1:25,000 is "the strongest evidence for the cause" and that "the correction belongs to the
triangulation". That holds only if the two series were each computed from the triangulation. If the 1:100,000 of
Tonkin was reduced or compiled from the 1:25,000 sheets, as was common in French colonial survey practice
[UNVERIFIED for the SGI; check SGI 1931], then the 1:25,000 is a parent of the 1:100,000, not a sibling. Agreement
then shows inheritance down one line of copies. It cannot tell an origin error from any other error made while the
1:25,000 was drawn. The ledger itself records "1:25k shares the triangulation: not claimed; no source found", while
§6 claims it. The same question applies, more mildly, to the two 1:100,000 editions. They share grid, triangulation
and, on many sheets, survey, so "both editions pass" is two samples of one lineage, not two independent replications.
**Evidence Anchor**: text: §6 "The 1:25,000 test is the strongest evidence for the cause"
**Why it matters**: Claim 2 (cause) and the "prediction for any SGI series" in §6 rest on this step. A Time Machine
reader works with map genealogy all the time and will raise it first.
**Suggestion**: (a) Look in SGI 1931, Solichon 1939 and the 1926 annual report (Robequain 1927, *BEFEO* 27, already
listed in `lit-search/screen.md` and indexed on OpenAlex) for how the Tonkin 1:100,000 was compiled. (b) Until then,
rewrite §6 as: "the shift transfers to a second series of a different scale and frame; whether that series is a
sibling or the parent of the 1:100,000 in Tonkin is not settled, so this test shows the shift is shared, not where it
began." (c) Say in §3 how the two editions relate: which second-edition sheets reprint first-edition survey and which
are new (the margin source notes used in S4 already give much of this).
**Severity**: Major
**Confidence**: 4 — core expertise: map genealogy and series compilation

### W2: The origin-error explanation is not tested by the pattern it predicts across the network
**Problem**: An error in the origin's longitude, carried through a triangulation, gives an offset that is about
constant in arc-seconds of longitude. In metres it shrinks with the cosine of latitude, and it does not grow with
distance from the origin. An error in the origin's azimuth would instead turn the network about Hanoi, so the offset
would grow with distance. A change of ellipsoid (Clarke 1880 local to WGS 84) adds an offset that varies slowly over
the 1,500 km of the series. The paper pools a single median in metres (+514 / -27 m) and tests a three-parameter
datum against it (§5.2), but never asks which of these patterns the 127 accepted sheets follow. S1 says the Clarke
1880 graticule "is read as if it were WGS 84; the difference stays inside the measured shift", so the measured shift
bundles the origin error with the ellipsoid change and the deflection of the vertical at the origin. Comparing that
bundle with the origin longitude alone puts unlike quantities side by side. Of the untested candidates for the
leftover 3-5" (§5.2), the deflection of the vertical can be estimated: the 1928-33 longitude was astronomic, and the
offset between astronomic and modern geodetic longitude at the Mirador is the east-west deflection divided by the
cosine of latitude, which a global gravity model gives.
**Evidence Anchor**: text: §5.2 "Untested candidates for the rest: the deflection of the vertical at the origin, the Paris-Greenwich value used"
**Why it matters**: As written, the cause claim rests on direction and rough size. The network pattern is the evidence
a geodesist would expect, and it can be had from data the paper already holds.
**Suggestion**: (a) Regress each accepted sheet's east offset, in arc-seconds, on latitude and on distance and bearing
from the Mirador. Report whether a constant in arc-seconds fits as well as a constant in metres, and whether any trend
with distance (azimuth error) shows. Set the bar before running, as elsewhere in the paper. (b) Estimate the
deflection at the Mirador from a published gravity model and say whether it is the right size to cover the 3-5". (c)
Bound the Paris-Greenwich candidate from the value the SGI states, if SGI 1931 gives one. (d) Rename "One shift, not a
datum" to "One shift, not a three-parameter transformation". In geodesy a datum is the origin, ellipsoid and
orientation, which is the thing the paper argues is wrong.
**Severity**: Major
**Confidence**: 4 — working knowledge of survey geodesy; the size of the deflection at Hanoi I have not checked

### W3: The arc-second shares are taken from the old-placement shift, not the shift in use
**Problem**: The 16.0" (15.55-16.98) that the two-thirds and four-fifths shares rest on is the height shift "on the
old placement" (471 m). The correction actually used is +514 m from the same fit under the grid placement (§5.2,
step 4). The ledger's other arc-second values sit higher: feature round 2 at 17.66" and the 1:25,000 at 17.5" (Figure
2 row). Against about 17.5", the SGI's 12.72" is nearer three-quarters than four-fifths, and the leftover is larger
than 3-5". The abstract and claim 2 carry the four-fifths figure.
**Evidence Anchor**: text: §5.2 "471 m (95% interval 455-498), 16.0\" of longitude (15.55-16.98), on the old placement"
**Why it matters**: It is a headline number in the abstract, and the size of the leftover is what W2's candidates must
explain.
**Suggestion**: Convert the +514 m grid-placement shift to arc-seconds at the accepted sheets' median latitude, add a
ledger row, and state the shares and the leftover as a range over all the arc-second values you hold (16.0", 16.29",
17.5", 17.66"). Use arc-seconds, not metres, whenever shifts from different latitudes are compared, including the
"within about 25 m" sentence of §5.4.
**Severity**: Major
**Confidence**: 4 — arithmetic on the ledger's own values; I did not rerun the fit

### W4: The planimetric half of the split is named but not studied, and the distortion and genealogy literature is missing
**Problem**: The paper takes the planimetric/geodetic split from Jongepier et al. (2016) and studies only the geodetic
side. Inside each sheet the geometry is fixed from four corners (bilinear blend, 25-point thin-plate spline, S1), so any
distortion inside the frame lands in the error. The error that remains is large and has structure: after correction
the 90th percentile is "about 1 km" (§5.2); south Laos air-photo sheets sit 0.5-1.7 km off inside the sheet (§7); the
far blind sheets are all air-photo or mosaic sheets (S5). That is the subject of a line of work the paper does not
cite. Jenny and Hurni (2011) give the standard tools for mapping distortion within a map. Vaienti, di Lenardo and
Kaplan (2025, *IJGI*) segment and cluster local distortion patterns. Vaienti, di Lenardo and Kaplan (2024, *CaGIS*)
infer lineage from deformation. S4 uses "lineage" for the survey source printed in the margin, a different sense from
the DHLAB one.
**Evidence Anchor**: text: §1 "A residual measures the first."; checked §2, §6, S4, references for distortion or genealogy work
**Why it matters**: The submission targets CaGIS and answers Vaienti 2025 directly. A DHLAB referee will read S4 and S5
as distortion and genealogy questions and ask why those tools are absent. Placing the work in that literature (Jongepier
2016 is already cited for the split; Jenny and Hurni 2011 is its standard method reference) shows the paper's scope:
it fixes the geodetic part and leaves the planimetric part, measured but unmodelled.
**Suggestion**: (a) Add a short paragraph to §2 on distortion analysis and map genealogy, citing the three works above.
(b) In §6 or §7 say plainly that the within-sheet error is planimetric, unmodelled, and largest on air-photo and mosaic
sheets. (c) Call S4 "survey source" rather than "lineage", or add one sentence linking it to genealogy in the DHLAB
sense. (d) Optional, labelled exploratory: show displacement vectors of the blind points by survey source (one figure)
to show whether the remaining error is a pattern or noise.
**Severity**: Major
**Confidence**: 5 — core expertise: planimetric distortion and genealogy. Norm grounding: Jongepier et al. 2016 (cited
in the draft) set planimetric accuracy as a research question in its own right; Jenny and Hurni 2011 is the field's
standard method reference.

### W5: Table 1 compares a gridded series with ungridded maps without saying so
**Problem**: Table 1 sets this paper next to Vaienti et al. (2025, Jerusalem city plans, no grid, hand georeferencing
as the reference) and Luft and Schiewe (2021). A series that prints its own coordinates is the case where a fresh,
random, independent check is easiest to run: the cell gives a strong prior and the ground is open to clicks. Without a
"problem class" column, the "no" entries read as faults of method rather than of setting. Vaienti 2025 also used a
6-fold cross-validation on its 86 maps (`automated-georef-landscape-2026-12-08.md` §5), which Table 1 does not show.
**Evidence Anchor**: table: Table 1, row "Vaienti et al. 2025"
**Why it matters**: At CaGIS this comparison will be read by the authors it describes. A fair table makes the narrow
claim (thresholds fixed before a fresh draw, wrong accepts counted) stronger, not weaker.
**Suggestion**: Add a column "Maps" (gridded series / ungridded plans / mixed). Note Vaienti's cross-validation in the
row. Add one sentence in §6: the blind audit is cheapest where printed coordinates exist, and harder where the ground
itself has changed, as in old city plans.
**Severity**: Minor
**Confidence**: 4 — core expertise: DHLAB georeferencing work

### W6: Two period witnesses are left unused
**Problem**: The paper uses SGI 1931, Solichon 1939 and the Survey of India report. Two other leads are not discussed:
(a) the 1926 SGI annual report (Robequain 1927, *BEFEO*), listed in `lit-search/screen.md` but not read; (b) the US
Army Map Service 1:50,000 of Vietnam (Barthelme et al. 2025 note its Indian 1960 datum; EPSG lists Indian 1960 with
transformations to WGS 84). If the AMS compiled any sheets from SGI sources [UNVERIFIED], a compilation note giving
the SGI-to-Indian-1960 offset would be a fourth written witness for the shift.
**Evidence Anchor**: absence: §3 "What is known of the datum" — expected later uses of the SGI network; checked §3, §5.2, §7, references
**Why it matters**: Each would narrow the 3-5" leftover or the 1.5" disagreement between the sources, both listed as limits.
**Suggestion**: Read the 1926 report for the longitude work at Phu Liên. Add one sentence on the AMS and Indian 1960
as a lead for later work, or check one AMS sheet's compilation note.
**Severity**: Minor
**Confidence**: 3 — the AMS compilation link is my lead, not a checked fact

### W7: European series literature that bears on joins and series georeferencing is missing
**Problem**: Step 4's joins and the multi-sheet setting have recent close parallels that the paper does not cite: Kuna,
Panecki and Zawadzki (2024, *IJGI* 13:249) on mosaicking and georeferencing multi-sheet maps, and Arnaud (2015, HAL)
on series and georeferencing in French. For the motivation (placement error limits change claims), SoDUCo's Paris work
offers a second case beside Barthelme: Wu, Chen, Gribaudi, Schindler and Mallet (2026, arXiv 2602.02154) align
historical maps to profile urban change.
**Evidence Anchor**: absence: §2 — expected recent multi-sheet and alignment-for-change work; checked §2, Table 1, references
**Why it matters**: The gap claim in §2 ("We found no historical series whose final placement was tested on points
drawn at random") is more convincing when the closest multi-sheet work is shown and set aside.
**Suggestion**: One sentence each in §2; no change to the claims.
**Severity**: Minor
**Confidence**: 4 — all four works checked to exist on OpenAlex; content of Kuna 2024 and Arnaud 2015 known from title and abstract only

---

## Detailed Comments

### Title & Abstract
- "Automated" is fair for the second edition (§5.5: no person on the corners of 310 of 348 sheets) but not for the
  first. That is Reviewer 1's and the editor's ground; from the domain side I note only that the abstract's cause
  sentence should read "two-thirds to three-quarters" or a range, after W3.

### Literature Review / Theoretical Framework
- **Coverage**: Good on datums of Habsburg and Hungarian series (Affek, Timár, Gede, Lieskovský) and on automated
  series placement. Missing: distortion and genealogy (W4), multi-sheet joins (W7), Time Machine and SoDUCo context (W7).
- **Integration**: Critical, not a list; Table 1 organises it by how quality is judged, which is the right axis.
- **Gap**: The gap is stated narrowly and the screen notes show it was narrowed honestly after the datum literature
  was found. Good.
- **Framework**: Planimetric versus geodetic accuracy (Blakemore and Harley; Jongepier) fits. It is applied to one
  half only (W4).

### Results / Discussion
- **Factual accuracy**: The Bonne parameters, grade conversion and Paris meridian (2°20′14.025″) are standard and
  match PROJ. 0.848 s × 15 = 12.72" is right. Survey of India pages differ between draft (pp. 10-12, 16) and ledger (ch.
  II §4, pp. 11-14); the ledger asks for a page-image check before posting.
- **Argument logic**: Cause (W1, W2) and the shares (W3) are where the logic outruns the tests.
- **Terminology**: "datum" is used for the origin error, the three-parameter shift and the missing published
  transformation; tighten as in W2(d). "No published datum" would be clearer as "no published transformation to a
  modern datum".

### Contribution to the Field
- **Incremental contribution**: A primary-source account of the SGI origin error, tied to a measured series-wide shift
  with an independent automatic witness; a blind random audit of a whole series. Both new for Indochina; the audit
  design is new for historical series as far as I know.
- **Positioning**: Sound against USGS, Heitzler, Gede; needs fairer framing against Vaienti 2025 (W5).
- **Overclaiming**: §6 on the 1:25,000 (W1) and the "prediction for any SGI series computed from the Hanoi origin".
  Keep the prediction but state it as conditional on the network being one piece (Q2).

### Missing Key References (all checked on OpenAlex, 8 Dec 2026)
- Vaienti, B., di Lenardo, I., Kaplan, F. (2024). Exploring cartographic genealogies through deformation analysis:
  case studies on ancient maps and synthetic data. *CaGIS*. doi 10.1080/15230406.2024.2424891 — lineage from
  deformation (W4).
- Vaienti, B., di Lenardo, I., Kaplan, F. (2025). Segmentation and clustering of local planimetric distortion patterns
  in historical maps of Jerusalem. *ISPRS IJGI* 14(3): 132. doi 10.3390/ijgi14030132 — distortion inside a map (W4).
- Jenny, B., Hurni, L. (2011). Studying cartographic heritage: analysis and visualization of geometric distortions.
  *Computers & Graphics*. doi 10.1016/j.cag.2011.01.005 — standard distortion method (W4).
- Kuna, J., Panecki, T., Zawadzki, M. (2024). Methodology of mosaicking and georeferencing for multi-sheet early maps
  with irregular cuts... *ISPRS IJGI* 13: 249. doi 10.3390/ijgi13070249 — joins (W7).
- Arnaud, J.-L. (2015). Séries cartographiques et géoréférencement, nouveau contexte, nouveaux enjeux. HAL AMU (W7).
- Wu, S., Chen, Y., Gribaudi, M., Schindler, K., Mallet, C. (2026). Deep learning enables urban change profiling
  through alignment of historical maps. arXiv 2602.02154 — SoDUCo line; alignment limits change (W7).
- Robequain, C. (1927). Service géographique. Année 1926. Compte rendu annuel des travaux exécutés par le Service
  géographique de l'Indochine. *BEFEO* (Persée) — primary source on the longitude work (W6).
- Optional, for the use case: Petitpierre, R., Uhl, J., di Lenardo, I., Kaplan, F. (2024). A fragment-based approach
  for computing the long-term visual evolution of historical maps. *Humanities and Social Sciences Communications*.
  doi 10.1057/s41599-024-02840-w. Biggs, D. (2018). *Footprints of War: Militarized Landscapes in Vietnam* (book;
  reviews indexed on OpenAlex) — a historian's use of Indochina maps and air photos, for the "so what" of §1.
- Search lead [UNVERIFIED]: any history of the SGI triangulation, especially whether the southern networks
  (Cochinchina, Cambodia, south Laos) were computed from their own origins before being linked to Hanoi.

---

## Questions for Authors

1. Was the 1:100,000 of Tonkin compiled from the 1:25,000 sheets, or were both drawn from the triangulation and plane
   table separately? (Decides what §5.4 shows; W1.)
2. Was the whole SGI network computed from the Mirador, or did the south (Cochinchina, Cambodia, south Laos) start from
   other origins and get linked later? If the latter, the south Laos sheets 1.0-1.4 km off after the shared shift (§6)
   may be a network seam, not poor sketching, and a single shift per edition is the wrong model there.
3. Does the east offset of the 127 accepted sheets, in arc-seconds, change with latitude or with distance from Hanoi?
   (W2.)
4. Which Paris-Greenwich value did the SGI use, and does SGI 1931 state it? (Closes one of the four candidates in §5.2.)

---

## Minor Issues

### Citation Format
- Timár (2023): the author's name is Tímár on the article; single author, as the draft has it.
- Blakemore and Harley: `screen.md` flags the year (1980 / 1981 / 1982) as [CHECK]; the draft drops the flag with no
  ledger row. Add a row.
- Survey of India pages: draft pp. 10-12, 16 against ledger pp. 11-14 (see Detailed Comments).

### Figures and Tables
- Figure 2: label the x-axis in arc-seconds as well as metres, so the shares can be read off (W3).
- Table 1: add the "Maps" column (W5).

### Language
- §3 "a sheet placed from them lands west of the ground": clear; keep.
- S4 heading "lineage": see W4(c).

---

## Criterion-Bound Judgements

Calibration status: `NOT_CALIBRATED`

| Dimension | Criterion source | Judgement | Evidence anchor(s) | Rationale | Uncertainty / scope limit | Decision bearing? |
|---|---|---|---|---|---|---|
| Originality | Card #3 (domain contribution against DHLAB, European series) | MEETS | text: §3 SGI 1931 quotation; table: Table 4 | Primary-source cause plus blind random audit of a whole series is new for the region and rare in the field | Novelty of the audit design judged from the paper's own search and mine on OpenAlex | yes: it is the reason to publish |
| Methodological Rigor | Reviewer 1's remit | NOT_ASSESSED | — | Outside the domain seat | — | no |
| Evidence Sufficiency | Card #3 (SGI datum reading, cause) | PARTLY_MEETS | text: §6 "strongest evidence for the cause"; text: §5.2 shares | Direction and rough size are shown; network pattern and series relation are not (W1-W3) | Depends on what the sources say about compilation | yes: claim 2 rests on it |
| Argument Coherence | Card #3 | PARTLY_MEETS | text: ledger "1:25k shares the triangulation: not claimed" vs §6 | Discussion claims more than the ledger allows | — | yes, repairable by rewording |
| Writing Quality | Field conventions for terms | MEETS | text: §5.2 "One shift, not a datum" | Plain and exact; "datum" used loosely (W2d) | Style yields to the author's rules | no |
| Literature Integration | Card #3 (DHLAB, SoDUCo, European series) | PARTLY_MEETS | absence: §2 distortion and genealogy work | Strong on datums and automation; missing distortion, genealogy, joins (W4, W5, W7) | — | yes for CaGIS fit, repairable |
| Significance & Impact | Card #3 | MEETS | text: §1 Barthelme et al. (2025) | Placement error limits change claims for a whole region's series; the method transfers to other gridded series | Transfer claim to other SGI series is conditional (Q2) | no |

The recommendation rests on Evidence Sufficiency and Literature Integration, both repairable with one geodetic
analysis on data in hand, one source check and rewriting. No strength above offsets those.
