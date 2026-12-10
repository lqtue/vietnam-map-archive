# Review 01: Journal-Fit Reviewer (associate editor, CaGIS)

Manuscript: "Can a placed map check itself? AI-assisted georeferencing of the Indochina 1:100,000 series, with blind human checks" (draft.md, with supplement.md, claim-ledger.md, build/paper.pdf). Reviewed 10 Dec 2026.

## Reviewer role and focus

I handle automated georeferencing and map-series papers for CaGIS. I judge fit, originality against the field, significance, whether the title, abstract and contributions match the results, structure and length, and readiness to submit (data, code, references). I leave the statistics to another seat.

## Recommendation

**Major revision** (before submission). Confidence: 4 of 5.

## Summary assessment

The paper georeferences both editions of the SGI 1:100,000 map of Indochina (580 records). It shows that two kinds of error escape control-point residuals: catalogue errors (11 sheets, 37.5-78 km) and a shared westward offset of about 500 m. Survey records from 1931 and 1948 explain 64-80% of that offset. The paper then measures the remaining error with blind tests on random sheets, with criteria fixed in advance, and carries the correction to a second series. The evaluation design is the real contribution, and it fits CaGIS well. Few georeferencing papers report a blind, pre-registered ground test, and Table 1 makes that gap visible. The archival tracing of the offset is a solid piece of cartographic history.

The paper is not yet ready, for four reasons. The title promises "AI-assisted georeferencing", but the AI's part is small and is never tested as a contribution. The core claim, that residuals cannot reveal a datum offset, is textbook knowledge. The novelty therefore rests on the test design and the sourced cause, and the framing should say so. The paper does not separate the origin error from the ordinary Clarke 1880-to-WGS 84 datum shift. And the code, data and one self-citation are not yet citable. Length and density also need work: 8,300 words, seven tables and six figures for a single case study.

## Strengths

1. **Blind, pre-registered ground test on random sheets** (§4 step 5; Table 4). Sampling with a recorded seed, imagery windows displaced at random, no outline shown, and criteria committed before scoring. This is a design other archives can copy, and Table 1 / S7 show that no comparator does it.
2. **Honest reporting of unscorable sheets and failures** (Table 4, rows "Unscorable" and "would fail"; Table 7). Reporting that both editions *fail* if unscorable sheets count as failures, and listing eight withdrawn checks, is rare and makes the work believable.
3. **Sourced cause of the offset** (§3, "The survey's own account", "A second account"). Quoting SGI 1931 (pp. 18-19, 34) and the Survey of India 1948 report to show the survey knew its origin was wrong and kept it is a real contribution to the history of this series. It also turns an anonymous "datum shift" into a checked, sourced number.
4. **Transfer test on a second series** (§5.4, Table 5). Applying the first-edition correction to the 1:25,000 Tonkin map with a rule fixed before the draw is a good out-of-sample check.
5. **Edge-failure lesson** (§6, "A correction that failed"; Figure 6). Points inside a sheet passed while the edges tore by 1.3 km. This is a concrete, transferable warning for series work.
6. **Human time reported** (§5.5, Table 6), with its weaknesses stated.

## Weaknesses

1. **MAJOR. The title does not match the paper.** Anchor: title, "AI-assisted georeferencing ... with blind human checks"; abstract (no mention of AI); §4 "Third, the tasks are divided"; Use of AI. The AI wrote code and read kilometre values that were then checked against a known grid (S6: the model saw the expected value). None of the three contributions (§1, lines 50-56) is about AI. A CaGIS reader will expect a study of an AI method. Fix: drop "AI-assisted" from the title, or make the AI role a tested contribution. A title on the real result would serve better, for example "What residuals cannot see: catalogue errors, a 500 m origin offset and blind ground tests in the Indochina 1:100,000 series". Keep the AI disclosure in the Use of AI section.

2. **MAJOR. Originality is framed on a point the field already knows.** Anchor: title question; §1 para 4; §6 "Can a placed map check itself? It can check its fit to its own grid. It cannot check its position on the earth." The paper itself cites Affek (2013), Jongepier et al. (2016) and Gede et al. (2022), who all know residuals miss datum offsets. Asking the question in the title invites the answer "we knew that". Fix: lead with what is new. (a) A blind, pre-registered ground test on random sheets as an evaluation standard for automated series georeferencing. (b) An archival source for the cause of a series-wide offset. (c) A measured transfer to a second series. Reword contribution 2 so it no longer claims that residuals failing to show a common offset is a finding.

3. **MAJOR. The origin error is not separated from the general datum shift.** Anchor: §1 "We found no published datum parameters for this series"; S1 "The Clarke 1880 graticule of the time is read as if it were WGS 84; any part of the offset that comes from this is not separated"; §7 "Cause of the offset". A geodesy-aware CaGIS reader will ask first how much of the 500 m comes simply from treating a local Clarke 1880 datum as WGS 84. That shift alone is often hundreds of metres. The unexplained 3.3-4.9" (95-145 m) and the north offset that grows with distance (S6) both look like a datum shift, not an origin error. Fix: state which modern regional datums and published transformations exist (for example EPSG entries for the region) and why none applies. Apply at least one as a sensitivity check, or explain why it cannot be applied. Move the S1 sentence into §3. Soften "Survey records account for 64-80%" in the abstract to "up to" and add the datum caveat.

4. **MAJOR. Two different corrections for one cause.** Anchor: §4 step 4, "514 m east and 27 m south for the second edition ... 480 m east and 26 m south for the first edition, from features measured on the second". If both editions share one origin error, a reader will ask why they get different corrections taken from different evidence. The first-edition value comes from features measured on the *second* edition by the same operator who then scored the first-edition test (§7 "One operator"). Fix: explain in one paragraph why the two values differ (the base positions before correction differ, rectangles against the printed grid?), show that the difference (34 m) lies within the error of each, and say whether one shared value would change either verdict.

5. **MAJOR. The abstract and conclusion overstate the reach of the results.** Anchor: abstract "190 m (135-260) on the first"; Table 4 "Sampled from 46 sheets with grade lines that fit within 30 m"; §7 "The first-edition sample also came from only 46 of 219 sheets." The first-edition result holds for a filtered fifth of the edition, not the edition. Likewise "reduced the median error ... from 534 to 77 m" (abstract) leaves out the interval 61-712 m and 3 of 10 sheets over 600 m (Table 5). Fix: say in the abstract that the first-edition sample came from 46 eligible sheets, and give the 1:25,000 interval or the 3-of-10 tail. The conclusion's "about 200 m at the median on both editions" needs the same scope.

6. **MAJOR. Not ready on data and code.** Anchor: §9 "**[PENDING]** commit"; positions available only as a website API (`/api/maps/<id>/annotation`); the reference Lê (2026b) is "Unpublished manuscript" at a GitHub blob URL. CaGIS (Taylor & Francis) expects a data availability statement with a persistent identifier. Fix: deposit the georeferencing annotations, blind-test points, rule files and scoring code in Zenodo (or similar) with a DOI and a fixed commit. Post Lê 2026b as a preprint with a DOI, or cut the dependence on it (§2 uses its 0-of-299 result).

7. **MAJOR. Length and density.** Anchor: whole paper; about 8,300 words in draft.md, 7 tables, 6 figures. Check the current CaGIS word limit and whether it counts references and tables. Even within the limit, §5 and §7 are dense with numbers that only the author can track: 16.0" / 17.5" / 17.7", 471 / 514 / 480 m, 197 / 195 / 198 / 220 m. Fix: move Table 7 and the "Frame geometry" paragraph of §7 to the supplement. Cut §6 "More than one operator" to two sentences. State the offset once in a single unit with its source, and explain in one line why the relief value moved from 471 m to 514 m. Shorten §5.5 to the totals.

8. **MINOR. Uncited and second-hand references.** Anchor: reference list. Vaienti et al. 2024 and Vaienti et al. 2025b are listed but never cited in the text. Jenny and Hurni (2011) is "quoted in Jongepier et al. 2016" (§2), which is a second-hand citation. Cheng et al. (2026) carries "(abstract read)" in the reference entry. Fix: cite or drop the two Vaienti entries. Read Jenny and Hurni and cite them directly. Remove the reading note from the entry and check its arXiv ID. The Survey of India 1948 report needs a holding library or a URL. The internal record notes that its page image is still unchecked.

9. **MINOR. Missing related work a CaGIS editor would expect.** Anchor: §2 "Datums of historical series". Timár's work on Bonne-projected series and their datum parameters (for example Timár and Mugnier 2010 on a Romanian 1:75,000 Bonne series, *Acta Geodaetica et Geophysica Hungarica* 45(1)) is the closest method precedent for recovering Bonne and datum parameters of a French-style series. Jenny's MapAnalyst work on accuracy of old maps also belongs here. Fix: add them and say how your test differs.

10. **MINOR. The comparison in Table 1 is uneven.** Anchor: Table 1 column "Independent check on random sheets". Your own row is the only one judged against criteria you designed for yourself. Fix: add a sentence saying the columns come from your reading of each paper, and give page numbers for each cell in S7.

## Questions to the author

1. Which published geodetic datums cover French Indochina, and what result do you get if you apply one before the origin correction?
2. Why does the first edition take a correction from second-edition features rather than its own relief matches?
3. What share of the 580 records is covered by any blind test result (the eligible pool, not the sample)?
4. Is the "AI-assisted" part something you want reviewers to judge? If so, what number tests it?
5. Will the 1:25,000 georeferences be published, and with what warning about the 3 of 10 sheets over 600 m?
6. Has anyone other than the author measured any blind point? If not, can one second operator repeat one test before submission, as §6 proposes?

## Minor and editorial points

- Abstract line 9: "580 catalogue records" but results speak of "567 georeferenced sheets" (§5.5) and "348" second-edition sheets. Give one count and say what is in and out.
- §1, contribution 2: the line break after "measures an" leaves a broken line in the markdown. Check the PDF.
- §3: "Clarke 1880" ellipsoid with `clrk80ign` in S1. Say which Clarke 1880 variant and why.
- §5.2: "17.7" (second feature round, with a wide interval)" appears without the interval or the point count. Give both or drop it.
- §5.3: "2 mm at map scale, or 0.4% of the height of a sheet" is useful. Add the usual tolerance for a 1:100,000 map of the period (often about 0.2-0.5 mm) for context.
- §6, MapEdge paragraph: "two of which we reconstructed from the paper" weakens the comparison. Say so in Table 1/S7, or move the comparison to the supplement.
- §7 (1): "27 exceeds the required minimum of 25". Give the rule file and line.
- §9: "Only Figure 1 reproduces part of a scan". Check that Figure 6, though schematic, uses no scan pixels.
- Use of AI: "one set of criteria by implication" is unclear. Say plainly that the author did not confirm the first-edition criteria before the test.
- Data sources: "Esri World Imagery, used as viewed" needs the dates and the licence terms for reproducing measurements.
- Pick one form for sheet names: "Kralanh (W)" or "Kralanh W" (Table 3 mixes them).
