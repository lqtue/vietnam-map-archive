# Outline v3: Measuring the geodetic accuracy of the Indochina 1:100,000 map series

Written 8 Dec 2026, before any rewrite. Replaces `outline.md` as the plan for draft 4 once Tuệ agrees. Draft 3 stays in
git as the source of text and numbers.

## What is wrong with draft 3
1. **Too many papers in one.** A case (two editions placed), a finding (a datum offset), a protocol (blind random
   assessment), a second series (1:25k), a lineage test, a pipeline (stages, pages, run record). Each is told in full.
2. **Maths nobody asked for.** The Bonne formulas, the bilinear grid, the filter equations of the height fit. A reader
   needs the projection's name and parameters (to reproduce) and the definition of the error measure (to judge the
   result). The rest is code.
3. **The shift is told five times** (abstract, §1 claim 2, §4.5, §5.2, §7), each with numbers.
4. **Tests and after-the-fact looks are mixed** inside results paragraphs; a reader cannot tell which is which at a glance.
5. **Section order follows the work, not the argument.** "What failed" sits between results and discussion; the 1:25k
   sits after "how good", though it is evidence for the cause.

## The paper in one sentence
A control-point residual cannot see an error that every sheet shares; on the Indochina 1:100,000 three independent
checks find such an error (a ~500 m datum offset), period sources explain most of it, and a blind test on randomly drawn
sheets, on two editions and a second series, measures what remains (~200 m median per sheet).

## Rule for maths
An equation stays only if a reader needs it to reproduce a number or to judge a claim. Everything else goes to the code
and the run record, cited by file.
- **Keep:** grade-to-degree conversion (one line; no reader can reproduce without it); the PROJ string (replaces all
  projection formulas, cite Snyder 1987 once); the sheet error $e_s$ and the test statistic (two lines, because the pass
  marks are on them).
- **Drop to the repository:** Bonne formulas, bilinear corner grid, thin-plate spline set-up, the height fit's filters
  and constants, bootstrap counts (state "bootstrap over sheets", give counts in the table note).

## Structure (target ~5,500 words main text; draft 3 is ~7,400 plus appendices)

**Title.** Measuring the geodetic accuracy of the Indochina 1:100,000 map series (Tuệ's).

**Abstract (200 words).** Problem (residuals miss shared error) → material (two editions, 580 rows) → what we did
(place from the print; three independent checks; blind random test) → results (11 filing faults; ~500 m offset, cause in
period sources; ~200 m median; same offset blind on the 1:25k) → limit (sheets with findable features).

**1 Introduction (550).**
- Why accuracy matters: change studies from old series (Barthelme et al. 2025).
- How series are placed and judged: control points, residuals (Allord et al. 2014; Kaim et al. 2014).
- Planimetric vs geodetic accuracy (Blakemore & Harley; Jongepier et al. 2016): residuals measure the first.
- The gap: datum shifts are known (Affek 2013; Gede et al. 2022), but corrections are judged on the points that made
  them. No historical series tested on random check points with marks set first.
- Three claims, one line each. Road map.

**2 Related work (400).** Three themes, each ending on what it does not do: (a) series georeferencing from corners and
content; (b) datum recovery for historical surveys; (c) accuracy assessment of historical maps (check points, held-out
points, NSSDA). One table: work × what is checked × independent check points × random × marks set first.

**3 The map and its datum (550).**
- The series: two editions, CartoMundi 325/561, scans CC BY 4.0, half-sheets, the printed Bonne kilometre grid.
- What period sources say: SGI 1931 and Survey of India 1947: the origin longitude, known wrong, kept on purpose.
  Quotes kept; the two figures (12.72", 11.25") and their difference.
- The 1:25k in two sentences (used only as a second series in §5.4).

**4 Method (900). Five steps, one paragraph each, one figure (pipeline diagram replacing Fig. 1 or beside it).**
1. Read the print: corners and printed cell; refusing corner finder or a click; grade conversion (eq. 1); PROJ string.
2. Check the catalogue: printed cell vs catalogue cell vs neighbours.
3. Independent checks of the offset: map features vs OSM/imagery; relief vs a modern elevation model (accepted only
   against displaced-model nulls); period sources with a rule set before reading. One sentence each on how they share
   no input.
4. One correction per edition, fixed before testing; joins looked at before any sheet moves.
5. Blind random assessment: draw, hidden offset, 3 points per sheet, $e_s$ (eq. 2), median over sheets with bootstrap
   interval, pass marks, left sheets counted both ways, reader repeat.
- One paragraph: rules committed before data, exploratory looks labelled; people's yes/no pages carry planted errors.

**5 Results (1,500). Each subsection opens with the test and its verdict, then numbers, then any after-the-fact look in
a marked paragraph.**
- 5.1 The print places each sheet: lattice; Table 1 filing faults; the grid turn test.
- 5.2 One offset, three checks: Table 2 (check × points or sheets × east × north × interval); sources explain 2/3-4/5;
  flat shift kept over a datum fit (bar set first). Figure 2.
- 5.3 Blind assessment, two editions: Table 3 (current Table 2); left sheets; Figure 3 map, Figure 4 before/after.
- 5.4 The same offset on a second series (1:25k): rule, verdict, Table 4 (short). Moved here because it tests the cause.

**6 Discussion (900).**
- What residual checks would have shown (all sheets pass) → the planimetric/geodetic split at series scale.
- Fitting a datum vs testing it (Gede et al.).
- How the figures compare (Luft & Schiewe; Janata & Cajthaml) and what a user can take (2 mm at map scale).
- What failed and why it matters, as one compact table with a sentence each (current §6 shrinks; the withdrawn
  per-sheet correction is the lesson: a point test inside a sheet cannot fail at its edge).

**7 Limits (350).** One reader; left sheets; the reference treated as true; north component; known bad ground; sources.

**8 Data and code (100).** Repository paths, run record, rules; Use of AI (100).

**References. Data sources.**

**Supplementary (not in the PDF body; a separate file or the repository):**
- S1 Projection and placement details (the maths removed from §4).
- S2 Height-fit details and constants.
- S3 Statistics and rule files (current Appendix B as a table).
- S4 Exploratory: lineage vs offset on the 2nd edition (unclear on its test; tail in mosaics and RAF sketches).

## Out of this paper (for the methods paper or thesis chapter)
- The pipeline package, its gates, the refusing publisher, run record and `verify` (current Appendix A).
- The people pages: planted errors, the two pages struck from the record, the one-field design.
- Stage 0 scout cards and local readers (PP-OCR, Qwen).
These are a second paper's contribution ("a placement pipeline whose every stage can fail"); here they get one
sentence in §4 and one in §8.

## Decisions for Tuệ
1. Pipeline and pages: out to a second paper (my pick), or kept as an appendix here?
2. Lineage test: supplementary only (my pick), or a short paragraph in §6?
3. 1:25k: in §5.4 as evidence for the cause (my pick), or in §6 as a transfer test?
