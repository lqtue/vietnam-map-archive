# Series 561: where do placed sheets sit on the ground? (written before any click)

Committed with the draw and the items. Nothing below changes after this commit.

**Question.** The placement takes the printed Paris grades straight to WGS84 (`lon × 0.9 + 2.337°`, `lat × 0.9`), with
no datum shift, and fits the four corners with an order-1 polynomial. How far is a placed sheet from the ground, and is
there a shared shift (a datum)?

**Why.** The corner check (`edge-finder-561.md`) measures pixels only. This is the first check of series-561 placement
against a witness the placement never used.

## Witness

OSM features that should have lasted since the 1950s:
- **river confluences:** OSM nodes shared by two `waterway=river` ways with different names;
- **main-road junctions:** nodes shared by two `trunk`/`primary`/`secondary` ways with different names or refs.

Tuệ clicks the same feature on the old sheet, so the old position is read by a person, not by Claude.

## Draw (`osm_check_561.py`, seed 20261207)

- **Pool:** the 333 placed sheets (stored corners, empty verdict), less both halves of Phu Diên Châu, Ban Khana and
  Kralanh.
- **Sheets:** sorted by latitude and cut into 15 bands, two sheets drawn per band (30 sheets), so a north–south trend
  can show. The first draw took one sheet per band and gave only 38 items: two southern sheets had no named confluence
  or junction in OSM. So a second sheet per band was added from the same seed before any crop was fetched or clicked.
  The first 15 sheets are unchanged.
- **Items:** up to 4 features per sheet, at least 3 km in from the sheet edge and at least 5 km apart, alternating
  confluence and junction where both exist. The order is shuffled.
- **Windows:** each crop is 600 px (about 5 km), centred where the placement puts the feature, moved by up to 150 px.

## Page

- **Left:** today's Esri imagery (or OSM, key `s`) with a red cross on the feature, and its kind.
- **Right:** the old-sheet crop.
- Tuệ clicks the feature on the old sheet; `n` means gone or changed, `u` means can't tell.
- **Hidden:** the sheet, its name, the window origin and the predicted position.

## Scoring, once (`osm_check_561.py score`)

- **Per item:** the click goes through the live placement to a lon/lat, minus the OSM node, in metres east and north.
- **Shared shift:** the median east and median north.
- **Direction agreement:** the share of items whose offset lies within 45° of that shift.
- **Spread:** median, p90 and max, both raw and after the shared shift is removed.

## Rules

- **A datum shift is found** if the shift is over 50 m **and** at least 70% of items point within 45° of it.
- **The placement is good to 50 m once the shift is removed** if the p90 after removing it is ≤ 50 m.
- **No result** if fewer than 30 items are clicked (the rest gone or unsure).

## Prediction, written first

- A shared shift of 100–500 m, the same way on most sheets: datum found.
- After removing it: p90 30–80 m, because rivers move, OSM is rough in rural Laos and Cambodia, and corners are off by
  about 30 m (round 1).
- Even odds on "good to 50 m".

## Limits

- **One reader:** Tuệ. Claude chose no positions: OSM gives the modern point, and the old point is Tuệ's click.
- **Anchoring:** the crop centre is the placement's guess, moved at random. A reader may lean toward the centre; the
  modern picture and `n` are there to resist that.
- **Rivers move** and OSM nodes in rural areas can be tens of metres off. Junctions in towns are firmer.
- **The live placement uses the stored corners**, not the refined ones. The refined corners change positions by about
  10–30 m (median 3.2 px), well under the shift this check looks for.

## Frozen (2026-12-03, before any click)

- 30 sheets, 77 items: 52 road junctions and 25 river confluences. Five sheets gave no item.
- `osm_check_561.py` `9c159ebf…`; draw `404a74ba…`; items `4dd11a6d…`.
- Crops: 77 of 77 fetched from tiles.maparchive.vn, none clamped. The crop files stay untracked (`work/indochine-100k/osm-check-561/crops/`).
- OSM features were read with Overpass (maps.mail.ru mirror; overpass-api.de was over capacity). The answers are cached
  locally, untracked.
