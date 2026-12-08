# Does error follow lineage? 2nd edition 1:100k, sheet shifts from heights (rule first)

Written 8 Dec 2026, before any source note beyond the 27 blind-test sheets was read for this purpose.

## Why
The scout pass (stage 0) reads each sheet's lineage from its margin: how it was surveyed, when, and what was updated later
from air photos. If error follows lineage, the pipeline should route and correct by lineage group, between "one shift
per series" (blind to local error) and "one shift per sheet" (broke the joins in south Laos). The 6 Dec grouping of the
27 blind-test sheets (`blind-test-561.md`: mosaic and air-photo sheets far off) was made after the result: a lead only.

## Data
- **Error measure (independent of the notes and of Tuệ's clicks):** each sheet's own shift from the fit to modern heights,
  under the grid placement (`terrain-grid-561.part0/1.json`, accepted rows; shared shift +514 E, -27 N).
  Residual r = distance of the sheet's own shift from the shared shift, metres.
- **Lineage (to be read):** the margin note at the top left of each sheet with an accepted height fit, read from a crop by
  Claude, before looking at that sheet's r. Classes, fixed now:
  S = regular ground survey only; SU = survey with a part updated from air photos (hatched part); A = drawn from air
  photos only (sketch); M = photo mosaic; O = other or unreadable. Also kept: survey scale, survey years, update year.

## Test
1. **Air-photo vs survey:** r in A+M against S. Mann-Whitney, one-sided (A+M larger).
   - Pass: p < 0.05 and median r of A+M at least 1.5 x median r of S.
   - Kill: p >= 0.2 or median ratio under 1.2: the source class does not predict error from heights.
   - Between: unclear.
2. **Survey campaign (exploratory, no pass mark):** among S and SU sheets, does the survey-years group explain the own
   shifts? Report the share of variance between groups against a shuffle of the group labels (1,000 shuffles).
3. SU is reported on its own (the update may cover a little or most of the sheet).
4. The 27 blind-test sheets are reported both with and without (their grouping was seen before this rule).
5. Nothing changes on the site. A pass is a reason to test lineage routing on fresh sheets, not to move any sheet.

## 1st edition
Same question later: its margins carry a survey-sector key (surveyors, years). No height fit was run on it; the
error measure there would be the 20 blind-test sheets only (too few for a pass mark).
