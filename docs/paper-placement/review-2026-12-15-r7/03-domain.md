# Peer Reviewer 2 (domain): historical map processing and colonial survey history

## Summary

The paper georeferences two series of the Indochina 1:100,000 and tests the result against evidence outside the fit. The blind ground tests and the catalogue errors are real and useful. The positioning is weaker than the evidence. Neither of the two map-content checks (rivers, relief) is new in kind, and neither cites its closest prior work where it is used.

**Does the novelty survive?**

- Matching a sheet's water to OpenStreetMap: **not new.** Luft and Schiewe did this in 2021.
- Correlating old-map relief with a modern elevation model to find a datum shift: **not new.** Gonçalves and Morgado did this in 2008 on colonial maps.
- A no-click audit of already placed sheets, with held-out marks and planted shifts: I found no earlier study. My search was short.
- Random blind sheets with pass marks fixed in advance: I found nothing that contradicts the narrow claim in §2. The broad claim in §1 does not hold (W3).

Search limits: web search only (a paper-search service had no credit), and three sites refused automated reading.

## Strengths

1. The offset is traced to the survey's own 1931 statement, with a quotation and pages, compared with a second source, and the remainder is admitted (§3, §8).
2. Table 5 gives each catalogue error with its evidence. Archives and users can act on it.
3. Positional error is measured blind on random sheets, and unscorable sheets are counted both ways (§6, §7, §12). This helps anyone who uses these maps as data.

I checked the grade-to-degree conversion, 0.848 s = 12.72", the 64-72% arithmetic and the sign of the shift. They are consistent.

## Weaknesses

**W1. MAJOR. The river check has no source.** (§8 "Today's rivers"; §2; abstract)
Luft and Schiewe segment water from scanned 1:100,000 sheets and match it to OpenStreetMap water to place them. Their follow-up uses the number and spread of RANSAC inliers as a confidence measure, so a person checks only the doubtful maps. Duan et al. (2020) align present-day water and road vectors to georeferenced scanned maps. §2 mentions Luft only as "water symbols"; §8 cites nobody. The literature search is dated 7 December and excluded content-based methods as already reviewed; the river rule is dated 14 December.
*Fix:* cite all three in §2 and §8. Say the matching is known, and state what differs: it audits a placement, needs windows to agree, abstains, and was tested with planted shifts.

**W2. MAJOR. The relief match has no source either.** (§8 "One offset"; S2)
Gonçalves and Morgado (2008) correlated elevation data from old maps with the SRTM model to georeference maps of former Portuguese colonies in poorly known local datums, and reported the datum shifts (including three East Timor maps). That is this idea for this purpose.
*Fix:* cite it. State the difference: printed relief ink instead of digitised contour heights, null displacements as an accept rule, and pooling over a whole series.

**W3. MAJOR. The gap is overstated.** (§1)
"Automatic georeferencing is judged by how well it fits, not by where the maps land on the ground." The paper's own Table 1 and S7 list position errors against outside references: Milleville (316 m against official outlines), Luft and Schiewe (101 m), DARPA (1.1 km), Vaienti (manual georeferencing). The 205-study review quoted just before concerns aerial and satellite images, not map series.
*Fix:* use the narrow §2 wording: ground error is rarely measured on a random blind sample with marks fixed in advance.

**W4. MAJOR. The datum statements conflict.** (§8; S6)
§8 says the deflection at Phu Liên "would overshoot (Supplement S2, S6)". S2 is about relief matching. S6 says "Deflection of the vertical was not computed." The reader gets no value, sign or method. The claim ledger has -8.9" from EGM2008; on that figure the records plus deflection exceed the measured offset, which changes what "about 150 m remains unexplained" means. Also, §8 says the Clarke-as-WGS 84 reading "explains the north trend"; S6 calls it "a candidate, not an explanation".
*Fix:* report the deflection figure and the total (percent) in S6, say the remainder is unresolved rather than missing a cause, delete "not computed", and write "could explain" for the north trend.

**W5. MAJOR. There is no account of the survey control or compilation.** (§3; §8; §12)
§12 offers "the unadjusted survey network" as a cause, but the network is never introduced. A 1909 history reports that earlier provisional 1:100,000 sheets were assembled from work of very different dates and methods, that regular geodesy began in 1899, and that Cochinchina's mapping was largely done separately by the local Cadastre. The first series starts in 1900. Some sheets may not rest on the Hanoi-origin network; I could not tell which. The correction also comes from hilly sheets only.
*Fix:* add a paragraph on triangulation, origin and compilation sources. Report offsets or blind errors by printed survey type and year, especially for the first series, or state that one offset is assumed for flat and early sheets.

**W6. MAJOR. The river flags are stated as findings.** (abstract; §13; §8)
"Found six second-edition sheets 0.7-2.1 km off." No ground point confirms them. The overlays were inspected by the AI assistant, one sheet fits one river and breaks another, and the check flagged 1 of 13 known bad sheets. The text also says nothing about channel migration, new canals or reservoirs since the surveys.
*Fix:* write "flagged six sheets as likely 0.7-2.1 km off; not yet tested on the ground", or click three points on each. Add river change to §12.

**W7. MINOR. "Haiphong observatory."** (§3)
The project's note on the Survey of India report says the longitude came by 1886-87 triangulation from Haiphong, itself fixed by telegraph from Cap Saint-Jacques. The 1909 history credits hydrographers with a Haiphong longitude in 1873. Neither mentions an observatory there. I did not open the 1931 or 1948 reports.
*Fix:* check the page and give the chain as the source states it.

**W8. MINOR. Datum literature is thin.** (§2)
No country-level datum reference for Vietnam, Laos or Cambodia is cited. Check Mugnier's *Grids & Datums* material. I saw only the book listing and could not open the country columns, so I do not know what they say.

**W9. MINOR. Clarity and leftovers.**
- "Edition" means two catalogue series; sheets also have their own editions. Define it once. Check whether post-1954 printings still carry the SGI imprint.
- The 1:25,000 Tonkin map appears in §8 with no source or method.
- S7 says "not yet for the pipeline's output", against Table 1. S1 and S6 cite old section numbers. S6 repeats two paragraphs. The supplement title differs. Table 8 comes before Table 7.
- Jenny and Hurni are quoted second-hand; cite what they wrote after reading it.

## Missing references

| Reference | What I read |
|---|---|
| Luft, J., Schiewe, J. (2021). Content-based image retrieval for map georeferencing. *Proc. ICA* 4: 69. https://doi.org/10.5194/ica-proc-4-69-2021 | in part (method, evaluation, summary) |
| Luft and Schiewe (2021), *Transactions in GIS* (already cited; use it at §8). https://doi.org/10.1111/tgis.12794 | search summaries only |
| Duan, W., Chiang, Y.-Y., Leyk, S., Uhl, J. H., Knoblock, C. A. (2020). *IJGIS* 34(4): 824-849. https://doi.org/10.1080/13658816.2019.1698742 (already in the project's library) | in part (abstract, introduction, results passages) |
| Gonçalves, J. A., Morgado, A. M. (2008). Use of the SRTM DEM as a geo-referencing tool by elevation matching. *ISPRS Archives* XXXVII, B2. https://www.isprs.org/proceedings/XXXVII/congress/2_pdf/7_WG-II-7/17.pdf | in part (abstract, introduction, conclusion) |
| *La Dépêche coloniale* (23 July 1909 and earlier part), survey history, reproduced at https://www.entreprises-coloniales.fr/inde-indochine/Service_geographique_Indochine.pdf | in part (history passages) |
| Mugnier, C. J. *Coordinate Systems of the World: Datums and Grids*. CRC Press. https://www.routledge.com/Coordinate-Systems-of-the-World-Datums-and-Grids/Mugnier/p/book/9781032310343 | not read (listing only) |
| Optional: Goodchild, M. F., Hunter, G. J. (1997), buffer measure for line accuracy. *IJGIS* 11(3): 299-306. https://scilit.com/publications/cda0e584ea6a45c6a1ca9dc121642990 | not read (search summary) |

## Recommendation

**Major revision.** The core result (blind ground error of about 200 m and the catalogue errors) stands. W1-W3 are mainly citation and wording. W4 and W6 need the text to match the evidence. W5 needs a short new paragraph and, ideally, one breakdown from data already held.
