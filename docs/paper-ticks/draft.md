# Count the wrong accepts: a blind test of printed-graticule readers for map-series georeferencing

*Draft 1, 2026-12-02 (series-325 limit, window rule, whole-grade guard, retrain and sheet gate added; 2026-12-07: the series-325 catalogue faults checked against the printed corner km). Not for posting. Items marked **[PENDING]** wait on a run; items marked **[CHECK]** wait on a source being read in full. Every number has a row in
`claim-ledger.md`.*

Lê Quang Tuệ (Vietnam Map Archive)

## Abstract

A historical map sheet can be placed on the earth by reading the coordinates printed along its
frame. A machine reader that gets a label wrong but accepts it moves the whole sheet, and nothing
downstream notices. We argue that such readers should be judged first by how often they accept a
wrong value, and only then by how much they read.

We test this on the *Indochine 1:100,000* series (Service Géographique de l'Indochine, 1947–1959).
The rule was written down before the test. Then 300 tick crops were drawn from 179 sheets that no
reader had seen, and labelled blind by a person in 22 minutes. Each reader was scored once.
Our model accepted 5 wrong values as labelled (3 after correcting two typing slips, found by a
check that used no reader output). The figures below use the corrected labels.

| Reader | Labels read correctly | Wrong values accepted |
|---|---|---|
| Small CRNN we trained (0.44 M parameters, 33 minutes on a CPU) | 89% | 3 of 300 |
| Tesseract with a pattern check | 72% | 22 |
| Gemini 3.1 Flash-Lite, zero shot | 92% | 16 |
| Gemini 3.5 Flash-Lite, zero shot | 80% | 4 |

No reader met the bound of a 2% upper limit on wrong accepts. Every real error of our model, and
most of Gemini's, came from one cause: a label stacked on two lines, read as a bare whole grade.
We fixed that and tested again on 300 new crops (gate 2): the failure was gone, but two misread
minute digits failed the bound by 0.1 point. A second fix (ink measured against the paper, and a
margin set so that validation showed no wrong accept) was frozen and tested on 300 more new crops
(gate 3). It passed: 93.1% of labels read, 0 wrong accepts in 299, upper bound 1.0%.

Run over all 5,319 crops of the series, this reader gives 261 of 348 sheets at least two accepted
ticks on each axis, against none for Tesseract. All three gates drew from the same 179 test
sheets. On a second series (198 new sheets of the first edition) v3 again accepted no wrong value
(0 of 184; bound 2.0%), but read only 51% of labels, so it fails there on coverage. Most of that
gap was crop placement, not reading: longitude crops missed labels printed outside the frame. With
wider crops, v3 read 87 of 116 longitude labels in an exploratory rerun, with 1 wrong accept (a 3
read as a 5). A rule that refuses any value more than one grade from the expected tick removes it.
Three further attempts to read more of series 325 were safe but gained little: a guarded
whole-grade form, retraining on series-325 crops, and judging whole sheets instead of crops. A text
detector that finds the label before v3 reads it did better: in a second blind gate on 300 new crops
it read 71% of labels, with 1 wrong accept in 265 (bound 1.8%). That still fails the 85% bar, so we
report series 325 as a measured coverage limit, not a pass. Refused labels
also exposed catalogue faults: three series-325 sheets whose half-sheet boxes are swapped, one box
off by a sheet (all four later confirmed by the kilometres printed at the sheet corners), one misprinted label, and, in the main series, one misplaced sheet (a second
suspected from one label and later confirmed) and one sheet whose side latitudes are misprinted. In all, 1,500 blind labels in five sets cost one person 90 minutes. The labels, crops, model weights and scripts will
be released.

## 1 Introduction

Map series were printed so that a reader could place them. A topographic sheet carries its
graticule as ticks along the frame, each with its value printed beside it. Archives that
georeference whole series usually ignore these labels. They look up each sheet's corners in an
index and detect the frame by line finding (Gede & Varga 2021; Uhl & Duan 2021, §20.3.1). That
works when the index is right. When it is wrong, the sheet is placed wrongly, and every check
that uses the same index agrees with the error. Our companion paper calls this "blind by
construction" (Lê 2026, §7.8).

The printed labels are an independent witness, because they came from the plate, not from the
catalogue. Reading them by machine brings a new risk. A reader that reads `21G` where the plate
says `21G` over `20'` does not fail loudly. It returns a valid value, one or two ticks away, and the
sheet moves by 10–20 km (a tenth of a grade is about 10 km). We call this a *wrong accept*.

Published work reports how much a reader reads:

- 95.6% of coordinate symbols on the Siegfried map (Heitzler et al. 2018);
- 75.9% of sheet IDs (Gede & Varga 2021).

Neither reports how often a confident read is wrong. Map-text work that does report precision
(Yu et al. 2016) gives it on a few map areas, as a point value, with no interval and no rule fixed
before the test. We could not find one that bounds wrong accepts.

This paper makes three contributions:

1. **A test design** for map-text readers that measures wrong accepts: a rule written first, a
   blind draw from unseen sheets, a blind labelling page, and one scoring (§5).
2. **A measured result** for three kinds of reader on one series: classical OCR, a small trained
   model, and the two cheapest models of a commercial vision family, used zero shot (§6).
3. **A released dataset**: 1,500 blind hand labels (three gates on the main series, two on
   series 325), 240 development labels, 103
   hand-confirmed and 2,226 machine-labelled training crops, with every reader's raw output (§10).

## 2 Related work

The question for this section is: when a machine places or reads a map and no person checks each
result, how often is it wrong, and how do we know? We searched OpenAlex on 2 December 2026 with
ten fixed queries on map georeferencing, map text and numbers, and selective reading. We kept
papers that place sheets or read map text automatically and report an error, and papers that
bound the error of what a reader accepts. The queries, the 217 hits and the screen are in
`lit-search/`. Papers found earlier by hand are marked there too.

**Placing sheets of a series.** Gede & Varga (2021) detect sheet corners with OpenCV and read sheet
IDs with default Tesseract, checked by a regular expression. They read 75.9% of IDs and misread
1.4% beyond automatic repair. Milleville et al. (2022) read edge coordinates only to crop the map
face, then place sheets from geocoded place names. Bahgat & Runfola (2021) also place maps from
place names. On 6,430 simulated maps, where the true placement is known, 26.9% came out within
5% error. Vaienti et al. (2025) transfer placement from placed maps to new ones by feature
matching, and accept a match by its number of matched keypoints. With more than 100, 86.9% of
map pairs had an error under 1% of the image diagonal, against 78.1% above 50. Favretto (2012)
checks a finished placement with independent points.

**Reading map text and numbers.** mapKurator has read over 60,000 maps of the David Rumsey
collection, over 100 million labels (Kim et al. 2023). Yu et al. (2016) check words read across
several editions against OpenStreetMap names. Anegawa et al. (1995) read elevation values on a
Japanese 1:50,000 sheet; an operator confirmed every string. Arundel et al. (2022) read spot
heights on USGS sheets. A model trained only on benchmark text read none; with 350 hand-made
examples and augmentation, accuracy rose to about 95%. Heitzler et al. (2018) are the closest
precedent: a CNN read 460 of 481 printed coordinate symbols on 20 random Siegfried sheets.

**Where they agree.** All of this work shows that a machine can find and read most of what is
printed, and that a few hundred hand labels from the target maps go a long way (Heitzler, Arundel,
and §4 here). None of it doubts that some reads will be wrong.

**Where they differ: what happens to a wrong read.** The papers take four positions.

- *A person checks every result.* Anegawa's operator and Heitzler's manual fix (2 of 20 sheets
  needed none) catch wrong reads, so the machine's own wrong-accept rate is never the thing
  measured.
- *The rule and its error come from the same maps.* Vaienti's keypoint rule was read off the 86
  evaluation maps, and the 86 of 113 new maps it accepted have no measured error.
- *The error is reported as a gain, or not at all.* Yu et al. report word precision 153% above
  Strabo's on nine Ordnance Survey areas, without intervals. The mapKurator system paper reports
  no error rate.
- *The error is measured on maps the method did not see.* Gede & Varga refuse IDs that fail a
  regular expression and give 1.4% misread IDs; Bahgat & Runfola test on simulated maps whose
  answer is known. Neither puts a bound on the error of what is accepted.

Accuracy here means the share read right among all reads. A placement pipeline needs something
else: the share wrong among the reads it accepts without a person.

**Bounding what is accepted.** Outside maps, this second quantity has a name and methods.
Selective classification trades coverage against the error among accepted cases (Geifman &
El-Yaniv 2017, §2). Recent work on invoices and receipts sets an accept rule on one sample,
tests it once on another, and bounds the error among accepted fields with an exact one-sided
binomial bound (Lonkar 2026, a framework shown on synthetic examples; Gurram 2026, on 13,859 fields
from 800 receipts). Gurram also shows the catch: fields from one document are not independent,
which roughly halves the effective sample (design effect 1.84–2.45). Two older tools make the
rule cheap to run on printed labels. When the expected text is known, a CTC model can score it
directly instead of decoding freely (Graves et al. 2006, §4.1), also under a pattern (Strauß et
al. 2016). Training on synthetic lines is standard (Jaderberg et al. 2014); we build ours from
real glyphs cut from the target sheets (§4).

**The gap.** We found no map-processing paper that fixes an accept rule before testing, tests it
once on labels typed blind, and bounds the wrong accepts. The document-extraction work shows how,
but on invoices, where the expected value is not known in advance. Sheet placement is easier in
one way: the catalogue says which tick each crop should show, so the reader only has to confirm
or refuse it. This paper does that and counts wrong accepts first. Following Gurram, we also
report the bound by sheet as well as by crop (§9).

## 3 Material

- **The series.** The *Indochine 1:100,000, 2nd edition* was printed by the Service Géographique
  de l'Indochine between 1947 and 1959. VMA holds scans of 360 of its sheets. Coordinates are in
  centesimal grades: 400 grades make a circle, and longitudes are counted east of Paris.
- **How the labels look.** Each sheet prints a label at every tenth of a grade along its frame,
  in the form `113G,90'`: whole grade, a raised G, a comma, two minute digits and a mark. Labels
  near a corner are often stacked, with `21G` above `20'`. Some ticks carry a whole-grade label
  only. Kilometre grid numbers (`1510`, `1450 K`) are printed in the same margin and look alike.
  Figure 1 shows each kind.

  ![Figure 1](fig1-label-forms.png) <!-- local file, not in the repo: the crops wait on a rights check. Rebuild with scripts/indochine100k/make_fig1.py -->

  *Figure 1. Label forms, as cut by the pipeline. (a) One line. (b) Stacked on two lines. (c) A
  whole grade with no minutes. (d) A kilometre grid number printed beside a label. (e) A crop
  with no label. (f, g) The same series-325 tick with the first crop box, which reached only
  inward from the frame line, and with the wider box. Made by `make_fig1.py`.*
- **The crops.** For every tick, the placement pipeline knows which value it expects from the
  sheet's catalogue extent. It cuts a crop (800 × 400 px for longitude, 620 × 500 px for
  latitude) centred on where that tick should be. The 360 sheets gave 5,795 crops on 348 sheets.
- **The task.** Given a crop and the expected value, accept or abstain. Locating the tick is out
  of scope.

## 4 Readers

**Tesseract.** Stock Tesseract on the label region, parsed by a pattern that knows the axis.
Latitude labels have two whole digits and longitude labels three.

**v2, our model.**

- **Network.** A CRNN with four convolutional blocks, a bidirectional GRU and a CTC output over
  `0–9` and `g`. It has 0.44 M parameters and reads a 32 × 192 line.
- **Input.** A locator finds the glyph chain of the label. Chains are ranked by position, glyph
  height and the raised G. A stacked label's second line is joined to the first, so every label
  becomes one line, such as `21g20`.
- **Training data.** It never trains on the 179 test sheets. Training uses:
  - 1,306 real crops from 144 training sheets, kept only where Tesseract read the expected value;
  - 1,306 new synthetic lines each epoch, built from glyphs cut out of those crops (a bank of 382
    zeros down to 54 fours, 338 G's), with 30% plain 2–4 digit numbers so the model learns that
    grid numbers are not labels.
- **Training run.** Seeded, 80 epochs, 33 minutes on a CPU. The checkpoint was chosen on
  label-only exact match on 177 validation crops from 19 other sheets: 97.7% at epoch 34.
- **Scoring.** The model scores every legal label on the axis with the CTC forward pass. For
  each candidate chain:
  - the **margin** is log p(expected value) minus the best log p of any other legal value;
  - the **guard** is log p(expected value) minus log p(the model's own free reading).

  It accepts when both pass their thresholds τ and g. The guard stops it from accepting a
  value when the crop plainly says something else.
- **Thresholds.** τ = 2 and g = −0.2 were chosen on the 19 validation sheets: the most coverage
  with an observed wrong-accept rate of at most 1%. That covered 76.5%, with 6 wrong accepts in
  686 units (353 crops plus 333 copies with the label erased).

**v2.1** extends each chain to the outer glyphs and adds a round of training on v2's own
confident reads (743 crops).

**v2w** is v2 with the bare whole-grade form removed: an expected value counts only in its full
form (`21g00`), and a bare `21g` reading counts against it. The change came from reading gate 1's
errors (§6), so gate 1 cannot test it. Its thresholds came from the same validation sheets, under
a rule tightened after gate 1 failed: a 95% upper bound of 1%. That gives τ = 1.5 and g = −2,
covering 75.4% with 2 wrong accepts in 686.

**v3** keeps v2's weights and v2w's rule against the bare whole grade, and changes two things, both
chosen from gate 2's errors and set on the validation sheets only:

- **Ink measured against the paper.** The paper tone is estimated with a median filter over a
  121-px window, and ink depth below it is doubled before the fixed cut-off. Faint, thin type no
  longer breaks into fragments. About 14 of v2w's 33 gate-2 misses were of that kind.
- **A wider margin.** τ and g were chosen so that validation showed no wrong accept at all:
  τ = 3, g = −1, covering 77.1% with 0 wrong accepts in 686 units (upper bound 0.44%).

**Gemini, zero shot.** The audit's production prompt, sent unchanged with the crop alone. We
tested `gemini-3.1-flash-lite` and `gemini-3.5-flash-lite`, the two cheapest models open to us.
Neither used any thinking tokens. A reply is accepted when it parses to the expected value. 300
calls cost US$0.09 and US$0.12.

## 5 The gate

The test was built so that its result could not be tuned:

1. **Rule first.** The pass rule, the readers and their frozen weights (by SHA-256), the scorer
   and the exact commands were committed before any crop was drawn.
2. **Blind draw.** 300 crops came from the 2,649 unlabelled crops on 179 sheets that no reader
   was trained or tuned on. One crop came from each sheet, then a second from 121 of them. The
   draw was seeded, and no reader output was used.
3. **Blind labels.** One person labelled every crop on a local page. The page showed the crop
   and its axis, but never the expected value, the sheet or any reader's output. Median time was
   3.0 seconds a crop, 22 minutes for 300. The labels were committed before any reader ran.
4. **One scoring.**

A **false-accept crop** is any one of:

- a labelled crop where the reader accepts a value 0.1 or 0.2 grade from the printed one;
- a labelled crop where it accepts any other value on the axis;
- a labelled crop where the printed label differs from the expected tick and the reader accepts
  the expected tick;
- a crop with no label where the reader accepts anything.

**The rule.** A reader passes when the one-sided 95% Clopper–Pearson upper bound on false-accept
crops is at most 2.0%, and it reads at least 85% of labelled crops correctly. With 300 crops, the
first condition allows at most one wrong accept.

## 6 Results

Gate 1, 300 crops: 264 labelled, 36 with no label.

| Reader | Correct of 264 | False accepts of 300 | 95% upper | Passes |
|---|---|---|---|---|
| v2 | 233 (88.3%) | 5 | 3.5% | no |
| v2.1 | 234 (88.6%) | 6 | 3.9% | no |
| Tesseract | 187 (70.8%) | 24 | 11.1% | no |
| v2 with Tesseract as a veto | 177 (67.0%) | 3 | 2.6% | no |

**Label check.** After scoring, we viewed every crop whose typed label differed from the
expected tick (4), and every no-label crop (36). Two were typing slips (`118g80` for `111g80`,
`122g30` for `112g30`). All readers had read those crops right, so they were wrongly counted as
false accepts. Two no-label crops show a grade label cut by the crop edge. With the slips fixed:

| Reader | Correct of 264 | False accepts of 300 | 95% upper |
|---|---|---|---|
| v2 | 235 (89.0%) | 3 | 2.6% |
| v2.1 | 236 (89.4%) | 4 | 3.0% |
| Tesseract | 189 (71.6%) | 22 | 10.3% |
| Gemini 3.1 Flash-Lite (scored after the gate) | 244 (92.4%) | 16 | 8.0% |
| Gemini 3.5 Flash-Lite (scored after the gate) | 212 (80.3%) | 4 | 3.0% |

If the two cut labels are also left out, v2 has 2 false accepts of 298 (upper bound 2.1%). **The
verdict holds under every version of the labels.**

**One cause.**

- **v2.** All three real false accepts read a label as a bare whole grade: a cut `117G,`, and
  two stacked labels (`21G` over `20'`, `25G` over `20'`).
- **Gemini.** 11 of its 16 are the same failure. Three more are copies of the example in its own
  prompt (`112g00`) on crops with no label at all. The other two are an invented `118g50` and a
  misread `17g690`.
- **Gemini 3.5 Flash-Lite.** It leaves 29 crops empty and reads less, but it is wrong less often.
  Three of its 4 false accepts are the same whole-grade failure; the fourth is a value read on a
  crop with no label.
- **Tesseract.** Its errors are mostly other values; it misreads digits.

**Paired.** v2 and v2.1 both read 227 crops right; v2 alone read 6 more and v2.1 alone read 7
more. v2.1's one extra false accept is a minute-digit error.

**Gate 2.** v2w removes the whole-grade form. The test used 300 new crops on the same 179
sheets, labelled blind in 18 minutes. The label check ran before any reader and changed nothing.
The rule and the readers were the same as in gate 1.

| Reader | Correct of 265 | False accepts of 298 | 95% upper | Passes |
|---|---|---|---|---|
| v2w | 230 (86.8%) | 2 | 2.1% | no, by 0.1 point |
| v2 | 232 (87.5%) | 4 | 3.0% | no |
| Tesseract | 204 (77.0%) | 8 | 4.8% | no |
| Gemini 3.1 Flash-Lite | 242 (91.3%) | 8 | 4.8% | no |
| Gemini 3.5 Flash-Lite | 214 (80.8%) | 3 | 2.6% | no |

- **The fix worked.** v2's two extra false accepts (#47, accepted as the whole grade 113.0; #99)
  are gone in v2w. It costs 2 correct reads.
- **Two minute-digit misreads remain,** both on correctly printed labels: a stacked `24G,` over
  `80'` accepted as 24.6, and `16G,60'` accepted as 16.5.
- **The pipeline's own case:** no reader accepted the expected value on the one crop whose label
  differs from it. Every false accept was a neighbour value, which matters only when a tick is
  located one or two places off.

**Gate 3.** v3 was frozen (weights and calibration by SHA-256) and the rule committed before 300
new crops were drawn from the same 179 sheets and labelled blind (10.9 minutes; 261 labelled, 38
with no label, 1 cut). The label check ran before any reader and changed two no-label crops (#89, #283) to cut
(a grade label cut by the crop edge). The scoring script leaves out only cut crops that carry a
note, and these two carry none, so it scored them as no-label crops: any accept on them would
count as a false accept. That is why 299 crops are scored, not 297. No reader accepted anything on
either crop, so leaving them out gives 0 of 297 and the same 1.0% bound.

| Reader | Correct of 261 | False accepts of 299 | 95% upper | Passes |
|---|---|---|---|---|
| **v3** | **243 (93.1%)** | **0** | **1.0%** | **yes** |
| v2w | 230 (88.1%) | 0 | 1.0% | yes |
| Tesseract | 210 (80.5%) | 11 | 6.0% | no |

- **v3 passes both parts of the rule.** It is the first test on crops that its fix never saw.
- **Paired with v2w:** both read 228 right; v3 alone 15, v2w alone 2. Neither accepted a wrong value.
- **v2w passes here too,** after 2 wrong accepts in gate 2. Its zero is partly luck: the two gates
  together give it 2 in 597.

**The whole series.** v3 was run once over all 5,319 crops on 348 sheets. An accept here means v3
accepted the value the catalogue predicts; it is not checked against a label, so a sheet printed
off its catalogue would count as a hit.

| Sheets | Crops accepted | Sheets with 2+ accepted ticks on both axes |
|---|---|---|
| 179 test sheets | 2,331 of 2,887 (80.7%) | 148 (82.7%) |
| 169 training and validation sheets | 1,755 of 2,432 (72.2%) | 113 (66.9%) |
| All 348 | 4,086 of 5,319 | 261 (75.0%) |

The crop rate is lower than the gate's because it counts crops with no label of their own (13% of
gate 3's draw), where the right answer is to accept nothing. The audit needs two ticks per axis. With Tesseract, 0 of 360 sheets had
them, because no latitude tick was ever accepted. The test sheets do better than the others; part
of that gap is 24 sheets added late to the harvest (39% of their crops accepted), and the rest is
unexplained. The gate's bound applies to the test sheets only.

## 7 How we got here

The test design came from earlier mistakes, so we report them.

- **The first trained model was scored on a set it had shaped.** Our first 207 hand-labelled
  crops were scored by several runs in turn, and their errors guided changes. On that set:
  - Tesseract read 162, with 12 false accepts;
  - model 1 read 170, with 2 false accepts and 1 accept on a crop with no label;
  - v2 read 188, with 0.

  None of these is a clean claim, and that is why gate 1 exists.
- **The first model learned from bad negatives.** To teach abstaining, we erased the label and
  trained the model to output nothing. The eraser often missed. Model 1 still read the target on
  137 of 2,898 erased training crops; in a seeded 20 of those, 16 still showed the label. So the
  model was told to see nothing where a label was.
- **The first locator's top chain was often not the label.** By model 1's reads this held on 197
  of 2,898 training crops (16 of a seeded 20 confirmed by eye), so the target text was attached to
  map texture.
- **The first checkpoint was chosen on a mixed metric**, half of it empty targets. On labels
  alone, the chosen model scored 62%, and a retrained model only 45%.
- **The person who labels can be wrong.** In gate 1, two typing slips moved v2 from a bound of
  2.6% to 3.5%. Gate 2 checks labels against the expected tick before any reader runs.
- **A fix that did not help.** v3 still misses many stacked labels. We tried to recover them with
  more training labels, then found the gap was in the locator, not the model:
  - Gemini 3.1 Flash-Lite read 614 training-sheet crops that v3 missed (US$0.19). It read the
    expected value on 107; the author confirmed 103 on a yes/no page in about 2 minutes, 4 were
    skipped as cut, none was wrong.
  - On those 103, v3's best chain was another value on 71 and the right one with too small a margin
    on 15. Boxing its candidates showed why: the locator splits `23G,` and `60'` into two chains, and
    the second-line search lands on the wrong ink. The trainer already draws 30% of its synthetic
    labels stacked.
  - A version that joins the two lines (v4) accepted 24–29 of the 103, but on the 353 validation
    crops it read less than v3 (75.4% against 77.1%) once its margin was set for no wrong accept,
    and 78.2% with a separate margin for joined lines. Over all training sheets that is 20 more
    crops and 3 more sheets. Too small to test, so v3 stays the reader.
- **Three ways to read more of series 325, none enough.** All were checked on spent sets only, so
  each shows no harm, not a gain. Each kept 0 wrong accepts on every set.
  - *A window.* v3 refuses any value more than 1.0 grade from the crop's expected tick (a
    series-325 half-sheet is 0.4 grade wide). It removes the one wrong accept on the new longitude
    crops (#120) and costs one correct read, the misprinted label on sheet 35 E. Gates 2 and 3 do
    not change. The width was chosen after seeing #120.
  - *A guarded whole-grade form.* v3 may accept a bare `116ᴳ,` when no minutes line can hide
    below or beside it (cover, second-line and ink tests, tuned on validation and gates 1–2,
    frozen before gate 3 and series 325 were read). It stopped all 9 attack crops where the bare
    form would have been a wrong accept. But it read only 4 of the 30 bare-grade labels on
    series 325 (6 of 32 by the labels' note, which counts 2 labels printed `,00′`), and series-325 coverage moved from 61.5% to 63.5% of 200 labels.
  - *Retraining.* Adding 786 crops from half of the series-325 sheets (seeded split; the other
    half kept for testing) gave Tesseract training labels on only 253, the easy ones. On the
    held-out half, the new weights read 24 of 49 stage-1 labels (v3: 23) and 43 of 55 longitude
    labels (v3: 45). The hard forms gained no examples, so the misses lie in finding and cutting
    the label, not in reading it.
  - *Judging the sheet, not the crop.* Following a-contrario detection (Desolneux et al. 2000, §2.3;
    Moisan et al. 2012), we simulated wrong placements on series 561 by asking each crop for its value
    shifted by 1 to 10 ticks. v3 accepted 9 of 30,720 such questions on test sheets (upper bound
    0.051%), but shifted accepts clustered on the same sheet, so the binomial odds cannot be
    trusted. At that rate the sheet rule needs two ticks per axis, the rule already in use: no
    sheet gained.
- **Finding the label first: series-325 gate B.** The misses were in finding the label, so we
  added a small text detector (PP-OCRv5 mobile, 5M parameters) in front of v3: v3 reads the whole
  crop and every box the detector finds, and a value is accepted if any of them accepts it. On the
  200 series-325 labels we hold (spent), it read 136 against v3's 123, with 0 wrong accepts. We then
  froze it and ran a new pre-registered gate on 300 new crops from 186 sheets, labelled blind
  (`tick-blind-gate-325b.md`). It read 175 of 246 labels (71.1%; 95% CI 65.0–76.7%), against 160
  (65.0%) for v3 alone on the same crops, with 1 wrong accept in 265 scored crops (bound 1.78%).
  The wrong accept (#258) prints `12ᴳ,40′` clean; v3 on the whole crop also accepted 11.4, a 1 read
  as a 2; the detector boxes added no wrong accept. The gate fails on coverage, as predicted
  (60–72%). Not read: 39 bare-grade labels (the form is off) and 26 minutes-only labels (left out
  as cut, as in the first gate).
- **Local vision-language models do not help as free readers.** Qwen3-VL-4B, run locally and asked
  to read each crop, read 158 of the 200 spent labels but made 26 wrong accepts in 217; on 10 of
  17 crops with no label it returned the prompt's example value (`tick-local-models-325.md`,
  exploratory). Scoring the expected value instead took about 100 s per crop on our laptop and was
  not run.
- **The ceiling on series 325.** Without whole-grade-only labels, v3 could read at most 170 of
  the 200 series-325 labels we hold (85%), and only if every stacked, cluttered and minutes-only
  label were read. So series 325 is a coverage limit of this reader, not a fault of the gate.

## 8 Discussion

**Wrong accepts decide.** Gemini 3.1 Flash-Lite reads the most labels and Tesseract the fewest,
yet both are confidently wrong several times more often than v2. The newer Gemini 3.5 Flash-Lite
trades coverage for caution, reading 80% with 4 wrong accepts. That is close to v2's rate, though
it reads less. A reader ranked by reading rate alone would
put Gemini first. For placing sheets, Gemini is the wrong choice unless it is gated.

**A veto is costly.** Requiring a second reader to agree cut v2's false accepts from 3 to 1, but
it lost a quarter of the correct reads. Removing the one failing form cost about 1 point of
coverage on validation (76.5% to 75.4%).

**Small and local is enough.** v2 trains in half an hour on a laptop CPU. It needs no
hand-labelled training data: only crops Tesseract can verify, plus synthetic lines from the same
sheets. It reads less than Gemini but is wrong far less often. We did not test which part of the
design gives that, whether the scoring of a known value or the training.

**Most of the human time is test labels, and that is right.** Training labels came free: the
catalogue tells us which value to expect, so a crop is labelled when a reader finds exactly that
value, and synthetic lines fill the rest. People were needed only for the test sets (about 50
minutes for three gates) and to confirm 103 hard training crops (2 minutes). Work on map text
also trains on synthetic maps (Li et al. 2021), and uses outside knowledge to check a reading:
Weinman (2013) aligns recognised words to a gazetteer and reranks them, removing 9% of word
errors (nearly 19% among words the gazetteer holds); joining placement with reading and type
style later cut word error by 36% on 30 maps (Weinman 2017). Our catalogue plays the gazetteer's part,
but it proposes one value per tick instead of reranking many. Test labels are different: a page that shows a proposed answer
invites agreement, so ours were typed blind. Fewer can be used without losing exact bounds. A
zero-wrong-accept result needs 149 scored crops at 95% (183 if one interim look is allowed), and
the series-325 gate stops at that point if it can (§9).

**A refusal can be a finding.** On series 325, five crops printed a different value from the one
the catalogue predicts, and v3 refused the predicted value on all five. Two causes were in the
catalogue: on sheets 84, 85 and 88 the CartoMundi boxes of the west and east halves are swapped
(3 of 108 sheets with both halves), and on sheet 159 the box is off by about one sheet width. The
fifth is a misprint on the map itself: sheet 35 E prints `115ᴳ,20'` where its places lie near 113
grades (checked by eye by the labeller). A reader that may not fill in the expected value
therefore also audits the catalogue it is checked against.

A second witness on the same sheets came later, from outside the reader. Each series-325 sheet
prints, at its frame corners, the kilometres of the projection grid it was drawn on. Read on every
sheet that prints them, they place both halves of sheets 84, 85 and 88 side by side, the west half
37.5 km west of the east half, as their names say; so the boxes were swapped, not the names. They
place 159 W (Kralanh) about 78 km west of where the series was then shown on the map, one sheet
width, as the refusal had it. They also found one fault the refusals did not: 159 bis E (Pnom
Koulen) was shown about 78 km west of its print. The series was re-placed from these printed values
in December 2026. We report this as found after scoring, like the cases below.

A misprint cannot be found from the print alone; it needs a second, independent witness. Gate B
gives the cleanest case. On sheet 51 W (Ke – [Bao]) the left edge labels a latitude line `25ᴳ,20`
(#240; the labeller confirmed the print). The catalogue expects 23.2, and the place itself, Kế Bào
island near 21.1° N, fits about 23.4 grades, not 25.2. The deciding witness was on the same sheet:
the right edge labels the same line `23ᴳ,20'`, and the next line up prints `40'` on both edges.
So one label is misprinted and the catalogue is right. The reader refused 23.2 on that crop, as it
should; which source was wrong took three more: the catalogue, the geography and the opposite
edge.

The sheet-level test (§7) did the same on series 561. Its stop test failed on one test sheet: on
Phu Diên Châu (W), v3 accepted the latitude shifted by −1.0 grade on all 10 crops and the expected
value on none. The crop cut for 21.1 prints `20ᴳ,10'`: the reader was right about the print. We
first read this as a sheet placed one grade off, and that was wrong. The sheet's number (88 W), the
name of its northern neighbour and its relief all put it where the catalogue does: its drawn ridges
and streams match a modern elevation model there (correlation 0.11) and not one grade south (0.01).
The side latitudes are misprinted. A training sheet shows a real fault: Ban Khana (W), longitude
−0.4 on all 7 crops, a half-sheet west of where it is filed, which the relief confirms (0.41 against
0.01). On a second test sheet, Kralanh (W), one longitude crop cut for 113.0 is accepted at −0.8 and
refused at its expected value, the same −0.8 as series-325 sheet 159 of the same name; one value is
below the rule. None of the three is placed by the two-ticks rule, since v3 refuses their expected
values. Searching over shifts thus finds sheets where print and catalogue disagree, and by how much,
but not which of the two is wrong. We report this as found, not as tested: the three were seen after
scoring, and the relief check came later still.

The search also misses faults. Later work outside the reader, which placed every sheet on the map's
printed grid, found seven sheets of this series filed 37.5 to 77 km wrong. The search had flagged two,
Ban Khana (W) and Kralanh (W). On the other five, none of the 17 longitude crops holds a label: each
box is cut where the catalogue expects the tick, and on a misfiled sheet the label can fall outside
it. So the search finds a fault only when a label still lands in the crop. The reader accepted no
expected longitude on any of the seven, so the two-ticks rule placed none of them.

**The prompt leaked, once.** Three of Gemini 3.1 Flash-Lite's wrong accepts are the example value
from its own prompt; 3.5 Flash-Lite did not do this. We measured one prompt and two small models,
so this is a warning, not a rule. Gate 2 kept the prompt unchanged and measured it again: 3.1 Flash-Lite
gave the example value on 3 of 33 no-label crops, 3.5 Flash-Lite on none.

## 9 Limits

- **One series.** The labels are clean, regular print. Hand-lettered or damaged labels would be
  harder.
- **Crops on one sheet are not independent.** The gate's bound treats crops as independent trials,
  but gate 3's 299 scored crops come from 178 sheets (at most 2 per sheet), and one sheet's print
  and scan affect both. Gurram (2026) measured a design effect near 2 for fields within one
  document. In the worst case, where a sheet's crops count as one trial, 0 false accepts in 178
  give an upper bound of 1.67%, still under the 2% gate.
- **Same sheets.** The blind crops are new ticks, but on the same 179 test sheets in all three
  gates, and v3's fix was chosen from gate-2 errors on those sheets. No other sheet of the series is
  unseen: the 24 sheets added late gave 41 crops to training. A blind gate on series 325 (the first
  edition, 198 new sheets, labels beside the grid lines) was written first, with two looks at 97.5%
  each. At stage 1, v3 made 0 false accepts in 184 (bound 1.98%) but read 49 of 96 labels (51%):
  safe, not sufficient. v2w made 3 false accepts there, and Tesseract 11. An 84-crop probe on 11
  other sheets of that series, not blind, found 36 accepted and none of them a neighbour value.
  After the gate, 107 of its 123 longitude crops proved to hold no label: the boxes reached only
  inward from the detected frame line, and the label is often printed outside it. Boxes reaching
  240 px both ways put a label in 116 of the same 123 crops. On these, v3 read 87 of 116 labels and
  accepted 1 wrong value in 120 (#120: `113ᴳ,60'` read as 115.6). These labels are ours, not
  blind, and the crops are spent, so this is exploratory. At that rate a 300-crop gate would pass
  about 3 times in 10. The window rule (§7) removes that wrong accept, but even with it v3 reads
  about 62% of series-325 labels, far under the 85% bar, so we do not run stage 2. A second gate (B)
  froze a detector in front of v3 and drew 300 new crops on 186 already-used sheets (§7): 71.1% read,
  1 wrong accept in 265 (bound 1.78%). Counting each sheet once (172 sheets), that bound is 2.73%,
  over 2%, so the safety half holds per crop but not under the worst-case sheet count. Gate B also
  leaves out 26 minutes-only labels as cut, which flatters coverage. Only 6 sheets of the series are
  still unused, so a later gate could use new crops but not new sheets.
- **The sheet gate's premise can be false.** It assumes the crop cut for a tick shows that tick's
  expected value. On a sheet the catalogue misplaces, or one whose labels are misprinted, it does
  not, and the gate counts a correct read of the print as a wrong placement (§8). Its model-free bound is therefore 1 of 179 sheets (upper 2.6%), not 0.
- **We changed a label because the reader disagreed, and were wrong.** After v3 flagged three
  crops, we set their labels to v3's values from a 2× view. At 6× one of them is a 3, not a 5. A
  label may change only after a full-zoom look and a check against the sheet's own geography.
- **A frame finder did not help.** Following Gede & Varga (2021) and Meijers & Schoonman (2024),
  we predicted the frame from the sheet's known size and rejected frames whose sides or diagonals
  disagreed. It passed its own checks on 47 of 220 sheets (21%) and fixed none of the problem
  crops, so we kept the simpler wide boxes.
- **Stacked labels are the main miss.** v3 reads them less often than one-line labels; a fix that
  joins the two lines did not improve validation coverage (§7).
- **One labeller.** The labels were checked only where a slip could show (§6). The 240 earlier
  labels have no recorded labeller.
- **Crops centred on expected ticks.** Errors in finding the tick are not measured here.
- **Gemini was added after gate 1.** It was never tuned on these crops, but its gate-1 rows were
  not pre-registered (gate 2 names it in advance).
- **Only the cheapest Gemini models.** We tested 3.1 and 3.5 Flash-Lite. The larger
  `gemini-3.8-flash`, which the audit used, is untested. Crops were sent without the audit's ×2
  upscale.
- **Our parser made one of Gemini's errors.** It read the malformed reply `17g690` as 17.69, within
  tolerance of 17.7. A strict parser gives 15 false accepts, not 16. Gate 2 uses the strict one.

## 10 Data and code

- Scripts are in `scripts/indochine100k/` of the VMA repository.
- The gates, with their commands and weight hashes, are `docs/research/tick-blind-gate.md`,
  `tick-blind-gate-2.md`, `tick-blind-gate-3.md` and `tick-blind-gate-325.md`. The series run is
  `tick-v3-all-sheets.md`; the stacked-label attempt is `tick-v4-stack-join.md`; the sampling note
  is `tick-few-label-evaluation.md`. What to try next, from the literature, is
  `tick-what-to-try-lit.md`; the frame finder is `tick-frame-325.md`. The series-325 attempts are
  `tick-edge-window.md`, `tick-whole-guard.md`, `tick-nn5-325.md` and `tick-sheet-gate.md` (with
  `tick-sheet-verify-lit.md`).
- The dataset holds:
  - the 1,500 blind labels (gates 1–3 and the two series-325 draws), as typed and as checked;
  - 240 development labels;
  - 2,226 machine-labelled training crops;
  - every reader's raw output;
  - SHA-256 sums.

  Its datasheet is `docs/research/tick-label-dataset.md`; it covers all four sets and lists the
  known issues. Zenodo DOI **[PENDING: rights check on the scans]**.

## Use of AI

*Follows COPE's position on authorship and AI tools and Springer Nature's rule on LLMs: tools
named, uses stated, the author responsible. **[CHECK]** wording against the venue chosen.*

- **Assistance.** Claude (Anthropic; Claude Code, models Opus and Sonnet, November–December
  2026) helped:
  - write the reader, training, sampling, labelling-page and scoring code;
  - run the experiments;
  - draft this text.

  The author set the questions and approved each pass rule before it was committed. The author
  checked the results against the repository and is responsible for all content.
- **No AI in the ground truth.** Every label in both blind sets was made by the author, on a page
  that showed no machine output. The label check in §6 was done by eye. No language model
  produced or corrected a test label.
- **AI under test.** Gemini 3.1 Flash-Lite and 3.5 Flash-Lite (Google) are readers under test,
  not assistants (§4, §6).
- **AI-proposed training labels.** Gemini 3.1 Flash-Lite proposed 107 training labels; the author
  confirmed or rejected each by eye (§7). None is a test label, and none was used in a gate.
- **Literature.** A Claude subagent read the sampling papers in §8 and drafted
  `tick-few-label-evaluation.md`; it marks which sources were read in full.
- **References.** Every reference was checked against the source; pages are given where cited.
  **[CHECK: Poms and the Geifman venue still open, see `claim-ledger.md`]**
- **Record.** The commit history keeps the order of rule, labels and scores, and each commit
  carries a co-author line naming the assisting model.

## References

- Arundel, S. T., Morgan, T. P., Thiem, P. T. (2022). Deep learning detection and recognition of
  spot elevations on historical topographic maps. *Frontiers in Environmental Science* 10: 804155.
  https://doi.org/10.3389/fenvs.2022.804155
- Bahgat, K., Runfola, D. (2021). Toponym-assisted map georeferencing: evaluating the use of
  toponyms for the digitization of map collections. *PLoS ONE* 16(11): e0260039.
  https://doi.org/10.1371/journal.pone.0260039
- Gurram, B. (2026). Valid per-field selective risk control for document extraction: three failure
  modes, a validity ladder, and when conditioning pays. arXiv 2608.14639.
- Lonkar, S. (2026). Human-centred, risk-constrained evaluation of financial document recognition:
  evidence, critical errors, and selective automation. arXiv 2611.02775.
- Anegawa, M., Shiku, O., Nakamura, A., Ohyama, T., Kuroda, H. (1995). A system for recognizing
  numeric strings from topographical maps. *Proc. 3rd ICDAR*, pp. 940–943. **[CHECK: page range
  from the scan's page numbers 940–942; confirm the last page]**
- Gede, M., Varga, L. (2021). Automatic georeferencing of topographic map sheets using OpenCV and
  Tesseract. *Proc. ICA* 4:38. https://doi.org/10.5194/ica-proc-4-38-2021
- Meijers, M., Schoonman, J. (2024). Mapping the edge: a novel approach to georeferencing historical
  map series. ICA Commission on Cartographic Heritage into the Digital, 18th conference, Bologna,
  pp. 268–280.
- Desolneux, A., Moisan, L., Morel, J.-M. (2000). Meaningful alignments. *IJCV* 40(1): 7–23.
  §2.3: the expected number of ε-meaningful events under the null is at most ε.
- Favretto, A. (2012). Georeferencing historical cartography: a quality-control method.
  *Cartographica* 47(3): 161–167. https://doi.org/10.3138/carto.47.3.1147
- Geifman, Y., El-Yaniv, R. (2017). Selective classification for deep neural networks.
  arXiv 1705.08500v2. **[CHECK: NeurIPS 2017 proceedings line not seen in the copy read]**
- Graves, A., Fernández, S., Gomez, F., Schmidhuber, J. (2006). Connectionist temporal
  classification: labelling unsegmented sequence data with recurrent neural networks. *ICML*,
  pp. 369–376.
- Heitzler, M., Gkonos, C., Tsorlini, A., Hurni, L. (2018). A modular process to improve the
  georeferencing of the Siegfried map. *e-Perimetron* 13(2): 85–100.
- Jaderberg, M., Simonyan, K., Vedaldi, A., Zisserman, A. (2014). Synthetic data and artificial
  neural networks for natural scene text recognition. arXiv 1406.2227v4.
- Li, Z., Guan, R., Yu, Q., Chiang, Y.-Y., Knoblock, C. A. (2021). Synthetic map generation to
  provide unlimited training data for historical map text detection.
  https://doi.org/10.1145/3486635.3491070 (arXiv 2112.06104; abstract read)
- Kim, J., Li, Z., Lin, Y., Namgung, M., Jang, L., Chiang, Y.-Y. (2023). The mapKurator system:
  a complete pipeline for extracting and linking text from historical maps. SIGSPATIAL '23 (demo).
  arXiv 2306.17059.
- Lê, Q. T. (2026). Blind by construction: verifying a georeferenced map series when the check
  shares the error. Preprint.
- Moisan, L., Moulon, P., Monasse, P. (2012). Automatic homographic registration of a pair of
  images, with a contrario elimination of outliers. *IPOL* 2: 56–73.
  https://doi.org/10.5201/ipol.2012.mmm-oh
- Milleville, K., Verstockt, S., Van de Weghe, N. (2022). Automatic georeferencing of topographic
  raster maps. *IJGI* 11:387. https://doi.org/10.3390/ijgi11070387
- Strauß, T., Leifert, G., Grüning, T., Labahn, R. (2016). Regular expressions for decoding of
  neural network outputs. *Neural Networks*. https://doi.org/10.1016/j.neunet.2016.03.003
- Poms, F., et al. (2021). Low-shot validation: active importance sampling for estimating
  classifier performance on rare categories. ICCV. https://arxiv.org/abs/2109.05720 (read in full
  by the subagent; **[CHECK]** by the author)
- Vaienti, B., di Lenardo, I., Kaplan, F. (2025). Georeferencing historical maps using local
  feature matching and Delaunay consistency. *Cartography and Geographic Information Science*.
  https://doi.org/10.1080/15230406.2025.2566789
- Weinman, J. (2017). Geographic and style models for historical map alignment and toponym
  recognition. *ICDAR*. https://doi.org/10.1109/ICDAR.2017.160
- Weinman, J. (2013). Toponym recognition in historical maps by gazetteer alignment. *ICDAR*.
  https://doi.org/10.1109/ICDAR.2013.209
- Yu, R., Luo, Z., Chiang, Y.-Y. (2016). Recognizing text in historical maps using maps from
  multiple time periods. *ICPR*.
- Uhl, J. H., Duan, W. (2021). Automating information extraction from large historical
  topographic map archives. In *Using Historical Maps in Scientific Studies*, ch. 20, §20.3.1.
