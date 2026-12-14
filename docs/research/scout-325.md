# 1st-edition scout (rule, 14 Dec 2026, written before any margin was read)

**What.** Each 1st-edition sheet's top and bottom margin (fetched from the tile cache, 0 network requests; local only),
read by the same local OCR as the 2nd edition (PP-OCRv5 mobile). One scout card per sheet:
- printed sheet number (`Carte de l'Indochine F^lle N° 121`) and half if printed;
- style: `k-labels` if at least 2 frame labels of the form `<number> K` are read, otherwise `unknown`;
- edition line (`Edition de <month> <year>`, revisions), survey team lines with years, the publishing service;
- the neighbour diagram (sheet numbers around the sheet), when read.

**Use in v1: descriptive only.** The cards feed the triage cards (style from the print, not the catalogue series) and
the lineage; no routing decision changes.

**Checks, reported as they come out:**
1. Coverage: share of sheets with a printed number read; share with style `k-labels`.
2. Agreement: printed number vs the catalogue's `sheet_number` (grid-325/halves.geojson).
3. As a misfile witness (for later use only): disagreements are listed against the 9 known 1st-edition catalogue
   errors. To be used in routing later, it must raise 0 false alarms on the sheets whose cell the print already
   confirms (reader verdict `fixed`), as the 2nd edition's margin check did (0 of 172).
