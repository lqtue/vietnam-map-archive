# Odd 1st-edition frames placed by name and twin (rule, 14 Dec 2026, written before any run)

**Question.** 18 odd 1st-edition sheets have no catalogue cell, so their frames come from values Tuệ typed. Can the
machine find the frame instead: take the 2nd-edition sheet of the same name as a rough location, try the lattice cells
around it, and let the twin (the 1st-edition sheet against the mosaic of placed 2nd-edition sheets) pick one?

**Scope.** The 12 odd sheets whose typed frame is a standard 37.5 x 50 km cell on the lattice. The 6 with other sizes
(54, 41, 55, 45, 75 km wide) stay with typing.

**Prior.** Names normalised (accents, spaces, hyphens, case, "(W)/(E)" dropped). Every placed 2nd-edition sheet whose
name equals the 1st-edition name, or contains it, gives its frame's NW corner. Candidates: lattice cells (37.5 km in x,
50 km in y) whose NW lies within 2 cells in x and 1 cell in y of any such corner. No name match: silent.

**Score.** The twin score of `twin_check_325.py` (same features, same 4-pixel search, same mosaic), with the sheet's own
pixel corners and each candidate cell as its frame. The live placement and the typed values are not read.

**Decision.** Answer the best candidate if its score is at least F = 0.0788 (the floor fixed in `twin-check-325.md`),
it beats every other scored candidate, and at least 5 other candidates are scored. Otherwise silent.

**Truth.** The typed frame (fillers 8 of 8 in that sitting). **Pass:** 0 wrong answers and at least 6 of 12 right.
**Kill:** any wrong answer. Each wrong candidate the rule rejects is a plant; report how many were scored.

## Result (14 Dec, scored once; `work/indochine-100k/odd-frames-twin-325.json`)
- **2 answers, both right:** Ban-Poung (cell -5,2) and Van Trinh (4,0) equal the typed frames; scores 0.243 and 0.582,
  each against 7 other scored cells. **0 wrong.**
- **10 silent, all for want of a name match.** Seven have no 2nd-edition sheet of that name (Cua-Sot, Hon-Gio, Tuy-Hoa,
  Cap Pak-Loung, Poulo-Gambir, Hon-Vat, Ma-Li-Po: islands, capes and a border sheet). Three match only 2nd-edition
  sheets that are themselves sent to a person (Savannakhet, Ha-Lang (W), Keng Kabao), which the rule excluded.
- **Verdict: FAIL on coverage (2 of 12, bar 6), safe (0 wrong).** Not wired in. Using routed 2nd-edition sheets as hints
  would be a change after the result and could reach at most 5 of 12; a place-name gazetteer would be the next prior.
