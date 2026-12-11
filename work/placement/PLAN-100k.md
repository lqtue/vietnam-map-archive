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
  within 50 m of the published position, (b) find all 7 misfiled 2nd-edition sheets by itself, (c) handle the 33 listed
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
