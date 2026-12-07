# Screen of the §2 search (7 Dec 2026)

Rule: `RULE.md` (committed before the search ran). Queries and raw hits: `search.py` -> `hits.json` (14 queries,
top 25 each, 303 unique); round 2, six targeted queries after round 1 showed what was missing -> `hits-round2.json`
(queries in that file's keys). Screened by title and abstract; the papers marked **read** were read in their full
text where the passage is quoted (local copies, not committed).

## Kept

| Gap | Paper | What it gives §2 | State |
|---|---|---|---|
| use | Barthelme, Darbyshire, Spracklen, Watmough 2025, *Environ. Res. Lett.* 20:124014, doi 10.1088/1748-9326/ae1bbe | 505 + Laos sheets of the US 1:50,000 Vietnam map (1963-73) used for land-use change; "georeferenced using 16 marked grid points" in "Indian 1960 datum"; "inaccuracies can remain ... This can lead to overestimates of change in pixel-level analysis ... we refrained from presenting detailed statistics for pixel-to-pixel transitions for this reason" | **read** (method, limits) |
| use | USGS, Allord et al. 2014, *Specification for the USGS Historical Topographic Map Collection*, TM 11-B6, doi 10.3133/tm11b6 | 190,000 sheets placed by software from printed control marks, "georeferenced to the original map datum"; a sheet passes if each control-point residual is under "one line width" (~4 px). The institutional practice: the datum is taken as printed, the gate is an internal residual | **read** (georeferencing section) |
| A | Affek 2013, *Geographia Polonica* 86(4):375-390, doi 10.7163/gpol.2013.30 | Omitting the datum transformation "may be a shift of several hundred meters between historical and contemporary map (which is very often blamed on inaccuracy of old maps)"; prime-meridian conversion (Ferro) as a known trap; no published transformation for Galicia | **read** (datum section) |
| A | Molnár & Timár 2009 (cited by Affek) | astronomically fixed local networks of the Habsburg surveys: inner error 35-40 m, between networks up to 250 m | second-hand; get before citing |
| A | Timár et al. 2023, *IJGI* 12:220, doi 10.3390/ijgi12060220 | native projection of the First Military Survey reconstructed from archival survey records (Cassini, centred on a named survey point); fit judged by residuals | **read** (abstract, conclusions) |
| A | Gede, Kerkovits, Varga 2022, *e-Perimetron* 17(4):192-202 | 1951-53 Hungarian series: datum read from a 1952 paper "between the lines", datum parameters chosen to "minimize the misplacement"; 1953 sheets off by ~40 m under the standard parameters | **read** 7 Dec |
| A | Schmitt's map of southern Germany 1797, *IJGI* 13:207 (2024), doi 10.3390/ijgi13060207 (authors not yet checked) | projection identified from archival sketches | abstract only; optional |
| A/B | Lieskovský et al. 2025, *IJGI* 14:274, doi 10.3390/ijgi14070274 | airborne lidar to find control points for Habsburg surveys; four adjacent sheets per area to check edges; validation by leave-one-out at control points. Nearest to our heights witness, but heights there are control, not a test | **read** (design) |
| B | Jongepier et al. 2016, *Cartographic J.* 53(2) | planimetric vs geodetic accuracy (after Blakemore & Harley); accuracy as a research question | **read** 7 Dec |
| B | Blakemore & Harley 1980, *Concepts in the History of Cartography*, Cartographica 17(4), monograph 26 | origin of the accuracy types. Jongepier cites it as 1982; OpenAlex lists a 1981 review of it | **[CHECK]** year and pages before citing |
| B | Kaim et al. 2014, *Quaestiones Geographicae*, doi 10.2478/quageo-2014-0029 | after Leyk et al. 2005: production-, transformation- and application-oriented uncertainty; georeferencing accuracy "could be expressed using RMSE" at control points | **read** (framework) |
| B | Favretto 2012, *Cartographica* 47(3) | check points against the ground as metadata | **read** 7 Dec |
| B | Ruiz-Lendínez et al. 2019, *IJGI* 8:552, doi 10.3390/ijgi8120552 | NSSDA and other point standards ask "at least 20" check points, and the tested and reference data must be "independently produced"; 20 is shown to be too few | **read** (abstract, constraints) |
| B | Janata & Cajthaml 2020; Luft & Schiewe 2021; Burt et al. 2019 | held-out points (~250 m), corner metric inside an assumed frame (101 m), residual reflects detection | in the first preprint's §2; cite, do not repeat |
| D | "A framework for moving beyond computational reproducibility" 2023, *Geographical Analysis*, doi 10.1111/gean.12370 (authors not yet checked) | reproductions in geography should test "internal validity and evidential value", not only rerun code | abstract; read before citing |
| C | SGI 1931, *Service géographique de l'Indochine: son organisation, ses méthodes, ses travaux* (Gallica); Solichon 1939 typescript (Gallica); annual report 1926 (BEFEO 27) | primary sources on SGI triangulation and series; may confirm or date the origin and the 1902 longitude | **read 7 Dec** (downloaded by Tuệ): SGI 1931 pp. 18-19, 34 give the origin error, 0.848 s of time (12.72", ~400 m east), kept on purpose; Solichon 1939 ff. 3-4 on uneven survey quality |

## Dropped
Modern geodesy (frames, GNSS, geoids), UAV and BIM georeferencing, species and museum georeferencing, land-cover
accuracy without historical maps, and history-of-Indochina titles with no map content. Round 1 query "blind evaluation
historical map processing ground truth" returned no map paper; round 2 found no paper on the Indochina (SGI) datum.

## What this changes in the argument
1. **Datum shifts of hundreds of metres in historical series are known** (Affek 2013; Molnár & Timár 2009; Gede et
   al. 2022). Draft 1 must not read as if the shift itself is the finding. The finding is narrower: a series-wide
   shift for a map with no published datum parameters, two-thirds traced to a written cause, and measured by
   checks that share no input with each other or with the placement.
2. **The usual quality gate is internal**: residuals at control points (USGS 2014; Kaim et al. 2014), leave-one-out at
   control points (Lieskovský et al. 2025), datum parameters fitted to minimise misfit (Gede et al. 2022). Standards
   do ask for independent check points (NSSDA, via Ruiz-Lendínez et al. 2019), and Janata & Cajthaml (2020) used
   held-out points. What we found no example of, for a historical series: check points drawn at random, pass marks
   fixed before scoring, and the non-scorable sheets counted both ways. State the gap that narrowly.
3. **Why it matters, with a citation from the same region**: Barthelme et al. (2025) use the US 1:50,000 sheets of
   Vietnam and Laos for land-use change and hold back pixel-level change statistics because of placement error.
4. **No published work on the Indochina datum turned up.** The Survey of India report stays our one source; the SGI
   1931 and 1939 documents are the place to look next.

## Fixes found in the first preprint's references (for that paper, not changed here)
- Milleville is Kenzo Milleville (PDF header): the first preprint lists "Milleville, S.".
- Meijers & Schoonman: the first preprint cites *e-Perimetron* 20(1) 2025; draft 1 here cites the 2024 Bologna
  proceedings. Use one; the journal version if it exists.
