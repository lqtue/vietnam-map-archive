# Editorial decision and revision roadmap (Phase 2, 10 Dec 2026, draft 7.1)

Mock review, academic-paper-reviewer full mode, round 2. Five seats ran as fresh subagents of one model family
(Claude Opus 5.5) with no access to each other or to round 1: separate roles, not independent reviewers. Reports:
`01-eic.md`, `02-methodology.md`, `03-domain.md`, `04-perspective.md`, `05-devils-advocate.md`. Every point traces to
one or more of them (seat tags). Claims checked against the files before triage are marked ✔.

## Decision: Major revision (5 of 5 seats, confidence 4 each)

Every seat praises the core: seeded random draws, rules committed before data, unscorable sheets reported both ways,
failures kept (Table 7), archival sources for the offset, claim ledger. No seat asks to drop the core result. Most
fixes are wording and analyses of data already collected; three need new human work.

## CRITICAL issues, adjudicated

| # | Seat | Issue | Ruling |
|---|---|---|---|
| C1 | DA | "Fixed in advance" cannot be checked by an outsider: commits are local, unpushed since 7 Dec; §9 says [PENDING] | **Validated** (✔ §9). Blocks submission, not the science. Fix: push, deposit with a DOI, cite rule and result hashes under Tables 4 and 5 |
| C2 | R1 | Pass verdicts rest on point estimates: 4 of 27 over 600 m has an upper bound of 34% against the 20% mark; the 1:25k median interval (61-712 m) runs past 150 m | **Validated as reporting.** The rules as written judged point estimates (only the 2nd-edition median had an upper-limit mark), so "pass" stands by the rule, but the paper must show, for each mark, whether the upper bound also meets it, and say so in the abstract |
| C3 | R3 (+DA M6, R1) | The satellite view follows the placement under test, shifted 0.8-2.0 km. Wrong look-alike matches near it, and which sheets end up unscorable, can favour the tested placement, including in "closer than before" and B-vs-A on the 1:25k | **Validated** (✔ `blind-test-561.md` l. 53). Not fatal: the hidden shift of each point is stored, so the bias can be measured now (error vs shift direction and size). State the design in §4 and the result in §5.3/§7 |
| C4 | R2 (+EIC 3, DA M2) | Clarke 1880 coordinates are read as WGS 84 and the effect is never modelled; it may explain the 3.3-4.9" remainder and the north trend | **Validated as an open gap.** Cheap to test: compute the field predicted by a published datum (Indian 1960 EPSG:4131 / Hanoi 1972 EPSG:4147, ✔ seat checked epsg.io) and the deflection at the Mirador from EGM2008, then compare with the measured offsets before claiming any share |

## Consensus (3+ seats)

| # | Issue | Seats | Round 1? |
|---|---|---|---|
| A | "Records account for 64-80%" overclaims: the pre-set range (14-20") failed, the spatial test fails on all sheets, the denominators mix 16.0" (superseded rectangle positions), 17.5" and 17.7"; "origin" not defined (geodetic Mirador vs Bonne origin) | EIC, R1, R2, DA | new |
| B | Blind test window and unscorable sheets bias toward the tested placement (C3) | R3, DA, R1 | new |
| C | First-edition result comes from 46 of 219 sheets (grade lines within 30 m) but abstract and conclusion state it for the edition | EIC, R1, DA | **yes, still open** |
| D | Verdicts vs intervals (C2); the 1:25k rule is weak: B = A + 480 m passes whenever a sheet's true east error exceeds ~240 m; "transfers" should be "consistent with" | R1, DA, EIC | partly (B in round 1) |
| E | Not yet citable: [PENDING] commit, no DOI, positions only via website API, Lê 2026b an unpublished file | EIC, DA, R3 | **yes, still open** |
| F | One operator; no repeatability on the 2nd edition (`repeat-561.md` drawn, not run; its draw holds all four >600 m sheets); 1:25k repeats 1.8 and 4.5 km off; 8 of 30 1:25k points >500 m | R1, R3, DA | **yes, still open** |
| G | Framing: "AI-assisted" in the title is not tested as a result; the title question is answered by construction (a TPS through the corner-derived points has zero residuals, so no residual check was computed); "residuals miss a shared offset" is known (Affek, Jongepier, Gede) | EIC, DA, (R2) | new |

## Points from one or two seats worth acting on

- R1: 15 of the 35 2nd-edition blind sheets were in the relief pool behind +514 / -27 m (DA's id match, not rechecked);
  score the 20 outside the pool on their own. Relief rule "passes nearly everything"; why 125 → 119; no interval on the
  correction. Use order-statistic intervals (2nd edition 110-316 m vs bootstrap 123-304). §7 leads with the trimmed 112
  sheets though the primary 125-sheet test failed.
- R1 number mismatches: 140 vs 152 km-read sheets; 119 / 125 / 112; north correction -26 vs -30 m.
- R3: abstention and planted-error language is borrowed but not applied (no answer rate + wrong-accept rate per step;
  4 altered crops bound the missed-disagreement rate at 53%, blurred with the 11%). The survey-key page where both plants
  were accepted (✔ `blind-test-25k.md` l. 87) is missing from Table 7. Give users per-sheet uncertainty
  (survey type, relief residual, hand or detected corners). Border caveat: the SGI Bonne 1:100k sheets are reportedly
  a reference for the Cambodia-Vietnam boundary; one sentence that the correction is for research, not boundaries.
- R2: read the SGI annual reports (Compte rendu annuel; a 1924 issue is on BnF) and Solichon 1939 for whether the 2nd
  edition kept the 1902 longitude; do not set aside the Survey of India's 410 m latitude error while using the same
  report for longitude; cite the source of the Bonne parameters; L7014 (Indian 1960) as a fourth witness.
- EIC: drop "AI-assisted" from the title or report the model's part as a result; ~8,300 words, 7 tables, 6 figures:
  move Table 7 detail and Frame geometry to the supplement after checking CaGIS's limit.
- References: Vaienti 2024 and 2025b listed but never cited (EIC); Jenny & Hurni second-hand; Burt et al. is 2020 not
  2019 (R2); Blakemore & Harley year; Cheng et al. abstract only; Survey of India page image unchecked. Missing:
  Timár & Mugnier 2010 (Bonne-projected Romanian series), Molnár & Timár 2009, Thongchai 1994.
- Author (not a seat, 10 Dec): IIIF and Allmaps storage is not described: scans unchanged, placement as a separate
  annotation, one correction re-placed the edition; the annotation can carry the error record (§6 Implications).

## Revision roadmap

**R-a. Wording only (no new data)**
1. Abstract and conclusion: first-edition frame (46 of 219); upper bounds beside each verdict; 1:25k with its interval
   and 3 of 10 over 600 m; records explain the offset "in part", one denominator, "origin" defined.
2. Title: drop "AI-assisted" or keep it with a result; reframe the title question as what the blind test adds.
3. §4: describe the view-follows-placement design and the 15-sheet pool overlap; IIIF/Allmaps storage (~120 words).
4. §5.4/§6: "consistent with a shared origin error", not "transfers".
5. Table 7: add the survey-key page; fix the number mismatches; references (Burt 2020, cite or drop Vaienti 2024/2025b,
   add Timár & Mugnier 2010); border sentence.

**R-b. Analyses of data already held (no clicks)**
6. Window bias: point error against hidden shift (size and direction) from `points.json`, all three blind tests.
7. Score the 20 2nd-edition blind sheets outside the relief pool.
8. Datum check: predicted offset field from Indian 1960 / Hanoi 1972 and EGM2008 deflection at the Mirador, against
   the measured offsets; then restate the remainder.
9. Order-statistic intervals; an interval on the +514 / -27 m correction; why 125 → 119.

**R-c. New human work (needs Tuệ)**
10. Run `repeat-561.md` (already drawn): decides whether the four >600 m sheets are map or operator error.
11. Second operator on one blind test (already in §6 as the first step).
12. Optional: a retest with the view centred on a position that does not depend on the placement.

**R-d. Before submission (needs Tuệ's yes)**
13. Push, DOI deposit of rules, records and annotations; cite hashes; fill §9.

Re-review after R-a, R-b and item 10. Items 11-12 can be stated as limits if not done.
