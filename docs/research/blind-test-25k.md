# 1:25,000 Tonkin & Thanh Hóa: does the 1st-edition 1:100k shift carry? (blind test, rule first)

Second series for the placement method (`docs/paper-placement/`). Written 8 Dec 2026, before any sample was drawn.

## The series (live catalogue, read 8 Dec, read-only)
Indochine 1:25,000 Tonkin & Thanh Hóa (SGI, 1903-1920s), series key `indochine-1-25-000-tonkin-thanh-hoa`.
- **Use the 143 public half-sheets only** (IGN via Nakala, DOI source URLs; 75 sheet numbers). Tuệ, 8 Dec: the
  full-sheet rows are drafts and will be removed.
- None of the 143 is placed. (The 60 placed rows are archived third-party joins; 4 placed drafts are full sheets.)
  So the test runs the pipeline from stage 1, not "live vs shifted".
- L7014 (US Army 1:50k, 671 rows, all placed) stays the later "different maker" case.

## Stage 1 is possible: the print carries the graticule (one sheet looked at)
Phat Diem (W), 1927, slug `phat-diem-w-1927`, scan 2686 x 3853 px (about 4.25 m/px).
- Frame corners print geographic values in **grades east of Paris**, the same style as the 1:100k ticks:
  SW `115G,20` / `22G,25`; NW `115G,20` / `22G,57'5` as printed to the eye; top edge `25'`, `30'`.
- The NW latitude reads like 57'5, but the frame is 0.10G wide by 0.125G tall (2212 x 2940 px), so the top must be
  **22G,37'5**. A 3/5 confusion on one label: settle it by a person and by the neighbour sheet, never by the reader.
- Inner frame lines at the 0.05G values (35', 30') are drawn: a graticule inside the frame too.
- In degrees: lon 103.68-103.77° from Paris = 106.02-106.11° E; lat 20.03-20.14° N. Phat Diem town (about
  106.08° E, 20.09° N) falls inside: the reading is right in kind.
- Not yet looked at: whether every half-sheet prints the same, and the E halves.

## Rule (written before any sample is drawn; sha256 of this section recorded below)
**Question:** does the 1st-edition 1:100k shift carry to the 1:25k, which comes from the same survey and origin?

1. **Sample:** 10 half-sheets drawn at random from the 143 public rows, seed 20261208, from a list sorted by slug.
   A sheet is replaced (next in the draw) only if its scan lacks a readable frame corner; replacements are reported.
2. **Placement A (print only):** each sheet from its four printed corner values (grades of Paris -> degrees, Paris
   2.33722° E), frame corners found by click or finder, values used as printed, no datum change. Each label is read
   by Claude and checked against the frame shape and the neighbour half; a disagreement goes to Tuệ.
3. **Placement B (prediction, fixed now):** A moved **+480 m east, -26 m north** (the 1st-edition 1:100k value,
   `grid-test-325.md`). Nothing is fitted on this sample.
4. **Witness:** Tuệ clicks 3 points per sheet on today's imagery, placed at random by the page, without seeing
   either placement. Points with no findable feature are skipped and counted.
5. **Score:** per-sheet median miss under A and under B.
   - **Pass (the shift carries):** B closer than A on at least 8 of 10 sheets, and the median over sheets under B is
     150 m or less.
   - **Kill (it does not carry):** B closer on 5 or fewer of 10. Report that as a result: the 1:25k has its own error.
   - 6 or 7 of 10, or 8+ with a median over 150 m: **unclear**, reported as such; no second sample is drawn to
     rescue it.
   - Sheets with fewer than 2 scored points are "left" and reported both ways, as in the 1:100k tests.
6. Nothing is written to production. Placements stay local until Tuệ says yes.

Status: rule set 8 Dec (Tuệ: "a" to the rule as written); committed before the sample is drawn.

Rule section sha256 (first 16): ff4e396e36b8e9cf, recorded 2026-12-08 16:26 +07.

## Result (8 Dec 2026, scored by `blind_25k.py score` against the rule above, unchanged)
Corners: Tuệ's yes/no sitting on proposed corners (64 corners, 19 clicked; planted crosshairs 5 of 5 caught, the one
planted value accepted, so values come from the cards, never from a yes). Lach Truong (draw #9) kept, as the rule says
(no unreadable corner); its E longitude is not printed and comes from the frame's own scale. Placement A scale check:
4.23-4.27 m/px across, 4.24-4.26 down on all 16 sheets.

| Sheet | Points | A (print only) | B (+480 E, -26 N) |
|---|---|---|---|
| Hoai Duc Phu (E) | 3 | 1,183 | 927 |
| Binh Xuyen (E) | 3 | 485 | 31 |
| Yen Dinh (E) | 3 | 556 | 76 |
| Phu Tien Hung (W) | 3 | 501 | 78 |
| Phu Ly (E) | 3 | 482 | 50 |
| Gia Binh (W) | 3 | 1,192 | 712 |
| Sen Cu (W) | 3 | 512 | 72 |
| Lach Truong | 3 | 625 | 320 |
| Vinh Yen (E) | 3 | 498 | 64 |
| Nam Dinh (W) (reserve, for Viet Tri) | 3 | 1,438 | 1,216 |

- **Pass: the shift carries.** B closer on 10 of 10; median over sheets under B **77 m** (A: 534 m); bootstrap 95%
  interval 61-712 m (wide: three sheets far off, see below).
- Left: Viet Tri (W), 1 point (`x`, cannot find more). Counted as not closer, B is closer on 10 of 11: still a pass.
- Reader repeat: 8 points, median 53 m; two repeats 4.5 km and 1.8 km from the first click (wrong matches).
- Fitted shift (all points, median): **+505 E, -16 N**, against the prediction +480, -26 fixed before the draw, and the
  2nd edition's +514, -27.

**After the result (exploratory, not part of the test):** the three far sheets are not shifted as wholes. In each, one
or two points sit 0.7-3 km off while the others sit within about 100 m, and the far points do not agree with each other
in direction: wrong matches on flat delta ground (alike villages, moved canals), as the 4.5 and 1.8 km repeats also
show. Point level: 30 points, median 75 m under B; 20 within 200 m, 8 over 500 m. The 22 points within 500 m of the
prediction give a shift of +505, -12. A per-sheet median of three points does not survive two wrong matches; a future
rule could drop a point that disagrees with the sheet's other points, fixed before its test, not applied here.

**So what:** the same origin shift, predicted from the 1st-edition 1:100,000, is found blind on a different scale and
print run (1:25,000, 1903-43) to within about 25 m. It is a property of the survey's origin, not of one series.

## Survey-key sitting (stage 0 lineage, 8 Dec 2026): not usable as evidence
16 items (Claude's transcription of each sheet's survey key beside the margin crop), y/n, two planted letter swaps
(items 4 Viet Tri (W), 59 Quynh Coi (W)). Answers: 16 of 16 yes, **both plants accepted**. Time per item fell from
58 s (first) to about 1 s (last eight). By the pages rule (DESIGN.md: a page whose plants are accepted is not evidence),
the lineage cards stay unverified. Tuệ's account: with that much text the only thing that could be checked was whether the key box is there, so a yes meant 'the sheet has a survey key', not 'the transcription is right'. The page asked the wrong question for a person. Lesson for the pages module: a y/n on a block of 8-11 lines does not work; check one
field per item (surveyor name, or years), or have the person type one field blind, and keep sittings short.
