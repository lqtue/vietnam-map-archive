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

## Addendum, 2026-12-01: two-stage stopping (committed before any crop is fetched, labelled or read)

To save labelling time (Tuệ's choice), the gate runs in two fixed stages. Nothing else changes.

- **Stage 1.** Tuệ labels crops in index order (the draw order, already random) until 150 crops are answered.
  The label check by eye is committed, then the readers are scored once on those crops.
  - If v3 has **0** false accepts on the scored crops, and at least 149 crops are scored (labelled + no-label), the
    false-accept part is decided: the upper bound is at most 2.0%. Labelling stops. Coverage is reported from the
    stage-1 labelled crops with its 95% Clopper–Pearson interval, against the 85% bar.
  - Otherwise labelling continues to 300 crops, and the gate is scored once more on all of them under the original rule.
- **Two looks, stated.** Stage 1 is a second look at the false-accept part. Stopping only when the count is zero,
  and continuing otherwise, can only make the pass rule stricter at stage 2 (a crop that failed at stage 1 stays
  counted), but the stage-2 bound is not adjusted for the earlier look. This is reported with the result.
- During labelling no reader output is shown or computed. The stop decision is made by Claude after the stage-1 label
  commit.

## Amendment, 2026-12-01: stage-1 size and the two looks (committed before any crop is labelled or read)

The addendum above stopped to *pass* after one look at full 5% error, which inflates the chance of a false pass
(`tick-few-label-evaluation.md`, C). Corrected here, replacing the addendum's numbers:

- Each look uses a one-sided 97.5% Clopper–Pearson upper bound (Bonferroni over two looks), so the overall false-pass
  error stays at most 5%.
- **Stage 1:** label until 183 crops are scored (labelled + no-label; cut and unreadable do not count). With 0 false
  accepts the bound is at most 2.0% and labelling stops. 183 is the smallest n where 0 of n gives 2.0% at 97.5%.
- **Stage 2** (any false accept at stage 1): label all 300; pass needs the 97.5% bound at most 2.0%, i.e. at most 1 false
  accept in about 300 (1 of 299: 1.85%; 2 of 298 fails).
- The coverage part is unchanged (at least 85% of labelled crops read correctly), reported with its interval.

## Result, stage 1 (scored once, 2026-12-01)

**Labels.** Tuệ answered all 300 (`3d05d238`): 133 labelled, 128 none, 39 cut; median 1.6 s, 17.7 minutes. The rule
stops at stage 1; the 117 crops after it are committed but not scored.

**Label check** (`d3c7ba51`, before any read): #205 and #230 none → cut (a grade label cut by the crop edge); #9 prints
`15G,` against the expected 13.0, label stays. Many no-label longitude crops show map interior: the series-325 crop
boxes often miss the margin (a crop-placement fault, not a reader fault). Minutes-only labels (`40'`) are common and
were marked cut.

**Stage 1** = the first 213 crops in draw order, 183 scored by our count (96 labelled, 87 none); `false_accept.py`
counts 184 scored (88 no-label). Weights hash matched (`cf91f5f5…`).

| Reader | Correct of 96 | False-accept crops of 184 | Bound | Passes |
|---|---|---|---|---|
| **v3 (the claim)** | **49 (51.0%; 95% CI 40.6–61.4%)** | **0** | **1.98% (97.5%)** | **no: coverage** |
| v2w (reference) | 46 (47.9%) | 3 (#62, #106, #192, latitude read as another grade) | | no |
| Tesseract | 40 (41.7%) | 11 | | no |

- **The false-accept part passes at stage 1**, so labelling stops by the rule. On 198 sheets it never saw, v3 accepted no
  wrong value.
- **Coverage fails clearly:** 51% against 85%, below the written prediction (60–75%). 19 of the 96 labels are whole grade
  only, which v3 refuses by design; 17 of its 47 misses are these. Without them: 49 of 77 (64%).
- **The narrower claim this supports:** v3's refusals hold on a new series; its coverage depends on the series.

**Exploratory, not pre-registered** (asked for after the result): v4s on the same stage-1 crops reads 51 of 96 and makes 1
false accept (#192, 13.8 accepted as 15.8, the same crop v2w got wrong). It would fail the false-accept part. Ad hoc
script, scored by our count of 183.

## After the gate: longitude crop boxes (exploratory, 2026-12-01)

107 of the 123 longitude crops in this gate showed no label. The boxes reached only inward from the detected top or bottom line, and the label is often printed outside it. `label_boxes_v2` (`indochine325_labels.py`) reaches 240 px both ways. `refetch_325_lon_v2.py` refetched the same 123 crops with the new boxes (tiles.maparchive.vn, 38 MB); Claude checked each by eye (`work/indochine-100k/tick-325-lon-v2-eyecheck.json`).

| | old boxes | new boxes |
|---|---|---|
| label in crop | 15 | 116 |
| label cut | 1 | 3 (frame corners) |
| no label | 107 | 4 (2 sheet numbers, 2 handwritten degree notes) |

In 6 of the 116 (#4, #61, #83, #120, #202, #287) the printed label is not the expected value, so the box or the catalogue extent is off for those sheets. Claude first missed #61, #120 and #287 (values were assumed equal to the target unless seen otherwise); v3 flagged them and a full-size look confirmed v3's reading.
This is crop placement only, checked by one reader (Claude), not by Tuệ. These crops are spent; any reader score on them is exploratory. A coverage claim needs a fresh blind gate, which must also check false accepts, since taller crops hold more map text.

**v3 on the new crops (exploratory), corrected 2026-12-02.** Same frozen v3 (`READER=nnlex3 NN_NOWHOLE=1 NN_TAU=3 NN_G=-1`), labels `tick-labels-325-lon-v2-claude.json` (Claude's, not blind, not typed by Tuệ; 3 cut crops left out). Correct 87 of 116 labelled; **false accepts 1 of 120**: #120 prints `113ᴳ,60'` and v3 accepted 115.6 (a round-top 3 read as 5). The expected tick was accepted on none of the 5 off-target crops. On the 86 longitude crops of stage 1, v3 now reads 66 correctly against 12 with the old boxes (before the #120 fix; #120 is not in stage 1).

An earlier version of this note said 0 false accepts. That was wrong: after v3 flagged #61, #120 and #287, Claude looked at them at 2× and set the labels to v3's values. At 6× zoom, #120 is a 3. Lesson: a label changed because the reader disagreed is not a label; check at full zoom, against the sheet's geography, before changing it.

**The five off-target crops, against the catalogue** (`grid-325/map-crosswalk.json`, `sources/serie-325.json`, CartoMundi boxes in Paris grades):

| crop | sheet | printed | catalogue box of the linked record | cause |
|---|---|---|---|---|
| #4, #202 | 85 W, Xieng-Khouang | 112.0, 112.2 | 112.23–112.63 (record 31927, titled `Xieng - [Khouang]`, i.e. the W half) | CartoMundi boxes swapped between halves: the E record 31926 has 111.83–112.23, which fits the print |
| #287 | 88 W, Phu Diên | 114.4 | 114.61–115.00 (record 31923, `Phu - [Diên]`, W half) | same swap: the E records have 114.21–114.61 |
| #83 | 159 W, Kralanh | 112.2 | 112.69–113.08 | box off by about one sheet width; cause not found |
| #61 | 35 E, Sơn La | 115.2 (flat-top 5 at 6×) | 112.99–113.40 | the sheet shows Sơn La, Mường La, Phù Yên (about 113 gr), so the print looks wrong: a misprint on the map: Tuệ read the crop at 3× on 2026-12-02 and confirmed `115ᴳ,20'` |

So on two sheets the catalogue's W and E boxes are swapped (W lies east of E). A placement built from those boxes would be one half-sheet off; the edge reader refused the expected value there, as it should. Before the next gate: list every sheet whose W box lies east of its E box, and leave sheets with a known catalogue fault out of the draw (they test the catalogue, not the reader).

Series scan (same files): of 108 sheets with both halves catalogued, 3 have the W box east of the E box: sheets 84, 85 and 88, all with VMA maps. Leave them out of the next draw until the catalogue is fixed.

## Coverage ceiling for v3 on series 325 (2026-12-02)

Before more reader work, a count of what v3 can read at all. v3 refuses whole-grade-only labels by design (`NN_NOWHOLE=1`).
- Latitude, stage 1 (Tuệ's labels and notes): 84 labelled; 17 are whole-grade only. v3 read 37 of them. Of the other 30 misses, about half are stacked (`15ᴳ,` over `20'`) and the rest sit tight between the frame's vertical rules. Ceiling without whole grades: 67 of 84 (80%).
- Longitude, new boxes (Claude, by eye on the 28 misses in `tick-325-lon-v2/out-v3.json`): 13 whole-grade only (#28, #51, #90, #153, #179, #201, #219, #224, #226, #246, #259, #267, #281); 5 minutes only (#8, #20, #34, #93, #291); 10 full one-line labels missed (#32, #66, #81, #98, #148, #172, #209, #228, #239, #299). Ceiling without whole grades: 103 of 116 (89%), or 98 (84%) without minutes-only.
- Together, even a perfect fix of stacked labels, frame-line clutter and minutes-only gives at most 170 of 200 (67 + 103; 85.0%), just at the gate's 85%; 165 of 200 (82.5%) without minutes-only. Only reading whole-grade labels can lift series 325 past the coverage bar, and that form caused the gate-1 wrong accepts.
