# Tick harvest: how often the edge-read code finds and reads a printed tick

Written before the run.

PREDICTION: at least 60% of sheets get at least 2 accepted ticks per axis (what the audit needs).

KILL LINE: under 30% of sheets means the crop/tick-finding stage, not the OCR, is the main problem. Stop tuning OCR and report.

Note: read_printed stops at the first failed tick of a pair, so the attempts are what the audit
would try, not every tick on every sheet.

## Result (2026-11-30, 360 saved sheets, 2,063 tick attempts, Gemini stubbed)

Data: `work/indochine-100k/tick-harvest/attempts-merged.csv` (not committed; crops beside it).
Two workers ran, one from each end of the list; the merged file has one row set per sheet.

### Question
How often does the edge-read code find a printed tick and the local reader return the right grade?

### Answer
By failure stage (all attempts):

| Stage | n | share |
|---|---|---|
| accepted | 562 | 27.2% |
| local read empty | 1,132 | 54.9% |
| no tick found | 263 | 12.7% |
| local read rejected (not within 0.015 of target) | 94 | 4.6% |
| sheet not audited (no attempts) | 12 | 0.6% |

By axis: longitude accepted 562 of 1,142 attempts; **latitude accepted 0 of 868** (773 empty, 49 no tick, 46 rejected).

Per sheet:
- At least 2 accepted ticks on both axes: **0 of 360 (0%)**. Longitude alone: 239 sheets (66%). Latitude alone: 0.
- Some accepted tick (all longitude): 260 sheets. None: 100 sheets (24 of these had no tick found at all; 12 were never audited because the saved file lacks lines/corners/wgs84 or the database row is missing).
- "No tick found" is mostly on the B (120) and T (94) sides; L and R together 49.

Ten worst sheets (no accepted tick, most attempts failed): Kampot (E), Pailin (E), Takeo (E), Muong-Tè (W), Haut-Donnaï (E), Phnom Leach, Bac-Kan (W), Tourakom (W), Lao-Kay (E), Tchépone (E). Map ids are in the CSV.

Look at a latitude crop (Phnom Tabeng (E), L, 15.3): the tick is in the crop and a person reads "15G30" easily, but Tesseract returns nothing. Latitude ticks are located (94% of latitude attempts found one); the reader fails on them.

### So what
- Verdict against the kill line: **0% is under 30%, so the line is crossed on the number. But its reason does not hold.** The kill line blames tick-finding. The data say tick-finding works (87% of attempts found a tick) and the reader is the main loss (55% empty, all of latitude). Reading the line as "stop tuning OCR" would be wrong: a latitude-only reader fix is the one change that could move the audit from 0% to about the longitude figure (66%).
- The audit needs both axes, so today the local reader alone confirms no sheet. Gemini fallback was stubbed, so this is the local reader's floor.
- Not checked: whether any accepted longitude read came from a crop with no text (562 accepted crops, none inspected); whether accepted reads are right beyond the 0.015 target window (no truth labels); why the 12 sheets were skipped.
