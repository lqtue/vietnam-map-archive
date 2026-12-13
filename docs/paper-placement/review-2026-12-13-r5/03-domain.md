# Round 5, Reviewer 2 (Domain): historical cartography, colonial survey and datums

Manuscript: draft 9.4, "What fit residuals miss: positional error in the georeferenced Indochina 1:100,000 series".
Also read: supplement.md (S1, S6), claim-ledger.md (catalogue and Thakhek rows), docs/research/holder-report-indochine-100k.md, type-odd-325.md, type-cells-325.md. No review-* folder opened. No network used.

## 1. Summary

The paper georeferences both editions of the SGI 1:100,000 Carte de l'Indochine from the Bonne kilometre values printed at the sheet corners. It uses external evidence (corner labels against the catalogue, relief against GLO-30, hand-measured features) to find 16 catalogue misplacements, one self-contradicting sheet (Thakhek) and a common westward offset of about 17.6" of longitude. Two archival sources (SGI 1931; Survey of India 1948) state that the adopted origin longitude was wrong by 12.72" or 11.25" and was kept on purpose. They explain 64-72% of the offset. Blind tests on random sheets put the remaining median error near 200 m, and the offset fitted to blind points on the Tonkin 1:25,000 series agrees with the correction. For historical GIS, the main contribution is a sourced, measured datum offset for a whole colonial series, set against what the survey knew. The new 9.4 material (misprint, swapped halves, false-origin labels) is useful but at present over-read, under-described and mixed up in one category.

## 2. Strengths

- **The archive explains the error (§3, §5.2).** The SGI's own decision to keep "les longitudes primitivement adoptées" so that published meridians would not move is an important finding for the history of colonial survey. It is quoted with page numbers and cross-checked against a second, partly independent source. The range of 14-20" was set before either source was read, and the paper reports honestly that both values fall below it.
- **The planimetric/geodetic split (Blakemore and Harley 1980; Jongepier et al. 2016, §1).** This is the right frame, and the paper uses it to show why residuals from the map's own coordinates cannot reveal the error.
- **Restraint on the deflection (§5.2, §7).** Overshoot at Phù Liễn, near closure at the Mirador, both estimates made after the result: the paper reports all of this and does not pick the convenient one.
- **The unadjusted network as a cause of spatial terms (§7, using the Survey of India misclosures).** This reading of the failed pattern test is historically well founded.
- **Second series as an external test (§5.4).** The paper says plainly that a shared network, a shared Paris longitude and a shared reading of Clarke 1880 as WGS 84 would all pass the test. That is correct and well stated.
- **Catalogue errors found from the print itself (§5.1, Table 3).** This is a real service to CartoMundi users. The note that Kralanh is misfiled the same way in both editions (holder report) is a good diagnostic of a shared index source.

## 3. Issues

### CRITICAL
None. My issues concern interpretation and description, not the validity of the blind-test verdicts.

### MAJOR

**M1. The coordinate convention is described two ways, and the false-origin sheets are missing from the paper.**
Location: §3 "Printed coordinates", Figure 1 caption, Supplement S1, §5.5.
Problem: Figure 1 and §3 describe printed values as distances from the origin ("300 km west and 350 km south"). S1 says "Printed values are X = E + 700 km, Y = N + 1 000 km", which is a false easting and northing. Both conventions occur on the sheets (type-cells-325.md: Borikhane W/E, Battambang W/E print "1200, 550"-style values). The main text never says so, yet §5.5's automatic reader and the typed-cell results depend on it. A reader cannot tell which values the sheets print.
Fix: In §3, state that most sheets label unsigned distances west/east and south/north of the projection origin (19g N on the 115g E Paris meridian; not at Hanoi, whatever the holder report says), while some sheets in Laos and Cambodia print false coordinates X = 700 + x, Y = 1000 + y with the labels set differently. List those sheets with their print dates. If they cluster late, the convention changed at a dateable time, which is worth one sentence of cartographic history. Make S1 say which convention the formula describes. Call it "false coordinates of the same origin", not "a second (false) origin" as in the holder report.

**M2. Thakhek: "the labels are therefore wrong" is one reading among several (§5.1, Abstract, §8).**
See §4 below. The geometry shows that the labels and the frame disagree. It does not show which one the engraver meant, and it does not show a misprint.
Fix: Replace "misprint" in the abstract and conclusion with "a sheet whose corner labels disagree with its frame". Give the extended-sheet reading, and run the check described in §4.

**M3. Catalogue errors, file errors and print states are counted as one kind (Table 3, Abstract "sixteen sheets were catalogued").**
Problem: Table 3 mixes (a) wrong footprints in the CartoMundi record (Kralanh, Pnom Koulen, Banteai Srei, Khong, Ban Khana), (b) a wrong title (Plei Ku (E) catalogued as Ya Li (E)) and (c) W/E halves exchanged. Case (c) may just as well be a mismatch between record and scan, or a naming error in the IGN/Nakala deposit, as an error in the catalogue's footprint. The paper already treats a fourth kind separately: "two records pointed to the wrong scan; the file names show this came with the files". The claim ledger grades the exchanged E halves and Vang-Vieng B (reader plus grade labels, no person looked). The count of 16 also counts one propagated error twice (Kralanh in both editions) and counts each swapped pair as two.
Fix: Use a taxonomy (§4c) and report both counts: affected records (16) and independent errors (roughly 11-12 by my count). For each swapped pair, say what the printed title or half label (Ouest/Est) on the scan shows and what the Nakala file name says. That decides whether the error lies with CartoMundi or with the deposit. Check "Xieng-Khouang (W)" paired with "Xieng-Thouang (E)": halves of one sheet that carry different titles suggest either a transcription error in the catalogue or two different sheets.

**M4. The three candidate causes of the offset are treated as separable additive terms (§5.2 deflection, §7 "Cause", S6 "Clarke 1880 read as WGS 84").**
Problem: In a local datum whose origin coordinates were adopted from astronomic observation, the difference between local and WGS 84 coordinates at the origin is (error of the adopted astronomic value) plus (deflection of the vertical at the observing station). Away from the origin, the difference between Clarke 1880 and WGS 84, together with the orientation of the ellipsoid, adds terms that vary across the series. "Records + deflection" and "Clarke read as WGS 84 with a datum fixed at the Mirador" are therefore not independent explanations. Partly they are one datum model counted twice. The paper's 20.2-21.6" overshoot may be partly an artefact of adding them.
Fix: Write one explicit datum model: Clarke 1880 IGN, origin at the station where longitude was observed, adopted astronomic coordinates, the records' correction, η and ξ from EGM2008 with a stated sign convention. Predict the east and north offset per sheet from it, with no fitting, and compare with the 125 relief offsets. This is a post-hoc analysis and should be labelled so, but it replaces three loose statements with one testable prediction. Also state where the longitude really originated: Haiphong (carried to the Mirador) or Phù Liễn. The relevant deflection follows from that.

**M5. A direct witness at the origin is missing.**
Problem: The strongest check would be the SGI's adopted coordinates of a monument that still stands (the Mirador, i.e. the Flag Tower; the Phù Liễn observatory; any surviving triangulation station) compared with its modern WGS 84 position. That measures the whole datum offset at one point, independent of relief matching and of the operator. S6 already places the Mirador at 21.0325 N, 105.8397 E, but the paper never gives the SGI's adopted value for it.
Fix: If SGI 1931 or the Survey of India report gives the adopted coordinates (in grades) of the Mirador or Phù Liễn, report the difference from WGS 84 as a fourth line of evidence in Figure 2. If no source gives them, say so in §7.

### MINOR

- m1. §2 "Datums of historical series" draws almost wholly on Central Europe. Literature I am confident exists and that would place the paper: Edney, M. H. (1997), *Mapping an Empire: The Geographical Construction of British India, 1765-1843*, University of Chicago Press (colonial triangulation as practice, relevant to reading the Survey of India report); Winichakul, T. (1994), *Siam Mapped: A History of the Geo-Body of a Nation*, University of Hawai'i Press (Franco-Siamese boundary mapping, the Mekong, Battambang/Siem Reap, which is where the misfiled and false-coordinate sheets cluster); Molnár, G., Timár, G. (2009), mosaicking the Third Military Survey sheets, *Acta Geodaetica et Geophysica Hungarica* 44(1) (datum and projection parameters recovered for a whole series; I am confident of the venue and year, less of the exact title). I know of French-language historiography of the SGI (e.g. in the Comité français de cartographie bulletin), but I cannot name a title with confidence. The author should search for it, because a history of the SGI's geodesy would either support or correct §3.
- m2. NIMA TR8350.2: Indian 1954 and Indian 1960 use the Everest ellipsoid. They are US-era readjustments that partly drew on French triangulation, not descriptions of the Clarke 1880 SGI system. Say this, or drop the sentence, because it now invites the reader to try them.
- m3. Paris longitude: give the Paris-Greenwich value the SGI used, if SGI 1931 states it. S1 uses 2°20'14.025" (the NTF value). Older French usage differs by up to about 1" (about 30 m), which is part of the 150 m remainder budget.
- m4. Name spelling is inconsistent: "Phu Liên" in the draft, Phù Liễn elsewhere in the project. Use Phù Liễn and give the French form (Phu-Lien) once. Explain "Mirador" in the main text (the Flag Tower of the Hanoi citadel), not only in S6.
- m5. "37.5-78 km": cells are multiples of 37.5 km, so say how 78 km arises (a centroid distance with a north component, or an off-lattice frame).
- m6. Print states: the first edition (1900-47) spans many printings. Kilometre labels and false coordinates may belong to particular printings. Record the print date (tirage) of each sheet behind Table 3 and Thakhek. A misprint, or a label convention, belongs to a state, not to "the sheet".
- m7. "Jenny and Hurni (2011, quoted in Jongepier et al. 2016)": Jenny and Hurni is in the reference list, so cite it directly with a page number, or drop it from the list.
- m8. "About two-thirds" (§8) against 64-72% (abstract): say "two-thirds to three-quarters", or give the range.
- m9. The holder report says the grid has its "origin at Hanoi". The Bonne origin is at 19g N on the 115g E meridian, and only the geodetic origin is at Hanoi. Correct this before anything is sent to CartoMundi.
- m10. The typed-cell conversion "across = |vertical - 700|" (type-cells-325.md) throws away the side of the central meridian. Values 550 and 850 both give 150. It is harmless for sheets known to lie west of the meridian, but the rule as written is ambiguous; keep the sign.
- m11. Cheng et al. 2026 (arXiv:2609.34781), Liu and Yang 2026 and Trachet et al. 2026 lie beyond what I can check. The editor should confirm them.

## 4. The draft 9.4 additions

### (a) Thakhek

The facts are sound: the west corners print "112 K 5", the east corners "75 K", and the frame is 6,370 x 6,060 px. At the batch scale of 121.5 px/km that is 52.5 x 50 km. Paper cannot stretch 40% in one direction, so the labels and the frame disagree. But "the labels are therefore wrong" does not follow. Note the numbers: **112.5 km is exactly the west edge of the standard cell (75-112.5 km), and 127.5 km is not a lattice line.** That is what an extended sheet looks like: the standard cell plus a 15 km strip added on the west.

French topographic series commonly let a sheet run past its standard frame where a small strip of territory or a feature would otherwise need its own sheet. (Practice in the SGI's 1:100,000 needs a source; I know the convention from French metropolitan and colonial series in general.) Thakhek lies on the Mekong about 107-110 km west of the central meridian by my rough calculation, just inside the standard cell's west edge. An extension of about 15 km would carry the sheet across the river to the right bank (Nakhon Phanom). Under the 1893 Franco-Siamese treaty that bank fell within a 25 km zone the French cared about. This historical reason is a hypothesis, not a finding, but it makes the extended-sheet reading likely. On that reading the corner labels can be:

1. **an engraving error** (the paper's reading);
2. **the standard-cell value kept by convention**: the label gives the sheet's cell, not the extended neatline. If so, it is a convention, not an error, and any reader that takes corner labels as neatline coordinates will mis-place every extended sheet;
3. **a plate-history artefact**: the extension was added to an existing plate and the corner labels were moved, not recomputed.

Two cheap checks separate these readings. First, look along the top and bottom borders for a tick or grid line labelled 112.5 about 1,820 px (15 km) in from the west neatline. If it is there, the corner label marks the cell line, and reading 2 or 3 fits better than a misprint. Second, apply the paper's own principle: one or two blind ground points in the western strip would test whether the frame placement at 127.5 km holds on the ground. At present "the published frame is right" rests on a frame width derived from the live placement, not on external evidence. Also ask whether other odd whole sheets (Paksé, Ya Li, Qui-Nhon, the islands) are extended the same way. If they are, this is a class with a rule, not one sheet.

Suggested wording: "Thakhek's west corner labels give the standard cell line (112.5 km), but its frame is 52.5 km wide; the sheet is extended 15 km west. Whether the labels are an error or mark the standard cell, the frame, not the labels, gives the position [ground check]."

### (b) Exchanged W/E halves and the false-coordinate sheets

*Exchanged halves.* Three pairs are 37.5-37.9 km apart, with the evidence graded B in the ledger (reader plus grade labels, no person). Before the paper calls these catalogue errors, it needs the printed half title of each scan, the Nakala file name and the CartoMundi record (footprint and title). If the scan's own title and its file name agree with each other but not with the footprint, the error lies in the catalogue. If the file name disagrees with the printed title, the error lies in the deposit, like the two wrong-scan records the paper already describes. The 0.4 km excess over 37.5 should be explained (frame shape?). Xieng-Khouang/Xieng-Thouang needs a look (M3).

*False coordinates.* The draft is silent on them, but they drive the §5.5 typed results and the holder report's "checked and found correct" list. Three points belong in the paper. First, they are false coordinates of the same Bonne origin (700/1000 km, matching S1's x_0/y_0), not a second origin. Second, the labels are set differently ("turned": the label that stays constant along an edge gives the across value). That is a convention of those sheets and should be described as such, ideally with one figure crop. Third, the sheets lie in Laos and western Cambodia. The misfiled sheets (Kralanh, Banteai Srei, Pnom Koulen, Khong) are in the same region, which was also occupied by Thailand in 1941-46. Whether the catalogue's footprints there were built from a misreading of the false-coordinate convention can be tested. Compare the catalogue's wrong cells with the cells a 700/1000 misreading would give. If they match, you have found the mechanism of the catalogue errors, which would be a strong addition.

### (c) How to present the anomalies

I suggest one short table with five classes, each with its witness and the party it concerns:

| Class | Example | Witness | Who should act |
|---|---|---|---|
| Catalogue footprint or title error | Kralanh (both eds.), Plei Ku/Ya Li | printed corner values, neighbours | CartoMundi |
| Record-scan linkage error | two wrong-scan records; possibly the W/E swaps | file name vs printed title | IGN/Nakala deposit |
| Catalogue geometry defect | Cao-Bang (W), zero-width footprint | footprint itself | CartoMundi |
| Label convention (not an error) | false-coordinate sheets; perhaps Thakhek | convention documented on several sheets | nobody; the reader software |
| Print error on the object | Thakhek, if the tick check fails | print against itself and the ground | nobody; note it in the record |

Count independent errors as well as affected records. In the abstract, write "16 records in the catalogue place sheets 37.5-78 km from the cell their own print gives". Do not imply that the print is always right: the print is a witness too, and Thakhek shows it can disagree with itself.

## 5. Recommendation

**Major revision (text and two small checks; no new blind tests).** The blind-test results and the archival explanation of the offset stand, and the archival part is a genuine contribution to the history of colonial geodesy. Four things need work. The coordinate convention is described two ways, and the false-coordinate sheets the method relies on are left out (M1). The Thakhek "misprint" is asserted where the numbers equally fit an extended sheet whose labels mark the standard cell (M2). Catalogue, deposit, convention and print anomalies are counted as one kind (M3). The causes of the offset are added as if independent when they belong to one datum model (M4). M1 to M3 are fixed by rewording plus a tick check on Thakhek and a title check on the swapped pairs. M4 is one post-hoc calculation, clearly labelled.
