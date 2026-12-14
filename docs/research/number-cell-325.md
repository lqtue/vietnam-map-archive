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
