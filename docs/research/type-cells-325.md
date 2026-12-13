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
