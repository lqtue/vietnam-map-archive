# Editorial decision, round 3 (draft 8, 10 Dec 2026)

Five fresh seats, one model family (Claude Opus 5.5), blind to each other and to rounds 1-2. Reports `01`-`05` here.
Claims checked against files before triage are marked ✔.

## Decision: Major revision (5 of 5, confidence 4 each)

Round 2's roadmap is largely done (table below). What remains is framing, two cases of selective reporting, and the
same human-side gaps (one operator, unpushed rules). No seat asks for the core to be dropped; DA raises no CRITICAL.

## CRITICAL issues, adjudicated

| # | Seat | Issue | Ruling |
|---|---|---|---|
| C1 | R1 (+DA) | Origin-pattern test reported selectively: on the primary 125 sheets M1, M2 and M5 rotation (139 m) were all killed; on the 112 the scale term (-81 m) was also killed; §7 reports one failure and calls the subset "constant" | **Validated** ✔ (`origin-pattern-561.md` l. 100-124). Report every model row (one compact table in S6, one sentence in §7) |
| C2 | EIC (+DA, R2) | Title credits the wrong instrument: printed coordinates, relief and features found the errors; blind tests measured what remained (§6 says so). "Human-in-the-loop" in the title is not a tested contribution | **Validated as framing.** Retitle so the finding and the measuring are split; Tuệ picks |

## Consensus (3+ seats)

| # | Issue | Seats |
|---|---|---|
| A | Title / framing (C2); "invisible to the residuals" argues against a check that never ran (TPS through corners has zero residual); narrow contribution 2 to "archival cause + blind test" | EIC, DA, R2 |
| B | Selective reporting: C1; earlier first-edition blind test of the 155 bulk-published sheets omitted ✔ (`first-edition-325.md`: 512 -> 177 m over 59 points, p90 995 -> 1,015 m); 17 sheets outside the pool have an upper bound of 480 m > 400 m mark, not said | R1, DA |
| C | Clarke-as-WGS84 "explains the north trend" is post hoc and model-dependent (R2's geodesic-development version gives 0.20-0.26", below the interval); predictor should be latitude change, not distance; listed in contribution 2 | R2, DA |
| D | Blind test cannot see gross errors: the window opens 0.8-2.0 km off, so a sheet kilometres off becomes unscorable; report worst-case medians with unscorable = infinite (R1: 266 m and 260 m, both still pass) | R1, R3, DA |
| E | Operator gross mismatches (~4 of 24 repeats 1.8-7.3 km); sheets scored on 2 points; 2nd-edition repeat not run | R1, R3, DA |
| F | Rules not verifiable by others ([PENDING], local commits, criteria approved "by implication"); who wrote each rule (AI drafted) | EIC, R3, DA |
| G | "Closer than the comparison" near-automatic on all three tests, not only the 1:25k; pass marks set near non-blind results | R1, DA |

## Single-seat points worth acting on
- R3: sample-size figure wrong ✔: two-sided exact bound falls below 20% at n = 242 (k = 36), not ~400; give a
  prediction bound for a new sheet (27 sheets: 25th largest covers ~89%).
- R2: deflection of the vertical is a required term of the 12.72" astronomic correction (EGM2008), not an optional
  cause; drop the "later networks" sentence on Indian 1960 / Hanoi 1972 (no source); split first-edition residuals at 1924.
- EIC: new results in the Discussion (MapEdge, edge experiment, Table 7) belong in Results; length ~9,100 words.
- Number mismatches: S7 labels the Vaienti keypoint row 2025a (Table 1 now 2025b); north slope 0.39 vs 0.40 (use 0.40);
  east slope +0.12 in `review-analyses` used metres/30.87, not arc-seconds of longitude (use S6's +0.02); 11 of 119 vs
  13 of 125 are different bases (say so); km reads 140 vs 152 sheets (say what the 152 are); reference working notes
  "(abstract read)", "[Cited via ...]".

## Round-2 roadmap: traceability

| Round-2 item | Status in draft 8 |
|---|---|
| Upper bounds beside verdicts; 1st-edition frame in abstract; 1:25k interval | done |
| "Consistent with", weak 1:25k rule stated | done |
| View-pull test, pool split, Clarke model | done (but see B, C) |
| IIIF / Allmaps storage, survey-key page in Table 7, citation fixes | done |
| Records "in part", 64-73% | done (denominator now subset median, see C1) |
| Repeat test, second operator, push + DOI | **open** (need Tuệ) |
| Per-step answer and error rates (selective-prediction framing) | **open** (R3 again) |

## Revision roadmap (round 3)

**Text and tables (no new data)**
1. Retitle (C2); contribution 2 narrowed; "invisible to the residuals" -> "not testable by residuals".
2. §7 + S6: all origin-pattern models on both sets; primary verdict KILL stated; 64-73% on the primary median
   (17.65") or say "subset".
3. §5.3: add the earlier first-edition test of the bulk-published sheets; state the 480 m upper bound.
4. Clarke model: "may explain", post hoc, model-dependent; remove from contribution 2.
5. §6 sample size: n ≈ 240; add a prediction bound for a new sheet.
6. Drop the Indian 1960 / Hanoi 1972 sentence; deflection named as a required term not yet computed.
7. Move MapEdge and the edge experiment into Results; fix the number mismatches and reference notes.
8. Abstention language: Table 1 "Abstains" scoped; or one table of answer and wrong rates per step.

**Analyses of data held**
9. Worst-case medians (unscorable = infinite); results without 2-point sheets; gross-mismatch rate from repeats.

**Needs Tuệ**
10. Title choice. 11. Repeat test (`repeat-561.md`). 12. Push + DOI deposit.
