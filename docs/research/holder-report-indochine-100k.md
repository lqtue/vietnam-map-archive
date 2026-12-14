# Report to the catalogue holder: Carte de l'Indochine 1:100,000 (draft, 13 Dec 2026, updated 14 Dec; not sent)

**For:** CartoMundi (IGN series 325, 1st edition 1900-47; series 561, 2nd edition 1947-59).
**From:** Vietnam Map Archive (VMA). **Status:** draft for Tuệ to read. Nothing has been sent.

## What we found
While placing both editions on the ground, we read the kilometre values printed at each sheet's corners and compared
them with the catalogue's footprint. On most sheets they agree. On the sheets below they do not. In every case the
scan itself carries the evidence; nothing here rests on our placement alone.

The printed grid: a Bonne projection, origin at Hanoi, cells 37.5 km wide and 50 km tall; each half sheet (W, E)
covers one cell. A few sheets in Cambodia and Laos count from a second (false) origin (across = 700 + x, up = 1000 + y)
and print their labels turned.

## A. Sheets catalogued in the wrong cell

### 1st edition (series 325)
| Sheet | CartoMundi fkey | Catalogue cell (x across, km) | Printed | Correct cell | Error | Evidence |
|---|---|---|---|---|---|---|
| Phu-Diên (W) | 31923 | -37.5 to 0 | (pair contradicts) | -75 to -37.5 | W and E halves exchanged (37.5 km) | corner km reader (disagree) and printed grade labels |
| Phu-Diên (E) | 31921 | -75 to -37.5 | | -37.5 to 0 | (pair) | as above |
| Vang-Vieng (W) | 32146 | -337.5 to -300 | | -375 to -337.5 | W and E halves exchanged | as above |
| Vang-Vieng (E) | 32145 | -375 to -337.5 | | -337.5 to -300 | (pair) | as above |
| Xieng-Khouang (W) | 31927 | -262.5 to -225 | | -300 to -262.5 | W and E halves exchanged | as above |
| Xieng-Thouang (E) | 31926 | -300 to -262.5 | | -262.5 to -225 | (pair) | as above |
| Kralanh (E) | 32060 | -187.5 to -150 | NE 225 K | -262.5 to -225 | true cell 75 km west | km labels and grade labels; Tuệ's blind look |
| Kralanh (W) | 32058 | -225 to -187.5 | SW 300 K | -300 to -262.5 | true cell 75 km west | Tuệ's blind look (SW 300, catalogue 225) |
| Pnom Koulen (E) | 32064 | -262.5 to -225 | NE 150 K | -187.5 to -150 | true cell 75 km east | Tuệ's blind look (NE 150, catalogue 225) |

### 2nd edition (series 561)
| Sheet | Error | Evidence |
|---|---|---|
| Kralanh (W), Kralanh (E), Banteai Srei (W), Banteai Srei (E), Khong (W) | 75 km from the printed cell | printed km values and ticks; blind checks |
| Plei Ku (E), catalogued as Ya Li (E) | 75 km, wrong title | as above |
| Ban Khana (W) | 37.5 km | as above |
| "Phnom Penh (W)" (IIIF id 2b6b8fad-f328-4f42-8fe2-21a8bc09d947), one of two records with this title | wrong title, right cell: the sheet is Prey Veng (W) | its cell (625-662.5 km E, 350-400 km N) lies between Phnom Penh (E) and Prey Veng (E), and the router confirms it; the margin prints "PREY-VENG" (local OCR of the top margin); its 1st-edition twin in the same cell is Prey-Veng (W). Found 14 Dec 2026 |

Kralanh is misfiled in both editions in the same way, which suggests the two records were made from one source.

## B. A misprint on the sheet itself (not a catalogue error)
| Sheet | fkey | What the sheet prints | What the paper shows |
|---|---|---|---|
| Thakhek (1st edition) | 31889 | west corners "112 K 5", east corners "75 K": a 37.5 km wide sheet | the frame is 6,370 px by 6,060 px, i.e. 52.5 km by 50 km at one scale (121.5 px/km): the west edge is at 127.5 km |

## C. Checked and found correct (listed so they are not reported by mistake)
- Battambang (E), Borikhane (W), Borikhane (E), Battambang (W): their labels look wrong only if read from the main
  origin; from the false origin they agree with the catalogue.
- Cao-Bang (W): its catalogue footprint is malformed (zero width), but the sheet is in the right place.

## How we checked
- Corner values were read by a local OCR reader whose accepts are bounded by planted wrong cells, and confirmed by
  Tuệ's blind typing with filler crops (all fillers right).
- The placements of the automatically placed 1st-edition sheets pass a blind ground test (30 random sheets, 89
  points: none worse than the published placement by more than 50 m).
- Records: `docs/research/km-reader-local-325.md`, `type-cells-325.md`, `type-odd-325.md`, `harm-test-325.md`,
  `work/placement/PLAN-100k.md`.

## Open before sending
- Confirm CartoMundi is the right recipient for both series, and the contact. (Tuệ.)
- Add the printed values of the three exchanged pairs and the 2nd-edition fkeys and catalogue cells.
- Decide whether to send page images of the corners (third-party scans; check the reuse terms first).
