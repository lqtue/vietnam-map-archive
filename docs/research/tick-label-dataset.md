# Indochine 1:100,000 tick labels: a hand-labelled dataset

*Datasheet. Draft, 2026-12-02. Covers all five blind label sets. Not yet deposited or published;
deposit needs Tuệ's yes and the rights check below.*

## What it is

These are crops of the printed graticule labels (grade labels such as `113g90`, centesimal
grades) on the edges of the *Indochine 1:100,000, 2nd edition, SGI 1947–1959* sheets. Each crop
is cut around the point where a placement pipeline expects a tick. Each is labelled with the
label actually printed there, with *no label*, or with *cut* (a label cut by the crop edge).

The set serves three purposes:

- an evaluation set for label readers;
- training data;
- the evidence behind the tick-reader results in the georeferencing paper.

## Contents

The package is built by `scripts/indochine100k/build_tick_dataset.py`.

| Part | Rows | Who labelled | Use |
|---|---|---|---|
| `gate1`: `crops/gate1/`, `labels.csv` | 300 crops on 179 sheets, series 561 (264 labelled, 36 no label); 22.1 min, median 3.0 s | Tuệ, on a blind page: no target, sheet or reader output shown | Gate 1 (`GATE.md`). Scored once |
| `gate2` | 300 crops on the same 179 sheets (265 labelled, 33 no label, 2 cut); 18.4 min, median 2.2 s | Tuệ, same page | Gate 2 (`GATE-2.md`). Scored once |
| `gate3` | 300 crops on 178 sheets of the same series (261 labelled, 36 no label, 3 cut); 10.9 min, median 2.1 s | Tuệ, same page | Gate 3 (`GATE-3.md`). Scored once |
| `s325` | 300 crops on 198 sheets of series 325, sheets the reader had never seen (133 labelled, 126 no label, 41 cut); 17.7 min, median 1.6 s | Tuệ, same page | Series-325 gate (`GATE-325.md`). Only the first 213 crops (stage 1) were scored; the other 87 are labelled but not scored |
| `s325b` | 300 new crops on 186 series-325 sheets (246 labelled, 19 no label, 35 cut, of which 26 print minutes only); 20.9 min, median 2.1 s | Tuệ, same page (with the "bare grade" box) | Series-325 gate B (`GATE-325b.md`): PP-OCRv5 detector + v3. Scored once |
| `dev`: `crops/dev/`, `labels.csv` | 240 crops on the same 179 sheets (207 labelled, 22 no label, 11 cut) | Labeller not recorded (commits by Tuệ, Nov 2026, with Claude as co-author; to confirm); the expected value and reader output were stored beside each label | Development set. It was scored by many runs, so it is spent as a test |
| `machine-labels.csv` (crops in `crops/train/<harvest>/` with `--train-crops`) | 2,226 crops on 165 non-test sheets: 1,483 Tesseract-attributed (1,306 train, 177 validation) and 743 v2 pseudo-labels | Machines, not people | Training only; noisy by design |
| `reads/<set>/` | per set, the raw outputs of the readers that were scored (v2, v2.1, v2w, v3, Tesseract; Gemini on gates 1 and 2; for `s325b` the detector boxes, v3 reads and score) | n/a | The raw outputs behind the gate results |
| `whole-bare-recount.tsv`, `whole-bare-check-blind.json` | 52 crops (gates 1–3) | Claude by eye; then Tuệ blind (shuffled, Claude's calls hidden): 52 of 52 agree | Which noted whole-grade crops print a bare grade and which print `,00′` |

The five blind sets hold 1,500 labelled crops and took 90 minutes of labelling in all. The same
person labelled all five; the gates drew crops at random with the stated seeds and at most 2
crops per sheet. A crop appears in only one set.

**`labels.csv` columns:**

- `set` (gate1, gate2, gate3, s325, s325b, dev), `file`, `source_crop`, `map_id` (the VMA sheet id),
  `sheet`, `side` (T/B/L/R), `axis`;
- `expected`: the tick value the pipeline expected;
- `label`: the printed value in grades, empty for no label or cut; `label_text`, as typed;
- `status`: label, none or cut;
- `note`: for example, `whole grade only` (see the known issues: it is unreliable) or
  `label cut by the crop edge`;
- `seconds`: labelling time;
- `label_as_typed` and `adjudication`: what was typed where a later check changed the label, and
  why (typing slips in gate 1; none to cut in gate 3 and series 325; cut to none in gate B);
- `printed_by_eye_if_noted_whole`: for the 52 noted crops of gates 1–3, `bare grade` or
  `grade,00 minutes`;
- `stage_325`: stage 1 (scored) or stage 2 (labelled, not scored);
- `labeller`.

## How each blind set was made

1. The pass rule (`GATE*.md`) was written and committed first, before any label or read.
2. The crops were drawn by `blind_sample.py` (seeds 20261205, 20261206, 20261207) or
   `blind_sample_325.py` (seed 20261208) or `blind_sample_325b.py` (seed 20261203); no reader output
   was used.
3. Tuệ labelled the crops on a local page (`label_page.py`), with the target hidden.
4. The typed labels were committed before any reader read the crops.
5. A label check by eye (Claude) covered every crop whose label differs from the expected tick
   and every no-label crop. It is committed before any read, and where it changed a label the
   typed answer is kept in `label_as_typed`. Gate 1: 2 typing slips fixed. Gate 2: no change.
   Gate 3: 2 no-label crops changed to cut. Series 325: 2 no-label crops changed to cut. Gate B: 2
   cut crops with no grade label changed to none (stricter).
6. Each reader was scored once.

## Splits: never train on the test sheets

- The 179 sheets of gates 1 and 2 (and the 178 of gate 3) and the dev set are for testing only.
- The machine labels cover only the other 165 sheets. `build_tick_dataset.py` asserts that the
  two sets of sheets share none.
- Series-325 sheets were not in any training set; a later retraining used half of them (see
  `tick-nn5-325.md`); the training crops are not part of this package.
- Within the machine labels, `split` follows the trainer's hash of the sheet id: 1 sheet in 7
  goes to validation.

## Labelling rules

- Type the grade label beside the tick nearest the centre of the crop.
- If the only grade label in the crop belongs to a nearby tick, type that label. This rule was
  made explicit at crop 118 of gate 1.
- A label needs the raised G. Kilometre grid numbers (`1510`, `1450 K`) count as *no label*.
- *E. Paris* is ignored.
- A label cut by the crop edge counts as *cut*.

## Known limits and known issues

- Gates 1 to 3 lie on the same 179 sheets as the dev set. Only series 325 is on new sheets; gate B
  draws new crops from 186 of the series-325 sheets already used by the first draw.
- One labeller for the blind sets. The check by eye is a second look by one reader (Claude), not
  an independent second label.
- **The `whole grade only` note is unreliable (gates 1–3 and series-325 stage 1).** The labelling
  page set it for any bare grade typed (`24g`), and `24g` was also typed for a label printed
  `24ᴳ,00′`. Of the 52 noted crops in gates 1–3, 20 print a bare grade and 32 print `,00′`
  (`whole-bare-recount.tsv`; gate 1: 6 of 6, gate 2: 6 of 18, gate 3: 8 of 28). In series-325
  stage 1, 17 of the 19 noted crops print no minutes by eye. Label values are right either way
  (`24g` and `24g00` are the same value). The page was fixed on 2026-12-02 and sets the note only
  when the labeller marks it.
- **Cut crops without the note (gate 3 #89, #283; series 325 #205, #230).** The check changed
  these from none to cut and wrote no `note`. The scoring script drops a cut crop only if it has
  the note, so the three in scored sets (#89, #283, #205) were scored as no-label crops (the stricter way); #230 is in stage 2, which was not scored. Gate 3 reports 299
  scored crops, not 297; 0 of 297 gives the same 1.0% bound. Stage 1 of series 325 is 184 scored
  by the script and 183 by our count. Filter on `status`, not on `note`, to find all cut crops.
- **Series-325 longitude crops use boxes that often miss the label.** The crop box for longitude
  was often wrong: 15 of the 123 gate longitude crops show a label. The later fix is in the
  dataset only through the new reads, not new crops. Treat longitude no-label rows on series 325
  with care.
- **Catalogue faults on series 325.** Sheets 84, 85 and 88 have W and E swapped in the catalogue,
  159 is off by one sheet and 35 E is a misprint, so a few `expected` values there are wrong by
  design; the label is what is printed.
- **Minutes-only labels are marked cut (series 325, both draws).** Series 325 prints many ticks
  with minutes only (`40'`, no grade). Both gates mark them cut, so they are outside the score;
  in gate B they are 26 of 300 crops (`adjudication` says which). Coverage figures leave them out.
- **Sheet 51 W prints a latitude label that disagrees with its geography** (gate B #240, `25G,20`
  against an expected 23.2; Tuệ confirmed the print). The label is what is printed.
- **Gate 1 #60 and #157 show a grade label cut by the crop edge but stay `none`** (found by the
  check; left as no label).
- The dev labels may have been made with the expected value visible; who made them is not
  recorded.
- The machine labels inherit Tesseract's errors and v2's errors.

## Rights: check before deposit

- The sheets are from the Service Géographique de l'Indochine, printed 1947–1959. The scans are
  held by the institutions recorded for each sheet in VMA (`maps` source fields).
- The crops are small parts of those scans.
- Confirm each holder's terms for derived data before choosing a licence (CC BY or CC0 for the
  labels; the crops may need the holder's terms).

## Results it supports

See the gate write-ups. In short (false-accept crops, v3 is the reader the paper claims):

| Set | v3 correct | v3 false-accept crops | Pass rule |
|---|---|---|---|
| Gate 3 (frozen v3, first test on crops its fix never saw) | 243 of 261 | 0 of 299 (bound 1.0%) | pass |
| Series 325, stage 1 | 49 of 96 | 0 of 184 (bound 1.6%) | false-accept part passes; coverage fails (51% against 85%) |
| Series 325, gate B (PP-OCRv5 detector + v3) | 175 of 246 (v3 alone 160) | 1 of 265 (bound 1.78%) | false-accept part passes per crop (2.73% by sheet); coverage fails (71% against 85%) |

Gates 1 and 2 are in `GATE.md` and `GATE-2.md` (v2 and v2.1 failed gate 1; v2w, v2 without the bare whole-grade form, was scored on gate 2). Numbers for each reader are in the gate write-ups and the preprint.
