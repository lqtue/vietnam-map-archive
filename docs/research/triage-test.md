# Stage 0 triage test: does the scout card sort sheets the way a person does? (rule, written before any data)

Written 9 Dec 2026. Nothing has been drawn, no card made, no sheet looked at for this test. Local only: nothing pushed, nothing written to the site.
Scope: **placement only** (which finder fits a sheet). Lineage, surveyors and dates are not scored here.
Parent: `work/placement/DESIGN.md` stage 0 ("card per sheet ... group sheets; route each group"; gate: cards against the person's blind reading on a random sample).
Card format precedent: `scripts/indochine25k/cards_25k.py` -> `work/indochine-25k/cards.json` (16 half-sheets, read by Claude on 8 Dec). This test uses a smaller card.

## Why the test is needed
Series and date labels barely predict how a model does on a sheet (Semap, R^2 = 0.043 between metadata and per-patch score; `~/Work/knowledge/lit/map-components-types-2026-12-09.md` §5, §9). So "this is a 1:100k sheet, send it to the tick finder" cannot be assumed. The grouping must be read from the sheet's frame and tested against a person on sheets nobody picked. No paper we found scores such a sorting (`map-components-types` §8 item 1; Banerjee et al. JCDL 2026 read at abstract level only, §11 there). MapEdge groups by series with settings a person writes (Meijers and Schoonman 2024).

## Fixed lists (set now, from the literature and our series; no edits after the draw)

**frame_class** (one value; the first that fits, in this order):
1. `not-a-map`: title page, index, legend sheet, photo, text.
2. `multi-sheet`: more than one map panel of equal rank on the scan (side-by-side sheets, a composite, a sheet index drawn as a map).
3. `city-plan`: a street or cadastral plan; squares or letters, no graticule or km values on the frame.
4. `graticule-neatline`: a rectangular frame whose edge carries latitude/longitude values or ticks (the Indochine 1:100k and 1:25k, Gede-type sheets).
5. `km-grid`: a printed rectangular grid with kilometre (or metre) values, with or without corner lat/lon (L7014, UTM and Bonne-km sheets).
6. `no-coordinates`: a frame, but no printed coordinates of any kind.
7. `no-frame`: cut, torn or unframed; the neatline is not visible.

**has_inset** (yes/no): a second small map inside or beside the main frame (location map, enlarged town).

**coord_kind** (one value for the main frame): `degrees` (Greenwich or unstated), `grads` (any meridian; says so if Paris), `km-grid`, `grid-squares` (letters/numbers, no values), `none`, `unreadable`.

**route** (one value):
- `ticks`: corner finder v2 plus the printed-value reader (`corner_finder_v2.py`, tick reader v3). For `graticule-neatline` with legible values on the edge.
- `grid`: the printed km-grid finder (`grid_place_561.py` family). For `km-grid` with legible values.
- `person`: everything else, and any sheet where the reader doubts. A card that says `unsure` counts as `person`.

`ticks` and `grid` are the **auto-finder routes**. `person` is the safe route.

## Population
All **public sheets of the VMA catalogue** (mixed series), read-only, listed once by the method of `scripts/indochine25k/blind_25k.py draw()`: a PostgREST read of `maps` with `status = public`, columns `id, slug, name, year, series_id, sheet_number, sheet_half, iiif_image, source_url` (service key from the main repo `.env`, never printed). If that key is not at hand, the public `/api/search?limit=5000` returns the same rows (`MAX_LIMIT 5000`, `src/routes/api/search/+server.ts`); either is accepted, the listing is written to `work/triage-test/catalogue.json` and its sha256 recorded in the draw log.
Rows kept: have an `iiif_image`, have a `series_id`. Rows dropped are counted by reason in the log.
**Excluded before the draw** (written to `work/triage-test/excluded.json` with reasons, sha recorded):
- the **build set**: 8 sheets chosen by hand to write and test the prompt (spread over frame classes; chosen and listed before the prompt is written; every sheet shown to the model as an example is in it);
- the 16 half-sheets whose cards fed the 1:25k card format (`work/indochine-25k/cards.json`, draw.json order 1-16);
- any sheet Tuệ has already read for a stage 0 or corner test, if its sheet id is in `work/*/answers*.json` or `check-answers.json` (list kept; this is a courtesy rule, not a second filter).

## Draw (seed written now)
- **Seed: 20261209.** List sorted by `slug`; `random.Random(20261209).sample(rows, len(rows))` gives the order.
- Take the first **30** in order, with a cap of **8 per `series_id`**: a sheet beyond the cap is skipped and logged. The next **10** (same cap) are **reserves**.
- A sheet is replaced by the next reserve only if its scan will not load or its long side is under 1,000 px. Every replacement is reported. A sheet the card or Tuệ finds hard is **not** replaced: that is the test.
- The draw runs once (the script refuses if `draw.json` exists), after the prompt is frozen (below), and writes `draw.json` with seed, row count, catalogue sha and per-series counts.

## Inputs both readers get (identical)
Per sheet, made once and saved: (a) the whole scan, long side 1,600 px, JPEG q85; (b) four corner windows, each 15% of the width by 15% of the height at native resolution (long side capped at 1,000 px, then shown at 800 px). Crops come from `fetch_crop()` (R2-first), never a raw curl to the IIIF region endpoint. Tuệ may open the full scan from a link; the model gets the five images only. Neither sees catalogue name, series, year or slug: the page and the prompt show an opaque number.

## Card (placement fields only; five)
`frame_class`, `has_inset`, `coord_kind`, `route`, and `why` (one short sentence, not scored; the model's is kept to read errors). No lineage, edition, neighbours or oddities.

## Model and prompt (frozen)
- **Reader: Gemini `gemini-3.8-flash`** through `work/ocr/scripts/gemini_client.py` (the repo default; rates in `work/ocr/prices.json`: US$0.75 in / 3.75 out per million tokens), thinking level `low`, temperature 0, JSON schema output with the fixed lists as enums, `GEMINI_STRICT=1`, one call per sheet, up to 2 retries on transport errors with the same input, no retry on a wrong answer. A failed or empty reply becomes `route: person`. Chosen over a Claude subagent because the sorting reader should not be the model that wrote this rule, the call log gives exact cost, and L7014 used it (`scripts/l7014/l7014_metadata_read.py`).
- **Prompt:** one file `docs/research/triage-prompt.md` (the fixed lists above, one definition line each, the order of the frame classes, the instruction "when in doubt answer `person`", no example from the draw). Developed only on the build set. **Frozen by a commit; its sha256 and the model string are recorded in this file's log before the draw.** No prompt edit after the draw, whatever the score.
- **Cost estimate** (a guess until the first calls are logged): about 8,500 input tokens (five images plus prompt) and up to 1,000 output tokens per sheet, so about US$0.010 per sheet; 40 sheets (30 + all reserves) about US$0.40; 40 build-set calls about US$0.40; total about **US$0.8**. **Hard cap US$3** for the whole test, counted by `call_cost_usd` from the call log; the run script stops at US$3 and says so. A tripled estimate still fits.

## Tuệ reads first (blind)
1. A local page (conventions of `work/placement/DESIGN.md` "Human pages": one job per page, keys not buttons, answers written at once). For each of the 30 sheets, in drawn order, it shows the same five images and the five fields as keys; Tuệ picks `frame_class`, `has_inset`, `coord_kind`, `route`. It logs **milliseconds per item**, the first-answer time and any change. No plants (these are readings, not yes/no on a proposal); no card is on the page.
2. The model runs **only after** `triage-answers.json` is committed (its sha256 in the log). The model's cards are not opened by anyone before that commit. Reserves are read by Tuệ only if a replacement was needed.
3. Tuệ's `route` is a direct judgment ("which finder would I use, or would I do it by hand"), not derived from the other fields; the derived route is also computed from Tuệ's fields and the card's and reported as a consistency check.

## Scoring (marks fixed now)
- **Per field:** exact agreement count out of 30 for `frame_class`, `has_inset`, `coord_kind`, `route`.
- **Route agreement:** k of 30, with the one-sided 95% Clopper-Pearson lower bound (27 of 30 gives 0.76; 24 of 30 gives 0.64).
- **Wrong auto route:** the card says `ticks` or `grid` and Tuệ's route is anything else. Reported as x of n (n = sheets the card sent to an auto finder) with the one-sided 95% Clopper-Pearson upper bound (for example 1 of 20 gives 0.22). Split in two: Tuệ says `person` (the dangerous kind) and Tuệ says the other finder.
- **Lost to a person:** the card says `person` and Tuệ names a finder. Reported, not a failure (it costs minutes, not wrong placements).
- Tuệ's `unreadable` or doubt answers are kept as given; they are not dropped.

## Pass, kill, in between
- **Pass (grouping can be automatic, with a person on `person` routes):** route agreement **27 of 30 or more**, **and** at most **1** sheet where the card says an auto finder and Tuệ says `person`.
- **Kill (grouping stays manual):** route agreement **under 24 of 30**. Report it as a result, with the per-field table.
- **In between (24 to 26, or 27+ with two or more auto-over-person sheets):** unclear. Stage 0 may propose groups, but a person confirms every group. No second draw to rescue it.
- Whatever the result, the per-series count of misses is printed, so a failure that sits in one series reads as that.

## What the test does not show
- Agreement with Tuệ is not placement quality; stage 1 gates test the finders.
- One reader (Tuệ) sets the standard, so any sheet class they misjudge is wrong in both. A second human on 10 sheets would firm it up; not planned.
- The cap of 8 per series flattens L7014 and the Indochine runs. The population is the catalogue as it is on the day of the listing.

## Order of work (each step ends in a commit or a file with its sha)
1. This rule committed (done by this commit; Tuệ's yes before step 2).
2. Build set (8 sheets) chosen and listed; `triage-prompt.md` written and tested on them only; prompt sha and model string added to the log below.
3. Listing, exclusions, draw (once).
4. Image prep for the 30 (+10 reserves).
5. Tuệ's page; answers committed with sha.
6. Model run; call log and cost; cards.
7. Score by one script, the marks above unchanged; result note appended to this file.

## Log
| Step | Value |
|---|---|
| Rule commit | (this commit) |
| Tuệ's yes to the rule | not yet |
| Prompt sha256, model string | not yet |
| Catalogue listing sha256, row count | not yet |
| Draw log sha256 | not yet |
| Tuệ's answers sha256 | not yet |
| Call log, total cost | not yet |
