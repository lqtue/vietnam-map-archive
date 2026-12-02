# Series 325: a candidate reader for gate C (exploratory, 2026-12-02)

**Question → Answer → So what.**
- **Question.** Gate B missed 71 of 246 labels. Can the misses be read safely?
- **Answer.** Yes, on used-up crops: about 90% read on gate B with 0 wrong accepts. Every number here was tuned on crops that are already used, so none is a claim.
- **So what.** A fresh, pre-registered gate C on new series-325 crops can now test it.

## Why gate B missed (see `tick-blind-gate-325b.md` §After the gate)

- **39 bare grades.** v3 read 36 of them right, but refused them by rule.
- **32 others:**
  - 7 stacked labels where only the grade line was read;
  - 5 right reads just under the bar;
  - 4 partial reads;
  - 11 chains on another mark;
  - 4 with no text found;
  - 1 misprint, rightly refused.

## The candidate (`scripts/indochine100k/tick_stack_join.py`, scorer `tick_stack_score.py`)

1. **Detector on 2× crops:** PP-OCRv5_mobile_det on the crop enlarged twice, because the label text is small. Boxes are padded 4 px.
2. **Stack join:** a box directly under another box is pasted beside it, and the two are read as one line. A tall box holding two lines is split at its emptiest ink row first.
3. **Bare grades, exact value only:** the whole-grade form is accepted only when it equals the expected tick, never for a neighbour in the 1-grade window. So a stacked `19G` over `80'` can't pass as 19.0 against an expected 19.8.
4. **Refuse on conflict:** readings come from the full crop, the boxes and the joins. If they accept more than one value, the crop accepts none.

Unchanged: v3 weights `tick-nn3` (tau 3, guard −1, `whole=False` for all other values) and the 1-grade window.

## Development results (one strict scorer: every value in the window tested; label and no-label crops scored)

| Set (all used up) | v3 on the full crop (+ bare rule) | + detector boxes | Candidate (all four) | Wrong accepts, candidate |
|---|---|---|---|---|
| 561 gate 1 | 245/264 | 254 | 254/264 (96.2%) | 0 / 300 |
| 561 gate 2 | 241/265 | 247 | 249/265 (94.0%) | 1 / 298: #245 (`17G,60'` read as 17.0; v3 itself, full crop) |
| 561 gate 3 | 248/261 | 249 | 249/261 (95.4%) | 1 / 297: #209 (`113G,30'` read as 113.8; a detector box) |
| 325 gate A (stage 1 + 2) | 81/133 | 89 | 102/133 (76.7%) | 0 / 259 |
| **325 gate B** | 185/246 | 209 | **221/246 (89.8%)** | **0 / 265** |

**Notes:**
- Gate A longitude crops often miss the label: the crop-box fault, `tick-frame-325.md`.
- Before gate C is frozen, the box path needs a stricter bar, so that #209 cannot happen. Set it on these used sets only.

Raw outputs (untracked, main checkout `work/indochine-100k/`): `tick-325b/polys.json`, `stack-reads.json`, `stack-reads-nobare.json`, `miss-diagnosis.json`; `tick-stack-{g1,g2,g3,325a}/`.

## Gate C labelling, as Tuệ asked

The page shows the **expected** value, never a reader's output. Tuệ presses y when the print shows it, or types the printed value when it does not.

Planted wrong values (about 1 crop in 6, ±0.2 or ±1 grade) check the y answers. If the y answers fail on them, the gate falls back to typed labels.

Pre-registered as `tick-blind-gate-325c.md` (box bar 4.0, 300 fresh crops). **It closed before any read:** the y/n
labels failed their plant check (5 of 36 planted values taken), so the reader is still untested on fresh crops. The 300
crops are unread and can carry a later gate with blind typed labels.
