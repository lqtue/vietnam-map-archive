# Review 01: Journal-Fit Reviewer (Associate Editor, CaGIS)

Manuscript: "Human-in-the-loop georeferencing of the Indochina 1:100,000 series: blind tests reveal what residuals cannot" (draft.md, 10 Dec 2026; supplement.md; claim-ledger.md; build/paper.pdf, 15 pp.)

## Reviewer role and focus

I handle automated georeferencing and map-series papers for CaGIS. I judge fit, originality against the field, significance, whether the title, abstract and contributions match the results, structure and length, and readiness to submit (data, code, references). I leave the statistics to another seat.

## Recommendation

**Major revision**, before submission rather than after. Confidence: 4 of 5.

## Summary assessment

The paper georeferences both editions of the SGI 1:100,000 map of Indochina from printed Bonne coordinates. It finds 11 catalogue errors and an eastward origin offset of about 500 m, two-thirds of which it traces to the survey's own 1931 record. It then scores the corrected sheets in blind tests on random sheets, with criteria fixed in advance. The topic fits CaGIS well: map-series processing, positional accuracy, and how automated georeferencing should be judged. The journal has recently run Burt et al. (2020) and Vaienti et al. (2025b), which this paper engages with directly. The archival tracing of the offset is new and useful to anyone who uses these sheets. The pre-registered blind test is a good practice that is rarely followed.

The framing is the main problem. The title credits "blind tests" with revealing errors that the printed coordinates and the relief matching actually found. "Human-in-the-loop" is in the title, but the design is never tested against a baseline. The general claim, that residuals cannot reveal a common offset, is admitted in §1 to be "known in principle" and is true "by construction" in this workflow (§6). So the methodological contribution is narrower than the title suggests. The main text runs to about 9,100 words with seven tables, and new results sit in the Discussion. Data and code are not yet deposited ("[PENDING]"). Each of these can be fixed.

## Strengths

1. **Archival tracing of a systematic error** (§3, §5.2). The paper ties the measured offset to SGI 1931 ("devrait subir une correction ... vers l'Est"), which the survey kept on purpose, and to the Survey of India 1948. It also reports that both values fall below its pre-set range (§5.2, "By that rule, the records explain the offset only in part"). Archival evidence used with this much care is rare in automated-georeferencing papers.
2. **Criteria fixed before scoring, and failures reported** (§4 design rules; Table 7; §7 "Departures from the rules"). Nine failed or withdrawn checks are listed. The verdicts are also recomputed with the unscorable sheets counted as failures (Table 4, "would fail"). This is the paper's strongest asset for a CaGIS audience.
3. **The southern Laos edge failure** (§6, Figure 6). Per-sheet offsets that pass point tests but tear sheet edges apart by 1.26-1.35 km is a concrete, transferable lesson for series work.
4. **Practical value to users of the series**: the catalogue corrections (Table 3), the corrected positions of 567 sheets, and the storage model (§4 "Storage": IIIF plus a georeference annotation, so one correction re-places an edition without new rasters).
5. **Comparison with MapEdge** (§6) on the same blind corners: a real head-to-head on abstention, which the field lacks.

## Weaknesses

**W1. CRITICAL: the title and the contributions credit the wrong evidence.** Title: "blind tests reveal what residuals cannot". In the paper, the catalogue errors were found by printed coordinates (§5.1) and the offset by relief matching and feature rounds (§5.2). The blind tests only *measure* the error that remains (contribution 3). §6 itself says "The errors in this study were found with external evidence: printed coordinates..., relief..., measured points". *Fix:* retitle around what was shown, for example "Georeferencing the Indochina 1:100,000 series: a 500 m origin error found from external evidence and a blind test of the result". Say in the abstract which evidence found which error.

**W2. MAJOR: "human-in-the-loop" is in the title but is not a tested contribution.** The three contributions (§1) do not mention it. No baseline is given (fully automatic, or fully manual), and most first-edition corners were marked by hand (§4 Step 1; §7 "Uneven automation"). The time figure (0.8 min/sheet, Table 6) leaves out rule and code writing and AI supervision, and the text calls it "probably too low". *Fix:* either drop HITL from the title and treat the workflow as context, or make it a fourth contribution with a comparison: what share of operator decisions changed a position, and what error would remain without them.

**W3. MAJOR: the general claim against residuals is close to a tautology here.** §6: "A thin-plate spline through points derived from the corners leaves no residual, so no residual threshold could have rejected either version." §1 admits the limit is "known in principle" (Blakemore and Harley; Jongepier et al.), and §2 cites Affek (2013) on datum shifts of "several hundred meters". A CaGIS referee will ask what is new. *Fix:* recast the claim. The new part is not that residuals miss a common offset. It is that (a) published *automated series* pipelines are evaluated in ways that would miss it (show this concretely with Table 1 / S7, for example whether Milleville et al. or Gede et al. would have caught a 500 m origin error), and (b) the error is sourced and measured for this series. Shorten the abstract's first three sentences to match.

**W4. MAJOR: generality is limited, and the abstract and conclusion state it too broadly.** The first-edition result rests on 20 sheets drawn from the 46 of 219 whose grade lines fit within 30 m (§4 Step 5; §7). About a quarter of the sampled sheets were unscorable, and both verdicts flip if they count as failures (Table 4). The conclusion still reads "about 200 m at the median on both editions". *Fix:* write "on scorable sheets of the second edition and on the best-fitting fifth of the first edition" in the abstract and §8. Keep the "would fail" row prominent.

**W5. MAJOR: the 1:25,000 test carries more weight than it can bear.** Contribution 3 and the abstract present it as external support. §5.4 concedes that "B is closer than A whenever a sheet's error has an eastward component above about 240 m", that no limit was set on the interval, and that the interval is 50-927 m with 3 of 10 sheets over 600 m. §6 says it "does not establish" a common origin error. *Fix:* downgrade it to a consistency check in the abstract and contributions. Report the fitted offset (505 vs 480 m predicted) as the informative number, not "10 of 10 closer".

**W6. MAJOR: structure and length.** The main text is about 9,100 words with 7 tables and 6 figures. Check the current Taylor & Francis instructions for CaGIS; this is likely over the limit. The Discussion holds new results: the MapEdge run (§6 "Abstention requires validation"), the 7.0 → 2.5 m edge experiment (§6 "Can a placed map check itself?") and Table 7. *Fix:* move the MapEdge comparison and Table 7 into Results (or merge Table 7 with §7 departures). Move the §5.1 detector detail and the §7 "Frame geometry" and Clarke-ellipsoid derivations to the supplement. Cut §6 "More than one operator" to two sentences. Aim for about 7,500 words.

**W7. MAJOR: not yet ready for data and code availability.** §9: "**[PENDING]** commit". The positions live only behind a live website API (`/api/maps/<id>/annotation`). The rebuilt versions are "not published" (§7). The prior study is an unpublished manuscript on GitHub (Lê 2026). *Fix:* deposit a frozen release (Zenodo or similar, with a DOI) holding the annotations as tested, the rule files with their commit hashes, the blind-test point sets and the scripts. Cite that DOI in §9. Post Lê (2026) as a preprint with a DOI, or cut the dependence on it (§2, §5.5).

**W8. MINOR to MAJOR: gaps in the literature for a CaGIS readership.** Accuracy-assessment standards are cited only through Ruiz-Lendínez et al. (2019). The NSSDA/FGDC (1998) and ASPRS (2014/2023) checkpoint standards speak directly to independent, well-distributed checkpoints, and the sample-size discussion (§6) should engage with them. The Bonne/Clarke 1880 basis of Indochina mapping is also described in grids-and-datums reference sources (for example the PE&RS "Grids & Datums" country notes; I could not confirm the exact Vietnam/Indochina column, so verify). These should be cited or shown not to cover the origin error. Chiang, Duan, Leyk et al. (2020, *Using Historical Maps in Scientific Studies*) is the standard CaGIS-adjacent overview and is missing.

## Questions to the author

1. Would any method in Table 1 / S7, as published, have detected the 500 m offset or the 11 catalogue errors? If some would (Luft and Schiewe; Wu et al. match to modern data), the novelty claim must narrow.
2. Was the SGI 1931 correction ever applied to later SGI or IGN products (for example the 1:25,000 or 1:50,000 series)? §7 says neither source states this. A CaGIS reader will want to know whether the offset carries into later Indochina datums.
3. Why publish the positions that were tested rather than the rebuilt versions (§7 "Frame geometry")? Which version will the deposited dataset hold?
4. What does the operator's prior exposure to the sheets (§7 "One operator") mean for the word "blind" in the title?

## Minor and editorial points

- Table 1 cites "Vaienti et al. 2025b" for image keypoints; S7 cites "Vaienti et al. 2025a" for the same row. Make them consistent (2025b by the reference list).
- §7 gives the north trend as 0.39" per 100 km; S6 gives 0.40" (0.27-0.52) for the same 112 sheets. Reconcile.
- References: remove the working notes "(abstract read)" (Cheng et al.) and "[Cited via Jongepier et al. 2016.]" (Jenny and Hurni). Read and cite Jenny and Hurni (2011) directly. Check that arXiv:2609.34781 resolves.
- The claim ledger still flags the Clarke 1880 IGN parameters as **[CHECK]**. Close this before submission.
- Survey of India (1948) has no archive locator or URL; add one, since it carries a key number (11.25").
- Abstract: "580 catalogue records" vs "567 georeferenced sheets" (§5.5) vs "337 ... public" (§9). Give one reconciliation in §3 or §9.
- §5.3: "A median error of about 200 m equals 2 mm at map scale". This is a helpful framing; also give it in the abstract.
- Figure 6 is labelled "schematic". If so, say what is drawn to scale; a referee will expect real geometry for a 1.3 km claim.
- Use of AI: this is clear and matches T&F policy. State whether the AI drafted the text the author submits (it says "drafted this text"). T&F requires that this be declared, and the author takes responsibility for it.
