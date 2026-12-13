# Editorial decision, round 5 (draft 9.4, 13 Dec 2026)

**Decision: Major revision.** All five seats: Journal fit major; Methodology major; Domain major (no critical);
Perspective minor if §5.5 is rewritten or cut, otherwise major; Devil's Advocate 1 critical, 7 major, 7 minor.
Same model family for every seat; role separation, not independent review.

The core paper (the two blind tests, the offset and its sourced cause) is not in dispute this round. The problems sit
almost entirely in the material added in draft 9.4.

## Checked by the editor before deciding
- **The harm test compares two corrections, confirmed.** `profiles/indochine-100k-1st.json`: `shift_m` 514/-27 (the
  automatic placement), `compare_shift_m` 480/-26 (the published first edition). Rescored on the 30 sheets:
  - as registered (auto on 514): auto 130.2 m, live 140.1 m, paired median -12.4 m, 0 harmed;
  - matched (both on 480): auto 146.5 m, live 140.1 m, difference of medians +6.4 m, paired median -5.9 m, largest
    sheet difference +44.4 m, 0 harmed. The verdict holds; "auto 9.5 m better" does not.

## Critical (must fix)
1. **Mismatched correction in the harm test** (Methodology C1, Journal fit). Report the matched-shift result first
   (paired difference with its interval), the as-registered one second; say which correction each arm uses.
2. **"The operator's corner work did not improve positions" is circular and over-scoped** (Devil's Advocate C1,
   Perspective C1, Methodology M1-M2). The detector's labels are the live corners and its search windows are centred
   on them; 17 of the 30 harm sheets were in its training or validation split; the frame is the 129 sheets the run
   accepted, not the edition. Drop the sentence or rewrite it as: on the accepted sheets, a detector trained on the
   operator's corners reproduces them within the test's resolution; report the 13 held-out test sheets separately.
3. **Counts contradict each other** (Journal fit, Methodology). §5.1 still says the print gave the expected cell on
   "139 of 140" and refers to "the other three first-edition errors", while Table 3 now lists nine.

## Major
4. **Development evidence presented as validation** (Methodology M3, Journal fit, Devil's Advocate). Detector v2:
   26 of 382 wrong as registered, 7 only after an amendment and blind clicks. Reader v11: a development plant check
   after three failed versions. Label each.
5. **The 38 typed sheets** (Methodology M4, Perspective M1-M2). No ground test; "18 of 18" counts fillers only; the
   rule was amended after the result and one typed value was replaced by the model's look; the odd-frame check tests
   a frame that came from earlier machine reads. Either give them a blind test or call them development, and drop
   "188 of 218" from this paper.
6. **"16 catalogue errors" mixes kinds and evidence grades** (Domain, Methodology, Devil's Advocate). Separate
   catalogue cell errors, scan-file errors, convention (false-origin) and print errors; mark which rest on a person's
   look (3) and which on machine reads, including the grade-label reader that failed its plant check.
7. **Thakhek** (Domain, Methodology, Journal fit). The scale argument rules out a 37.5 km frame, but the labels may
   mark the standard cell line on an extended sheet rather than be a misprint; "the published frame is right" is not
   checked independently. Call it an anomaly with both readings. §8's "independent evidence revealed both errors"
   does not cover it.
8. **First-edition error differs between samples without comment** (Journal fit): 130-140 m in the harm sample
   against 190 m in Table 4. Explain: different frames (accepted sheets vs the 46 best-fitting) and different points.
9. **Two detector stories** (Perspective M4): §4/§5.1/§7 describe the old detector (9 of 15), §5.5 the new one.
10. **Coordinate convention** (Domain): described two ways in the main text and S1; the false-origin sheets the method
    relies on are not introduced in the main text. Datum terms (deflection, origin error, Clarke read as WGS 84) are
    added as separate causes when they belong to one datum model.
11. **Time accounting** (Perspective M3): Table 6 stops at 9 Dec; the sittings of 10-13 Dec are missing.

## Scope (consensus of Journal fit and Perspective)
Most of the automatic first-edition material belongs in the companion automation paper (`../../paper-automation/outline.md`).

## Roadmap, in order
- **Option A (recommended).** Take §5.5 "A blind test of the automatic first edition" and the abstract and
  conclusion sentences about it out of this paper, keeping one scoped sentence with the matched-shift result and a
  pointer to the companion paper. Fix the counts (C3), split the error table by kind and evidence (6), recast
  Thakhek (7), fix the convention text (10). Small, no new data.
- **Option B.** Keep §5.5 and fix items 1-5, 8, 9, 11 in place. More text, and the paper's argument gets longer.
- Either way, optional new evidence: a person's look at the six exchanged-half sheets and at Thakhek (about 10 crops).
