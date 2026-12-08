# Editorial decision and revision roadmap (Phase 2, 8 Dec 2026)

Mock review, academic-paper-reviewer full mode. Five seats, one model family (Claude Opus 5.5): separate roles, not
independent reviewers. Reports: `01-eic.md`, `02-methodology.md`, `03-domain.md`, `04-perspective.md`,
`05-devils-advocate.md`. Every point below traces to one or more of them (seat tags in brackets). Three claims were
checked against the files before triage (marked ✔).

## Decision: Major revision

All five seats: major revision. None asks for new fieldwork to keep the core; most fixes are framing, reporting and
one or two cheap fresh tests. The design (rules first, seeded random draws, hidden-offset click page, left sheets
counted both ways, failures kept, ledger reruns) is praised by every seat.

## Devil's Advocate CRITICAL, adjudicated

**C1. The paper claims the field never counts wrong accepts, yet bounds no wrong-accept rate for its own production
steps.** Corroborated by EIC W1, R1 §3, R3 W1-W3. Evidence: the 2nd-edition corner finder failed its bar (13.5 px vs
12) and was used behind an ungated shape check; the model-read km values have no error rate; the height-fit rule file
says acceptance does not mean correct; finder v3 passed but answered 9 sheets (upper bound 28%).
**Validated.** It blocks acceptance until fixed. Two ways out: (a) reframe: the measured guarantee is the end-to-end
blind audit; per-step refusals cut the person's work but are not each bounded; or (b) add per-step fresh blind gates.
Roadmap R1 takes (a) now and (b) for the two cheapest steps.

## Consensus (3+ seats)

| # | Issue | Seats |
|---|---|---|
| A | Per-step wrong accepts not bounded (C1) | DA, EIC, R1, R3 |
| B | 1:25k called "strongest evidence for the cause": interval 61-712 m, no interval on the fitted shift, 3 of 10 over 600 m; and it shows a shared frame or inheritance, not the cause | EIC, R1, R2, DA |
| C | First-edition blind test drew only from the 46 graticule-placed sheets ✔, not the 218 live | R1, DA |
| D | Unreported rule departures: 561 reserves 6-8 never shown ✔; Viet Tri replaced; 1:25k page used after its planted value was accepted ✔ (disclosed in §5.4 but against §4's rule wording) | R1, R3, DA |
| E | One reader; no repeatability on the 2nd-edition test; 1:25k repeats 1.8 and 4.5 km apart | R1, R3, DA |
| F | No frozen deposit: commit [PENDING], no DOI, no licence for placements, clicks/plants not released | EIC, R3 |
| G | Survey of India year (1947/1948) and pages differ between text, references and ledger | EIC, R1, R2 |
| H | DHLAB literature missing: Vaienti 2024 CaGIS, Vaienti 2025 IJGI (Jerusalem distortion), Jenny & Hurni 2011 | EIC, R2 |

## Points from one seat worth acting on

- R2 W2: test the origin-error claim by its pattern: offsets in arc-seconds should not change with distance from the
  Hanoi origin (azimuth error would); deflection of the vertical is a candidate for the leftover 3-5".
- R2 W3: SGI share of the shift uses 16.0" (old shift); with the applied +514 m it is nearer three-quarters. Give a range.
- R1: pooling rule committed minutes after a first fit result; the applied +514/-27 has no interval; "shared by every
  sheet" overstates (23 of 127 more than 250 m off, south Laos cluster).
- DA M6: p90 point error 1,061 m undercuts the "fields and villages" use claim.
- DA M1/M2: left sheets are not missing at random (the rule file says so).
- EIC W6: "the 86 new maps" conflates two sets in Vaienti 2025.
- R1: exact intervals for pass-mark shares (4 of 27 over 600 m: 4-34%; 2 of 20: 1-32%; 10 of 10: 69-100%).

## Disagreements

- Scope: EIC says one paper, keep it; R3 wants a companion data paper (JOHD). Compatible: data paper later.
- Title "automated": EIC minor, DA major. Synthesis: change it (cheap).

## Revision roadmap (author triage below is Claude's proposal; Tuệ decides)

### Fix now (text only, no new data)
1. Reframe abstract, §1, Table 1: the guarantee is the blind random audit; refusals reduce the person's work; per-step
   wrong accepts bounded only where measured (v3 0/9, ≤28%). Drop "the field never counts" or narrow it. [C1]
2. Title: "Semi-automated" or "Placing the Indochina 1:100,000 series from its printed coordinates, with blind checks". [EIC W4, DA]
3. §6: 1:25k = same geodetic frame on another scale, consistent with inheritance or a shared origin; not cause. Add the
   interval and the 3 far sheets to Table 5. [B]
4. Table 4 and abstract: state the 46-sheet frame of the first-edition test; add exact intervals beside pass marks. [C, R1]
5. New short "Departures from the rules" paragraph: reserves 6-8, Viet Tri, the 1:25k accepted plant, 27 not 30. [D]
6. SGI share as a range (about 2/3 to 3/4) with the shift used named; "shared by every sheet" → "shared by the accepted
   sheets"; p90 stated beside the median in the use claim. [R2 W3, R1, DA M6]
7. Survey of India year and pages made consistent; Vaienti "86 maps" fixed; add Vaienti 2024, Vaienti 2025 IJGI,
   Jenny & Hurni 2011 (verify each). [G, H, EIC W6]
8. Remove draft header and internal paths; figure files renamed to their numbers; short conclusion. [EIC]

### Cheap fresh tests (rule first, each under a day)
9. Origin-error pattern: regress the accepted sheets' offsets (arc-seconds) on latitude and distance from the origin;
   rule and pass mark written first. [R2 W2]
10. Blind typed check of 30-50 km-value crops read by the model, with edited-digit plants, to bound its error. [R3 W3, C1]
11. Repeat a sample of 2nd-edition blind clicks (repeatability), or one blind test re-clicked by a second person. [E]

### State as a limit (no fix now)
12. One reader; deflection of the vertical and the leftover 3-5" unexplained; left sheets not missing at random.
13. 2nd-edition corner finder used after failing its bar, behind an ungated shape check: say so plainly.

### Disagree or defer, with reason
14. Fresh test drawn from all 218 first-edition sheets [R1 W1]: defer; state the frame instead (item 4). Worth doing
    before a journal, not before the preprint.
15. Per-step gates for every step [C1 option b]: too large; items 10 and the existing v3 gate cover the two steps
    that place sheets with no person.
16. Deposit with DOI and licence [F]: needs Tuệ's yes (publishing); plan it with the preprint post, not before.
