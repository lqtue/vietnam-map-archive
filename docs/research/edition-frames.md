# Do the 1st and 2nd edition share a frame? (10-sheet look, 2026-12-04)

Exploratory. One reader (Claude), by eye, not blind. Margin images are third-party scans and stay local
(session scratchpad; not committed). Pairs: `work/indochine-100k/edition-pairs-10.json` (first 10 pairs
found by seed 20261204 whose 2nd-edition W and E halves both have a stored extent and whose 1st-edition record has
the same sheet number; where the catalogue held two 1st-edition records I took the first).

## Question
Does a 1st-edition sheet (1900–47, "whole") cover the same ground as the 2nd-edition W and E halves together, or as one half?

## What I saw
- **All ten 1st-edition scans are portrait** (about 5,000 × 7,300 px, aspect 1.40–1.55), the shape of one 2nd-edition half
  (e.g. Pursat W 5,052 × 7,466), not of the W+E union (which would be landscape).
- **Printed tick labels, read against the union of the two halves** (grades E of Paris; "left/right" = the frame edge,
  placed from a label and a scale of about 11,700 px per grade; reading error about 0.01–0.04 grade, 1–4 km):

| Sheet (no.) | 1st-edition edge read | 2nd-edition W half | 2nd-edition E half | Matches |
|---|---|---|---|---|
| Tourane (132) | left 117.73, right 118.11 | 117.33–117.72 | 117.72–118.12 | **E half** |
| Mu Gia (110) | right edge 115.0; top 20.0 | 114.21–114.61 | 114.61–115.00 | **E half** (right edge only) |
| Phan Rang (214) | right edge about 118.82; bottom 12.40 | 118.05–118.43 | 118.43–118.82 | **E half** (right edge only) |
| Saigon (221) | left edge about 115.76 | 115.76–116.14 | 116.14–116.53 | **W half** (left edge only) |
| Son Tây (48) | left 114.20, right about 114.60 | 114.20–114.60 | 114.60–115.00 | **W half** |
| Paksane, Gia Ray, Mahaxay, Hà Giang, Cheo Reo | not read | | | |

## Answer
- **A 1st-edition sheet has the extent of one 2nd-edition half, not of both.** Which half varies (E for three sheets,
  W for two). Tourane and Son Tây, where both edges were readable, match to within my reading error.
- Both editions print grades E of Paris on the same grid, so a 1st-edition sheet's corners should equal the matching
  half's corner grades. The frame is drawn differently (nested frame, graduation band, K-grid), so a frame finder
  built for the 2nd edition does not carry over.
- The catalogue's `sheet_half: whole` for the 1st edition is therefore not "both halves". The other half of the pair
  has no 1st-edition counterpart under that sheet number (the 1st edition has 221 cells, the 2nd 360).

## So what
- A 1st-edition sheet could be placed by copying the corners of its matching 2nd-edition half, then applying the same
  datum correction. Untested. It needs (a) a rule for which half a 1st-edition sheet matches (the printed edge labels
  decide) and (b) an OSM check on a sample.
- Five of ten sheets read; two of them on one edge only. This is a look, not a test. Kill: a 1st-edition sheet whose
  printed edges match neither half.
