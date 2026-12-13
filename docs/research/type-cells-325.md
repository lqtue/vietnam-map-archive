# 1st edition: type the corner values the reader leaves unread (rule, 13 Dec, written before any typing; Tuệ: "ok set up the typing page")

## What
Run v0.7 stops 27 half sheets (with a catalogue cell) at "cell not read". Their km labels are printed on the outer
corners (a W half: NW and SW; an E half: NE and SE). Tuệ types the two values at each outer corner, blind (no sheet
names, no expected values), mixed with 10 filler crops from sheets the reader fixed. Page: `scripts/indochine100k/km_type_325.py serve`,
set `work/indochine-100k/km-type-325/` (64 crops: 54 sample, 10 filler; local only).

## Rule for using a typed value
- Fillers first: the typed set is used only if every filler typed with two values equals the reader's values
  (absolute km). A filler mismatch sends that crop to a third look; the set waits until it is settled.
- A sheet is **fixed by typing** if, at every outer corner typed with two values, both equal the catalogue cell's
  expected values at that corner (absolute km), and at least one corner was typed with two values. Typing is per corner,
  so the 50 km mirror zone is settled by which row shows 50 and which 0 (or 100).
- A typed pair that differs from the catalogue at any corner: **print contradicts catalogue**, to a person and the holder list.
- 'n' (no label) or 'u' (unreadable) at both outer corners: stays "cell not read".
- Sheets fixed by typing then go through the same frame checks as every sheet; nothing else changes.
- Recorded as a person-in-the-loop placement ("cell typed by a person"), not as automatic.

## Result (13 Dec, scored once; `work/indochine-100k/km-type-325/score.json`)
- Fillers: 10 of 10 typed equal to the reader's values. The set is used.
- 27 sheets: 20 fixed by typing, 6 contradict the catalogue, 1 not read (Ron (W): no label at either outer corner).
- Contradictions: Kralanh (W) (300, catalogue 225) and Pnom Koulen (E) (150, catalogue 225), the known misfiles;
  Borikhane (W), Borikhane (E) and Battambang (W) print values from the false origin (e.g. "1200, 550" = up 200,
  across -150) and agree with the catalogue once converted, which this rule did not foresee (Battambang (W) is not in
  the profile's false-origin list); Viêt-Trì (W) SW typed 540 where 450 is expected and NW agrees: likely a typo,
  needs a third look. All six go to a person under this rule.
- Run v0.8 (`runs/indochine-100k/2026-12-13-stage-1st-v8typed`): 167 placed (17 with the cell typed by a person;
  Ban Sot (E), Cao-Bang (W), Kompong-Cham (W) are typed-fixed but stop at frame checks), 51 to a person. The 17 sit
  11-97 m from the live placement (right cells). No sheet lost its placement.

## Amendment after the result (13 Dec, Tuệ: "ok", after Claude's look at the six crops)
- Viêt-Trì (W) SW: the crop reads "75 K" and "450 K." (sideways); typed 540 was a slip. Claude's look replaces it.
- False-origin sheets print the labels turned: the vertical label is constant along an edge (across), the horizontal
  label changes by 50 km from corner to corner (up). Converted: up = horizontal - 1000, across = |vertical - 700|.
  Borikhane (W), Borikhane (E) and Battambang (W) then agree with the catalogue at every typed corner. Battambang (W)
  added to the profile's false-origin list (it held only Battambang (E)). Scorer: `scripts/indochine100k/km_type_score_325.py`.
- Result: 24 fixed by typing, 2 contradict (Kralanh (W), Pnom Koulen (E): real misfiles), 1 not read (Ron (W)).
- Run v0.9 (`runs/indochine-100k/2026-12-13-stage-1st-v9`): 170 placed (20 with the cell typed by a person), 48 to a
  person; new: Battambang (W), Borikhane (E), Borikhane (W), 23-49 m from live; Viêt-Trì (W) now stops only at the
  opposite-sides check (paper stretch). Gate (blind harm test): pass.
