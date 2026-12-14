# Hand lists in the 2nd-edition run: rule (written 14 Dec 2026, before the computation)

## Question

`scripts/indochine100k/grid_trial_561.py` holds four lists made by hand during earlier work: `MOVED`, `CORNER_ERROR`,
`PRINTED_X`, `SCAN_SIZE` (and the one-off `Qui Nhon (E)` rule, "printed ticks"). In the reference run
`work/placement/runs/indochine-100k/unify-b-2nd` these decide the frame of some placed sheets. "The machine places
the series" must not rest on a person's list. Which placed sheets depend on a list, and does a machine source give
the same value?

Count at the start (from `grid-trial-561-refined.json` field `rule` against `routing.json` `placed`): 314 placed, 33
routed. Of the 314: 282 "standard cell" and 14 "long frame: side from the stored record" (catalogue + automatic
corners, no list); **11 "scan size: whole cell", 7 "printed kilometres", 1 "printed ticks" = 19 sheets from a hand
list**. Sheets the lists move or correct (`MOVED`, `CORNER_ERROR`; 6 + 9 + 4 scan-size sheets) are already routed to a
person and stay routed.

Disclosure: before writing this rule I had read the catalogue rows (`grid-cells-561.json`) and the tick accepts of
the 19 sheets, and I had seen that two of them (Söng Cau (E), Kompong Som (W)) will probably not agree. The tolerance
below comes from the ground-error argument, not from those rows.

## Rule

A sheet is **hand-list dependent** if it is placed and its trial `rule` is not "standard cell" and not "long frame:
side from the stored record". (Read from the trial's `rule` field; the lists are not imported.) The hand frame H is
its trial `frame_km` (x0, x1, y0, y1, km on the Bonne grid).

**Machine value M** = the catalogue record's rectangle. Centre = (`x_left` + 18.75 + `centre_off_km[0]`,
`y_bottom` + 25 + `centre_off_km[1]`), half sides = `width_km`/2, `height_km`/2 (`grid-cells-561.json`, rows).
Step 0, formula check on the 282 + 14 sheets that need no list: the median absolute edge difference between M and
the trial frame must be under 0.3 km, else M is not read right and the experiment stops.

**Keep** the placement only if **all four edges of H are within 0.5 km of M's edges** (source: catalogue record).
Why 0.5 km: a frame edge error maps one to one into ground error (1 km of edge = about 1 km at the sheet edge); the
placement bars are 50 m on sheets. 0.5 km is the loosest value that does not turn the record's own noise (width and
height differ from the lattice by up to 0.5 km on standard sheets) into a refusal of every sheet; it is a check on
the hand value, not on the final ground error.

**Vetoes** (a kept sheet is routed if either fires; they never rescue a sheet):
- Printed grid ruler (`grid-ruler-561.json`), where it measured `width_km` and `height_km`: veto if either differs
  from H's width or height by more than 0.5 km.
- Tick reader accepts (`tick-v3-all/accepts.json`, 0 wrong in 299 blind): each accepted label is a printed value in
  grades from Paris (x 0.9 + 2.3372 degrees E of Greenwich). Veto if an accepted longitude or latitude lies outside the
  frame's longitude or latitude range by more than 0.1 degree (about 11 km). This is a coarse witness (a tick names
  a value to 0.1 grade, the frame edge is not read from it); it can only catch a gross error.

Diagram reader and margin reader (`diagram-box-reads-561.json`, `margin-reads-561.json`) give a sheet's number, half
and neighbours, not a frame edge in km; they are not sources for this value and are not used. (They decide the cell,
which is the misfiling check's job.)

**Otherwise** the sheet goes to a person with the reason `S16 frame value from a hand list` (stage: frame checks).

Hand lists stay in the code only as a record; no stage reads them for a value in the new run. The kept sheets
carry the same points as before: H is confirmed, not replaced, so their placement is unchanged.

## Tests and pass / fail

1. **Step 0** (above): median edge difference under 0.3 km on the 296 list-free placed sheets. Fail = stop.
2. **False vetoes**: the two vetoes run on the 296 list-free placed sheets; they should fire on none. Any firing
   there means the veto is not trustworthy for the 19; the count is reported and, if over 5% (15 sheets), the veto is
   dropped and the result stated without it.
3. **Planted errors**: for each of the 19 hand frames, move one edge by -5, -2.5, -1, +1, +2.5, +5 km (19 x 4 x 6 =
   456 plants). The rule must refuse every plant. Fail = any plant kept: the rule is too loose and the run is not
   used.
4. **Nothing else changes**: the new run's routing equals the reference's, except for sheets whose hand-list
   dependence the rule refuses. Every other placed sheet keeps byte-identical points; every routed sheet keeps its
   reasons. The route-561 gate (a)-(e) is rerun on the new routing and must pass.
5. **Report** per sheet: kept (source, edge differences) or routed (which edge, how far, which veto).

The experiment passes if 1-4 hold. The number of sheets kept is a result, not a bar: any number from 0 to 19 is a
valid outcome.

## Not claimed

The catalogue record agreeing with a hand value to 0.5 km does not show the placement is right; it shows no list is
needed to choose the frame. The record's own errors (16 catalogue errors, holder report) are checked elsewhere, by
the flagger's S11b (shape vs record) and the cell checks. The misfiling check `margin_cell3_561.py` and the
flagger's labels (`flag_561.py`) still read `MOVED`, `CORNER_ERROR`, `PRINTED_X`, `SCAN_SIZE` from the source text; that
is a separate use and not changed here.
