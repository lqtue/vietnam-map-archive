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

## Result (14 Dec)
- 218 sheets, 436 strips (124 read on this Mac, 312 on a Colab T4 through the OCR switch, setting `margin-v1`, same
  models; device recorded per strip). Fetch: 0 network requests (all tiles in the cache).
- **Parser fixes made after seeing reads** (patterns only, no cut-off): OCR writes `N°` as `N9 ` or `Ne`, and `0K` as
  `OK`. The first run reported 28 "disagreements"; all were `N9` read as the number 9.
- **Printed number:** 104 of 218 read. By half: E 86 of 97, whole 16 of 22, W 2 of 99. The number is printed on the
  eastern half only (the title runs across both halves), so the W halves have none to read.
- **Agreement:** 88 agree with the catalogue's sheet number, **0 disagree** (0 on the 157 print-confirmed cells).
  16 odd sheets with no catalogue cell print a number (Ya Li 156, Thakhek 112, Cua-Sot 96, Ban-Poung 108, Tuy-Hoa 174,
  Paksé 139, Cap Pak-Loung 40, Soukhouma 145, Quang Ngai 144, Poulo-Gambir 166, Ha-Lang 10, Savannakhet 121,
  Keng-Kabao 116, Bô-Kham 164, Van Trinh 120, Ma-Li-Po 1).
- **The number cannot catch the known misfiles:** on Kralanh (E) 159, Pnom Koulen (E) 159 bis, Vang-Vieng (E) 84,
  Oudong (E) 198 the print agrees with the catalogue's number. The catalogue's error is the **outline** it stores for
  that number, not the number. A witness would have to map number -> cell from the numbering scheme itself.
- **Style:** `k-labels` read on 110 of 218 (labels on the left and right frames are printed sideways and the read uses
  one rotation). Edition year read on 130.
- **Wired:** scout stages (margin fetch, read, cards) run first in the 1st edition's pipeline; triage cards take style,
  printed number, edition year and survey lines from them. Routing of both editions unchanged (`2026-12-14-corpus-e`).

## Sideways read (14 Dec, after the result above)

The same 436 strips, turned 90 and 270 degrees (setting `margin-side-v1`, Colab T4, 252 s,
`scripts/placement/margin_side_325.py`). K labels from both reads now count; the rule (two or more = `k-labels`) is unchanged.

- **Style:** `k-labels` on **184 of 218** (was 110); 34 unknown. 74 sheets owe it to the sideways read.
- The values read are round kilometre figures (75, 150, 300, 550 ...), which is what frame labels look like.
  **False positives were not checked.**
- Number, edition year and catalogue agreement are unchanged (104, 130, 88 agree, 0 disagree).
- **Wired:** stage `margin-side` runs between `margin-read` and `scout-cards`. Corpus run `2026-12-14-corpus-f`:
  routing of both editions and `corpus-sheets.json` byte-identical to the reference; 74 triage cards now say the style was
  read from the margin; 34 still take it from the catalogue. `verify --all` passes both editions and the corpus.

