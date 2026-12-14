# Review round 6, seat R3: human computation, selective prediction, and the archive user

Manuscript: draft 10, "Georeferencing a map series by machine, and measuring the result: two editions of the Indochina 1:100,000". Read: `draft.md`, `supplement.md`, `claim-ledger.md`, `work/placement/ARCHITECTURE.md`. No earlier review read.

## 1 Summary

The paper describes a pipeline that places the two editions of the SGI 1:100,000 map of Indochina, where every stage can abstain and send a sheet to one person. It sets out a measurement design built on four parts: planted errors to bound each accept rule, fillers on typing pages, blind ground tests with rules written first, and a T/D label on every number. The paper is unusually candid. It says which numbers are development work, reports failed tests (Table 7), and corrects its own harm test (the matched 146.5 vs 140.1 m figure). The finds are real and useful to archives: 16 catalogue errors and a survey offset that the survey itself recorded.

From my seat, three things fall short of what the text claims. (a) The "abstain + planted errors" framing borrows the language of selective prediction and risk control, but the quantity measured is a different one, and the paper does not say how to get from it to the error a user meets. (b) The human-in-the-loop controls are designed against careless crowd workers. The risk here is a single expert who built the system and knows the design. The paper's own records show the person accepting planted errors on yes/no pages, but the main text does not report it. (c) The headline "about 9 hours for 567 sheets" mixes a development budget with an operating cost, uses a denominator that is not the pipeline's output, and leaves out the time that made the reference placements. Separately, the archive-facing promise (§11, "the result should travel with the map") is not yet met, and the paper says nothing about catalogue holders, colonial naming or reuse terms for derived points.

## 2 Strengths

- **T/D grading of every number** (§5, Tables 3-4) is the most useful habit in the paper, and other georeferencing studies should copy it. The claim ledger, with a rerun command per number, makes it auditable.
- **Zero-tolerance planted-error gate** (§5, §10). Dropping v8, v10 and v13b, each over a single planted cell, is real discipline, and Table 7 shows the gate doing work.
- **Honest harm-test correction** (§7): the paper reports the matched-correction figure that makes the automatic result look worse, and it names the training-split overlap (17 of 30).
- **Imagery-window displacement and the pull test** (§5, S10) are a thoughtful answer to anchoring, a known risk in annotation.
- **Storage as annotations over untouched IIIF scans** (§4) is the right design for archives: one fix re-places every sheet, and provenance can sit beside the image.
- **The operator's role is defined as "short list plus reason"** (§11, ARCHITECTURE "People handle the odd sheets"). This is a sound division of labour, and the routing reasons use one shared vocabulary.

## 3 Weaknesses

### W1 CRITICAL: what the planted-error gate measures is misnamed against selective prediction and risk control
*Location:* §2 "Abstention and planted errors"; §5 "Planted errors bound each accept rule"; §11 "Abstention needs a measured accept rate"; Abstract.

Selective prediction (Geifman and El-Yaniv 2017) and Learn-then-Test (Angelopoulos et al. 2025) bound the **selective risk**, P(wrong | accepted), on draws from the natural data distribution, with a held-out calibration set. The paper measures **P(accepted | planted wrong)**: the rate at which a rule lets a synthetic wrong answer through, where the errors are built by the authors (8 neighbour cells, W/E swap, 15-50 px slips). These are different quantities. Getting from one to the other needs (i) the prevalence of real errors (here about 16 misfiles in about 577 records, roughly 3%) and (ii) evidence that planted errors look like real ones. Real errors may not be neighbours: Kralanh (E) is 75-78 km off and misfiled in both editions, and Thakhek is a misprint that no plant models. The paper also has a natural-distribution estimate it does not connect to this: the blind harm test (0 of 30, bound 9.5%) is the closest thing to selective risk on the first edition.

Three statistical problems follow.
1. **Plants are not independent.** The 8 neighbours and the W/E swap of one sheet share one scan, one OCR read and one set of failure modes. An exact binomial bound on "0 of 1,568" or "0 of 4,352" (§7, S12) treats them as independent and is far too tight. The effective n is closer to the number of sheets, or should come from a sheet-clustered bound.
2. **Selection on the plant set.** v6, v7, v8, v10, v11, v12, v13 and v13b were each run against the same plant set, and the one that passed was kept (§7, §10). The plant set has become a development set. The bound reported for v11 is a post-selection bound. LTT handles this with fixed-sequence or Bonferroni testing over the candidate family. The paper should either do that or grade the plant-based bounds D.
3. **Zero-tolerance is a decision rule, not a risk bound.** "A rule that accepts any planted wrong cell is not used" is sensible engineering. It does not by itself say how often an accepted sheet is wrong.

*Fix:* Rename the quantity to "planted wrong-accept rate" and give its definition in §5. Add one paragraph in §2 that states the difference from selective risk. Report a sheet-clustered upper bound. Give the implied selective risk under the observed misfile prevalence, with that assumption stated. Either cite LTT for what it actually guarantees and apply a multiple-testing correction across reader versions, or drop the LTT citation. In the Abstract, replace "every rule that accepts a sheet is tested with planted errors" with wording that does not imply a bound on accepted-sheet error.

### W2 CRITICAL: the person's own accept rate on planted items is not reported, and the records show failures
*Location:* §5 "Typed sets carry fillers... Yes-or-no pages carry planted wrong items in the same way"; §12 "One person"; S10 departure (3); claim-ledger rows "Survey-key sitting not evidence" (16 of 16 yes, both plants accepted) and "Corner sitting" (1 of 1 planted value accepted).

The paper sets out planted items on yes/no pages as a control on the person, but it never reports how the person did on them. The ledger shows that on the 1:25,000 pages the person accepted both planted items in a survey-key sitting, and the single planted value on the corner page. S10 mentions only the second, as a "departure", and says it does not change a verdict. To a human-computation reader this is the central result of the HITL design. The same instrument that bounds the machine shows the human rubber-stamping under a run of yeses. This is the well-known acquiescence effect when plants are rare.

*Fix:* Add a table to §9 or §12: for every page type, the number of plants or fillers shown, the number caught, and the exact upper bound on the person's miss rate. Report the failures in the main text. Say which verdicts rest on yes/no pages, and for each whether its plants were caught. Raise the plant rate on yes/no pages, or switch them to forced-choice or typed answers. The paper's own timings (1.4 s per yes/no against 2.2 s typed) suggest typed answers cost little more.

### W3 MAJOR: fillers are drawn from easy items and guard against the wrong threat
*Location:* §5 "Typed sets carry fillers" ("a filler whose value the reader already fixed"); §7 "Typing" (10 of 10 and 8 of 8); Table 2 "Typing".

Gold questions in crowdsourcing (Hettiachchi et al. 2021) catch inattentive or adversarial workers. Here the worker is one careful expert. The live risk is systematic misreading of **hard** items: worn labels, turned false-origin labels, a missing "K". The fillers are exactly the items the OCR reader could read, so they are easier and may look different. 18 of 18 right gives a 95% upper bound of about 15% on the filler miss rate, and nothing about the declined items. The record shows that hard items fail in ways fillers cannot catch: one typed value was a slip found only by "a second look", and in another case a typed "500" was a misread of "550K" (ledger, "The disagreement"). The rule was then amended after the result.

*Fix:* State the bound (18 of 18, upper bound about 15%). Add a blind second entry on a random subset of the declined items, either by the same person after a delay or, better, by a second person. Report agreement on hard items. Draw fillers from previously typed hard items as well as reader-fixed ones. Until then, label the 34 typed sheets "placed from one unchecked entry" in the output metadata (see W6).

### W4 MAJOR: the operator is also the builder, the scorer of truth and the reference
*Location:* §4 "Division of labour"; §7 "Blind harm test" and "Corners"; §12 "One person"; §11 "What a person is for".

One person built the rules, approved every amendment, made the reference corners the detector learned from, clicked the disputed corners that settled the detector's amended verdict (19 of 26 sided with the detector), and measured the ground points. "Blind" here means blind to the outline and error, not to the design. The person knew plants existed, roughly how often, and had seen every first-edition sheet. The repeat test failed (3 of 20 over the limit), and 7 of 44 repeated points lay more than 500 m apart. For a median of about 200 m, that noise is not small. The amended detector result (26 to 7 of 382) rests entirely on this person's tie-breaking.

*Fix:* Say plainly in §12 that the person was not blind to the design, the plant rate or the sheets, and list which T results depend on the person as arbiter (detector amendment, harm test, all ground tests). Recruit one independent person for a small blind re-measure, for example 10 sheets of each edition's ground test and the 26 disputed corners, and report agreement. Until then, soften §11 "measures what the person does" to "measures what one person did".

### W5 MAJOR: "about 9 hours for 567 sheets" is not a fair operating cost
*Location:* Abstract (last sentence); §9 Table 6 and text; §13 ("One person spent about nine hours on 567 sheets").

- **Denominator.** 567 = 348 + 219 sheets *published*, most placed by earlier operator work. The pipeline's own output is 314 + 188 = 502 placed (154 of the 188 with no person). Per-sheet cost should use the run being claimed.
- **Window.** Table 6 covers 1-13 December. The 159 first-edition placements from grade lines, the second edition's earlier hand corners, the tick-reader labels (299) and the September-November calibration rounds all fall outside it. Yet those placements are the reference in the harm test and the source of the detector's training labels. The human cost of the training data is a real cost of the pipeline.
- **Kind of cost.** "Checking readers and detectors" (146 min) and much of "Checking placements" (257 min) is development and evaluation, not what a new series would need. The reader cannot tell the marginal cost of the next series.
- **Weak basis.** 334 of 560 minutes are inferred from answer gaps with a 120 s cap. Two click pages have no time. The ledger shows the figure moved from 468 to 560 minutes between drafts. Supervising the AI assistant, writing the rules and reviewing the code are left out. For a one-person system built by an LLM, that may be the largest human cost.

*Fix:* Split Table 6 into (a) operating cost for the packaged runs (typing, routed sheets, the flags a person must look at), per sheet *routed* and per sheet *placed*; (b) evaluation cost (blind tests, plants); (c) development cost; and (d) out-of-window labour that produced training and reference data, estimated even roughly. Give a sensitivity range for the cap (60/120/300 s). In the Abstract and Conclusion, replace the sentence with something like: "Operating the packaged runs took about X minutes of a person's time; evaluating them took about Y; the reference corners the detector learned from were made earlier and are not counted." State the AI-supervision exclusion in the Abstract-level claim, not only in §9.

### W6 MAJOR: the map user gets no per-sheet provenance or error record yet
*Location:* §11 "Implications for archives" ("VMA does not yet show it"); §11 "Use of the corrected maps"; Data and code (first bullet: "the automatic runs reported here are not yet published").

The paper's main argument for archives is that tested error should travel with the sheet. Today a user of maparchive.vn gets the operator's placement, not the pipeline's. They get no flag saying which sheets were typed, twin-confirmed or routed, and no error band. The S5 finding that air-photo sketches and mosaics carry the large errors (mosaics median 1,380 m) matters a lot to a user, and it is exploratory and invisible. The datum treatment (Clarke 1880 coordinates handled as WGS 84, plus a translation) is also not attached to any record.

*Fix:* Specify, in the paper, the per-sheet record to be written into each annotation, even if it is not deployed yet. Minimum fields: placement method (print / twin / typed / operator); stage versions and run id; checks passed and any warnings; correction applied (514/480 m) and datum treatment; edition-level tested error (median, p90 and tail share, with T/D grade); the margin's survey-source note as a risk marker; whether the sheet was in any blind sample; and the annotation version, so that citations stay stable when a correction changes. Publish the automatic runs as a separate, versioned layer before citing them as the result. A short JSON example in the Supplement would make the promise concrete.

### W7 MAJOR: catalogue holders, colonial context and reuse terms are not discussed
*Location:* §8 Table 5; §3; §11 "Use of the corrected maps" ("not for boundary questions"); Data sources (Esri, OSM).

- **Holders.** Sixteen errors in CartoMundi/IGN records, and two scans attached to the wrong record in Nakala (ledger), are findings that the holders should receive. The paper does not say whether they were told, and it should. A short "reported to" sentence and a link to the report would turn a finding into a correction others can use.
- **Colonial context.** The sheets were made by a colonial survey for administration and military use. They carry French transliterations ("Xieng-Thouang", "Pnom Koulen") and cover today's Vietnam, Laos and Cambodia, including contested borders. One sentence on naming (keep the printed names as data and link modern names, without overwriting them) and on boundary use would help, given the 200 m median and the 1 km tail. The "not for boundary questions" warning should sit in the per-sheet metadata, not only in §11.
- **Reuse of derived points.** Ground points were measured on Esri World Imagery and compared with OSM. Releasing those point sets as data may fall under Esri's terms and ODbL share-alike. Say what will be released and under which licence.

*Fix:* Add a short "Ethics and reuse" paragraph in §11 or §12 that covers these three points.

### W8 MINOR: count inconsistencies that a careful reader will trip on
- Abstract "routes 33 to one, plus 12 drafts" vs §1 contribution 1 "routes 45". Use one framing.
- §7 "For 50 sheets the reader declined"; S11 "46 go to the typing page"; Table 4 "38 sheets fixed by typed values"; run "34 from typed values". Reconcile the four in one sentence (50 declined, 46 to typing, 38 typed, 34 placed, 4 taken by the twin?).
- Table 6 per-sheet row "(348; 219)": label it as published sheets, or change it as in W5.
- Ledger row "310 appears twice": the draft's two 310 sets (no earlier ground click; no person on corners) were not checked for equality. Either check it or use different words in §6.

### W9 MINOR: the router's false-flag rate needs a cost framing for the person
*Location:* §6 "Router"; Table 3.
3.7% false flags on about 350 sheets is about 13 needless looks, cheap at the measured seconds per item. The 2 missed harm sheets (Kralanh (E), Pa-Kha (W)) cost a misplaced sheet each. State that trade-off in person-minutes against expected wrong sheets. That is the operating-point argument a selective-prediction reader expects, and the paper has the numbers for it.

## 4 Recommendation signal

**Major revision.** The engineering and the candour are strong, and the catalogue and datum findings stand on their own. The two CRITICAL items are framing and reporting, not new experiments. Rename and correctly bound the planted-error quantity against selective risk (W1). Report the person's own plant results, failures included (W2). The headline time claim needs restating as operating versus development cost (W5). A small independent second-person check (W3/W4) and a concrete per-sheet metadata spec (W6) would make the archive argument hold.
