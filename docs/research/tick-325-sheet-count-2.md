# Series 325: sheets placed after fetching every held-back crop (exploratory, 2026-12-02)

**Question → Answer → So what.**
- **Question.** The first count (`tick-325-sheet-count.md`) placed few sheets because we held few crops per sheet. If we hold every tick crop on every sheet, how many sheets does the reader place? Where do the rest stick?
- **Answer.** The candidate reader places 55 of 203 sheets (was 29); the gate-B reader 28 (was 15). The crop read rate did not change (67%). No placed crop is wrong where we hold a label (0 of 362), and no fault sheet is placed. Of the 54 sheets that pass longitude but fail latitude, 26 print **minutes only** on the second tick (`40'`, no grade), 9 print a full label the reader does not read, 10 have too few latitude crops, and 9 are something else (crop misses the label, label cut at the sheet edge, ambiguous read).
- **So what.** More crops placed 26 more sheets, as predicted, and the pool is now used up: gate C aside, we hold every crop the box finder gives. The next lever is the minutes-only label (up to 26 more sheets, if a read grade from a neighbouring tick may fill in the grade; that needs its own pre-registered test) and then the 9 full labels that go unread.

Not a gate: the reads are not blind and nothing was pre-registered. Gate C's 300 crops were never fetched, read or put in a set (asserted in code, see below). The classes in the table below were set by eye by one reader (Claude); no second reader checked them. No label file was changed.

## What was fetched (`scripts/indochine100k/fetch_325_rest.py`)

Pool as in `blind_sample_325c.py`: 917 crops (probe sheets, fault sheets, gate A and B spent). Of them 300 are gate C's draw, and 313 of the other 617 were already held (gate-A/B folders, the training half, the wide longitude refetch). That leaves **304 crops on 83 sheets**, about 53 MB (the brief expected about 600; the real remainder is smaller because the pool counts the 300 gate-C crops).

| Step | Count |
|---|---|
| Fetched, first pass | 299 (5 had one unreadable tile and were not saved) |
| Fetched after one re-run | 304 of 304, 0 failed |
| Host | `iiif.maparchive.vn` tiles via `iiif_tiles.fetch_crop_level0`, as `fetch_325c.py` |

**Gate-C check.** `fetch_325_rest.py` asserts that no fetched name is a gate-C name. `build_sheet2_325.py` asserts the same for every symlink of `tick-325-sheet2` and for the finished folder. Both assertions passed: 0 gate-C names in the set (1,257 crops). Nothing in `tick-325c/` was opened.

## Method

- Set `tick-325-sheet2` = the 953 crops of `tick-325-sheet` + the 304 new ones = **1,257 crops on 203 sheets** (`build_sheet2_325.py`; symlinks only).
- Reader: `tick_stack_join.py det` then `read`, unchanged (frozen for gate C).
- Count: `tick_sheet_count_325.py <dir> tick-325-sheet2`; rules unchanged (at least 2 different ticks read exactly, no off-target accept on that axis). The script now takes the set name as a second argument; run on `tick-325-sheet` it gives the first note's numbers again (29 and 15).

## Results

| Reader | Set | Crops read as expected | Sheets placed (of 203) | Placed, of those with ≥ 2 crops per axis | Wrong placed crops, where labelled | Fault sheets placed |
|---|---|---|---|---|---|---|
| Candidate | before (953 crops) | 644 / 953 (67.6%) | 29 | 29 of 96 | 0 / 362 | 0 of 9 |
| Candidate | **after (1,257)** | 842 / 1,257 (67.0%) | **55** | 55 of 157 | 0 / 362 | 0 of 9 |
| Gate-B reader | before | 487 / 953 | 15 | 15 of 96 | 0 / 283 | 0 of 9 |
| Gate-B reader | **after** | 632 / 1,257 | **28** | 28 of 157 | 0 / 283 | 0 of 9 |

The 304 new crops carry no label, so the "wrong where labelled" check covers the same 362 and 283 crops as before. It says nothing about the new reads.

Axis status of the 203 sheets (candidate, after): both axes pass 55; longitude only 54 (latitude stuck); latitude only 35; neither 59. (`tick_lat_stuck_325.py`.)

## Sheets stuck on latitude (candidate, longitude passes, latitude fails): 54

I made a montage of each sheet's latitude crops (with the reader's accepted values on it, `tick_lat_stuck_325.py`; the images are not committed, third-party scans) and looked at every one. Class by what blocks a second distinct latitude tick:

| Class | Sheets | What I saw |
|---|---|---|
| **(a) minutes only** | **26** | The second tick prints `40'`, `60'`, `80'` or `20'` with no grade. The other latitude tick on the sheet is often read already (one tick confirmed), so the sheet needs one more. |
| (b) full label printed, not read | 9 | `15ᴳ,80'`, `13ᴳ 80'`, `14ᴳ 80'` and the like are clear in the crop, the reader gives nothing. |
| (c) too few latitude crops | 10 | 0 crops: 5 sheets; 1 crop: 2; 2 crops that are the same tick: 3 (the pool holds no more). |
| (d) other | 9 | Crop misses the label (box lands on the line, not the text); label cut at the sheet's outer edge; a grade-only label (`25ᴳ,`) with the minutes outside the crop; one `60'` read as both `12.0` and `12.6` (refused by the conflict rule). |

Sheet ids (first 8 characters).
- **(a):** 14d25f66, 19d4396c, 1cc1b0aa, 2bb8c8a2, 3c89705e, 3d8d5d6c, 427427a1, 45d39f7a, 4891053d, 49d28930, 58bb9367, 5ba27947, 5cbd1eeb, 6bc2c66d, 74b3514d, 7e18a262, 85cce041, a5e4cf58, a73229cf, bd2fc4d2, c8af856b, c8d3e7fa, c92d6c6c, d51c7031, e31a3d7e, f6dad58d.
- **(b):** 03d09a78, 0823467d, 3a559e64, 40a63c9c, 711f723c, 84b6d9a2, 8fb1e1bf, f364df16, f9425582.
- **(c):** 53076632, 610c3bda, 737a720f, 9e1da627, d073eebe (0 crops); 43b6937f, 9b425ee7 (1); 4e7cac73, cbe53ed1, fb91658a (one tick twice).
- **(d):** 0f858548, 28e5d86f, 447742a8, 86b44aba, 910f8bed, 97cfe43a, b16b2c17, e60aef9c, efb843b4.

A pattern in (a): the grade is printed once, on one of the five ticks of a grade (`24ᴳ,20'` or `19ᴳ`), and the other ticks print minutes alone. Several sheets show it on both sides (`40'` left and right). Minutes alone fix the tick only if the grade comes from the neighbour. That is a different rule from the one now in use; this count did not test it.

Caveats. One reader, no second check. A sheet can sit in two classes (for example a minutes-only tick and an unread full label on the same sheet); I put it where the blocker for the second tick is. Sheets in (b) and (d) may also still fail latitude after a fix, as may (a) sheets whose other tick is not read.

## Off-target refusals

Same six sheets as in the first note, **no new ones**: 88 W Phu Diên, 85 W Xieng Khouang, 159 W Kralanh (known faults), and Ke-Bang (W), Pnom Koulen (E), Keng-Kabao (checked by eye in the first note). The 304 new crops added no off-target accept.

Two prints I noticed in the stuck-latitude montages and have **not** confirmed (the reader accepted nothing there, so they are not refusals):
- `a5e4cf58` (lat 13.0, both sides): the label looks like `15ᴳ,`, where 13.0 is expected.
- `2bb8c8a2` (lat 23.2, left): `25ᴳ,20` where 23.2 is expected; the right side of the same sheet reads 23.2.
At crop size a 3 and a 5 are close; each needs a look at the full sheet before it counts as a catalogue fault or a misprint.

## Files

`scripts/indochine100k/fetch_325_rest.py`, `build_sheet2_325.py`, `tick_sheet_count_325.py` (set name argument), `tick_lat_stuck_325.py`. Data (not committed): `work/indochine-100k/tick-325-rest/`, `tick-325-sheet2/` (reads, `placed-*.json`, `axis-*.json`) in the main checkout.
