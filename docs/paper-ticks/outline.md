# Preprint outline: reading printed graticule labels, with a measured wrong-accept rate

*Outline, 2026-12-01. Not prose yet. A companion to `docs/paper/draft.md` ("Blind by
construction"), not part of it. That paper's §6 uses printed ticks as an independent input; this
one measures how far a machine reader of those ticks can be trusted.*

**Working title.** *Count the wrong accepts: a blind test of a printed-graticule reader for map
series georeferencing.*
Alternative: *Reading the frame: verifying printed graticule labels on the Indochine 1:100,000
series.*

## The claim, in one line

A reader of printed coordinate labels must be judged by how often it accepts a wrong value, not
by how much it reads. Measured that way, under a rule written before the test:

- A small local CRNN reads 88–89% of labels, but fails on wrong accepts: 3–5 of 300.
- Stock OCR reads 71% and is confidently wrong 8% of the time.
- One rule caused every real error, and was fixed. Gate 2 decides whether the fix passes.

## Why it matters, for the introduction

- Series georeferencing either looks up a sheet's corners or reads them. Reading needs an error
  rate that a library can act on.
- Published work reports per-symbol accuracy (Heitzler et al. 2018) or a share of IDs read (Gede
  & Varga 2021). None reports a confident-wrong rate.
- A wrong accept is silent: the sheet lands in the wrong place and passes its own checks. That
  is the "Blind by construction" problem, one level down.

## Sections

| § | Content | Evidence (file in repo) |
|---|---|---|
| 1 | Introduction: the silent-error problem; the contribution is a gate and its result, not a better OCR | `docs/paper/draft.md` §6 (cite) |
| 2 | Related work: corner lookup versus reading; Heitzler 2018; Gede & Varga 2021; Milleville 2022; CTC lexicon scoring (Strauß 2016); synthetic lines (Jaderberg 2014); selective prediction and risk–coverage | `~/Work/knowledge/lit/edge-label-reading-2026-11-30.md`, `edge-read-lit-answers-2026-11-30.md` (private notes; cite the papers, not the notes) |
| 3 | Material: the SGI 1:100,000 series; label form (`113G,90'`, stacked, whole grade, kilometre numbers nearby); how crops are cut at expected ticks | `scripts/indochine100k/harvest_all_ticks.py`; one figure of label types |
| 4 | Readers: Tesseract with a pattern check; v2 CRNN (real-glyph synthesis, Tesseract-attributed labels, LLR against every legal rival plus a free-path guard); v2w | `tick_nn.py`, `tick_nn_v2.py`, `tick_score_v2.py`, `train_tick_nn_v2.py` |
| 5 | Method: the gate (pre-registered rule, blind draw, blind labelling page, one scoring, label check reported apart); definition of a false-accept crop; thresholds set on validation sheets only | `tick-blind-gate.md`, `tick-blind-gate-2.md`, `blind_sample.py`, `label_page.py`, `false_accept.py`, `calibrate_nn_v2.py` |
| 6 | Results: gate 1 table; paired counts; label check (2 slips); the single error cause; gate 2 | `tick-blind-gate.md` §Result; gate 2 **pending** |
| 7 | What went wrong on the way (honest history): the first model's masker kept the label; chain 0 not the label on 197 of 2,898 crops; a checkpoint picked on a mixed metric; test set spent by repeated scoring | `tick-reader-diagnosis.md`, `placement-ledger.md` (branch `placement-ledger`) |
| 8 | Discussion: wrong accepts versus coverage; a veto buys safety but costs a third of coverage; label errors are as large as reader errors at this scale; one labeller | — |
| 9 | Limits: same 179 sheets for both blind sets; one series; one labeller; the crops are cut at expected ticks, so locator errors are out of scope | — |
| 10 | Data and code: the dataset (540 hand labels, 2,226 machine labels), weights with hashes, Zenodo DOI | `tick-label-dataset.md`; deposit **pending** |

## Figures

1. Label types on one strip: plain, stacked, whole grade, cut, kilometre number.
2. The pipeline: expected tick, crop, chains, lexicon scores, accept.
3. Risk–coverage curve on the validation sheets for v2 and v2w, with the chosen points marked.
4. The gate 1 false-accept crops (5), each with what was printed and what was accepted.

## Numbers and where each one comes from (claim ledger, to grow)

| Number | Value | Source | Label |
|---|---|---|---|
| Gate 1, v2 correct / false accepts | 233 of 264 / 5 of 300 | `false_accept.py`, `LABELS=tick-labels-blind300.json` | A |
| Gate 1, v2 after label check | 235 / 3 | `tick-labels-blind300-adjudicated.json` | A |
| Gate 1, v2.1 | 234 / 6 | same | A |
| Gate 1, Tesseract | 187 / 24 | same | A |
| Gate 1, v2 with a Tesseract veto | 177 / 3 | same | A |
| Labelling time | median 3.0 s, 22.1 min for 300 | `tick-labels-blind300.json` `secs` | A |
| Validation, v2 against v2w | 76.5% coverage, 6 of 686 against 75.4%, 2 of 686 | `tick-nn3/calibration.json`, `tick-nn3w/calibration.json` (untracked; hashes in the gate) | A once weights are deposited |
| Heitzler 2018 | 460 of 481 symbols (95.6%); 2 of 20 sheets need no fix | paper pp. 93, 98 | C |
| Gede & Varga 2021 | 75.9% read, 1.4% misread | paper §3.2 | C |
| Gate 2 | — | **pending** | — |

## Open before posting

1. **Gate 2 result**: Tuệ is labelling the second 300.
2. **Rights**: check each scan holder's terms, then deposit the dataset and weights on Zenodo
   and paste the DOI into §10.
3. **Who made the 240 dev labels**: unknown; §7 and the datasheet say so.
4. **Full texts**: Heitzler and Gede & Varga are read in full; anything else cited needs its PDF
   read and page numbers.
5. **Venue**: arXiv cs.CV or cs.DL, or *e-Perimetron*, where both prior works appeared. To decide.
6. **Authorship and AI use**: say who ran what (paper rule) and disclose the Claude-assisted
   code and analysis.
