# Why sheets are far off without a warning (15 December 2026, development: looked at after the blind tests)

## Cause
- **The frame is right, the drawing inside is wrong.** Printed corners sit on the neat line (six flagged sheets, four
  neighbours). Removing the 514 m datum correction makes surveyed and unsurveyed sheets much worse; neither class has a
  common offset left (medians under 50 m), so the correction is not the cause.
- **How the sheet was compiled.** 72 2nd-edition sheets have blind points (not one random sample: it includes sheets the
  river check flagged and their neighbours). 16 are over 600 m: 13 printed with no ground survey, 2 with only a rough one, 1 surveyed; 14 "Edition
  Provisoire". By source note, "air photos; photo mosaic" is worst: 7 of 10. In the two random samples alone, no ground
  survey 4 of 15 over 600 m, rough ground work 1 of 1, ground survey 1 of 33 (notes checked by eye, see below).
- **Why it was silent.** The pipeline places from the printed frame and numbers and never checks the drawing. The river
  check gives an answer only when windows agree, and a sheet wrong by different amounts reads "cannot tell".

## A warning from disagreeing windows
`why_off.py windows` keeps the river check's nine windows for all 556 public sheets (554 answer or not as in the sweep).
Rule, **picked from five tried, on these same sheets**: at least 2 windows answer and half or more say over 600 m.

| Clicked 2nd-edition sheets | Bad (over 600 m) caught | Good (300 m or less) warned |
|---|---|---|
| All | 13 of 16 | 2 of 43 |
| Without those the river check flagged | 8 of 11 | 2 of 43 |
| Random samples only | 4 of 6 | 2 of 33 |

It fires on 47 of 337 live public 2nd-edition sheets (28 with no ground survey, 2 rough, 16 surveyed, 1 not stated).
**Tested the same day on 15 sheets never clicked (`blind-test-windows.md`): it holds**, 7 of 10 warned sheets over 600 m,
1 of 5 not warned. It is now one reason for a warning in the draft labels.

## Draft labels, live public 2nd-edition sheets (`why_off_labels.py`; `river-check/labels-2nd.csv`, not sent anywhere)
- **Position warning** (117): no ground survey, the river check or the patch rule flags it, or measured over 600 m.
- **No problem found** (186): ground survey and the river check answers within 300 m. Not "correct".
- **Not checked** (34): the rest.

**Correction (15 December).** The margin reader garbles "régulier", and it missed "Levé du terrain" without it: 10 sheets
labelled "no ground survey" have one, and 2 more cite a rough one (`survey-checked-561.json`, all 108 notes read by eye).
The counts above are the corrected ones. The other direction (a surveyed label on an unsurveyed sheet) was not checked.

The 1st edition is not sorted yet.
