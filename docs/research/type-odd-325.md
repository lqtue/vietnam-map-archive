# 1st edition: type the frame values of the odd sheets (rule, 13 Dec, written before any fetch or typing; Tuệ: "1")

## What
23 sheets stop at the cell in run v0.9 because they have no usable catalogue cell: 21 odd whole sheets (Ya Li, Paksé,
Qui-Nhon, the islands...) and Phan-Thiet (W) and (E) (odd frame, off the lattice). Ron (W) prints no labels and is left out.
Their placement uses the run's frame (`rect`, taken from the live placement, which came from Claude's earlier reads of
the corner values). A person's blind typing of the printed values is the independent check of that frame.

## Crops and page
- All four corners of each sheet, cut with the cell step's boxes (top: `cell_325.BOX`, bottom: `km_bottom_325.BOX`),
  around corner finder v2's corners (the live corner where the finder declined). Tile host only, estimate 350 requests.
- Mixed with 8 filler crops from sheets the reader fixed. No names, no expected values on the page.
- Tuệ types the two values in the printed order ("n" no label, "u" unreadable).

## Rule
- Fillers: as `type-cells-325.md` (all fillers typed with two values must equal the reader's values).
- A corner **agrees** if its two typed values equal the frame's |x| and |y| at that corner (km, either order, within
  0.5 km); a false-origin reading (horizontal = 1000 + y, vertical = 700 + x) also counts.
- A sheet is **fixed by typing** if at least 2 corners are typed with two values, every typed corner agrees, and the
  typed corners cover both of the frame's across values or both of its up values (so the frame size is read, not assumed).
- Any typed corner that disagrees: **print contradicts the frame**, to a person.
- Fixed sheets then go through the same frame checks as every sheet. Recorded as "frame typed by a person".

## Result (13 Dec, scored once; `work/indochine-100k/km-type-odd-325/score.json`)
- Fillers: 8 of 8 equal to the reader's values. The set is used.
- 23 sheets: 21 fixed by typing, 1 contradicts, 1 not read.
  - Thakhek: both west corners typed 112.5 where the frame (from the live placement) says 127.5; the east corners agree.
    Two corners agreeing points at the live frame, not the typing: to a person, and a candidate live fix.
  - Vientiane Ban Keun: no label at any corner.
  - Phu-Gia prints its labels turned (up first); the either-order rule takes it.
- Run v0.10 (`runs/indochine-100k/2026-12-13-stage-1st-v10odd`): 188 placed (150 automatic, 20 cell typed, 18 frame
  typed), 30 to a person. Of the 21 typed-fixed, Quang Ngai stops at opposite sides and Phan-Thiet (W) and (E) at
  shape vs record (taller sheets). The 18 new sheets sit 13-145 m from live (Van Trinh 145 m, Ban-Poung 84 m).
