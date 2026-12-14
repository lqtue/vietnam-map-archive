# Round 6 editorial decision: draft 10 (14 Dec 2026)

**Decision: major revision.** Signals: EIC major, R1 major, R2 minor (major on framing), R3 major, DA four CRITICAL items.
Five role-separated seats, one model family; not independent reviewers.

## What holds (all seats)
The measurement design, the T/D labelling, the failure table (§10), the catalogue-error finding and the sourced datum
cause. R1 recomputed every exact bound in the paper and found them right. R2 checked the survey facts (0.848 s, Bonne
parameters, 64-72%) and found them right.

## CRITICAL, adjudicated

| # | Issue | Seats | Verdict |
|---|---|---|---|
| C1 | The ~200 m "blind test on random sheets" in the abstract and §13 does not measure the pipeline. 2nd edition: scores the published placement (operator corners). 1st edition: 190 m is 20 of the 46 best-fitting sheets on the 6 Dec grade-line placement. | EIC, R1, DA | **Upheld.** Report these as tests of the published placements; give the harm test as the 1st-edition machine figure; say no blind test of the packaged output exists yet. |
| C2 | Router "harm" = 7 misfiles + 14 sheets that differ from the operator by >50 m. The abstract says "placed wrongly". 19 of 21 is agreement with the operator; no CI. | EIC, R1, DA | **Upheld.** Rename (disagreement with the operator), give the CI (about 70-99%), keep "wrong" for the 7 misfiles. |
| C3 | 1st-edition leakage: `route_325.sheets()` builds each sheet's ground frame from the live placement (rounded to 100 m) and the corner windows are centred on live corners. The harm test can only test pixel corners, not the cell; 20 of 30 sheets were within 50 m anyway. | R1, DA | **Upheld; checked in code** (`work/placement/vma_place/route_325.py` lines 40-66, docstring says so). The machine reads and confirms the cell, but the frame numbers come from the operator's placement. "154 placed with no person" must say this. |
| C4 | Plant bounds measure "accepts a planted wrong answer", not "an accepted sheet is wrong"; plants are clustered by sheet; reader versions were chosen on the same plants; plants cover ±1 cell while 9 of 16 real errors are 75-78 km moves. | R3, EIC, R1, DA | **Upheld in part.** Rename the quantity; give sheet-level bounds (corners: 6 of 98 sheets, bound 11.7%); state the selection over versions; add 2-cell and W/E-of-neighbour plants or say they are untested. Conversion to a per-sheet error rate is optional. |
| C5 | The person's own catch rate on planted items is not reported; the ledger shows misses (1:25k survey-key page, corner value page). | R3 | **Upheld.** Add a table of plants caught per page type. |

## MAJOR, to fix
1. **1st-edition correction:** the profile applies 514 E (`shift_m`) but Table 2 says 480; 480 is only the comparison shift. Fix the table and say which one placements use (R1, EIC).
2. **Twin not independent of the catalogue** where both editions share an error (Kralanh (E)); say so (EIC, DA).
3. **Post-result changes to plant numbers:** the twin's first count placed 13 of 1,568 plants; the reader's plant check skips two sheets after v10 failed there. Report both (R1).
4. **T/D contradictions:** the text says one T number on the 1st edition, Table 4 grades four T; the matched harm rescore is D (EIC, R1).
5. **Missing literature:** ICDAR 2021 MapSeg (graticule task), DARPA/USGS 2022 challenge (median RMSE 1.1 km), MapEdge in Table 1/S7; narrow "no study found" (R2).
6. **Planimetric/geodetic reversed** in §1; read Jenny & Hurni directly (R2).
7. **Framing:** the stages are standard; lead with the measurement design (title, abstract, contribution order) (R2, DA).
8. **Datum paragraph:** the 3-parameter datum tried and not adopted; Clarke-as-WGS84 limits (R2).
9. **"9 hours for 567 sheets":** split into operating, evaluation and development time; 567 vs 502 placed; window starts 1 Dec (R3, DA).
10. **One operator** built the system, made the reference corners and broke ties; repeat test failed. Second entry or second person on a small sample (R3, R1, DA).
11. **Archive user and holders:** no per-sheet provenance yet; say whether the 16 errors were reported; colonial context; reuse terms of points measured on Esri imagery (R3).
12. **Number mismatches:** 359/360 records; 38 vs 20+21 typed; odd frames 21/22/23; Table 6 rows vs totals; 127 vs 125 relief; 89 vs 97 harm points; S7 still draft-9 row and "2025b" (EIC, R2, DA).

## Roadmap
**A. Text only (hours):** C1, C2, C4 wording, C5 table, MAJOR 1-9, 11-12. Reframe abstract and conclusion around the
measurement design; state plainly that the 1st-edition frame comes from the operator's placement.
**B. Small analyses (local):** sheet-level plant bounds; CI for 19 of 21; plant table for the person; harm test restricted
to the 10 informative sheets (bound 26%); 2-cell plants for reader and twin.
**C. New data (Tuệ's clicks, ~1 h):** a blind ground test of the packaged output on fresh sheets (both editions), and
blind clicks on the 14 "harm" sheets that differ from the operator. This is the only fix that turns C1-C3 into tests.
**D. Structural (larger):** a 1st-edition run whose frame values come from the reader and typing, not the live placement.
