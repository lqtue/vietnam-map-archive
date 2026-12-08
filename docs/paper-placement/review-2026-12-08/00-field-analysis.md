# Field Analysis Report (Phase 0, academic-paper-reviewer full mode, 8 Dec 2026)

Run on the inherited session model (Claude Opus 5.5). All seats are the same model family: role separation, not
independent error processes. Reviewers are read-only; nothing here edits `draft.md`.

## Paper Basic Information
- **Title**: Automated georeferencing of the Indochina 1:100,000 map series using printed coordinates and blind checks
- **Abstract length**: ~250 words
- **Full text length**: ~5,800 words main text, plus `supplement.md` (S1-S5)
- **Number of references**: 31 (+5 data sources)

## Field Analysis

| Dimension | Analysis Result |
|-----------|----------------|
| Primary Discipline | GIScience: automated georeferencing of historical map series |
| Secondary Disciplines | Historical cartography and geodesy (datums of colonial surveys); evaluation methodology / selective prediction (ML); digital humanities (map archives) |
| Research Paradigm | Empirical, quantitative, confirmatory (pre-registered rules) with labelled exploratory analyses |
| Methodology Type | System + evaluation: a five-step pipeline with refusal gates; blind random-sample accuracy assessment; three independent witnesses for a datum offset; archival source reading |
| Target Journal Tier | Q1 (CaGIS) or Q2 (ISPRS IJGI): method + case study with a falsifiable evaluation design |
| Paper Maturity | Pre-submission draft (draft 4.1): structure settled, claims ledgered, single author, one reader for all clicks |

## Recommended Target Journals (Top 3), fitted to EPFL DHLAB and the Time Machine network (Tuệ, 8 Dec)
Venues of Kaplan, di Lenardo, Vaienti and Petitpierre since 2021 (OpenAlex, 8 Dec): CaGIS (Vaienti et al. 2024, 2025),
ISPRS IJGI (Jerusalem distortion patterns 2025), Humanities and Social Sciences Communications (Petitpierre 2024),
Digital Scholarship in the Humanities (cadastre vectorisation 2023), Journal of Open Humanities Data (Venice 1808,
London 1891 datasets), Computational Humanities Research, ICDAR MapText.
1. Cartography and Geographic Information Science: DHLAB's own georeferencing venue; the paper answers Vaienti 2025 directly.
2. ISPRS IJGI: open access; DHLAB, Lieskovský, Milleville and Timár publish there.
3. Journal of Open Humanities Data, as a companion data paper for the placed sheets (DHLAB's practice for map datasets).

## Reviewer Configuration Cards (revised for the EPFL / Time Machine lens)

**Card #1: Journal-Fit Reviewer (EIC).** CaGIS associate editor who handles computational historical-cartography
submissions from Time Machine labs (Venice, Paris, Amsterdam, Jerusalem). Judges: is wrong-accept counting plus a blind
random audit new against Vaienti 2025, Heitzler 2018, USGS; is "automated" earned; one paper or several; would a DHLAB
reader cite it.

**Card #2: Peer Reviewer 1, Methodology.** Statistician of positional accuracy assessment (NSSDA, check-point design,
bootstrap). Focus: blind-test design (27 / 20 / 10 sheets), left sheets, bootstrap over sheets, pass marks, one reader,
the 24-decoy null, independence of the three witnesses, after-the-fact looks.

**Card #3: Peer Reviewer 2, Domain.** Researcher in computational historical cartography at a Time Machine lab
(georeferencing propagation, planimetric distortion, map genealogy), with working knowledge of survey geodesy. Focus:
comparison with Vaienti 2024/2025 and the Jerusalem distortion work, Petitpierre's map-processing line, SoDUCo-style
Paris work; the SGI datum reading and the unexplained 3-5"; missing European literature.

**Card #4: Peer Reviewer 3, Cross-disciplinary.** Time Machine infrastructure and ML evaluation: selective prediction
and annotation QA, and how placements become reusable data (IIIF/Allmaps annotations, 4D city models, linked data,
JOHD-style datasets). Focus: are refusal + bounded wrong accepts real selective prediction; planted gold items; how
the AI-read values are bounded; what an archive or Time Machine node could reuse.

**Seat 5: Devil's Advocate (fixed).**

## Review Strategy Recommendations
- Watch the gap between the title's "automated" and what was automated (first edition mostly clicked; §5.5, §7 say so).
- The strongest numbers rest on one reader; repeatability measured only on the first edition.
- Tension to expect: Methodology (wants larger, fully pre-registered samples) vs Journal-Fit (wants one sharp contribution).
- Constraint from the author: cite only numbers in the draft or `claim-ledger.md`; style advice yields to the author's
  plain-English rules.
