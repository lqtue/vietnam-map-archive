# One cell rule for both 1:100,000 editions, with the twin as a witness (rule)

Written 13 Dec 2026, before any number below was computed (Tuệ: "focus on the two 1:100k first").

## Why

Today the two editions decide a sheet's cell by different rules. The 2nd edition keeps the catalogue cell unless a
witness contradicts it; the 1st edition needs its own print to confirm the cell, so 50 sheets went to a typing page.
The twin check (`twin-check-325.md`) gives the 1st edition a witness that can contradict: the placed 2nd-edition sheet
on the same ground. The same witness works the other way: a placed 1st-edition sheet can witness a 2nd-edition sheet.

## The rule (one for both editions)

For each sheet, the witnesses are: its own print (1st: corner-value reader v11; 2nd: tick reader, margin number,
diagram, as in flagger run 7) and its twin (the other edition's mosaic, twin check with delta 0).

1. **Catalogue cell stands** if at least one witness confirms it and none contradicts it.
2. **Another cell** is used only if the print and the twin both point to the same cell and it is not the catalogue's;
   the sheet is placed there and listed for the holder report as a catalogue error.
3. **Otherwise the sheet goes to a person** (as now: typing page on the 1st edition, the person's lane on the 2nd).

A twin "confirms" a cell when it beats all 8 neighbours (margin >= 0); it "points to" the cell that wins; it
"contradicts" when another cell wins. A twin with no answer (sea, too little overlap, no placed twin) is silent.

## Steps

1. **1st edition (data on disk):** apply the rule to all 218 sheets using reader v11's verdicts and the twin fits
   already made (`twin-check-325.json`; candidate cells are the run's cell and its 8 neighbours, so a catalogue cell
   one step away is covered; a catalogue cell further away counts as twin silent).
2. **2nd edition:** fit the reverse twin check (each 2nd-edition sheet against the mosaic of 1st-edition sheets placed
   automatically or from typed values and confirmed), same code and settings, delta 0.
3. **Planted catalogue errors, both editions:** move each sheet's catalogue cell to each of its 8 neighbours; count
   sheets the rule would place at a planted cell (rule 1 or 2).

## Bars

- **Safety:** 0 sheets placed at a planted cell, on each edition.
- **Known errors:** every known catalogue error (16) either goes to a person or is placed at the cell the live site
  already has (where a person put it).
- **Report:** sheets placed without a person, per edition, against today's runs (1st: 150 automatic + 38 typed;
  2nd: 314); sheets whose outcome changes, listed.

## Evidence grade

All 1st-edition sheets and the 2nd edition's routed sheets have been looked at before, so this is development evidence.
The fresh test of the corpus rule is the next series with two overlapping editions or styles.

## Results

### Step 1, 1st edition (13 Dec; `work/indochine-100k/cell-rule-corpus-325.json`)

Implementation note: the first computation counted a twin as confirming whenever its cell scored highest among the
scored candidates; on 13 sheets the true cell had no score (its twin is routed or misfiled, or there is no twin), so a
neighbour "won" by default and 13 of 1,568 planted cells were placed. The rule says a confirming cell beats **every**
neighbour, so every neighbour inside the 3 x 3 grid must be scored. Applied literally (a correction made after seeing
that number):

| | Sheets |
|---|---|
| Catalogue cell kept, and right | 161 |
| To a person, catalogue right | 26 |
| To a person, catalogue wrong (all 9 known errors) | 9 |
| Placed at a wrong catalogue cell | **0** |
| Planted catalogue cells placed | **0 of 1,568** (1,118 twin silent, 450 contradicted) |

Change against run v0.10: 11 sheets would get their cell without a person, but 7 of them still stop at the frame
checks (stretched paper, odd sizes), which the cell rule does not touch. **Net: 4 sheets no longer need typing**
(Plaine des Jarres (W) and (E), Borikhane (W) and (E)). Rule 2 (print and twin agree on another cell) cannot run on the
1st edition: reader v11 says only that the print disagrees with the catalogue, not which cell it shows.

### Steps 2 and 3, 2nd edition (13 Dec; `work/indochine-100k/cell-rule-corpus-561.json`)

Reverse twin fit: 347 2nd-edition sheets against the mosaic of placed 1st-edition sheets (`twin_check_561.py`).
Print witness on the 2nd edition: S7 or S12 = contradicts; printed ticks accepted on both axes = confirms; else silent.
Frame checks (S3, S6, S10, S11b) still stop a sheet, as today.

| | Sheets |
|---|---|
| Cell kept by the rule, catalogue right | 316 |
| To a person, catalogue right | 23 |
| To a person, catalogue wrong (all 7 known misfiles) | 7 |
| Placed at a wrong catalogue cell | **0** (Luân Châu and Tourakom (W) show a 1-cell offset only because their printed frames are wider than the cell) |
| Planted catalogue cells placed | **0 of 2,784** (2,468 twin silent, 316 contradicted) |

- The twin is mostly silent on the 2nd edition: it confirms 12 sheets and contradicts none. The 1st-edition mosaic has
  gaps (only placed sheets, odd frames), so few cells have all neighbours scored.
- Against run v5: **302 placed automatically, against 314; 0 gained, 12 lost.** The 12 have neither accepted ticks on
  both axes nor a twin confirm; today they pass because nothing contradicts them.

### Verdict

Safe on both editions (0 wrong, 0 of 4,352 planted cells), but **one rule for both is not free**: +4 sheets on the 1st
edition, −12 on the 2nd. The twin works best as an added witness inside each edition's own rule: on the 1st edition it
confirms cells the print cannot read (4 sheets off the typing page); on the 2nd edition it adds little. Not wired in yet.

### Wired into the 1st edition (13 Dec, Tuệ: "1"; run v0.11, `runs/indochine-100k/2026-12-13-stage-1st-v11twin`)

`route_325` 0.3.0: where reader v11 declines, a twin confirm (beats every neighbour) gives the cell; a twin contradict
sends the sheet to a person. The 2nd edition keeps its own rule. Plant check as in step 1 (0 of 1,568).
Result: 188 placed, 30 to a person (unchanged); 4 sheets now get their cell from the twin instead of typing
(Plaine des Jarres (W) 39 m and (E) 40 m, Borikhane (W) 23 m and (E) 49 m from live). Placed without a person's typing:
154 (150 automatic + 4 twin). Gate passes; `verify --all` passes both editions; v0.11 is the reference.

### The score floor on the 2nd edition (14 Dec, diagnostic only; not wired)
Same rule as the 1st edition's amendment (`twin-check-325.md`), floor from the 2nd edition's own placed sheets:
F = 0.1533 (highest wrong-cell score 0.148 on 139 sheets, 639 wrong cells); 7 of 139 true cells score under it (the
1st-edition mosaic is patchier). Run `2026-12-14-ref-2nd`: of 310 placed sheets the twin confirms 73 and contradicts 0;
of the 37 sent to a person it confirms 10 and contradicts 0. The four misfiles with S7 (Banteai Srei (W), Khong (W),
Kralanh (W), Ya Li (E)) are silent, not confirmed. Six of the 10 confirmed routed sheets stop only on S12 (ticks vs
catalogue): Muong Phalane (E), Tuyên-Quang (W) and (E), Luc-An-Chau (E), Dong-Hoi (E), Thanh-Ba (W). Whether the twin may
clear an S12-only stop needs a test against the router's known harm sheets first.
