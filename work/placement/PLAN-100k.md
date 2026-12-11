# Packaging the automatic chain for the two 1:100k editions (plan, 11 Dec 2026)

Tuệ, 11 Dec: package the automation and make sure it works on the two 1:100k series first. Contract: `DESIGN.md`;
components and bars: `COMPONENTS.md`.

## What "automatic" means today, and what is still hand-made
The 2nd-edition placement that matched the published one (`automatic-rerun-561.md`) is automatic in its corners and
its shift, but its **cells and frame sizes** rest on lists written by hand in `grid_trial_561.py`: `MOVED` (7 misfiled
sheets), `SCAN_SIZE` (15 odd scans), `CORNER_ERROR` (9), `PRINTED_X` (9), and one sheet by name. The readings behind them
came from the print, but a person and a model decided each entry. The 1st edition needs a person for 55% of its corners
and a paid model for its printed kilometres.

## The design for the package
A sheet is placed from **its corners and the values printed at them**; the catalogue is only checked, never trusted.
1. **Corners** (`corners`): the frozen finder for the frame type; a corner may be declined.
2. **Cell by hypothesis test** (`cell`): candidate cells = the catalogue cell and every cell within two steps. For each
   candidate, the local reader (v3, which scores an *expected* label against all legal alternatives) is asked whether
   the printed ticks agree. Accept the one candidate the ticks support; decline if none or more than one. A candidate
   other than the catalogue's is a catalogue fault, flagged and applied by the rule, not by hand.
3. **Frame extent** (`extent`): odd-size frames from the printed values at both ends of each side, not from a list.
4. **Shift** (`shift`): relief match, pooled per edition, with its acceptance test.
5. **Annotation** (`annotate`): 9 points, thin-plate spline, as published.
6. **Gates and record**: each stage writes its outputs, its declines and its gate verdict into the run record;
   `verify` reruns every number.

## How we know it works (fixed now)
- 2nd edition: the package, run from cached inputs, must (a) place at least the 334 sheets the automatic rerun placed
  within 50 m of the published position, (b) find all 7 misfiled 2nd-edition sheets by itself, (c) handle the 31 listed
  odd sheets without the lists, or decline them, and (d) give the same blind score (201 m) within 5 m.
- 1st edition: report coverage (sheets placed with no person) and the blind score on the sheets it places; the target
  is coverage, since accuracy already matches the person's where the finder answers.
- Every decline is listed with its reason; nothing goes live.

## Steps
1. Cell by hypothesis test on the 2nd edition, from the stored reads where they exist: compare with the hand lists on
   all 348 sheets (agree / decline / disagree). This is the step that replaces the hand lists.
2. Frame extent from printed values; same comparison.
3. Wire corners, cell, extent, shift, annotate into `vma_place` stages with a run record; check (a)-(d).
4. 1st edition: same stages with its finder and a local km/grade reader; report coverage; then the 2-corner fallback.

## Amendment (Tuệ, 11 Dec): odd sheets stay with a person; the machine must flag them
"Human still needed to work on odd maps. What automation needs is to correctly flag these maps without compromising
automated capability and correctness." So the package does not try to place odd sheets. It places the standard ones and
**flags** the rest for a person. The central component is the flagger. Written before any flag is computed.

**Signals** (all automatic, from cached outputs): frame size off the standard 37.5 x 50 km by more than 2.5%; frame not
a clean four-sided shape; corner finder declines a corner; printed ticks support a cell other than the catalogue's, or
no cell; tick edges disagree with the corners; relief match rejects or is missing. A sheet is flagged if any signal fires.

**Labels, 2nd edition ("needed a person")**: the union of the hand lists in `grid_trial_561.py` (MOVED, SCAN_SIZE,
CORNER_ERROR, PRINTED_X, Qui Nhon (E)) and the 14 sheets whose hand corners moved the placement by more than 50 m
(`automatic-rerun-561.md`). These labels were made on the same sheets the signals were tuned on, so the 2nd edition is
the **development** set.

**Bars** (each reported with its count and exact 95% bound):
1. **Catches**: every labelled sheet is flagged (0 missed).
2. **Capability**: at most 10% of unlabelled sheets are flagged.
3. **Correctness**: every unflagged sheet lies within 50 m of its published (person-checked) placement.

**Test**: freeze the flagger, then run it once on the 1st edition, where "needed a person" = sheets whose corners a
person fixed in `corner-audit-325`, sheets the finder declined, and misfiled sheets. Same three bars. A miss on bar 1 is
the worst outcome: a wrong sheet published without a person seeing it.

### Amendment 2 (11 Dec, before any flag is computed): signals that leak the person's work are dropped
- **Tick reader accepts** (`tick-v3-all`): the expected tick values were taken from the live placement, which already
  carries the person's fixes (e.g. moved cells), so they cannot flag a misfiled sheet. Dropped from this run.
- **Tick edges** (`tick-edges-561.json`): measured against the stored, person-checked corners. Dropped.
- **Relief**: fitted on 131 hilly sheets only; "missing" cannot be a flag (217 flat sheets would all be flagged). Used:
  relief fitted and (not accepted, or own shift more than 250 m from the pooled +514 / -27 m).
- So this run has **no misfiling signal**. A machine misfiling check (printed values vs catalogue, cell hypothesis test)
  is a separate component; until it exists, bar 1 is expected to miss misfiled sheets that look standard, and this is
  reported, not hidden.
- Signals used: S1 frame width or height (refined corners) off the median by > 2.5%; S2 skew |NW+SE-NE-SW| > 12 px;
  S3 any corner declined by the finder; S5 relief as above.
