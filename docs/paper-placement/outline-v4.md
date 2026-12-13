# Outline v4: the paper as automated georeferencing and measurement on two French map series (13 Dec 2026)

Tuệ, 13 Dec: "i want the paper to be about automated georef and measurement on two french map series."
The two series: the Carte de l'Indochine 1:100,000, 2nd edition (CartoMundi series 561, 348 sheets placed) and
1st edition (series 325, 218). Replaces the framing of drafts 1-9.4 ("What fit residuals miss"), where automation was
the method and the error findings were the result. The companion outline `../paper-automation/outline.md` merges in.

## Working titles
1. Automatic georeferencing of two French map series, measured: abstaining steps, routed exceptions and blind ground tests
2. Georeferencing two colonial map series by machine, and measuring the result
3. Count what the machine gets wrong: automated georeferencing of the Indochina 1:100,000 in two editions

## Claim (one sentence)
A georeferencing pipeline whose every step can abstain, whose accept rules are bounded by planted errors, and whose
output is tested blind on the ground places most sheets of two map series by machine; it sends a person a small,
measured share; and the external checks it needs also find what the residuals cannot (catalogue errors, a datum offset).

## Sections and evidence (grade: T = test fixed before data; D = development; P = person's look)
1. Introduction: automatic georeferencing is judged by its own fit; we judge it by wrong accepts and blind ground error.
2. Related work: MapEdge, Heitzler 2018, USGS/DARPA, Vaienti 2025, MapSeg graticule task; selective prediction,
   planted errors, accuracy standards (existing §2, plus `~/Work/knowledge/lit/icdar-map-field-2026-12-11.md`).
3. The two series: grid, editions, catalogue, datum, false origin (existing §3 + domain review item 10).
4. The pipeline (one figure per series, the steps-and-checks charts): corners -> frame checks -> cell (print vs
   catalogue) -> placement -> shared correction -> warnings; what each step reads, its abstain rule, its check.
5. Measurement design: planted errors, typed sets with fillers, blind ground tests with rules fixed first, the rule
   that no cut-off is chosen on the sheets it is scored on, development vs test labelled everywhere.
6. Results, 2nd edition (mostly T):
   - corners: refined detector 1 of 77 wrong (failed its 12 px bar by one corner); MapEdge comparison (T)
   - tick reader v3: 0 of 299 wrong, bound 1.0%, places 261 of 348 alone (T)
   - router: held-out 19 of 21 harm sheets, 3.7% false flags (nested CV, D+)
   - packaged run: 314 placed, 33 to a person (D)
   - offset: relief 127 of 131 (T); blind test 201 m (T); no-operator rerun: 14 of 348 moved > 50 m (T)
7. Results, 1st edition (mostly D, one T):
   - corner detector v2: as registered 26 of 382 wrong (FAIL); 7 after blind clicks under an amendment (D)
   - cell reader v11: 0 planted cells accepted (D); 150 of 218 placed by machine
   - typed values: 38 sheets, fillers 18 of 18, rule amended after the result (D); no ground test yet
   - blind harm test, 30 of 129 accepted sheets (T): 0 harmed; matched correction auto 146.5 m vs live 140.1 m
     (paired median -5.9 m); detector trained on live corners, 17 of 30 in its training or validation split
   - first blind test of the published placement: 190 m (T)
8. What the checks found: catalogue errors split by kind and evidence (cell errors, scan-file errors, false-origin
   labels, Thakhek anomaly with both readings); the ~500 m offset and its sourced share (existing §5.2, shortened).
9. Human time per task, to 13 Dec (Table 6 extended from the page timers).
10. Negative results: relief as cell witness, latitude labels, tight OCR re-read, MapEdge as second finder, join check.
11. Limitations: one person; 1st-edition development evidence; training on live corners; typed sheets untested;
    1:25k and Sénégal not yet run with frozen cut-offs.

## What must be done before the draft can claim it (gaps)
| Gap | Why | Cost |
|---|---|---|
| G1 Rescore the harm test with the matched correction as primary; report the 13 held-out detector-test sheets apart | round-5 critical 1-2 | local, minutes |
| G2 A fresh blind harm draw on sheets outside the detector's training and validation split | removes the circularity | ~15 min of Tuệ's clicks |
| G3 Blind ground draw on the 38 typed sheets | they have no ground test | ~15 min of Tuệ's clicks |
| G4 Table 6 to 13 Dec | time accounting | local |
| G5 A third series with frozen cut-offs (Tonkin 1:25k profile, or Sénégal) | any claim beyond these two | days; optional for this paper |

## What leaves the paper or shrinks
- The 1:25,000 section becomes a short transfer note (or moves to limitations / future work).
- The survey-record cause of the offset shrinks to one subsection of §8.
- The origin-pattern and frame-geometry analyses go to the supplement.
