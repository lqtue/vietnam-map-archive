# 1st edition (series 325): blind typing check of the model-read corner km (rule, written before the draw)

Committed before the sample is drawn and before any crop is cut. Nothing below changes after this commit, except the
"Draw record" at the end, which is added after the draw and holds only counts and hashes.

**Question.** A model (Claude) read the printed kilometre values at the frame corners of 152 first-edition sheets, and
the placement of those sheets stands on them. How often is the value the model accepted different from what a person
reads blind on the same crop? (Review points W3 and the devil's advocate on `docs/paper-placement/draft.md` §5 / §7:
"the model that read the kilometre values has no measured error rate of its own".)

## What was read, and what exactly is tested

The model did **not** read blind. `printkm_325.py sheets` drew each sheet's *expected* km on its contact-sheet row, and
the model answered "agree" or "disagree" (`work/indochine-100k/offgrid-325/printkm/readings.json`: 139 agree, 1 disagree,
Kralanh (W), which prints 300K / 350K and was moved to its printed cell). The 12 name-check sheets were read by the same
model from the corner crops (`offgrid-325/names/labels.json`). So the value tested is **the km the model accepted**,
which is the km of the sheet's final cell (`offgrid-325/placed-cells.json`). A model that rewrote the print toward the
expected value would be caught here, because the person never sees that value.

## Population

One unit = one sheet = the one corner crop that prints the km (top right on E sheets, top left on W and whole sheets;
the crop is the 400 x 130-140 half-pixel window around the clicked frame corner that the model's contact sheet used).
A corner prints two numbers (one written across, one up the side), so a unit holds two printed values.

Counted from the files (`km_read_blind_325.py count`): **152 sheets** (304 printed numbers):

| Part | Sheets |
|---|---|
| On-grid live, corner crops from the 7 Dec printed-km check | 96 |
| Moved onto the printed cell (check 1 to 3 of the same run) | 44 |
| Name-check sheets, cell set from the printed corner km | 12 |
| **Total** (80 read at top left, 72 at top right) | **152** |

Expected value per unit: x = |left| km at a top-left crop, |right| km at a top-right crop; y = |top| km, from the
final cell. Three sheets print on the 700 W / 1000 S false origin (Borikhane (W), Borikhane (E), Battambang (E)): their
printed number is the Bonne km + 700 (x) and + 1000 (y), as on sheet 22 W (checked on the crops; those three also print
the two numbers the other way round, across = y).

**Not in the population (said plainly).** 17 more sheets were also placed from model-read corner km, with every
corner read and then clicked: the 7 odd frames, the 9 placed in the "last 12" run and sheet 22 W. They are not drawn.
The 48 graticule sheets whose cell was only *checked* against the print (48 of 48) are not drawn either: their cell
comes from grade lines, not from the read. The result therefore covers the 152 whose cell stands on the read alone.

## Sample, seed, plants

- **Sample:** 40 sheets, simple random without replacement from the 152, `random.Random(20261209).sample` over the
  list sorted by sheet id (`km_read_blind_325.py draw`).
- **Plants: 4 more crops** drawn at random (`Random(20261210)`) from the 112 sheets not in the sample. In each, one
  printed number is **replaced by a number cut from the crop of another sheet** (same typeface, same print, a
  different value), so the crop now shows a value that no model read and no lattice expects. The new pair is the truth
  for that crop. The edit is made by hand after the draw (the target box and the donor box are chosen by eye on the
  crop), the truth is written into `key.json` before the sitting, and its hash is recorded below. If a patch can be
  seen as a patch, it is redone before the sitting.
- Page order: the 44 crops shuffled, `Random(20261211)`. The page does not tell sample from plant.

## The page

`km_read_blind_325.py serve` (port 8811). One crop at a time, auto-framed, keyboard only: type the two numbers (the one
written across first, then the one written up the side; "75 50"), Enter saves and advances; `u` = cannot read, `n` =
no km label in the crop; arrows move. It is sent only the crop (an opaque file name), the position and the person's own
typing. **It is never sent a model value, a sheet name, a cell, a catalogue field or a file name.** Answers are written
at once to `work/indochine-100k/km-read-blind-325/answers.json` (atomic replace, seconds per crop logged).
The person is told to type what is printed, not what they expect.

Crops, key and answers stay local (third-party images; this repository is public). Only this rule, the script and the
draw record are committed.

## Scoring (`km_read_blind_325.py score`, once, after the sitting)

- A typed pair **agrees** when both numbers equal the model's accepted values. A pair with the right numbers in the
  other order (across/up swapped) counts as agreeing and is reported as "swapped".
- **Wrong accept** = the model's accepted value differs from a **readable typed value** (either number).
- `u` and `n` crops are **not** wrong accepts. They are reported and left out of the readable count; the strict
  bound, which counts each of them as a wrong accept, is reported beside the main one.
- Reported: the counts, the exact one-sided 95% Clopper-Pearson upper bound on the wrong-accept rate (readable crops
  and strict), the plants, median seconds per crop.

## Pass mark (set now)

All three hold:
1. **At least 36 readable** crops of the 40 (otherwise the verdict is "inconclusive", not a pass).
2. **At most 1 wrong accept** among the readable crops. Bounds: 0 of 40 gives 7.2%; 1 of 40 gives 11.3%; 1 of 36
   gives 12.5% (the worst case that still passes); 2 of 40 gives 14.9% (fail).
3. **All 4 plants typed as printed.** One plant typed as something else (the model's value, the lattice value, a guess)
   means the typing is not trusted: the check is **void** and is reported as void, not as a pass; it is then rerun on a
   fresh draw. (4 plants cannot bound a miss rate; they only catch a person who stopped reading. Said so in the paper.)

**Prediction, written first:** 0 wrong accepts of 40 (139 of 140 agreed with a lattice that would reject most misreads),
a few `u` on the turned-round or false-origin labels, plants all right. A disagreement on a flat-topped 3 / 5 is the
likeliest miss, as in the tick gates.

## On a disagreement

For each wrong accept the person gets a **third look**: the same corner at full resolution from the tiles host (a few
requests, Tuệ told first), typing again blind. The result and the full-resolution crop are recorded in `answers.json`
(`third`) and reported next to the count. **It does not change the count**: the first typing stands. What the third
look decides is only the explanation (model misread, person misread, print unclear, catalogue/edit fault), which goes into
the text. A wrong accept on a sheet that is live gets its own check by eye on the placement; nothing is written live
without Tuệ's yes.

## What this cannot show

- One person types, and that person built the placement and has seen many of these corners. The tick gates showed that
  a shown value draws the eye; nothing is shown here, but the person can still know what to expect. A second reader
  would be the real fix.
- The sample is 40 of 152: it bounds a rate at about 7 to 12%, not 1%.
- 17 sheets read by the same model are outside the population (above).
- Wrong cells that print the same km as a right cell are not a reading error and are not what this tests.

## Draw record

(added after the draw: counts and sha256 of `draw.json` and `key.json` only; the answers file was empty at this point)

- Drawn 8 December 2026 with the script at commit `3c8f6f50`: population 152, sample 40, plants 4, 44 crops, page
  order shuffled. Nothing was typed, and no draw was repeated.
- `draw.json` sha256 `11e53082b25dbde2953a69afe5767116d373190dd5e54fe0d19e830a20d6d80f`.
- Plants: Gia Ray (W), Phong - Thô (W), Bac - Kan (E), Vinh (E). Edited by `km_read_blind_325.py plant`: the across number
  of the first two is swapped between them (150 / 300), the up number of the last two is swapped between them
  (600 / 200); the patch comes from the other plant crop, colour-matched, boxes chosen by eye on the 3x crops (see
  `PLANT_SWAPS`). Truths: [300, 650], [150, 650], [0, 200], [0, 600]. Because the donors are the other plants, a plant's
  truth can never equal the model's value for that sheet or the lattice value. Originals are kept in `crops/orig/`.
- `key.json` sha256 after the edit `f7334ea51dfd2f9ae87d57ae1c1fcaebea1555937b689c1c7e34d38ba4597443`.
- After the draw, three changes to the page or script only (no change to the draw): the `plant` subcommand, a guard
  against two saves at once, and example numbers removed from the page text (a shown value can anchor).
- Page and scorer were tested on made-up answers (all 44 answered, with a swap, a disagreement, an unreadable crop and
  a plant miss: verdicts PASS and VOID as the rule says); the made-up answers were deleted.
- Start: `python3 scripts/indochine100k/km_read_blind_325.py serve 8811`, then open http://localhost:8811 . Score:
  `... score`. Expected sitting: 44 crops, about 4 to 8 minutes (typing two numbers took 3.5 s per label in the tick gates).

## Result (9 Dec 2026, scored by `km_read_blind_325.py score` against the rule above, unchanged)
44 of 44 answered, median 2.9 s per crop. Sample 40: 40 readable; 36 agree, 3 agree with the two numbers swapped,
1 disagrees. Wrong accepts counted: 1 of 40, exact one-sided 95% upper bound 11.3%. Plants: 4 of 4 typed as printed.
**PASS.** The disagreement: Kompong-Cham (E), model 550, typed 500. Third look (Tuệ, full crop): the print reads 550K;
the sheet number (199, one row below Kompong Chhnang at 550) agrees. The typed value was a misread; by the rule the count
stays 1. No live placement changes.
