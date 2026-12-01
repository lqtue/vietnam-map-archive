# Indochine 1:100,000 tick labels: a hand-labelled dataset

*Datasheet. Draft, 2026-12-01. Not yet deposited or published; deposit needs Tuệ's yes and the
rights check below.*

## What it is

These are crops of the printed graticule labels (grade labels such as `113g90`, centesimal
grades) on the edges of the *Indochine 1:100,000, 2nd edition, SGI 1947–1959* sheets. Each crop
is cut around the point where a placement pipeline expects a tick. Each is labelled with the
label actually printed there, or with *no label*.

The set serves three purposes:

- an evaluation set for label readers;
- training data;
- the evidence behind the tick-reader results in the georeferencing paper.

## Contents

The package is built by `scripts/indochine100k/build_tick_dataset.py`.

| Part | Rows | Who labelled | Use |
|---|---|---|---|
| `blind300`: `crops/blind300/`, `labels.csv` | 300 crops on 179 sheets (264 labelled, 36 no label) | Tuệ, on a blind page: no target, sheet or reader output shown | The clean test set. It was used once, for the gate in `GATE.md` |
| `dev`: `crops/dev/`, `labels.csv` | 240 crops on the same 179 sheets (207 labelled, 22 no label, 11 cut) | Labeller not recorded (commits by Tuệ, Nov 2026, with Claude as co-author; to confirm); the expected value and reader output were stored beside each label | Development set. It was scored by many runs, so it is spent as a test |
| `machine-labels.csv` (crops in `crops/train/<harvest>/` with `--train-crops`) | 2,226 crops on 165 non-test sheets: 1,483 Tesseract-attributed (1,306 train, 177 validation) and 743 v2 pseudo-labels | Machines, not people | Training only; noisy by design |
| `reads/` | 3 readers × 300 crops | — | The raw outputs behind the gate result |

**`labels.csv` columns:**

- `set`, `file`, `source_crop`, `map_id` (the VMA sheet id), `sheet`, `side` (T/B/L/R), `axis`;
- `expected`: the tick value the pipeline expected;
- `label`: the printed value in grades, empty for no label; `label_text`, as typed;
- `status`: label, none or cut;
- `note`: for example, whole grade only;
- `seconds`: labelling time;
- `label_as_typed` and `adjudication`: two typing slips, fixed after scoring and recorded
  beside the crop;
- `labeller`.

## How the blind set was made

1. The pass rule (`GATE.md`) was written and committed first (`bef4f4e1`).
2. Then the crops were drawn by `blind_sample.py` (seed 20261205; at most 2 per sheet; no
   reader output used).
3. Tuệ labelled the crops on a local page (`label_page.py`). Median time was 3.0 s per crop,
   22 minutes in all.
4. The labels were committed (`77d63388`) before any reader read the crops.
5. Each reader was scored once.

## Splits: never train on the test sheets

- The 179 sheets in `blind300` and `dev` are for testing only.
- The machine labels cover only the other 165 sheets. `build_tick_dataset.py` asserts that the
  two sets of sheets share none.
- Within the machine labels, `split` follows the trainer's hash of the sheet id: 1 sheet in 7
  goes to validation.

## Labelling rules

- Type the grade label beside the tick nearest the centre of the crop.
- If the only grade label in the crop belongs to a nearby tick, type that label. This rule was
  made explicit at crop 118.
- A label needs the raised G. Kilometre grid numbers (`1510`, `1450 K`) count as *no label*.
- *E. Paris* is ignored.
- A label cut by the crop edge counts as *cut*.

## Known limits

- The blind crops lie on the same 179 sheets as the dev set.
- One labeller for the blind set. A second look (Claude, after scoring) covered every labelled
  crop whose label differs from the expected tick, which is where a value-changing slip shows,
  and all 36 no-label crops. It found 2 typing slips (fixed and recorded) and 2 no-label crops
  showing a grade label cut at the edge (left as no label).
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

See `GATE.md`. In short, as labelled:

| Reader | Correct of 264 | False-accept crops of 300 |
|---|---|---|
| v2 | 233 | 5 |
| v2.1 | 234 | 6 |
| Tesseract | 187 | 24 |

No reader passed the rule: at most 2.0% false accepts (95% upper bound) and at least 85% read
correctly.
