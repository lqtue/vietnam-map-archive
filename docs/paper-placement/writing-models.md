# How comparable papers make the case, and what draft 1 should learn

*7 Dec 2026. Seven papers from `~/Work/Library`, read in their abstract, introduction, evaluation and
conclusion (not cover to cover). Quotes are from the PDFs' text.*

| Paper | Venue | Why compare |
|---|---|---|
| Heitzler et al. 2018, Siegfried map | e-Perimetron | national series, printed grid, Bonne projection |
| Gede, Kerkovits & Varga 2022, Hungary 1951-53 | e-Perimetron | whole national series (1,147 sheets), **datum read from a 1952 source and adjusted** |
| Meijers & Schoonman 2024, "Mapping the edge" | ICA heritage conf. | series from neatline corners and the sheet index; Allmaps |
| Milleville et al. 2022 | IJGI | automatic placement, error in m and % of sheet |
| Vaienti et al. 2025 | CaGIS | strongest journal paper of the set; clean limits section |
| Jongepier et al. 2016 | Cartographic J. | accuracy of historical maps as the research question |
| Favretto 2012 | Cartographica | quality control with independent check points |

## What they do that we do not

1. **They open with what the placement is for.** Gede: "Old topographic map series are keys when we need geographic
   information from the past ... Making the map content comparable requires accurate georeferencing." Heitzler:
   georeferencing "is critical to minimize error propagation when subsequent tasks are to be performed". Jongepier
   opens with landscape reconstruction. Draft 1 opens with a definition ("A map series is a grid of sheets") and
   never says who uses this map or what a 500 m error breaks.

2. **They place the gap in a line of work, with a quote.** Jongepier cites Imhof (1964), "Among the yawning gaps in
   work on cartographic history, is the lack of precise information about map accuracy", and Harley (1967) (the Imhof quote is second-hand, via Ravenhill and Gilg 1974). Favretto:
   most projects' "only quality control ... is to overlay the most up-to-date vector layers ... and to check area by
   area". Draft 1's §1 cites only our own preprints, and §2 is a list of names.

3. **They use the field's words, once, then may go plain.** GCPs, neatline, sheet index, RMSE, check points, and
   Jongepier's split (after Blakemore & Harley 1982) between **planimetric** accuracy (shape, distance) and **geodetic**
   accuracy (where the map sits in a global frame). That split is our argument: frame fits, joins and print reads
   measure the planimetric side; the datum fault is geodetic and invisible to them. Draft 1 says "witness", "miss",
   "left sheets", "rule first", "tore the joins" and never ties them to the standard terms. A reviewer reads that as
   not knowing the field.

4. **The datum is told as a source problem.** Gede gives two pages to the Hungarian datum: censored sources read
   "between the lines" (Homoródi 1952), the PROJ string used, and the size of the gap (75 m at 20°30'). Our Survey of
   India story is the same kind of evidence and better (a stated error, a date, a direction) but gets one paragraph.
   **Gede is also prior art for adjusting a series datum**: they tuned the datum "to minimize the misplacement". We
   must cite this, and the contrast is our point: they fitted the datum; we fixed it before a blind test.

5. **Error is given in the reader's units.** Gede: "under 1% of the sheet size for 89% of the sheets". Vaienti:
   "RMSE below 1% of the map diagonal for 71 of [86]". Milleville: "316 m (1.67%)". Draft 1 gives metres only. At
   1:100,000, 200 m is 2 mm on the paper and about 0.4% of a 50 km sheet; the 480-514 m shift is about 5 mm,
   many times the drawing's own precision. That one sentence tells a reader why the shift matters. **[CHECK: a source
   for the drawing precision of a 1:100,000 sheet before using a number for it.]**

6. **One headline result per abstract.** Gede's abstract has one accuracy sentence; Vaienti's has two. Draft 1's
   abstract carries about fifteen numbers in three paragraphs, so the reader cannot tell which result matters.

7. **Results are organised by claim, failures folded into limits.** Vaienti: method, evaluation, then "Limitations and
   future work" in prose, each limit tied to its effect on the result and to the test that would settle it. Heitzler
   reports each module's precision on "20 randomly selected" sheets, failures included, in one evaluation section.
   Draft 1 is ordered like a lab notebook (what was done, then a table of failures, then a discussion of slogans).

8. **Discussion argues with others' results.** Heitzler's discussion shows one figure: a stream that breaks across
   two Swisstopo sheets and joins under their method, and a road that still breaks, and says why. Draft 1's §8 has
   four bold maxims ("The print beats the catalogue", "Tests that cannot fail are not tests") with no comparison
   to any other paper.

## What draft 1 does that they do not (keep it)
- A test of the final placement on points chosen at random, with pass marks fixed first. None of the seven does
  this: Heitzler and Gede score their own detectors; Vaienti and Milleville score against reference placements or the
  points used; Favretto proposes check points but not a blind draw.
- Failures reported with numbers. The withdrawn own-shift (passes point tests, breaks the join) is the clearest
  example in the set of a check that shares the error; it deserves a figure-led paragraph, as Heitzler does.
- A written cause for the shift, two-thirds explained.

## The argument, rewritten in one paragraph (for draft 2)
Historical map series are used to measure change, and change measured from a misplaced sheet is wrong. Libraries
place series from catalogue corners and judge the result by how well sheets fit their own grid and their neighbours.
Those checks measure planimetric accuracy. They cannot see a geodetic error that every sheet shares, such as a wrong
survey origin, nor a sheet filed under the wrong number whose corners are still well-formed. We show both errors at
series scale on the Indochina 1:100,000 map: a shared shift of about 500 m (5 mm on the paper), two-thirds of it
traced to a 1902 origin longitude found wrong in 1930-33, and 11 sheets filed 37.5-78 km away. Placing every sheet
from what it prints removes the filing errors; only checks outside the map (today's features, today's heights, the
survey's own record) found the shift. A blind test, rules set first, puts the median sheet error near 200 m on the
sheets where features can be found.

## Changes for draft 2, by section
| § | Change |
|---|---|
| Abstract | one paragraph: use, gap, map, method, one headline result (blind median ~200 m, both editions), the cause, the faults; drop the rest to the body |
| 1 | open with use (change detection, extraction); name the planimetric/geodetic split; the gap with cited sources; contributions as three numbered claims |
| 2 | three groups as Vaienti does (coordinate-, feature-, toponym-based) plus "accuracy assessment" (Jongepier, Favretto, Blakemore & Harley) and "historical datums" (Gede 2022; Timár et al.); say where each stops |
| 3 | the datum as a source story, Gede-style: what the SGI used, what the Survey of India says, what is known of the later re-adjustments |
| 4 | method in fixed steps (frames, cell, projection, shift, warp), field terms first time |
| 5-6 | results by claim: (1) the print places the sheets (cell reads, faults); (2) the shift is real and shared (three checks); (3) how good the placement is (blind tests, relative error) |
| 7 | fold "what failed" into the claim it bears on; keep the withdrawn fix as its own figure-led subsection |
| 8 | discussion against Gede (fitted datum), Heitzler (detectors scored, not placement), Favretto (check points, not blind) |
| 9 | limits in prose, each with its effect and the test that would settle it (Vaienti's form) |

## Sources to read before draft 2
- Blakemore and Harley (1982), on accuracy types, as cited by Jongepier; full reference not yet checked. Not in the
  Library.
- Timár et al. on historical datums of military map series (cited by Gede; Hungarian). Search for English work by
  Timár on Habsburg and other series datums.
- A source for the plotting precision of printed topographic maps.
