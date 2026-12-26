# Changelog

Vietnam Map Archive. The app deploys continuously to Cloudflare Pages, so a
version here is a marker rather than a build: the number goes up when something
structural changed — a rewrite, a new data layer, a re-cut of the routes — not
on a schedule.

**The numbering is not invented.** The first app labelled itself `v1`, `v2
stable` and `v2.1` in its commits; this repository's early commits label
themselves `v1` through `v3.3`, and there is a `VMA_v3.2` snapshot repo to
match. So the hand-drawn HTML app keeps **1.x–2.x**, the SvelteKit rewrite keeps
**3.x**, and everything after that continues from `v3.3` — the last number
anyone wrote down.

Versions 6.0 and 7.0 to 7.7 are written out in full, because that is the
architecture that exists today. Everything earlier is summarised; the detail is in `git log`,
and most of it has been replaced.

The plain-language version of this file is published at
[maparchive.vn/changelog](https://maparchive.vn/changelog); its source is
`src/routes/(editorial)/changelog/releases.ts`. Add a release to both.

Raw history: `git log --reverse --format='%ad %s' --date=short`.

| Version | Date | In one line |
|---|---|---|
| [7.7](#77--december-2026) | Dec 2026 | A faster site: static pages, less start-up code, IIIF level 1 crops, cite a box, the catalogue on phones; then reading words without an account, the 1:100,000 preprint, one search rule, one look |
| [7.6](#76--december-2026) | Dec 2026 | Explore rebuilt for phones (quick actions, year steps, Find maps here), share links carry the stack, short names and year slugs, a shorter home page |
| [7.5](#75--october-2026) | Oct 2026 | Map genre, subjects, depicted state and scan role are independent |
| [7.4](#74--september-2026) | Sept 2026 | A sheet is addressed by its name: `/catalog/plan-de-la-ville-de-saigon-1799`, with every uuid link still landing |
| [7.3](#73--september-2026) | Sept 2026 | One page per sheet: the scan itself moved onto the catalogue record, and `/scan` stopped being a public address |
| [7.2](#72--september-2026) | Sept 2026 | A survey is one thing: 514 sheets on the map as two layers, and a page for every sheet a survey contains, held or not |
| [7.1](#71--september-2026) | Sept 2026 | The scan tools renamed after what they do, and split by the job in front of you |
| [7.0](#70--september-2026) | Sept 2026 | Sixteen pages instead of twenty-three, one design system with dark mode, a front page that costs nothing, and OCR that can measure itself |
| [6.0](#60--august-2026) | Aug 2026 | A job queue and a worker, layered source, status transitions inside Postgres |
| [5.2](#52--june-2026) | Jun 2026 | `/explore` and `/trip` |
| [5.1](#51--may-2026) | May 2026 | One layer stack, a mobile viewer, bulk upload and scout |
| [5.0](#50--april-2026) | Apr 2026 | Route groups, `MapShell`, a unified catalogue, the OCR pipeline |
| [4.1](#41--march-2026) | Mar 2026 | Admin pipeline, blog, the first vectorization |
| [4.0](#40--february-2026) | Feb 2026 | Supabase, accounts, stories — the map became a platform |
| [3.4](#34--january-2026) | Jan 2026 | View modes, core modules pulled apart |
| [3.3](#33--december-2025) | Dec 2025 | Undo/redo, shareable links, the trip page |
| [3.0](#30--october-2025) | Oct 2025 | Rewritten in SvelteKit |
| [2.1](#21--june-2025) | Jun 2025 | A time slider |
| [2.0](#20--april-2025) | Apr 2025 | First stable public site |
| [1.0](#10--april-2025) | Apr 2025 | One `index.html` and a folder of scanned maps |

---

## 7.7 — December 2026

Live 2026-12-14: PRs #148 to #159, and the image Worker redeployed with IIIF level 1 on (version
fdcadaa0; rollback bdecbcc0). No migrations. Speed numbers are from this Mac and noisy; Cloudflare
real-visitor numbers are the judge.

**Speed.** Sheet pages read in parallel behind a 5-minute edge cache (#149). The home page (#150)
and the text pages (#152: about, changelog, research, blog, contribute, directory) are prerendered;
#152 also restores Cloudflare visit counting, blocked on static pages since #150. Explore starts the
opening sheet from the route load (#151) and loads less code at start (#155: 529 → 404 kB gzip on
phones; palette, Vietnamese dictionary, tour, story player and others load on use).
`scripts/check-startup-js.mjs` fails the build past 445 kB (Explore) or 135 kB (home). iPhone Safari
shows the home strip's thumbnails (#148).

**IIIF level 1.** The image Worker cuts any region from the tile pyramid it already holds (#153,
switched on by #154): `/iiif/<id>/x,y,w,h/<size>/0/default.jpg`, capped at 2 Mpx (`maxArea`).
Every one of the 1,532 maps in use has a full pyramid; the 61 archived 1:25k sheets have none.
Viewer tiles do not change.

**Explore (#156).** Cite a box: right-click (desktop) or Share → "Cite a box on this sheet", drag,
and get a crop link on the map's uuid (never its slug), a citation line (maker, title and date, box,
holder, sheet page, link, access date; missing parts left out) and a link back to the spot. Share
is the one entry for both. Split view holds exactly two sheets, one year bar per half, Left/Right
rows with a swap button. The opacity button acts on the top map in view and says which; it is off
in split.

**Catalogue (#157, #158).** One-line title on every screen, Explore's search, filter and two-handle
timeline, and on phones Explore's Browse all rows (a tap opens the sheet page). Browse collections
is four tabs: Series, Area, Region, Held by. `/api/search` returns `short_name`. Phone page 11,646 →
5,611 px. Loading cues site-wide: a top bar after 150 ms, skeleton rows, a spinner on the scan, a
busy Retry.

**Old tabs (#159).** `kit.version.pollInterval` 5 min; once a new version is out, the next in-app
link loads the page whole.

Checks at merge: `npm run check` 0/0, 562 pure tests, 60 browser tests against the built site, CI
green; live checks after each deploy.

### Added to 7.7 by 2026-12-25 (PRs #161 to #186)

One migration: 130, additive, applied before the deploy.

**Reading words without an account (#183).** `/contribute/read`: three crops a round, one with a known
answer; two visitors must agree and staff approve. Turnstile per round, no name or IP address stored.
The keys are read through `$env/static/private`: the dynamic kind comes back empty on Pages.

**The 1:100,000 preprint (#182).** "Precise but not accurate", EarthArXiv,
[doi:10.31223/X54N9M](https://doi.org/10.31223/X54N9M), not peer reviewed; data and code at
[doi:10.5281/zenodo.25566719](https://doi.org/10.5281/zenodo.25566719). Blog post in English and
Vietnamese. "Load all sheets" draws a whole series at any zoom, for any reader (#181, #182).

**Search (#167, #172).** One query rule for the three map searches: accents fold, a place matches
under its old and English names, best match first, stricter map-text matches. Results open at the
right place, and searches and clicks are counted.

**Explore.** The opacity button fades a series too (#171); a mark on sheets with a position warning
(#173); a rotation hint on desktop and no rotation on phones (#178).

**Catalogue (#174, #175).** Laos, Cambodia and southern China as places, with their provinces; sheet
page titles carry the year.

**One look (#164).** One line weight, square corners, one text-page layout; Share and Cite on one
screen with seven citation formats. Report a problem and the release banner (#176, #180), home hero
(#169, #177, #179), About as tiles (#162, #163), December post (#161).

**Fixes.** The tile-caching service worker is retired (#165); an unused heading font is no longer
preloaded (#166); the story map stays drawn past stop 1 (#168); an OCR re-run no longer stores a word
twice (#170). Instructions refreshed (#184).

**Maps.** 67 maps of Saigon and Chợ Lớn published (collection "Saigon maps"): 1,416 public of 1,661 in
the catalogue. Not georeferenced yet. Blog post `sixty-seven-maps-of-saigon-2026-12`. Corrected 26 Dec: one
scan showed Ouidah, not Saigon, and is a draft again, so 66 and 1,415.

**Infrastructure (2026-12-25).** Tiles are served from R2 without the Worker. `iiif.maparchive.vn` is
now a custom domain of the `vma-tiles` bucket, and a URL Rewrite Rule sends full square tiles and the
200, 400 and 800 px previews to `/tiles/…`; `info.json`, edge tiles, crops and odd sizes stay on the
Worker through its routes. Addresses do not change. In scripted visits 273 of 309 image requests
skipped the Worker; 480 requests on 60 random public maps all answered. The aim is the free plan's
100,000 requests a day, which ran out on 2026-12-04. Way back: turn the rule off. Rules and traps:
`docs/guides/admin-tooling.md`, *Tiles without the Worker*.

`info.json` no longer lists thumbnails in a number OpenSeadragon takes for zoom levels, which drew
some maps stretched or misplaced there (10 of 60 sampled; #186, Worker version 3424df05, rollback
fdcadaa0). VMA's own viewer was not affected.

## 7.6 — December 2026

Live 2026-12-13: PR #145 (e6d8c9e0) and PR #146 (ecae076d); migrations 127, 128 and 129 in
production. The work started from usage, not a plan: `map_opens` and Cloudflare Web Analytics, with
the bulk-run hours removed, showed about 140 real visits a day, a quarter on phones, and the Saigon
and Hà Nội city plans as what readers open most.

**Explore on a phone.** It opens on the 1959 Saigon plan (no start chooser). A bar names the top
sheet with ‹ › to step through the maps of the same place by year; the other years are looked up on
the first tap, not on arrival. The bottom tab row became one bar ("Tap to see / hide / go back to
quick actions") over a sheet of tiles in four groups, each tile one panel. Opacity is a droplet
button stepping 100 / 75 / 50 / 25 %. No zoom or north buttons, and rotation is locked, on every
screen size in Explore.

**Finding maps.** A pill, "Find maps here" (or "Zoom in to find maps"), appears when the view leaves
the open sheet; it asks the server only when tapped, and counts survey sheets as maps of a place.
Right-click "Find maps here" on desktop uses the same path. One search field, "Search maps or
places…", filters the list locally and sends the place lookup only on its own row. Maps of this
place, Series and All maps fold as sections, with a year timeline that follows the open list.

**Layers and links.** Rows use short names, mark the map in charge, dim maps out of view and offer
"Remove maps not in view"; Traced and Studio moved into the row's ⋯ menu, which was rebuilt as
grouped rows. Side-by-side gives the lower half its own year bar. `?map=` carries up to four sheets
in order plus `&view=split|lens`; the camera hash is shorter (`#@10.7765,106.701,15z`). A Share
tile (phone) and button (desktop), and Saved maps for a signed-in reader.

**Names and addresses.** Migration 127 adds `maps.short_name` (≤ 40 characters); 128 fills it for
39 long titles, approved by the owner; the year bar and phone lists show it. Migration 129 re-mints
87 slugs as year + short name (`1968-sai-gon`); the 088 trigger keeps every old slug in
`map_slug_aliases`, `/catalog/<old>` 301s, and since #146 `/explore?map=<old>` opens its sheet too
(the page had re-matched the old word against its list).

**Chrome and pages.** `--border-hair` (1px) is the default for chrome; hover is a grey tint inside
`(hover: hover)`; yellow is kept for a control that is on and for states and legend categories. The
phone header is VMA · search · ☰ at 46px, with theme and Sign in at the top of the menu, which
regroups 17 rows into 12 with a four-step type scale. The front page leads with "Start with a city",
four short steps and a two-column band (about four phone screens, from eight), and its hero split
follows the pointer. Page names match across menu, footer and the search window. The rules are in
`docs/guides/design-system.md` §Chrome, Dec 2026.

Checks at merge: `npm run check` 0/0, 533 pure tests, the browser suites (smoke, explore, series,
catalog, screens, i18n) against a local server, and CI green.

## 7.5 — October 2026

Migration 116 is in production; the app changes went live 2026-10-07.
Seven primary map genres replace the mixed form/extent vocabulary. Controlled
subjects, depicted state and image content roles are independent. Previous types
and source-backed classification notes remain available; ambiguous originals are
marked for review. Old ingest type names normalize to canonical values.

Three navigational charts became hydrographic, one administrative map became
thematic, Coffyn's proposal is explicitly marked proposed, and two L909 versos
have index roles. Six ambiguous originals await native-legend review. Migration
115 remains pending and was not included in this schema push.

The editor uses the canonical vocabulary and offers subjects/state/evidence.
Selected OCR text wraps in the bottom bar and has a multiline edit field; canvas
boxes no longer overlay captions on the original lettering. SQL checks, linked
schema read-back and type checking verify the migration and local integration.

## 7.4 — September 2026

### October 5, 2026 — Province coverage

Migration 111 adds `maps.regions` and `regions_2025`. Catalog Area filters, counts and the table use all listed provinces. The bbox backfill uses a 10% share of sampled Vietnamese land for normal sheets and 2% with a 40×40 grid for sheets spanning over 2° on either axis. Wide sheets retain no dominant province. Final database read-back found 933 maps with lists (392 spanning multiple provinces), 566 without lists (325 without a bbox), and no dominant province missing from its list. These are modern locators, not historical administrative claims.

**Current.** Every sheet was addressed by its uuid —
`/catalog/787439c7-8015-496d-a458-df61b89a4391` — which is the URL a reader is
asked to paste into a message, and which says nothing about what is on the
other end. Migration 088 gives each sheet its name.

### The rule, and why a collision takes the year

- **`maps.slug`, minted in Postgres** (`map_slug_base` folds the name the way the gazetteer folds a
  place name; `map_slug_mint` picks a free address). Deliberately **no client-side slugifier** to be
  its twin — the gazetteer key needs one because a label on screen has to find its place page
  without a round trip, but nothing needs to *guess* a sheet's address: every row that can link to
  one already carries what the database minted.
- **Measured before it was designed.** 147 of 153 names were already unique, and all six colliding
  groups were the same place in a different year — Vinh Yen 1906 and 1919, Plan de la ville de
  Saigon 1799 and 1878. So the disambiguator is the **year**: `vinh-yen-1906` tells a reader which
  sheet they have, `vinh-yen-2` tells them only that it was second in the door. A bare counter is
  the last resort and applies to exactly **one** row on today's corpus — a second *Quang Yen 1904*
  that shares its name, year, holding institution and source URL with the first, and is very likely
  a duplicate record rather than a second sheet.
- **When a name collides, neither sheet keeps the bare slug.** Both take the year. There is no
  honest basis for crowning one; `/catalog/vinh-yen` would claim to be *the* Vinh Yen map while
  being one of two, chosen by upload order; and it stays stable as the archive grows, because a
  third Vinh Yen then renames nothing. Under first-one-wins the clean URL is decided by upload order
  and every later sheet inherits a number for good.
- **A slug is minted once.** Renaming a sheet does not re-address it — a title is edited for a typo
  or a fuller transcription, and a URL that moved with it would break links already shared, silently
  and after the fact. Re-addressing is deliberate: set `slug` to null and the trigger mints a fresh
  one.

### Nothing that was ever published dies

- **`map_slug_aliases`** holds every address a sheet has answered on — a bare name it was demoted
  off, or one retired by a deliberate re-mint. `/catalog/[id]` resolves slug → alias → uuid and
  **301s** the last two, so every link minted before September 2026 still lands and says where it
  went.
- `?map=` accepts all three shapes (`resolveMapRef`, moved to `$lib/data/maps/resolveRef.ts` — it
  was a pure two-line lookup sitting behind an import of the OpenLayers layer store, so no
  browser-less test could reach it). The uuid branches are not dead code: a label hit and a
  footprint submission reach the UI carrying only `map_id`, and a uuid there is a working 301 rather
  than no link at all.
- `/api/*` stays on uuids. The slug is an **address**, not an identity: it can be re-minted and a
  collision can move it, so it is never a foreign key and never a join key.

### Two bugs the tests caught

- **The demotion silently did nothing.** `map_slug_mint` excludes the row it is minting for, so an
  incumbent asked to give up `vinh-yen` was told its own address was still free and handed straight
  back what it came to surrender. The fix is an explicit `p_forbid`; the test that pins it asserts
  the *incumbent* moved, not just that the newcomer got a year — get only that half right and the
  archive looks correct while every link to the older sheet has quietly moved.
- **`slug` would have been a required field.** `supabase gen types` marks a NOT NULL column with no
  default as required in `Insert`, which would have forced both map-creating routes to compute a
  slug client-side — the duplicated rule this migration exists to avoid. The column carries
  `default ''` for that reason alone; `''` is never a value the mint can return, so it is a
  sentinel, and if the trigger were ever disabled the second row through would fail the unique index
  loudly.

## 7.3 — September 2026

Two pages showed one sheet. `/catalog/[id]` had the title, the
date, the creator, the places, the rights and a URL worth pasting, and a picture
of the scan 157 pixels wide. `/scan?mode=inspect` had the scan at full
resolution and told you nothing about it. They are one page now.

### The scan is on the sheet's own page

- **`SheetZoom.svelte`** (`features/catalog/`) — the still, and the tiled IIIF image behind a click.
  `ImageShell` is **dynamically imported on that click**: /catalog/[id] is server-rendered for
  crawlers and most visits never zoom, so OpenLayers stays out of the first paint. Full screen is a
  CSS state on the same instance, with the view re-fitted on the way in and out;
  `requestFullscreen()` is not used, because it is refused for non-video elements on iOS Safari.
- **The still was the stored thumbnail at whatever width the sheet was mirrored with.** For
  `1707c017` that is **157 px**, drawn across a 56 rem column. It asks for 800 through `atWidth` now
  and steps down if that width was never written.
- **There is no "just link the full image".** A level0 sheet 404s every size it did not mirror —
  `/full/max/`, `/full/1249,937/` and the three its own `info.json` advertises, all verified against
  the live bucket. The tiles are the only way to see it whole, which is why the answer is a viewer
  rather than an `<a>`.

### `/scan` is staff-only

- **No default mode.** `/scan` with no mode, and any mode that is not in `$lib/core/scanModes.ts`,
  is redirected to `/catalog` by `hooks.server.ts`; `?map=<uuid>` becomes `/catalog/<uuid>`, so the
  address every bookmark, the /explore action strip and the catalog drawer used keeps the sheet it
  named. 302, not 301: the path is still live for the staff modes, and a cache careless about the
  query string would take them with it.
- **An unknown mode used to fall through to inspect**, which is public — so a typo in a mode name
  looked like it had worked and quietly showed the wrong surface. That fallthrough is the redirect
  now. The mode vocabulary lives in one module because two files read it: the hook that redirects
  and the dispatcher that renders.
- `?mode=inspect` stays, unlisted, and is gone from the footer, the Tools menu, the command palette
  and /directory. Its remaining job is a **draft**.

### A draft sheet has somewhere to land

- `/catalog/[id]` resolved published rows only, so retiring `/scan?map=` would have sent every draft
  to a 404. It serves a draft to a **signed-in** reader now, with a banner saying so and `noindex`;
  anonymous still gets a 404 rather than a redirect to sign in, which would confirm the id exists.
  That is the line **migration 063** already draws on `maps` itself — open contribution means a
  volunteer legitimately works on unpublished sheets, and anonymous is the boundary that matters.
- Two buttons that had become one destination collapsed: the /explore rail's *Scan* and *Share*, and
  the catalog drawer's *Image* and *Share page*.

## 7.2 — September 2026

The archive learned the difference between what it **holds** and
what a survey **contains**, and the gap turned out to be most of the corpus.
Two migrations, three routes, no new dependency.

### A survey is a thing now

- **`series_sheets` (mig 083)** — one row per sheet a survey contains, held or not. Status is
  derived from `held_by`/`source` and never stored: `held_by` set is held, `source` alone is a scan
  somebody has located, neither is a gap. 706 rows: L7014 627 cells (461 / 123 / 43), Indochine 79
  (59 held).
- **`map_series` counts cells, not rows (084)**, and gains `survey_sheets` as the denominator. The
  Indochine survey holds three cells in two printings each, so /explore had been saying "56 sheets"
  over 53. **085** rebuilds 083's check constraint, which was null-blind and had never once fired —
  `held_by = 'map'` against a NULL `held_by` evaluates to NULL, and a CHECK rejects only false.
- **L7014 is one row in /explore, and one layer on the map.** The pre-tiled mosaic and the nine
  hand-placed city sheets are complementary, not alternative: the mosaic's hole over Saigon *is*
  what the city sheets cover. `buildSeriesRows` folds a raster archive together with the database
  series it declares itself `halfOf`, so one tap adds the survey and the row reads *461 of 627
  sheets*.
- **A survey is one stack row too.** It was two — mosaic and city sheets, an opacity slider, an eye
  and an × each, two of the ten stack slots — so editing one survey meant editing two layers in
  step, and the halves could be dragged apart. `RasterRef` and `SheetsRef` are now one `SeriesRef`
  carrying `parts`, and `LayerRenderer` gives each row two z-slots so the warped sheets still draw
  above the mosaic's pixels. A stack saved before this reads back through `readOverlayRef` (each
  half as a one-part row) and `foldLegacyOverlays` (the pair merged in the higher of their two
  positions, keeping its opacity); a survey saved as its sheets half alone comes back with the
  mosaic under it.
- The `?map=` written when a layer is removed is the topmost **sheet**, not the topmost row. A
  series left on top has no catalogue row, so its synthetic id reached the URL as a share link that
  opens an empty page.
- **`?series=<key>`** — the counterpart of `?map=<id>`. The layer stack lives in localStorage and
  had no address, so a survey was not something you could send anyone. Takes either half of a folded
  row's key, carries no camera of its own, and is consumed once applied.

### Every sheet a survey contains has a URL

- **`/catalog/series/<key>`** and **`/catalog/series/<key>/<number>`** — 452 mosaic cells were
  drawable on the map and invisible in every list and every search, because they have no `maps` row.
  Unheld sheets get a page too, carrying `noindex`: useful to a researcher, not something to compete
  in search with the sheets that exist.
- **`/catalog/series`** is the index. The coverage pages had one way in — a `›` inside a full-screen
  tool behind `ssr = false` — so no address a crawler could follow and nothing for the command
  palette. It reads `map_series` rather than a hand-kept list, so a survey appears by being
  ingested. In `sitemap.xml` with one entry per survey, and in `paletteDestinations.ts`, which is
  what also puts it on /directory.
- A survey with no imported index appears in neither, because its coverage page 404s deliberately.
  `ams-l909` was in the sitemap for one revision, which is a crawl invitation to a 404.
- The per-sheet pages are deliberately **not** in the sitemap: the series page links all 706, and
  the ~200 unheld ones are `noindex`.
- Palette ties break by position in `DESTINATIONS` instead of alphabetically. "Map series" had taken
  the query `map` off "Map viewer" on the strength of an s preceding a v.

### IIIF derivatives that were never written

- **62 Indochine sheets 404'd every width-addressed derivative**, `?force_proxy=1` included, because
  the R2 worker renders nothing and they were mirrored before `tile_map.sh` grew its `full/800,`
  step. `MapCard` hid a failed image outright, so 56 published sheets drew nothing in /catalog's
  grid while the same rows drew fine in list view, which has always stepped down. Both ends fixed;
  0/62 → 62/62.
- **Six L7014 drafts** were missing 400 and 200 while 800 served. 12 objects written from the tile
  pyramid; 31 sheets × 3 widths all serve.
- **`backfill_iiif_widths.py` could not tell "missing" from "refused".** Its probe used urllib's
  default User-Agent, which the edge answers with **403**, and it reads anything that is not a 200
  as missing — so it reported 31 of 31 L7014 and 62 of 62 Indochine sheets as missing all three
  widths. Curl, same URLs, same second: 6 and 0. A real run would have rewritten 93 objects that
  already served, then failed its own verification pass through the same probe, so a wholly
  successful run and a total failure printed the same thing. One User-Agent header.
- **The status column on a coverage page had no colour to say it with**: `is-{status}` spelled a
  modifier that does not exist in `editorial.css`, whose tints are `.chip-green` / `.chip-yellow` /
  `.chip-gray`, so all 627 badges rendered as one bare pill.

### An index nobody maintains

`series_sheets.held_by` and `map_id` have no trigger and no function behind them
— the one-off importers are the only writers. The index is correct today and
goes wrong silently the first time anyone publishes a draft or georeferences one
of the obtainable sheets: the coverage page keeps drawing that cell as missing,
and its percentage is wrong by a plausible amount. `scripts/check_series_index.mjs`
joins the index to `maps` and exits 1 on a cell the index calls a gap that a
`maps` row claims, or a `map_id` pointing at a row that is gone. **It is the
detector, not the fix** — deriving those columns in a view or a trigger is still
open. Clean on production: 0 adrift, 0 dangling over 706 sheets.

Known limit, recorded rather than fixed: `series_sheets` is keyed
`(series_key, sheet_number)`, one row per cell, and the archive holds **10 cells
in more than one edition** — three with two published printings each, fourteen
years apart. The coverage page can name exactly one of them.

### Around the edges

- The front page's "Where things stand" band announces both surveys. It had said *"The last written
  update was in May"* four posts later, and the page said **"1791 to 1968"** twice when published
  sheets run to 1984.
- /about gains a count read from `series_sheets` — 520 of 706 sheets across two complete surveys —
  with copy saying why it must not be added to the 103 catalogued maps. Its city line is capped at
  four places plus a count; it had grown to thirteen.
- `maps.location` had two spellings each of Saigon and Huế, typed from an ASCII sheet title during
  this week's L7014 ingest. Merged, 29 distinct → 27. Data only.
- `vi.ts` is **generated** from `work/copy/translate-vi.md`; a hand edit to it survives exactly
  until the next regeneration, which is how `'All sheets in this survey'` went missing. Restored at
  source, 283 entries.

### Tests

`tests/series-sheets.spec.ts` pins what a coverage page claims — that `source` is
provenance and not possession, that the three statuses partition the survey, the
cell camera including a zero-area bbox, and the paging loop, since PostgREST caps
an unbounded select at 1000 rows silently and Cochinchine's three series are 826.
Mutation-checked: three deliberate breaks fail five of the nine. Suite 263 → 273.

### The deploy

Two `npm run build` runs in one shared worktree, a minute apart, published a
deployment missing a blog post and two images while serving every other new page
— same commit, different bytes. `build` wipes `.svelte-kit/output` before writing
it, so the loser's output is half-overwritten and the deploy that runs last
publishes whatever is on disk. Neither build log said anything; it was found by
diffing the two deployment URLs against the custom domain, and fixed by one clean
build alone.

---

## 7.1 — September 2026

`/scan` re-cut around the work rather than around the machinery
that does it. No migration, no new dependency; the whole change is which
component a URL mounts and what the panels are called.

### Modes named after the work

- `?mode=triage` → **`?mode=prepare`**: the layout pass, the neatline, the tile grid, save, queue.
- The OCR review left it and became **`?mode=text`** in its own right.
- `?mode=trace` and `?mode=review` → **`?mode=shapes`**, with `?tab=draw|segment|validate`.
- Old spellings are **aliases in the dispatcher**, not redirects — `triage`, `ocr`, `trace` and
  `review` all still land where they now live. An unknown mode falls through to `inspect`, which is
  public, so an un-aliased old link would have looked like it worked; `tests/smoke.spec.ts` asserts
  all six spellings.
- The switcher is the left rail's footer, beside the sheet list — the one part of the page that does
  not change with the mode. `digitalize/PhaseTabs.svelte` became `shared/SidebarTabs.svelte`, links
  or buttons depending on the row.

### Prepare and Text are one component

`DigitalizePage.svelte` is mounted for both, from one `{#if}` covering the pair,
so moving between them is a prop change rather than a remount: the OL map, the
IIIF tile source and the open sheet stay warm. Two page components would have
rebuilt the canvas every time an operator checked their crop.

### The text review is four jobs, not ten categories

- **Names · Index · Numbers · Other** (`ocr/jobs.ts`), tabs at the foot of the panel, each badged
  with its row count.
- The OCR category cuts across all four: the 1942 sheet's printed index alone contributed 719
  `street` and 630 `institution` rows, none of them marks on the map, all in the same chip as the
  street names being checked. The category chips survive as a refinement *inside* a job.
- The four **partition** the loaded rows, which is what makes the counts a promise that clearing all
  four clears the sheet. `tests/ocr-jobs.spec.ts` holds the partition, not the four rules — a row
  matching two jobs is reviewed twice and one matching none is never seen, and neither looks like an
  error anywhere.
- Picking a job reframes the canvas on the part it reads and, over a printed block, takes the boxes
  down: there one rectangle covers fifty rows, so the boxes hide the table the reviewer is there to
  read.

### Shapes is one loop instead of three pages

Draw by hand, hand the rest to MapSAM2, check what it drew — one sheet, one
canvas, three tabs. `TracePage.svelte` and `ReviewPage.svelte` are gone;
`trace/traceData.ts` and `review/reviewQueue.ts` hold the writes. Geometry and
type edits in Validate are held until the verdict and sent with it.

### One table module instead of four

- Every sortable column header is `$lib/ui/SortHeader.svelte` — a real `<button>` in the `<th>`,
  with `aria-sort` on the cell. None of the four hand-rolled versions was reachable from a keyboard
  and none said anything to a screen reader.
- One indicator: both carets drawn, one lit, so a header keeps its width when the direction flips.
  /catalog had written five lines of that markup per column; the other three concatenated a text
  arrow into the header string.
- `tableSort.ts` moved to `core` (four tables, four features, and a feature may not import another)
  and absorbed /catalog's second copy. It is decorate-sort-undecorate now: the value function runs
  **once per row** rather than once per comparison, which mattered because `OcrSidebar`'s parses a
  regex and ran ~22,000 times per keystroke on a 2000-row sheet.
- Blanks sort last in **both** directions, and collation is `numeric` everywhere — `Rue 100` follows
  `Rue 11`. The contribute tables used to stringify a missing value, so an uncategorised row filed
  under "undefined", between `t` and `v`.
- `tests/table-sort.spec.ts` caught the direction bug in the first version of the blank rule.
- And then the **table itself**: `$lib/ui/DataTable.svelte`. Four tables each wrote the same fifteen
  lines — the scroll container, the `<table>` and its density, a `<thead><tr>` looping `SortHeader`
  with plain `<th>`s hand-written around it for the dot / thumbnail / actions columns, the
  `<tbody>`, an empty-state paragraph after it. Only the rows differed, and the rows are the point
  of each one, so they stay with their table and arrive through the default slot.
- A blank column is a **column** now
  (`{ key: 'dot', label: '', srLabel: 'Status', sortable: false }`), not a `<th>` beside the loop,
  so a table's header is one list read in one place, order included. Anything under the table — an
  empty state, a "show 500 more" button — is the `after` slot, because the four disagreed about what
  belongs there.
- The one catch, and it is documented in the component: a caller's scoped CSS reaches its own
  `<tr>`/`<td>` but not the `<table>`/`<thead>`/`<th>`, which are now `DataTable`'s. `CatalogTable`
  keeps a `.ct` wrapper it owns and six rules became `:global()` inside it.

### One tab strip instead of five

- `$lib/ui/Tabs.svelte`. It replaced `ChunkyTabs`, `.admin-tabs`, `MapEditModal`'s `.tabs`, both
  rails' hand-written `.sb-rail-tabs`, and the `.phase-tabs` the /scan sidebars had invented for a
  slot the rails already owned.
- Three of the five were already the same `.chip` in a flex row with a different gap. **Only one of
  the five said anything to a screen reader.**
- Two tones, because `.chip` and `.sb-pill` are two design systems on purpose — what is shared is
  the markup, the API and the semantics. A row with an `href` makes the whole strip links with
  `aria-current`; without one it is a real `role="tablist"`.
- `.shapes-search` folded into `.sb-search.is-compact` the same way: the same flex row, the same
  hairline, the same borderless input, a quarter-rem of padding apart, in the same design system.
  `.mo-search` — a modal class that had outlived its modal, worn last by `CatalogSidebarPanel` —
  went the same way, and `.sb-search` grew a third size, `.is-page`, for the full width of an
  editorial page. Four field designs, one left.

### The element vocabulary cut in half

- **Buttons: twenty-seven selectors across nine families → eleven.** `.btn` is an action, `.chip` is
  a choice, and they share one modifier vocabulary with the sidebar's `.sb-btn` / `.sb-pill`:
  `.is-xs/.is-sm/.is-lg`, `.is-primary/.is-danger/.is-success/.is-ghost`,
  `.is-on/.is-block/.is-icon/.is-disabled`.
- Four tones had been spelled three ways each — `.btn-primary` · `.chip.primary` ·
  `.action-btn.primary-btn` — which is what made "check every button" a job nobody could finish.
- None of what went was a design: `.action-btn` was a size, `.pill-btn` was lighter chrome and
  nothing else, `.btn-outline` was already the default, `.tool-btn` was `.sb-btn.is-sm` in a bar
  already running on `--sb-*`, and `.ctrl-btn` / `.btn-icon-edit` / `.btn-icon-delete` / `.cmp-btn`
  were one round shape at three sizes.
- **Badges:** `.source-type-chip`, `.ocr-cat-chip` and `.essentials-pill` were each a one-file copy
  of `.badge-chip.is-sm` plus a tint.
- **Cards: fourteen patterns → nine.** `.post-card`, `.subscribe-card`, `.sidebar-card` and
  `.profile-card` were `.section-card` re-typed in four files with a different padding. It takes
  `--card-pad` now, plus `.is-sm` for a column of them and `.is-link` when the whole card is a link.
- `components/buttons.css` 335 → 228 lines; the stylesheets 7,429 → 7,208. The ledger of every
  retired name is in the header of `buttons.css`, and `tests/screens.spec.ts` fails if one comes
  back.

### The catalog page, top down

- **The 260px facet rail is gone and `FacetRail.svelte` is deleted.** It was a column of counted
  chips that cost the table a third of the page — which is why the table hid its Type and Collection
  columns under 800px while a filter nobody scrolled back up to touch sat in the space. All seven
  columns fit now.
- The three facets are the `<details class="sb-more">` disclosure `/explore` already wore
  (`ArchiveFilters`, given a `showSearch` prop so the page's own field stays the only search box).
  Honest trade: the chips were multi-select and carried counts, the selects take one value per facet
  and carry none. The three still combine.
- **List or grid**, a `Tabs` strip in the results toolbar, remembered in `vma-catalog-view-v1`. The
  grid is `MapCard` — the home page's card — so there is no second card component. Its `href` is
  nullable now: **null makes it a `<button>` that dispatches `open`** rather than an anchor, so a
  grid card opens the same detail drawer its table row does and a draft is not asked to link to a
  public page it has not got. `<svelte:element>` picks the tag.
- The page's search field had been styled **twice** — a 2.5px pill in the route's `<style>` over
  `.catalog-page .chunky-input` in the layout sheet — and the scoped copy won every conflicting
  property, so what actually reached the screen from the second was a box-shadow *inside* the box.
  It is `.sb-search.is-page` now.
- The dot-grid ground and the bordered `.state-panel` went with it: the same chrome the home page
  dropped in 7.0, still running on the one page that had not had the pass. A second, dead copy of
  the dot field sat in `components/catalog.css`, which `/catalog` does not even load.
- Filtering from the field and then pressing **Reset** used to leave the page's own box showing a
  query the results had stopped answering to — the store is two-way now, guarded.

### One archive list instead of three

- `ArchiveMapRows` **is the catalog table with its columns reduced**: the same `DataTable`, header
  and row rules, minus the four a 380px rail cannot carry, and the thumbnail in place of the pick
  control. /explore, the /scan rail and the catalog's own sidebar all render it.
- It had been a hand-built `<ul>` of bordered buttons, beside a *second* hand-built `<ul>` —
  `CatalogTableCompact`, **deleted** — doing the same job in the catalog sidebar with no two details
  alike: year 1rem extrabold against 0.82rem bold, title semibold-muted against regular-ink, the
  pick control a 32px circle against a `.btn.is-xs`. One knob is left, `rowAction`, for the one real
  difference: a tap means *add a layer* on /explore and /scan, *open the record* in the catalog.
- **The picture of the sheet is the button.** A plus sign says a row can be added; the scan says
  which sheet is being added. Still a real `<button>` with `aria-pressed`.
- Which meant a third caller for `atWidth()`, so it left `FeaturedSheet` for
  `$lib/core/iiif/thumbUrl.ts`. The stored `maps.thumbnail` is 800px wide; the rail draws it at 48
  and the /catalog table at 96, and both had been fetching the full 800 for every row.

### /screens now has to be telling the truth

- It claimed "everything in `src/lib/ui/`" while rendering **ten of seventeen**, and its card blurb
  counted "twenty … four … sixteen" over a list of seven and seven. A reference nobody can trust is
  worse than none, because it is consulted and then believed — and while it was wrong, five tab
  strips were built.
- `tests/screens.spec.ts` reads the source and fails when a `ui/` component is not named on the
  page, when the card inventory names a selector its file no longer has, or when a retired element
  class comes back.
- The counts derive from the arrays. `Tabs` (both tones), `SortHeader`, `PaletteSearchField`,
  `CatalogGrid` and `.sb-search` (both sizes) are on the page; `NavBar` and `EditorialFooter` are
  named separately rather than sharing one row.

### Two files came apart

- `OcrSidebar.svelte` 928 → 673: the row is `OcrRow.svelte`, and the column geometry moved to
  `shapes-table.css` where the `<th>`s can reach it too.
- Story review left `/scan` for `/admin?tab=stories`. A story has no sheet and no canvas; it had
  been riding inside a pixel-coordinate tool it shared nothing with.

---

## 7.0 — September 2026

The month the surfaces were consolidated and the reading pipeline
got a way to measure itself. 157 commits.

### The route merge — twenty-three pages became sixteen

- The archive is one subtree (`/catalog`, `/catalog/[id]`, `/catalog/place/[name]`) instead of three
  sibling routes.
- `/admin` is one console with `?tab=bulk|scout|status`. Before this, `/admin` itself was a 404 —
  only its three children existed.
- `/explore` is the map surface, mode chosen by `?mode=browse|studio|story`.
- `/scan` is the scanned-image surface, mode chosen by `?mode=inspect|triage|trace|review`.
- Grouping by shell rather than by verb is what lets the map, the basemap and the warped sheet stay
  loaded across a mode change instead of being rebuilt.
- Every retired path 301s to its replacement, so old links and printed QR codes still work.
- `/directory` renders the one page index, from the same list the command palette offers.

### One design system

- A plate-tone palette taken off the sheets themselves, replacing a second cooler palette the map
  sidebars had been using.
- Dark mode, with four things pinned on purpose because they must not flip: yellow's ink,
  accent-fill text, the ink-slab footers, and the light-pinned heroes.
- The theme toggle is two states, light ⇄ dark, not three.
- One button system: emoji iconography and the blobs around it are gone; the offset shadow came off
  every button.
- The app is set in Google Sans with a pairing chosen to stay readable for older eyes; every label
  is set the way the sheet it came from set it.
- A two-tier top bar: three public links in the bar, every tool behind one `Tools ▾` menu.
- Type, colour, border and shadow all route through tokens; fifteen undefined CSS variables were
  repaired and the sheets deduped.

### The home page got cheap

- The header is two still images with a slider between them, and the live map moved to a section
  further down. Every visitor used to pay for the whole map engine to look at scenery they had not
  asked for.
- At rest the front page is now ~63 requests / ~0.9 MB; the live demo costs its 71 requests and 1.36
  MB only if a reader scrolls to it.
- The demo's four beats — modern city, 1882 sheet warping over it, traced footprints, validated
  labels — play on every visit, with the sheet's footprints and labels frozen into the bundle
  instead of fetched.
- The header's slider sweeps by itself until the reader touches it, then stops for good. It never
  runs under `prefers-reduced-motion`.
- The page's data is server-rendered, so a crawler sees the catalogue and a true published count
  instead of a fallback number.
- Fixed: a phone could not scroll past the hero (OpenLayers' non-passive wheel listener), and the
  hero quoted a label count it was simultaneously capping below.

### /explore

- Split into two rails: the archive on the left, the sheet on top of the stack on the right. Both
  wear the same frame and share the CSS rather than copying it.
- The left rail is two tabs — All and Picked — answering to one search box, so a query narrows the
  layer stack as well as the archive.
- The right rail is Info / Legend / Control, with place search and My location at its crown.
- Each layer-stack row is two lines now: name and actions on top, opacity slider underneath. The
  name is the zoom-to button, so no press-vs-drag threshold.
- A lit legend row and the map's pulse are one thing — picking a place, or a legend entry, rings the
  spot instead of just moving the camera.
- "My location" finally draws where the reader is; it used to move the camera and leave no marker.
- Fixed: a share link keeps the camera it was sent with.

### /scan

- One left rail for every mode — which sheet, what is drawn over it, how far to dim the paper — so a
  mode change swaps the right-hand panel instead of rebuilding the page.
- Triage now proposes the whole thing and leaves a person only to agree: the layout pass adopts its
  own main-map region as the crop, tile priorities come from the density pre-pass, and saving is the
  acceptance.
- Regions survive a remount; the neatline and the regions follow the pointer.
- A sheet can be reviewed from the keyboard, one hand on the map.

### Reading the sheets (OCR)

- **A measured gate.** Runs can be scored without writing to production, with columns for diacritic
  retention, category, detection and the label's baseline rotation.
- **seq-v1 is the default prompt** — it passes the gate; v8 on the sequence path failed it (recall
  −14, char_acc −2.7) and was rejected on the numbers.
- **A sheet's printed street index is now read**, and a body pass is scored against it — free ground
  truth, no hand labelling.
- Two passes by default: a grid, a half-tile-shifted grid, then a vote. `passes: 3` adds a 1200 px
  pass for small type.
- A label is stored as its own rectangle, not just the box around it.
- Tiles are sized by ground distance rather than by pixels, so one setting means the same thing on
  sheets at different scales.
- A run reports what it cost.
- Fixed: the twelve faults the automated path was hiding; the row-sequence call never received the
  prompt the run asked for; letter-spaced street names left residue; a jittered small box was being
  counted as a second word; the dedupe was deleting distinct streets; a partial write looked like a
  finished run; a sheet with over 1000 extractions lost its tail and its counts.

### Infrastructure

- **The basemap is self-hosted** — one PMTiles archive covering Hanoi to the Mekong in R2, served
  off a custom domain with the build date in the key, so a rebuild cannot strand readers on stale
  bytes. It replaced a Saigon-only extract that left 21 of 40 sheets on bare fill.
- The fonts are self-hosted too; three render-blocking Google Fonts requests are gone, along with
  the Google Translate widget (~100 kB on every page for a control that never rendered).
- `info.json` is cached at the edge, and the two hosts every page needs are warmed early.
- Fixed: the mirrored tile pyramid was falling through to archive.org; thumbnails asked R2 for a
  size it did not have; `tile_map.sh` was dying silently on every map; the warped canvas was not
  cleared between frames.
- Security: the browser was being handed an unvalidated session; draft maps stopped being
  anonymously readable.
- Cross-feature seams are declared and lint-enforced, so one feature can only reach another through
  a stated public entry point.
- The dead search cluster (four components and 412 lines of CSS) and a duplicate location layer were
  deleted.

### Elsewhere

- Search inside the maps, a place-time index, and the period press.
- Two pages that make the system visible to its owner: `/admin?tab=status` and `/screens`.
- A published map's georeference can be reopened and corrected in one click.
- Scout gained the AGS Library, a usable image on every row, and a recorded reason instead of a
  score.
- Five sheets carrying NAC2 scholarship are featured.
- Copy: say what the archive is and has, rather than what it will have; the archive is of Vietnam
  and now says so consistently.

---

## 6.0 — August 2026

The cleanup and the queue. 74 commits, after seven quiet weeks (13 Jun → 2 Aug).

- **`src/lib` was restructured into layers** — `core → data → map → features → routes`, with `ui` as
  leaf primitives and `server` import-guarded — and the rule is enforced by lint rather than by
  review.
- ~3.1k lines of grep-verified dead code deleted; every oversized component split; server
  boilerplate consolidated into `$lib/server`.
- **A job queue and a worker replaced the copy-paste CLI.** Publishing enqueues work; a worker
  claims it. Worker keys mean pipeline machines hold no database credentials.
- **Status transitions moved into Postgres** as `security definer` RPCs, and `map_pipeline_status`
  became a view over the queue.
- One visibility model: `draft | public | featured`. A published map must be georeferenceable.
- Stories got a review queue; contributions got a rate limit.
- Server-rendered share page with link previews.
- OCR: level-aware label ↔ footprint join, an auto-priority tile grid from a density pre-pass,
  legend extraction, numbered legend points on the georeferenced map, and **the eval harness that
  gates core-pipeline changes on measured quality**.
- The SAM2 seed module that never existed, plus a colour pre-pass.
- Fixed: node builtins now carry the `node:` prefix, or the Cloudflare bundle publishes nothing; the
  build runs from a clean output dir and gates on bundle integrity; the basemap came off CARTO's
  keyless endpoint after it began stamping "API KEY REQUIRED" over every tile.
- Deployment: several rounds of it. The conclusion is that there is no root `wrangler.toml` — one
  displaces the dashboard's whole environment — and secrets resolve through `$env/static/private`,
  because the dynamic form does not bind on Pages.

---

## 5.2 — June 2026

`/explore` arrived with its welcome chooser, coverage lookup and guided tour, and
`/trip` with it. Catalogue search was consolidated into one shared engine.
Coverage lookup became role-aware so staff see draft maps; the admin map-edit UI
was restored in the catalogue; the "Looking up maps…" spinner stopped hanging.

## 5.1 — May 2026

The viewer was rebuilt around a single concept — one layer stack — and mobile
got a three-tab bottom bar backed by one shared drawer, after which desktop and
mobile shared components. Bulk R2 upload, one `MapEditModal` for admin edits,
holding institutions, the scout discovery pipeline, unified catalogue search with
full-text search, and a codebase cleanup pass. The basemap moved to Protomaps
with Esri satellite. `/annotate` became `/studio` and gained a keyframe
animation panel.

## 5.0 — April 2026

Six numbered phases of structural work: the trace tool, a rewritten label tool
replacing a monolith, a unified `/catalog` with admin features, `MapShell`
composability, a profile page, and route groups with the editorial UI. The OCR
pipeline and R2 mirroring landed, along with the digitalize tools, the pipeline
status API and the footprints API.

## 4.1 — March 2026

The admin pipeline, the about and blog routes, the export API, and the first
SAM-based vectorization pipeline (later superseded by MapSAM2). MGRS support for
4–10 digit references. Google login. The VWAI and CDEC experiments, cleaned out
again by the end of the month.

## 4.0 — February 2026

Supabase, accounts, migrations, PWA and mobile fixes, story publishing, the
annotation store, and the first Label Studio. This is where the map stopped
being a document and became a platform with users.

## 3.4 — January 2026

View mode controls, and the core modules pulled apart for the first time.

## 3.3 — December 2025

Annotation history with undo/redo, shareable map URLs, a responsive layout,
rotation, and the trip page. Commit `v3.3` on 16 Dec 2025 is the last version
number anyone wrote by hand; the [`VMA_v3.2`](https://github.com/lqtue/VMA_v3.2) snapshot repo was
pushed the day
before it.

## 3.0 — October 2025

**Rewritten in SvelteKit**, in four days: the commits read `v1`, `v2`, `v3`,
`v3.1`, `v3.2` between 27 and 30 October 2025. Same project, second
implementation — this is the repository you are reading.

---

## Before this repository

The first two years live in separate repositories on GitHub, now read-only.
They were left where they are rather than folded in — most of their weight is
scanned images, and the history is one click away. They are where the numbering
comes from.

The 2025 site is still published at
[lqtue.github.io/VMA](https://lqtue.github.io/VMA/), with a notice pointing
here.

### 2.1 — June 2025

A time slider, so the maps could be moved through rather than picked from a
list (`v2.1 with time slider`, 17 Jun 2025). A README followed on the 21st,
setting out the vision, the phases and the volunteer roles. Last push to that
repository: 30 Jun 2025.

### 2.0 — April 2025

`v2 stable` (20 Apr 2025): a welcome screen, an instruction popup after it fades,
and a narrative track in `narrative.csv`.

### 1.0 — April 2025

[`lqtue/VMA`](https://github.com/lqtue/VMA), created 3 Apr 2025, first upload on the 12th: one
`index.html`,
hand-written CSS and JS, a folder of scanned sheets as `.webp`, and web fonts.
Served from GitHub Pages at `lqtue.github.io/VMA`. 73 commits, most of them
`Add files via upload` — the maps were the content and the site was the wrapper.

[`lqtue/historical_maps`](https://github.com/lqtue/historical_maps) (25 Jun 2025) is a single
`index.html` and one commit —
an experiment, not a version.
