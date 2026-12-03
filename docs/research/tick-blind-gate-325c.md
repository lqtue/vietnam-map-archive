# Series 325, gate C: the stack-join reader (written before any crop is fetched, labelled or read)

Committed with the draw. Nothing below changes after this commit.

**Question.** On new series-325 crops, does the stack-join reader (`tick-325c-candidate.md`) meet the gate rule? And,
whatever the verdict, what share of labels does it read safely?

**Why a new gate.** Gate B (`tick-blind-gate-325b.md`) failed on coverage: 71.1% read, 1 false accept in 265. The
candidate was built on gate B's misses and on the four other used sets, so its 89.8% on gate B is not a claim. Gate C
draws crops that no reader, rule or person has seen.

## Reader, frozen (sha256)

- `scripts/indochine100k/tick_stack_join.py` `595b121b9f1188b6b7677a50bb75d90c194a1f1a885cc7ad33550c89c6b0982a`;
- `scripts/indochine100k/tick_stack_score.py` `8c211d0b8de0ac38eea6ec671409a1001aad026d32b3b8a8270cee1cc33769d1`;
- v3: weights `tick-nn3/weights.pt` `cf91f5f5…`, `tick_v3.py` `eb8f3664…`, `tick_nn.py` `0d76d0dd…`,
  `tick_score_v2.py` `33d6e268…`; PP-OCRv5_mobile_det (paddleocr 3.7.0, paddlepaddle 3.3.1), as in gate B.

**What it does:**
1. The detector runs on the crop enlarged twice. Boxes are padded 4 px.
2. v3 reads the full crop, each box, and each stack join (a box pasted beside the box under it; a tall box split at its
   emptiest ink row first).
3. Values: only those within 1 grade of the expected tick. tau 3.0, guard −1.0, `whole=False`. A bare grade is
   accepted only when it equals the expected value.
4. Refuse on conflict: if the readings accept more than one value, the crop accepts none.
5. **New, set on used sets only:** a value accepted only by a box or a join must reach margin 4.0, not 3.0. This
   stops gate 3's #209 (`113G,30'` read as 113.8 from a box, margin 3.0). The cost on used sets is 1 right read on
   gate 3 and 1 on 325 gate A, and none on gate B. 3.5 would also stop #209. 4.0 is taken so the bar does not sit just
   above the one case it was set on.

**Development numbers (all used, not claims), at this setting:** 561 gates 1–3: 254/264, 249/265, 248/261 read; 0, 1
(#245, v3 on the full crop), 0 false accepts. 325 gate A: 101/133 (75.9%), 0/259. 325 gate B: 221/246 (89.8%), 0/265.

## Crops

`blind_sample_325c.py` `e243a22b…`, seed 20261204: 300 crops on 180 sheets (120 sheets with 2, 60 with 1; 114
longitude, 186 latitude). The pool has 917 crops (`tick-labels-325c-blind300.json` `610da31d…`).

Left out:
- the crops of gates A and B, 585 of them, both spent;
- the 11 probe sheets;
- the catalogue-fault sheets 35, 84, 85, 88 and 159.

Kept: the tick-nn5 training half, as in gate B.

Fetch: `fetch_325c.py` `64fbe627…`, from tiles.maparchive.vn only.

## Labels: y/n against a shown value (changed from gates A and B, at Tuệ's request)

`label_page_yn.py` `3349de71…` shows the crop and asks "Does the label say `25G,60'`?".

**Answers:**
- `y`: the print says the value shown;
- `Y`: the same, but printed as a bare grade with no minutes;
- `n`: not that value; Tuệ then types the printed value;
- `x`: no label at all; `c`: cut; `u`: can't read.

`n` does not mean "no label" here, unlike the blind page.

**What the page shows:** the expected tick, or on 54 of the 300 crops a planted wrong value (±0.2 or ±1 grade). The
page does not know which. The key (`tick-labels-325c-plant-key.json` `1a9fe0e8…`) is committed now and is never read by
the page. No reader output, file name or sheet reaches the browser.

**The risk this adds:** showing a value invites a y without reading. The planted values measure that.

**What the plants can't catch.** Suppose the print differs from the expected tick and Tuệ still answers y. The label
then equals the expected value, so the check by eye never sees it. A reader that accepts the expected value there makes
a false accept that is scored as a correct read.

The 54 plants are the only measure of this risk:
- 2 misses in 54 still allows a miss rate up to about 11% (95% upper bound);
- gate B had 4 of 246 labels that differed from the expected tick;
- one hidden false accept would move a 0-of-265 bound from 1.12% to 1.78%, and two would fail the gate.

So a pass here is weaker than a pass on blind typed labels, and the report will say so.

**Label check:**
1. A **planted value answered y** is a labelling miss, unless Claude's check by eye finds that the print really shows
   that value (a catalogue fault).
2. **More than 2 misses** of 54 means the y answers aren't trusted. Every y crop is then typed again blind on
   `label_page.py`, and the typed labels are used. Fewer than 3 misses: the y labels stand, and the miss count is
   reported.
3. **The check by eye covers:**
   - every label that differs from the expected tick;
   - every none and cut crop;
   - every planted crop.

   It is committed as `tick-labels-325c-checked.json` before any read. No reader is run before that commit.
4. Minutes-only labels are marked `c`, as in gates A and B, and are left out of the score.

## Scoring, once

```
work/ocr/.venv-local-vlm/bin/python tick_stack_join.py det  tick-325c <draw>
PYTHONPATH=… work/ocr/.venv-train/bin/python tick_stack_join.py read tick-325c <draw>
python3 tick_stack_score.py tick-325c work/indochine-100k/tick-labels-325c-checked.json      (tau_box 4.0, the default)
```

Scored: labelled and no-label crops (cut and unreadable left out). Correct: the printed label is accepted. False
accept: any other value on a labelled crop, or any value on a no-label crop.

## The rule (unchanged, one look)

Pass when both hold:
- the one-sided 95% Clopper–Pearson upper bound on false-accept crops is at most 2.0%;
- at least 85% of labelled crops are read correctly.

Each part is reported on its own, with the coverage's 95% interval and the bound counting each sheet once.

## Prediction, written first

- **False accepts:** 0 or 1 of about 265 scored crops (bound about 1.1–1.8%).
- **Coverage:** 80–89%. Gate B's 89.8% was tuned on gate B, and gate A's 76% came from crops with the old, narrow
  longitude boxes. Gate C uses gate B's boxes, so it should land between the two, nearer gate B.
- **Verdict:** about even odds of passing on coverage.

If it fails, nothing is tuned on these crops. The finding is then the blind safe coverage of this reader on series 325.

## Labels, y/n pass (2026-12-02, before any read)

Tuệ answered all 300 in 10.4 minutes (median 1.4 s per crop): 218 labelled (180 by y), 23 none, 48 cut, 11 unreadable.

**Plant check failed.** Of 36 planted crops that carry a label, 5 got the planted value: 3 by y (#82, #84, #253) and 2
typed (#7, #205). Claude's check by eye: all 5 prints show the expected value, not the planted one. So these are
labelling misses, not catalogue faults: 5 of 36, 14% (95% CI 5–29%). That is more than 2, so by the rule above the y
answers are not trusted. Typing was anchored too (#7, #205), so the typed answers are suspect as well.

**Lesson:** showing a value draws the eye to it. Gates A and B, typed blind, had no such check, but nothing showed them
the expected value.

**Why the misses happened.** Tuệ caught 31 of the 36 planted values. Each of the 5 misses was one digit off the print:
- #82: print 112G,60', shown 113;
- #84: print 17G,60, shown 17.4;
- #253: print 116G,60', shown 116.8;
- #7: print 11G,80', shown 12.8;
- #205: print 117G,80', shown 117.6.

A y took a median 1.3 s, against 3.5 s for a typed label and 2.1 s for gate B's blind typing. A y checks that the print
looks like the shown value. The misses came from every kind of plant (+1 grade 2 of 10, −0.2 2 of 11, +0.2 1 of 7,
−1 grade 0 of 8), so the cause is attention, not one kind of plant.

## Closed (2026-12-02, Tuệ: option C)

Gate C closes before any read. The rule allows no verdict on the stack-join reader.

**What stays true:**
- **No reader has run on these 300 crops.** They are still fresh for a later gate with blind typed labels. That gate
  would keep this draw and this reader, frozen as above, with new labels typed on `label_page.py`.
- **The finding is about labelling, not reading.** A page that shows the expected value takes 14% of planted wrong
  values (5 of 36). The blind design of gates 1–3, A and B is what keeps their labels free of the catalogue.

**Seen in the check by eye, before any read:**
- #35 is a handwritten `109°25` (to be scored as none);
- #98, #115 and #161 print values that differ from the catalogue (115G,60'; 113G,20'; 25G,20' against 23.2, the same
  pattern as gate B's #240);
- #150 prints a bare `25G`.

## Addendum, 2026-12-03: blind typed labels (written before any typing)

Tuệ chose (3 Dec) to run gate C as "the later gate" named above: **the same draw, the same frozen reader, new labels typed
blind**. Rules, crops, scoring and the pass rule are as written above. Only the labels change.

- **Frozen hashes checked on 2026-12-03 on main (`a37f2499`):** all match. That covers `tick_stack_join.py` `595b121b…`,
  `tick_stack_score.py` `8c211d0b…`, `tick_v3.py`, `tick_nn.py`, `tick_score_v2.py`, `blind_sample_325c.py`,
  `fetch_325c.py`, and `tick-nn3/weights.pt` `cf91f5f5…`.
- **Label file:** `tick-labels-325c-typed.json` `3d2d029d…`, built by `make_325c_typed.py` `225a3d2f…`.
  - It copies only the draw's fields: sheet, axis, side, target, box, crop.
  - Nothing comes from the y/n pass, so the page cannot show an old answer.
  - New order, seed 20261205; `orig` keeps the draw index.
- **Page:** `label_page.py` `6e1d28f2…`, key `325c`. This is the blind page of gates A and B: no value shown, no target,
  sheet, file name or reader output sent to the browser.
- **Label check:** as in gate B.
  - Claude checks by eye every label that differs from the expected tick, and every none, cut and unreadable crop.
  - Claude never changes a label because a reader disagrees, since no reader has run.
  - The checked file `tick-labels-325c-checked.json` is committed before `det` or `read` runs.
  - The y/n answers are not used, except to report how often they agree with the typed labels, after scoring.
- **Residual risks, reported with the result:**
  - Tuệ saw these 300 crops on 2 Dec, each beside a shown value, 3 of them planted wrong and taken. A typed label could
    come from memory, not reading. That seems unlikely after one quick look at 300 crops, but it can't be ruled out.
  - Claude looked at the 36 planted crops and at #35, #98, #115, #150 and #161, before any read.
- **Prediction, unchanged:** 0–1 false accepts, 80–89% read, about even odds of passing on coverage.
- **Page change after 4 of 300 answers (2026-12-03, Tuệ's request):** `label_page.py` `885bd8e0…`.
  - A minutes-only label can now be typed (`40'` or `'40`). It is saved with status `minutes` and is not scored,
    exactly as `c` was for minutes-only labels.
  - The grade alone with a trailing space (`14 `) now marks a bare grade, as Shift+Enter did; `14 0` stays 14ᴳ,00'.
  - The typed text is now saved as typed (it was trimmed).
  - Nothing about what the page shows changes: still no value, target, sheet or reader output.
  - The 4 answers before the change stand.
- **Second page change after 114 answers (2026-12-03, Tuệ's request):** `label_page.py` `d1b95047…`. A leading space then 1–2
  digits (` 4`, ` 40`) also marks minutes only; one digit means tens of minutes (` 4` = 40'). It was an error before.
- **Third page change after 138 answers (2026-12-03, display only):** `label_page.py` `6af35094…`. The axis the page already
  named is now a large coloured badge with its digit count and which edges carry its labels. Nothing new is shown.

## Blind typed labels and label check (2026-12-03, committed before any read)

Typed blind by Tuệ: 230 labelled, 38 minutes only, 19 none, 13 cut. 30.9 minutes in all, median 2.1 s per crop.

Check by eye (Claude), covering every label that differs from the expected tick and every none and cut crop:
- **4 labels differ from the expected tick.**
  - Three match the print, so they stay: #1 `113G,20'` (draw #115), #96 `115G,60'` (draw #98), and #84 a bare `25G`
    (draw #150).
  - #257 (draw #35) is a handwritten `109°25`, in degrees not grades. It becomes none, as set above.
- **19 none: all stay.** They show map interior, kilometre numbers or spot heights. #7 and #113 show part of a figure at
  the crop edge; they are kept as none, the stricter choice.
- **13 cut.** 11 stay. #207 and #293 show no longitude label at all, only a latitude label and kilometre numbers, so
  they change from cut to none, the stricter choice (as gate B did for #69 and #170).
- **Flag, not changed: #50 (draw #161).** Tuệ typed `23G,20`, which is the expected value. At 6× the second digit could
  be a 3 or a 5. Claude read `25G,20'` on 2 Dec, the same pattern as gate B's #240, sheet 51 W. The rule checks only
  labels that differ from the expected tick, so this one stands as typed. The result is also given with it as 25.2.

Result: 229 labelled, 22 none, 11 cut, 38 minutes only. **251 crops to score.** Minutes-only labels are 38 of 300
(12.7%), outside the score.

## Result (scored once, 2026-12-03)

```
tick-325c tau_box 4.0: correct 192/229 (83.8%, 95% CI 78.4%-88.4%), false accepts 0/251 [], bound 1.19%;
each sheet once: 0/164, bound 1.81%; PASS=False
```

| Part | Result | Rule | |
|---|---|---|---|
| False accepts | **0 of 251** (bound 1.19%; each sheet once 0 of 164, bound 1.81%) | ≤ 2.0% | holds |
| Read correctly | **192 of 229, 83.8%** (95% CI 78.4–88.4%) | ≥ 85% | **fails, by 1.2 points** |

**Verdict: fail, on coverage.** This is within the prediction (0–1 false accepts, 80–89% read). Nothing is tuned on these
crops.

- **The finding.** On series 325, the frozen stack-join reader reads about 84% of printed labels blind, with no wrong
  accept in 251. Unlike gate B, the bound holds even when each sheet is counted once.
- **#50 (draw #161) does not move the result.** The reader accepted nothing on it, so it is a miss whether the print is
  `23` or `25`. Tuệ typed 25.2 on the y/n pass and 23.2 blind today: the print really is ambiguous.
- **Minutes-only crops (38):** the reader accepted nothing on any of them.
- **The y/n labels, compared after scoring.** On crops labelled in both passes they agree on 211 and differ on 6:
  - 5 are the planted values taken on 2 Dec, now typed right (#7, #82, #84, #205, #253 in the draw);
  - 1 is #161.

  Typing blind removed the anchoring error.
