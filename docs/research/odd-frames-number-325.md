# Odd 1st-edition frames from the sheet number and the twin (rule, 14 Dec 2026, written before any run)

**Question.** The name-plus-twin search (`odd-frames-twin-325.md`) was safe but answered 2 of 12: most odd sheets had
no usable name. Does the printed sheet number give a better starting point?

**Scope and truth.** The same 12 odd sheets with a standard 37.5 x 50 km cell; truth is the typed frame.

**Prior (the only change).** The number witness's prediction for the sheet's whole-sheet cell (`number-cell-325.json`,
`odd_hints`, west edge x, north edge y): its two half cells (x, y) and (x + 37.5, y), for every prediction, **plus** the
name prior of the earlier rule. Candidates, score, floor F = 0.0788 and decision are unchanged: lattice cells within 2 in
x and 1 in y of a prior corner; answer the best if its score is at least F, beats every other scored candidate and at
least 5 others are scored. No prior: silent. The typed values and the live placement are not read by the search.

**Pass:** 0 wrong and at least 6 of 12 right. **Kill:** any wrong answer. Unchanged from the earlier rule. Every other
scored candidate is a plant; report the count, and for each silent sheet whether the true cell had a score at all.

**Read it as development.** The number hint was chosen after seeing that its row matched the typed frame on 13 of 13
odd sheets (`number-cell-325.md`), so this is not a fresh test.

**Use.** Diagnostic. Wiring it into the 1st edition's run needs a pass and Tuệ's yes.

## Result (14 Dec, scored once; `work/indochine-100k/odd-frames-number-325.json`)
- **2 answers, both right** (Ban-Poung, Van Trinh: the same two as before), **0 wrong**, 68 wrong candidates scored and
  rejected. **FAIL on coverage (2 of 12, bar 6). Not wired.**
- **All 10 silent sheets have no score at the true cell**, so no starting point can help: the twin has nothing to compare.
  Checked after the result against the 2nd-edition frames:
  - 6 have no 2nd-edition sheet over half of the true cell (0 to 40%): Cua-Sot, Hon-Gio, Tuy-Hoa, Cap Pak-Loung,
    Poulo-Gambir, Hon-Vat (coast, capes, islands).
  - 4 have one that is itself waiting for a person: Savannakhet, Ha-Lang (W), Keng Kabao, Quan-Ba (E) (over Ma-Li-Po).
- **So** the twin can place at most 6 of the 12 odd sheets, and only after those 4 2nd-edition sheets are placed. The
  "gazetteer as next prior" idea in `odd-frames-twin-325.md` is closed: the limit is coverage, not the prior.
