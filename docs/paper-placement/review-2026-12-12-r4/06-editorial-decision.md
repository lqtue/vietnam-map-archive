# Editorial decision, round 4 (draft 9.2, 12 Dec 2026)

**Decision: major revision.** All five seats: major revision. No seat asks to drop the core result (blind tests on random
sheets under rules fixed first; the SGI 1931 record that the survey kept a known origin error). One CRITICAL finding,
confirmed by the editor with a rerun. The devil's advocate says nothing blocks a preprint once the overclaims are fixed;
with C1 confirmed, the abstract must change before any posting.

Seats: 01 EIC (journal fit), 02 methodology, 03 domain, 04 perspective, 05 devil's advocate. Five fresh subagents, same
model family, role separation only.

## CRITICAL

**C1. The deflection of the vertical is taken at the wrong station (03 W1; confirmed).**
The survey's longitude was carried from Haiphong (fixed 1874), and the 1928 correction came from the Phù Liễn
observatory near Haiphong (draft §3 "The survey's own account"; `docs/research/osm-check-561.md` l. 336-347). The
deflection that enters the longitude is therefore the one where the longitude was observed, not at the Mirador in Hanoi.
Editor's rerun (EGM2008, same method, `scripts/indochine100k/deflection_phulien.py`, station 20.8058 N, 106.6300 E from
OSM): astronomic minus geodetic longitude **-8.9"** (steps 0.02-0.1 deg: -8.89 to -9.00"), against -4.2" at the
Mirador. Records plus this term give **about 20.1-21.6"**, against the measured 17.65-17.7": **114-122%**, outside the
14-20" range set in advance. The abstract's "87-96%" cannot stand.
- Required: drop the 87-96% from the abstract, contribution 2 and §8. Report the records' 64-72% as the result. Report
  the deflection as an unresolved term whose size depends on the station (about 4" at the Mirador, 9" at Phù Liễn,
  model resolution about 9 km) and which, at the station that matters, would overshoot.
- Also (03): the Mirador deflection belongs in the latitude (observed there in 1902) and predicts ~75 m north against
  27-43 m measured; say so where the north offset is discussed.

## MAJOR (raised by two or more seats unless marked)

**M1. New automation material reads development as validation (01, 02, 04, 05).**
- §5.1 "97% of 1,308 plants" is run 6, tuned to catch one sheet. The frozen run-4 test (rule first) scored 95.4%, and
  its false flags (10.7%) failed their own bar. Neither is in the draft.
- §6 "tested in the same way" is wrong for the frame checks: on the 1:25k all 16 frames were bad (no false-flag rate;
  10 of the 16 catches are the detector abstaining, so only 6 are informative); on L7014 none were bad (no catch rate).
  S11b took its scale from the test sheets themselves.
- EIC: most of this belongs in a follow-up paper. **Editor: agree.** Keep at most a short, labelled statement; move the
  rest out.

**M2. §5.5 "the repair of rare large errors" is not measured (01, 02, 04, 05).**
The blind comparison could not differ: its rule predicted "Pha Bo (E) only". None of the 14 moved sheets was drawn
(chance of none: 0.33; for the three ~1 km sheets 0.70). The first-edition 142 vs 146 m changes both corners and offset
on 9 selected sheets the detector may have been tuned on. Reword to what was measured (the two versions differ by more
than 50 m on 14 sheets), or measure: about 20 minutes of blind ground points on the 14 sheets (needs Tuệ).

**M3. Reproducibility of the new numbers (01).**
`plant-test6-561.json` and `automatic-rerun-561.json` are git-ignored; `work/benchmark/flag-l7014.json` is untracked;
`automatic-rerun-561.md` postdates commit 3cb0d704, which §9 cites. Fix with the deposit and an updated §9 commit.

**M4. "Fixed in advance" covers two kinds of evidence (02).**
The blind tests were prospective. Other rules (origin pattern, automation tests) were committed seconds before results
computed on data already in hand. The pass marks were set after a non-blind 223 m. Say which is which.

**M5. The failed repeatability test is not marked as failed in Table 4 or the abstract (02, 05).**
At 16% mismatched points, about 2 of 27 sheets could land over 600 m from mismatches alone.

**M6. User-facing bounds overreach (04, 05).**
"A new first-edition sheet below 311 m with 86%" covers only the 46 best-fitting of 219 sheets, and only scorable
sheets; same for the 1,380 m / 89% second-edition statement.

**M7. The 1:25,000 test is billed too strongly (01, 03, 05).**
B is A moved 480 m; the series shares the network, the Paris longitude and Clarke-as-WGS 84, so it cannot separate
causes. Lead with the fitted offset (505 m E, 16 m S against 480 predicted) with an interval.

**M8. Length (01).** About 8,600 words of main text and a 328-word abstract; Limitations is longer than the Discussion.
Target about 7,000. 01-eic.md l. 94 gives an ordered cut list.

**M9. Survey history gaps (03).**
The Survey of India says the network was never adjusted (misclosures 30" in azimuth, 1/6,000 in scale), which fits the
unexplained rotation and scale terms. Indian 1954/1960 (NIMA TR8350.2) needs a mention, so "no published
transformation" must narrow. An independent check is available: the origin's published coordinates against the modern
Flag Tower (03's rough figure 16.6" east, 1.4" north; depends on the Mirador being the Flag Tower, unverified).

**M10. Title partly holds (05).** Printed coordinates are the map's own evidence; the offset was first seen in ground
clicks; blind tests also found things and relief matching also measured. Consider a title about what fit residuals miss.

## MINOR
- §6 "about 240 sheets": finite population of 310 gives about 135-140 (hypergeometric; 02). Check and fix.
- One- and two-sided bounds mixed without saying so (02).
- Correction applied as constant metres; an origin longitude error is a constant angle (about ±18 m across the series; 03).
- §5.1 counts first-edition catalogue errors inconsistently with Table 3 (01).
- The assembly diagram and ticks are independent of the catalogue but not of each other; diagrams can be out of date (03).
- North-offset sign convention unclear (03).
- Survey of India may relay French data rather than being a second account (03).
- Perspective's suggested citations (Chow 1970, El-Yaniv & Wiener 2010, Madras et al. 2018, Mozannar & Sontag 2020,
  Bansal et al. 2021, Parasuraman & Manzey 2010, Wolfe et al. 2005, Oleson et al. 2011) were given from memory: verify
  each before use.
- A risk-coverage table (no operator / automatic + routing / full operator) and one pooled table of all plants (04).

## Against round 3
- Round-3 CRITICAL "origin-pattern models reported selectively": fixed (all models reported; no seat raises it).
- Round-3 CRITICAL "title credits blind tests": still raised (M10), now as MAJOR.
- New this round: C1 (deflection station), M1-M3 (the material added in 9.2), M9 (survey history).

## Roadmap (editor's order)
1. **C1:** abstract, contribution 2, §5.2, §7, §8 reworded; ledger row with the Phù Liễn rerun. (Local.)
2. **M1, M2:** cut the 9.2 automation material to a short labelled paragraph, or remove it; reword §5.5. (Local; the
   20-minute blind check on the 14 sheets needs Tuệ.)
3. **M4-M7, minor fixes:** wording and one hypergeometric recomputation. (Local.)
4. **M8:** cut to about 7,000 words by 01's list. (Local.)
5. **M9:** Survey of India non-adjustment and Indian 1960: needs the page images and TR8350.2; the Flag Tower check needs
   a sourced position of the Mirador. (Partly needs sources Tuệ holds.)
6. **M3:** deposit and §9 commit (needs Tuệ's yes to push).
