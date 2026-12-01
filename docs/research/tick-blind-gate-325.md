# Tick reader on series 325: blind gate (written before any crop is fetched, labelled or read)

Committed with the unlabelled draw. Nothing below changes after this commit.

**Question.** Does v3, frozen as in gate 3, meet the same rule on a second series (Indochine 1:100,000, 1st édition,
series 325), on sheets it has never seen? Gates 1 to 3 reused the same 179 sheets of series 561, so this is the first
test on new sheets.

**Reader, frozen.** `READER=nnlex3 NN_NOWHOLE=1 NN_TAU=3 NN_G=-1`, weights `tick-nn3/weights.pt` (sha256
`cf91f5f581012f06a7b0bc72a44c5570aba1033d4a400f2bfb08362d4e45c546`), `tick_v3.py` at commit `3a64ad79`'s tree. No
retraining and no threshold change for this series. References: v2w and Tesseract, once each.

**Crops.** `blind_sample_325.py`, seed 20261208: 300 label crops on 198 sheets (1 or 2 per sheet), from a pool of 1,570
crops on 198 sheets. The 12 sheets and 84 crops in `label-compare.json` (the earlier probe) are excluded. Crop boxes
come from `indochine325_labels.label_boxes` (the audit's traced or expected line position, generous margins), so a crop
is centred on a line's expected position, not on a located tick. No reader output is used in the draw.
Crops are fetched afterwards with `fetch_crop_level0`, i.e. `tiles.maparchive.vn` only, about 1,500 tile requests.

**Labels.** Tuệ labels all 300 on `label_page.py` (blind: no target, sheet or reader output shown): the printed grade
label beside the line nearest the centre; `15g` for a whole grade; `n` none; `c` cut; `u` unreadable. A label check by
eye (every label that differs from the expected value, every no-label crop) is committed before any read.

**Scoring, once.** `false_accept.py` with the checked labels. Same false-accept definition as gate 1 (a neighbour
±0.1/±0.2, any other value, or the expected value when the printed label differs, or anything on a no-label crop).

**The rule (unchanged).** v3 passes when the one-sided 95% Clopper–Pearson upper bound on false-accept crops is at most
2.0% **and** at least 85% of labelled crops are read correctly. The two parts are also reported on their own.

**Prediction, written first.** The false-accept part passes (0 or 1 of about 280 scored crops) and the coverage part
fails (60–75% of labelled crops read), because on the earlier 84-crop probe v3 read 36 and the misses were mostly
stacked and whole-grade labels. If coverage falls under 85% the gate fails; the false-accept result is the finding.
If it fails, nothing is tuned on these crops.
