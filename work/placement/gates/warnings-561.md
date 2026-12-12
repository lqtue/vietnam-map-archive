# Steps 5 and 6 of the 2nd-edition run: join check and relief check (rule, 12 Dec 2026, written before either is run)

Both are **warnings**: they are written on the sheet's record and shown to a person, but they do not change which
sheets go to a person in this run. Changing the routing needs a held-out test of its own.

## Step 6: relief check (frozen, from flagger run 1, never tuned since)
Source: `work/indochine-100k/terrain-grid-561.part*.json` (each sheet's own relief fit, made before the flagger).
**Warn** if the relief fit was not accepted, or the sheet's own offset is more than 250 m from the pooled shift
(+514 m E, -27 m N). Sheets with no relief fit (flat) get "no witness". Reported: counts; how many of the 14
sheets placed more than 50 m off carry a warning; how many of the others do.

## Step 5: join check, rebuilt from cached corner windows (new; no tile fetches)
The earlier join score needed rendered edge pictures (about 50,000 tile requests for this edition) and failed its
coverage bar on the 1st edition. This version reuses its scoring on pixels already on disk.
- **Pairs:** placed sheets whose frames share an edge (from `rect_km`). For each end of the shared edge where both
  sheets have a corner, take both sheets' cached 600 px corner windows (`corner-refine-561`).
- **Mapping:** each sheet's own automatic placement (its four corner pixels, bilinear onto its rectangle in grid km).
  Both sheets use the same grid and shift, so agreement in grid km is agreement on the ground.
- **Profiles:** along the shared edge, from 150 m to 2,000 m from the corner, every 10 m; darkness averaged across a
  strip 40 to 140 m inside each sheet; slow trend removed (25 samples).
- **Score:** the along-edge shift (within +-250 m) at which the two profiles agree best (normalised correlation).
  An end counts if its best correlation is at least 0.3 and both profiles have ink (sd > 2 grey levels). Pair score =
  median |shift| over counted ends; no counted end = "can't tell". **Warn** if the pair score is over 100 m.
- Limits: sees a tear along the edge only, not a gap across it; within 2 km of the corners only.

## Test of step 5 (score once)
- **Clean pairs:** both sheets placed and neither among the 21 "would be wrong" sheets. False warnings at most 10% of
  scored clean pairs.
- **Planted tears:** each clean pair again with one sheet's profile shifted 200 m along the edge (direction from seed
  20261212). Warned on at least 80% of scored planted pairs.
- **Coverage:** reported; fail if fewer than 50% of clean pairs are scored.
- Pass = all three. If it fails, it is still written to the record as "join check: not validated", and reported.
EOF
