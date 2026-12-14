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

## Amendment 1 (14 Dec, after the first computation; stated, not hidden)

The first run gave two plant results that the rule's wording counts as failures: Keng Kabao (west edge, +5 km) and
Kompong Som (W) (west edge, +5 km) were "kept". Both sheets are refused by the rule as it stands (their hand west edge
is 4.9 and 4.7 km from the record), and the plant of +5 km moves the hand value onto the record's value. That is not a
wrong acceptance of a bad value; it is the record agreeing with the plant. A plant test only measures false
acceptance on sheets the rule keeps. So the plant bar is amended: **plants count on the sheets the rule keeps.** The
strict reading (all 19) is reported next to it and fails by those two plants. The amendment was made after seeing
the result; it changes no kept or refused sheet.

Second finding while writing the script: two sheets are both named "Phnom Penh (W)". My first version keyed the
catalogue rows and tick accepts by name and mixed them (a false veto and a 75 km step-0 maximum). It is keyed by sheet
id now; the numbers below are from that version only.

## Result (14 Dec 2026)

Code: `scripts/placement/handfree_561.py` (stage `handfree`, version `handfree-561-v1`), profile
`indochine-100k-2nd-handfree` (a copy of the 2nd-edition profile with the stage added and `trial` pointing at the new
file; the real 2nd-edition profile, `references.json` and the reference run `unify-b-2nd` are untouched). New files:
`work/indochine-100k/grid-trial-561-v2.json`, `handfree-check-561.json`, run
`work/placement/runs/indochine-100k/2026-12-14-handfree-2nd/`. `route_561.route` reads `profile["trial"]` (default as
before) and routes an otherwise unflagged sheet with `needs_person`; `reasons.py` knows `S16` (frame checks). All
upstream stages were cache hits; only `handfree` ran. No tiles, no network.

Before to after (reference `unify-b-2nd` to the new run): **placed 314 to 310, to a person 33 to 37.** The 4 new
routed sheets are the only change: every other placed sheet has the same points and `how`, every other routed sheet
the same reasons. Route-561 gate (a)-(e): pass (0 placed over 50 m, 7 of 7 misfiled routed, 0 blind sheets changed over
5 m); `vma-place verify` on the new run: ok; `verify --all`, 2nd edition: ok (reference reproduced).

Tests:
1. Step 0 pass: 310 list-free sheets, median edge gap record vs frame 0.168 km (p95 0.43, max 2.18; bar under 0.3).
2. False vetoes: 0 of 310 (ruler: 3 sheets answer in the series, none of the 19; ticks: none fire). The vetoes are
   vacuous on the 19; the decision rests on the catalogue record.
3. Planted errors: 912 plants (38 hand frames, the 19 placed and the 19 already routed, x 4 edges x 6 sizes; the rule text said the 19, the script ran all 38). None is kept on a
   sheet the rule keeps: **pass (amended bar)**. Strict bar (all 19 placed hand sheets): **fail by 2 plants**, Keng
   Kabao and Kompong Som (W), west edge +5 km, which land on the record's own value (see Amendment 1).
4. Nothing else changes: pass (above).

Per sheet (the 19 placed from a hand list; gap = largest of the four edge differences, km, H vs record):

| Sheet | Hand rule | Hand frame x0 x1 y0 y1 | Record | Gap | Outcome |
|---|---|---|---|---|---|
| Mu Gia (E) | scan size | 662.5 700 1050 1100 | 662.5 700.03 1049.99 1100.02 | 0.04 | kept |
| Mu Gia (W) | scan size | 625 662.5 1050 1100 | 624.97 662.6 1049.97 1100.06 | 0.10 | kept |
| Ron (W) | scan size | 700 737.5 1050 1100 | 700.05 737.59 1049.99 1100.02 | 0.09 | kept |
| Mahaxay (E) | scan size | 662.5 700 1000 1050 | 662.51 700.03 1000 1050.03 | 0.03 | kept |
| Mahaxay (W) | scan size | 625 662.5 1000 1050 | 624.95 662.59 999.95 1050.07 | 0.09 | kept |
| Plei Ku (W) | scan size | 925 962.5 650 700 | 924.77 962.76 649.79 700.25 | 0.26 | kept |
| Pak Hin Boun (E) | scan size | 587.5 625 1050 1100 | 587.41 625.13 1049.92 1100.1 | 0.13 | kept |
| Pak Hin Boun (W) | scan size | 550 587.5 1050 1100 | 549.85 587.69 1049.88 1100.12 | 0.19 | kept |
| Ban-Poung (E) | scan size | 512.5 550 1050 1100 | 512.32 550.23 1049.84 1100.18 | 0.23 | kept |
| Tang Phloch (W) | scan size | 475 512.5 400 450 | 474.78 512.6 399.81 450.21 | 0.22 | kept |
| Tang Phloch (E) | scan size | 512.5 550 400 450 | 512.31 550.07 399.85 450.19 | 0.19 | kept |
| Ron (E) | printed km | 737.5 790 1050 1100 | 737.52 790.14 1049.93 1100.08 | 0.14 | kept |
| Phnom Leach | printed km | 400 475 450 500 | 399.73 475.15 449.51 500.49 | 0.49 | kept (borderline) |
| Poste du Lac | printed km | 925 1000 450 500 | 924.78 1000.21 449.51 500.46 | 0.49 | kept (borderline) |
| Qui Nhon (E) | printed ticks | 1037.5 1085 600 650 | 1037.6 1085.28 599.51 650.43 | 0.49 | kept (borderline) |
| Tourakom (W) | printed km | 305 362.5 1150 1200 | 324.58 362.99 1149.7 1200.35 | 19.58 | **person** |
| Söng Cau (E) | printed km | 1037.5 1085 550 600 | 1038.68 1086.83 549.52 600.44 | 1.83 | **person** |
| Keng Kabao | printed km | 580 625 950 1000 | 584.89 625.11 949.92 1000.1 | 4.89 | **person** |
| Kompong Som (W) | printed km | 395 437.5 300 350 | 399.73 437.64 299.76 350.28 | 4.73 | **person** |

**15 sheets keep their placement, all on the catalogue record (no veto fired); 4 go to a person with "S16 frame
value from a hand list".** The kept 11 "scan size" sheets are the record's standard cell (every edge within 0.26 km)
where the corner finder had measured an odd size: the record and the list agree, the corners do not (the corner check,
S3, and the shape check, S11b, passed them). The kept "printed km" and "printed ticks" sheets are the wide sheets
(75, 52.6 and 47.7 km wide records): the record's wide width confirms the hand value. Three of them (Phnom Leach,
Poste du Lac, Qui Nhon (E)) pass by 0.01 km on the y edges, because the record's height for those sheets is 50.98
km against the hand 50: 0.49 against the 0.5 bar. If the bar were 0.4 km they would be routed too (12 kept, 7
routed). The three refused "printed km" sheets disagree by 1.8 to 19.6 km west-east; Tourakom (W) is a 57.5 km hand
width against a 38.4 km record.

## What this shows and what it does not

- No placed sheet of the 2nd edition now rests on a hand value unless the catalogue record gives the same value to
  0.5 km. The count of sheets whose *value* a machine source set: 15 of the 19 (all by one source, the catalogue
  record; the ruler, ticks, diagram and margin readers cannot confirm a frame edge).
- It is the same record that set the 14 "long frame" sheets and that the flagger's S11b checks against, so the
  record's own errors (16 in the holder report) are not caught here: a sheet whose record and hand value share the
  same wrong value would be kept.
- Ticks as a veto are coarse (0.1 degree = 11 km). They did not fire anywhere; they are a net for gross errors only.
- The kept sheets' points are the hand frame's points, which equal the record to 0.5 km: the placement is unchanged,
  the source of the value is now stated. A rebuild from the record's rectangle would shift points by up to 0.5 km and
  change sheets that pass the gate; not done.
- The two "Phnom Penh (W)" sheets share a name, and `routing.json`, `flag7` and the grid ruler are keyed by name, so
  the routed set has 347 entries for 348 sheets in the trial (one of the pair is not in the routing at all). Not
  changed here; it should be fixed by keying the run on the sheet id.
- `margin_cell3_561.py` and `flag_561.py` (the misfiling check and the flagger's scoring labels) still read
  `MOVED`, `CORNER_ERROR`, `PRINTED_X`, `SCAN_SIZE` from the text of `grid_trial_561.py`. The 7 `MOVED` sheets are
  routed anyway; the other lists feed the harm labels. A person's list is still an input to those checks.
- The join and relief warnings changed only through the removed sheets (join pairs 510 to 501, planted catch 261/301 to
  267/311).
- `verify --all` for the 1st edition fails right now: `route_325.py` has uncommitted edits from another session. Not
  related to this change.

## Folded into the reference (14 Dec, Claude after checking)
- The hand-list-free pipeline is now the 2nd edition's own profile; the test profile `indochine-100k-2nd-handfree` is removed.
- route-561 0.5.0 keys routing by sheet id (flag7 writes `per_sheet_id`; warnings look up by sheet). The two sheets titled
  "Phnom Penh (W)" are now both in the run and both placed: 311 placed + 37 to a person = 348. No other entry changed.
- 2b6b8fad ("Phnom Penh (W)", 625-662.5 km E, 350-400 km N) lies between Phnom Penh (E) (587.5-625) and Prey Veng (E)
  (662.5-700); the 1st-edition Prey-Veng (W) is its twin. It is Prey Veng (W) with a wrong catalogue title.
- References: 2nd `runs/indochine-100k/2026-12-14-ref-2nd`, 1st `runs/indochine-100k/2026-12-14-frame-own-1st`;
  `verify --all` passes both.
