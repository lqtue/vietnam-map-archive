# Reading the printed ticks on the Indochine 1:100,000 sheets: checkpoint, 2026-12-01

**Question.** Can a small local model read the printed grade labels on a sheet's edge (such as
`113g90`) safely enough to place the sheet on the map without a person?

**Answer, so far.** Not yet. It reads about 89% of labels, but under a blind test it accepted a
wrong value 3 times in 300 (5 as typed). The rule allows about 1. All three real errors come from
one cause, and a fix is in a second blind test now.

**So what.** Bet 2, measured gates: the reader now has a measured wrong-accept rate under a rule
written before the test. None of the published work we found reports one.

## What was tested

- **Sheets.** *Indochine 1:100,000, 2nd edition, Service Géographique de l'Indochine,
  1947–1959.* Each sheet prints a grade label beside every tenth-grade tick on its frame.
- **The task.** The pipeline knows which tick it expects at each point on the frame. The reader
  says whether the printed label there matches.
- **The error that matters.** Accepting a label that is *not* the expected one. That places the
  sheet in the wrong spot, and nobody notices.

**Readers:**

- **Tesseract** (`tick_reader.py`): stock OCR with a pattern check.
- **v2** (`tick_nn.py`, `tick_nn_v2.py`, `tick_score_v2.py`): a small CRNN trained on the CPU,
  in about 33 minutes. It was trained on:
  - real crops from 165 sheets, labelled by Tesseract where it read the expected value;
  - lines built from real glyphs cut from those sheets.

  It scores every legal label with the CTC forward pass. It accepts only when the expected value
  beats every rival by a margin, and beats the model's own free reading. Both thresholds were set
  on 19 validation sheets.
- **v2.1**: v2 with wider glyph chains and a round of self-labelled training.

## How it was tested

1. The pass rule was written and committed first (`tick-blind-gate.md`). A reader passes if:
   - the 95% upper bound on wrong accepts is at most 2.0% (about 1 in 300); and
   - at least 85% of labels are read correctly.
2. 300 crops were drawn at random from 179 sheets that no reader ever trained or was tuned on.
3. A person labelled them on a page that hid the expected value and every reader's output. This
   took a median of 3 seconds per crop, 22 minutes in all. The labels were committed before any
   reader ran.
4. Each reader was scored once.

## Result (gate 1)

| Reader | Read correctly (of 264) | Wrong accepts (of 300) | Passes |
|---|---|---|---|
| v2 | 233 (88%) | 5 (upper bound 3.5%) | no |
| v2.1 | 234 (89%) | 6 (3.9%) | no |
| Tesseract | 187 (71%) | 24 (11%) | no |
| v2, with Tesseract as a veto | 177 (67%) | 3 (2.6%) | no |

**After a label check:** all crops where the typed label differs from the expected tick were
viewed, along with all 36 no-label crops. This was done after scoring and is reported apart.

- Two of v2's wrong accepts were typing slips in the labels; v2 had read them right.
- With those fixed, v2 has 3 wrong accepts (upper bound 2.6%) and still fails.
- Every real error read a stacked or cut label as a bare whole grade (`21G` over `20'` taken as
  21 alone).

The full record, crop by crop, is in `tick-blind-gate.md`.

## Next: gate 2, in progress

- **v2w** is v2 with the bare whole-grade form removed. A label must show its minutes.
- It was tuned on validation sheets only. There it cut wrong accepts from 6 to 2 of 686, and
  coverage fell from 76.5% to 75.4%.
- The rule is unchanged and was written first (`tick-blind-gate-2.md`).
- 300 new crops are being labelled blind. The result will be added here, pass or fail.

## How this compares

| Work | Reads | Read correctly | Wrong accepts |
|---|---|---|---|
| This work, v2 | whole grade labels | 88–89% | 1.0–1.7%, measured |
| Heitzler et al. 2018, Siegfried map | coordinate symbols, one at a time | 95.6% of symbols | not measured; 2 of 20 sheets needed no hand fix |
| Gede & Varga 2021 | sheet IDs, by Tesseract and a pattern | 75.9% | 1.4% misread |

As far as we found, no published work reports a confident-wrong rate for this task.

## Data

- 540 hand-labelled crops:
  - the 300 blind crops;
  - 240 earlier labels, used during development.
- 2,226 machine-labelled training crops.
- The readers' outputs, with checksums.

The datasheet is `tick-label-dataset.md`. The package is not yet deposited; that waits on a check
of each scan holder's terms.

## Reproduce

All scripts are in `scripts/indochine100k/`. The commands are in the two gate files.

The model weights are not in the repo. Their SHA-256 hashes are in the gate files, and they will
be deposited with the dataset.
