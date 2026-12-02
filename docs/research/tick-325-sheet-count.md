# Series 325: sheets placed from the reads we hold (exploratory, 2026-12-02)

**Question → Answer → So what.**
- **Question.** The per-crop gates measure labels. A release places sheets. How many series-325 sheets would be placed today, and does a geometry check catch wrong ones?
- **Answer.** Few, because we hold few crops per sheet: the median is 3 latitude and 2 longitude. The candidate reader places 29 of the 96 sheets that hold at least 2 crops per axis, the gate-B reader 15. No placed crop is wrong where we have a label (0 of 362). The geometry check refused every known fault sheet that has crops, plus three new ones.
- **So what.** The limit on sheet coverage is the number of crops per sheet, not the reader. The next step is to fetch every tick crop on every sheet, then count again.

Not a gate: the reads are not blind and nothing was pre-registered. Gate C's 300 crops are left out, including the 144 that also sit in the training-half folder, so gate C stays unread.

## Method (`scripts/indochine100k/tick_sheet_count_325.py`)

**Crops:** 953 on 203 sheets, from gate A (300), its wide longitude refetch (123), gate B (300) and the training half (785). A file name found in several folders uses the newest box.

**Reader:** `tick_stack_join.py`, as frozen for gate C (box bar 4.0). The gate-B reader is approximated from the same run: full crop plus detector boxes, no joins, no bare-grade rule.

**Axis rule:**
- at least 2 different ticks must read exactly their expected value;
- no crop on that axis may accept any other value. Ticks on one sheet share one offset, so a misread or a shifted catalogue box breaks the line.

A sheet is placed when both axes pass.

## Results

| Reader | Crops read as expected | Sheets placed (of 203) | Placed, of the 96 with ≥ 2 crops per axis | Wrong placed crops, where labelled | Fault sheets placed |
|---|---|---|---|---|---|
| Candidate | 644 / 953 | 29 | 29 | 0 / 362 | 0 of 9 |
| Gate-B reader | 487 / 953 | 15 | 15 | 0 / 283 | 0 of 9 |

**Labels:** a label counts only for the image it was typed on. An earlier count matched gate-A labels to wider crops of the same name and showed 85 false "wrong"s.

## What the geometry check refused (candidate reader)

Every one of these reads was checked by eye, and every one is right: the print differs from the catalogue.

| Sheet | Print vs. expected | Known? |
|---|---|---|
| 88 W Phu Diên (`03cb6e47`) | −0.4 | yes: W/E swap |
| 85 W Xieng Khouang (`7f2e5c30`) | −0.4 on 2 crops | yes: W/E swap |
| 159 W Kralanh (`3f82b037`) | −0.8 | yes: off one sheet |
| **Ke-Bang (W)** (`9c974b0b`) | `115ᴳ,60'` where 115.2 was expected, on top and bottom: +0.4 | **new**: half a sheet, the swap pattern |
| **Pnom Koulen (E)** (`9308ff93`) | `113ᴳ,40'` where 112.6 was expected: +0.8 | **new**: the Kralanh pattern |
| Keng-Kabao (`7fe5e2ef`) | `18ᴳ,60'` where 18.8 was expected: −0.2, one crop | new; may be the crop's position, not the catalogue |

## Why so few sheets

At about 68% of crops read, an axis with 2 crops passes only when both are read (about 46%). With both axes, that's about 21%. With 6 crops per axis, the same reader would pass an axis about 98% of the time. **More crops per sheet is the lever.**

The gate-C draw left 617 pool crops undrawn. They can be fetched (free, from tiles.maparchive.vn) without touching gate C's 300.
