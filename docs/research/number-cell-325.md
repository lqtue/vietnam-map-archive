# Number-to-cell witness for the 1st edition (rule, 14 Dec 2026, written before any number was computed)

**Why.** The scout showed the printed sheet number agrees with the catalogue's number even on misfiled sheets: the
catalogue's error is the outline it stores for the number. So test the outline against the numbering scheme itself.

**Assumption to be tested, not trusted:** within a row of the 1:100,000 lattice the numbers rise by 1 from west to east,
one whole sheet (75 km, two halves) per number. Rows break irregularly (coast, borders, `bis` sheets).

**Anchors.** Sheets whose catalogue cell the print already confirms (corner-value reader verdict `fixed`), with their
catalogue number (the printed number where read; the scout found 0 disagreements). The whole sheet N's west edge x and
north edge y come from those anchors (W half: its own cell; E half: its cell minus 37.5 km).

**Witness for sheet N (leave-one-out: N's own halves are never anchors for N).**
- Predictions: from anchor N-1: (x + 75, y); from anchor N+1: (x - 75, y). `bis` numbers get no prediction.
- **confirm** if at least one prediction exists, all predictions agree with each other and with the catalogue cell;
- **contradict** if at least one prediction exists, all predictions agree with each other, and they differ from the
  catalogue cell;
- **silent** if no prediction, or the predictions disagree with each other (a row break).

**Checks (all reported):**
1. False alarms: contradictions on the anchors themselves (leave-one-out). **Bar: 0.**
2. Known errors: verdicts on Kralanh (W)/(E), Pnom Koulen (E), Vang-Vieng (W)/(E), Xieng-Khouang (W),
   Xieng-Thouang (E), Oudong (E), Battambang (E), Kompong-Cham (W) (the 1st-edition entries of the holder report).
3. Planted errors: every anchor moved by one cell (8 directions) and by 75 km (one whole sheet, 4 directions);
   share contradicted, confirmed (must be 0), silent.
4. Odd sheets with a printed number (16): predicted whole-sheet cell from N-1/N+1, as a location hint for the twin.

**Use.** Diagnostic in this run. Wiring into the cell rule (as a contradict-only witness) needs check 1 at 0 and Tuệ's yes.

## Result (14 Dec, `scripts/placement/number_cell_325.py` -> `work/indochine-100k/number-cell-325.json`)
- 196 sheets with a catalogue cell; 157 anchors (print-confirmed).
- **Check 1 passes:** 0 contradictions on the 157 anchors (115 confirm, 42 silent).
- **Check 3:** planted moves on anchors: 1,380 of 1,884 contradicted (73%), **0 confirmed**, 504 silent.
- **Check 2, known errors:** contradicts Kralanh (W) and (E), but **for the wrong reason**: its prediction (x = 375 km)
  comes from a neighbouring number across a row end, 600 km away, not the true cell 75 km west. Silent on Pnom Koulen
  (E) (`bis`), Vang-Vieng, Xieng-Khouang/-Thouang; confirms Oudong (E) and Kompong-Cham (W).
- **Two false alarms outside the anchors:** Battambang (W) and (E) are contradicted (prediction 75 km east), but the
  twin confirms Battambang (W), its typed values agree with the catalogue once read from the false origin
  (type-cells-325.md), and the run places it 23-49 m from the published placement. The numbering skips a whole sheet
  there (Poulo-Gambir 166 is an odd coastal sheet).
- **Verdict: not safe as a contradiction witness** (the row assumption breaks at coasts and odd sheets, and the anchor
  check cannot see it). Not wired.
- **Check 4, odd sheets:** of 16 with a printed number, 13 get a single prediction. Its row (north edge) matches the
  typed frame on 13 of 13; the typed west edge lies inside the predicted whole sheet on 10 of 13 and one whole sheet
  further east on 3 (Tuy-Hoa, Cap Pak-Loung, Poulo-Gambir, all coastal). **Useful as a location hint:** row from the
  number, x within one whole sheet either side. Next: rerun the odd-frame twin search with this hint (new rule first).
