# Test inventory

Explore scale (2026-10-19): `explore-search`, `explore-runtime`, `explore-api`, and
`explore-inspection` pure specs cover bounded pages, full totals, selected-map hydration,
stale requests, role gates, cache isolation and legacy references. `series-load` also
checks a shared six-request budget, retry cooldown, 250 distant pans, offscreen eviction
and disposal after pending loads. `tests/browser/explore-pagination.spec.ts` mocks
10k/100k catalogs on desktop and mobile: 60 rendered results, correct total, next/back,
search, sparse timeline positioning and no whole-catalog read. `PURE_ONLY=1` excludes
`tests/browser/`; these fixtures need the local dev server but no database writes.
`npm run test:explore-sql` requires the dedicated loopback `vma_explore_performance`
database and checks migration 126 transactionally; `VMA_EXPLORE_BENCHMARK=1` adds
10k/100k timings. Migration 125's public tally is checked by `test:model-sql`.
Measurements and deployment order: `docs/journals/261019-explore-performance.md`.

Usage measurement (2026-10-06): `measurement.spec.ts` verifies opt-in gating,
role exclusion, parameter/route sanitization, page deduplication, revocation and
best-effort failure handling using an injected adapter. These are privacy and
reporting boundaries, not evidence that a production GA4 property is configured.
`studio-measurement.spec.ts` distinguishes hydration/unchanged work, meaningful
feature edits, failed updates and acknowledged nonempty saves.
`measurement-save.spec.ts` uses mocked PostgREST responses to pin that a successful
zero-row update is not a confirmed save; it performs no database writes.


Taxonomy (2026-10-06): `map-type-contract.spec.ts` checks the editor vocabulary and
legacy aliases. `tests/sql/map-taxonomy.sql` checks database constraints, alias
normalization and invalidation of stale reviews after edits or reviewer deletion.
Run it in a fresh local `vma_map_taxonomy` database; it supplies stand-in tables,
applies migration 116 and rolls back. A database-name/loopback guard prevents production use.

Catalog header (2026-10-06): `catalog-series.spec.ts` verifies collection browsing and
facet controls start collapsed, expand with native disclosures, and keep collection links
in the server-rendered HTML. Drawer tests explicitly open the collection browser.

Coverage/type fixes (2026-10-06): `map-region.spec.ts` pins positive-area polygon overlap for
small provinces on wide sheets and excludes boundary-only contact and polygon holes;
`catalog-areas.spec.ts` checks that geographic regions partition the 63-province reference set
and do not inherit 2025 mergers. `catalog-series.spec.ts` checks the live Cochinchine HCMC
coverage and region API/filter parity. `map-type-contract.spec.ts` compares editor choices
with migration 116's canonical types, catching the previously incompatible type dropdown.

City collection SEO (2026-10-06): `catalog-series.spec.ts` checks English and Vietnamese
collection HTML, canonical/hreflang pairs, image previews and both sitemap addresses without
requiring JavaScript. Coverage parity counts distinct map links because a preview and title
can link to the same record.

L909 additions (2026-10-06): `series-sheets.spec.ts` pins that a partial city index never
claims the historical survey denominator; `series-rows.spec.ts` pins that the partial index
is linked while its count is described as indexed cities.

What `npm run test` actually runs, and why each check exists. Moved out of `CLAUDE.md` (Sept 2026).
Verbatim.

`npm run test` starts a dev server on 5173, or reuses one already running. It runs **493** tests (`npx playwright test --list`, 2026-10-14, after `keys.spec.ts` came):
the **twelve** smokes in `tests/smoke.spec.ts` (the twelfth, Sept 2026, pins that a retired
`/scan?map=<id>` link lands on that sheet's own page rather than dropping the id at `/catalog` — the
public viewer merged into `/catalog/[id]`, and every bookmark, every /explore action strip and the
catalog drawer pointed at the old address; it uses a synthetic uuid on purpose, because the redirect
is a URL rewrite that knows nothing about the row and pinning it to a real sheet would fail the day
that sheet is unpublished) and the **eleven** in `tests/catalog-series.spec.ts`, which are
**read-only** (they hit the real Supabase project but never write), plus 470 browser-less pure
checks that ride the same runner — `tests/l7014-model.spec.ts` (series facets match the durable key
after a display-label change and omit unlinked maps; two scans group only when they have the same
printing UUID; unresolved scans remain separate, and an institution is held only through
an explicit matching printing or source-item link), `tests/sheet-printing-fields.spec.ts`
(verified identities need a source URL and reviewer note, sparse unreviewed rows remain legal,
dates are not guessed from booleans/fractions, and metadata edits preserve existing evidence),
`tests/press.spec.ts` (the Gallica CQL builder and the NLV year
window), `tests/explore-keys.spec.ts` (the /explore time scrubber, and whether a share link's hash
camera survives its own `?map=`), `tests/review-status.spec.ts` (the review words: each table's own status — OCR `validated`, footprint `needs_review`, scout `ingested`, story `submitted`, triage `ready` — maps to `pending`, `approved`, `rejected` or, for a machine's unjudged output, `proposed`. A wrong row shows a rejected footprint as "Approved" and the page reads fine; the file also fails to compile if an app status type gains a value the map has not heard of), `tests/keys.spec.ts` (`use:keys`, the one keyboard action: it skips typing fields, held Ctrl/Meta/Alt unless the binding asks, a key already taken, and Enter or Space on a focused button; `update` swaps the map and `destroy` removes the listener. Events are plain objects, so a regression is a wrong key swallowed in a field, which does not look like a bug until someone types a `v`), `tests/tween.spec.ts` (the annotate-mode easing that replaced
animejs), `tests/search-fold.spec.ts` (diacritic folding in the map picker),
`tests/map-region.spec.ts` (the 63 provinces fold into exactly 34, a sheet takes the province under most of it rather than under its centre, open water keeps its province but a neighbour's land does not, a country-scale bbox gets none),
`tests/local-search.spec.ts` (the catalog's in-browser search: accents and đ fold both ways, every token must start a word, `1920s` is a prefix, a sheet number matches its column exactly),
`tests/catalog-filters.spec.ts` (the year range is inclusive, open-ended and drops undated rows; the Surveys / Plans split; the decade histogram keeps empty decades; a sheet label carries its half only when the sheet is cut in two; series options list each survey once, biggest first, and skip plans; a series name shortens to its head plus the scale; the Info year shows the survey year and, when a plain different item date exists, "1873 (print 1937)"),
`tests/catalog-slice.spec.ts` (the catalog's drawn slice keeps each group's full count, and the two-page read returns every row at 0, 1, 2 and 3 pages — a shared query builder once answered with whichever range was set last),
`tests/triage-suggest.spec.ts` (level0 tile addressing and the triage proposal),
`tests/map-grid.spec.ts` (the printed reference grid, cell to point), `tests/coordinates.spec.ts`
(typing a position into the location search — and mostly the **military grid reference** the US Army
sheets of Vietnam carry, `48Q XD 850 418`. Those are UTM on the **Indian 1960** datum, and a reading
that ignores the datum lands ~480 m east-southeast: a point on a map, in the right neighbourhood,
four blocks from what the reference meant, with no error anywhere to say so. The 100 km square
letters are pinned against squares the historical record fixes independently — Saigon is XS, Khe
Sanh XD, the Ia Drang YA, Huế YD, Đà Nẵng BT — because a one-off in the row offset or the column set
moves every decoded reference exactly 100 km, which reads as a different bug entirely; the decode of
`XD 850 418` is then checked against the combat base's own coordinates. Also pins the two directions
a parser on a keystroke can fail: a place name that is read as a coordinate outranks the real place
results, and a square from another zone or another country is a position invented out of nothing),
`tests/authCallback.spec.ts` (where `/auth/callback` may send someone after sign-in — every
off-site spelling, `/\evil.com` above all, falls back to the root, because the old guard returned the
attacker's string and the redirect looked exactly like a successful sign-in),
`tests/route-modes.spec.ts` (`/explore` accepts only its current modes plus the shipped `annotate`
alias, and `/admin` never resolves an unknown tab to the write-capable bulk screen),
`tests/stale-after-change.spec.ts` (the rebuild set when a published map's pixels or georeference
change: a re-georeference re-derives exactly `ocr_labels.geom` and `footprints.geom` from stored
pixels, so a schema change there is a deliberate edit here; a rescan has no equivalent yet —
`stale-after-change` in the ROADMAP), `tests/legend-drafts.spec.ts` (the Legend tab's drafts: an editor's fields trim and blank to null, refuse what the notes field cannot hold, a reset manual point is dropped rather than kept, a place search rides with the map-placed point it led to and is dropped when the point is reset, an approximate point is framed by its `accuracy_m` box (wider in longitude away from the equator), and the drafts kept in localStorage round-trip per sheet, restore only entries still on it, drop malformed rows and survive blocked storage), `tests/legend-entry.spec.ts` (a staff-placed legend position is saved in image pixels, never frozen as lng/lat, and the legacy `point=` form is still read until every row is converted), `tests/legend-pixels.spec.ts` (the pixel side of the legend tool: which body numerals can name an entry, whether one agrees with its index cell, which entry `n` walks to and which numeral Enter takes; and the work tracks: "no legend on this sheet" (`triage.legend = 'none'`) closes the Legend track and leaves `legendReadiness` and the "Legend found, not read" filter alone, legend entries outrank it, and it no longer blocks "All done". The first two are shared by the public ground-space GET and the staff pixel GET, so the two readings cannot drift), `tests/street-index-grid.spec.ts` (that same cell-to-rectangle arithmetic, pinned against the Python
copy of it: `ocr street-index` reads a sheet's printed street directory and has to place each street
as it writes, because the box columns are NOT NULL, so `_cell_rect` in `ocr.py` and `cellBox` here
are checked against one committed fixture — a drift between them does not look like a bug, it looks
like a street a few hundred metres from where it belongs on a map where everything is a few hundred
metres from something; also pins the one asymmetry on purpose, that only the TypeScript side reads a
run of cells), `tests/triage-state.spec.ts` (what still stands between a sheet and an OCR run — the
predicate that decides whether money is spent, and whose old form queued nothing across the whole
corpus while reporting success), `tests/mpp-parity.spec.ts` (the two ground-metres-per-pixel
estimators against one sheet's real GCPs — `scale.py`'s affine fit over all the control points and
`collection_aoi.mjs`'s ground-area-over-pixel-area ratio, which had never been run on the same
input; they agree to 0.24%, and the 2.8x that sat in the docs for weeks was the same map measured on
two different scans, neither figure saying which, which is why the test also stands as the reason a
m/px number needs its scan's pixel size written beside it), `tests/density-parity.spec.ts` (the
tile-density signal against real 1882 ink, because it exists twice — measured TS for the browser
proposal, Python for the automated one — and a drift between them looks like a sheet that simply
came back thin), `tests/ingest-cells.spec.ts` (how a sheet of paper is named: the cell-number,
quadrant, part and printed-year parsers in `scripts/lib/cells.mjs`, which every institutional ingest
reads a catalogue through. They existed as copies in four scripts whose headers said "lifted
verbatim" with nothing enforcing it, and they had already drifted — measured over the 304 real IGN
copy records, three part classifiers disagreed on **79** of them, every assemblage, because
`ingest_indochine_nakala.mjs` had no assemblage branch and called each one 'whole'; it reached no
database only because that script's input file happens to be pre-filtered, and a re-fetch over serie
175, which is all assemblages, would have minted 79 two-half cells as whole sheets. The strings are
bytes copied out of the four real catalogues rather than cases re-derived from the parsers, because
a checker that shares the parser's blind spot passes while the corpus is wrong: ANU's lowercase-L
Roman numerals ("Sheet 6738 lll"), the five spellings of three Indochine `bis` cells, the note that
names the other half in its second clause, and the three four-digit decoys on a TTU collar — a datum
and two currency-of-information dates — that a greedy `\d{4}` files under the wrong decade entirely
reasonably. The full-corpus run, old parsers against new over all 304 IGN records, 160 ANU items and
both hand-read tables, is `node scripts/lib/cells.test.mjs`; the dumps it needs are 42 MB and
gitignored, so this is the half that rides CI), `tests/label-obb.spec.ts` (the OCR label rectangle:
an angle-and-size object whose axis-aligned box is derived, so the round trip through the columns is
asserted at every angle — including 45, where the box alone is blind — plus the corner drag that
resizes along the label's own axes), `tests/layout-regions.spec.ts` (the layout vocabulary and which
rectangle steers the tile grid), `tests/georef-editor-url.spec.ts` (which IIIF source Allmaps Editor
is handed when reopening a map's control points), `tests/iiif-source-size.spec.ts` (whether a IIIF
endpoint serves the scan an annotation was actually drawn on, and which endpoint a re-mirror should
aim at. Both halves are one bug, found by reading the live rows rather than the code: the mirror
rewrites an annotation's source URL with a string replace, which cannot touch `width`/`height`,
`resourceCoords` or the SvgSelector mask. The 1942 sheet is the case — its rescan lives under a
**dated** R2 key, `…-7651a1c48aba-20260911` at 14915x12602, while the bare map id still serves the
original 7479x6314, and Allmaps authors the georeference against the original. So a re-mirror that
assumes the bare id is internally consistent and **silently demotes the sheet back to the old scan**
— half the resolution, thumbnail and primary source row included, no error anywhere — while a
re-mirror that keeps the rescan aims IA-space coordinates at an image twice the size, which is the
whole georeference doubled. `r2MirrorBase` picks the second and `sourceSizeMismatch` refuses it with
a 409 before the first write, which is the only honest outcome: the rescan is affine-with-offset to
the original, so rescaling the mask is wrong by up to 75 px and re-georeferencing is a human
decision. Of the 252 R2-hosted sheets exactly one, this one, is on a non-canonical key, so the base
rule is a no-op everywhere else — which is precisely why nothing would have caught it. The check
that must **not** fire is pinned too: an R2 base with no `info.json` yet is the *first* mirror of a
sheet, whose tiles that very call tells the operator to build, and a guard blocking it would leave
the tool unable to onboard anything), `tests/bounds-probe.spec.ts` (which maps /explore asks Allmaps
about — only georeferenced ones without a bbox, which today is none of them: the predicate lives in
`core/geo/mapBounds.ts` because `useMapList` had its own copy that skipped the bbox rung entirely
and re-asked the annotation server about all 102 published sheets on every cold load),
`tests/series-load.spec.ts` (a whole survey in one layer: which of its sheets are fetched at all —
by bbox against the padded viewport, claimed before the await so a `moveend` inside the round trip
cannot double them — and how the ones that arrive are counted, `addGeoreferenceAnnotationByUrl`
resolving with `(string | Error)[]` so that a sheet which fails to parse comes back *inside* a
fulfilled promise and only a failed fetch rejects; count rejections alone and a half-drawn series
reports itself complete, which looks exactly like a survey with gaps in it),
`tests/layer-stack.spec.ts` (what the overlay stack holds and how a saved one is read back: that
nothing meaning "this sheet" — `?map=`, the Info rail, story playback, the year scrubber — ever
answers with a series row, whose synthetic `series:<key>` id resolves to no catalogue row and hands
out a share link that opens an empty page; plus the localStorage migration, since a survey was one
stack row per route until Sept 2026 and a reader who had L7014 on the map has two saved rows for one
survey (the mosaic half is dropped on load since its retirement, 2026-10-03) — a ref that no longer parses takes the layer off the map with no error at all, and the fold
that puts the halves back together has to land on the *same* id the /explore list offers or the next
tap draws the survey twice), `tests/series-rows.spec.ts` (the /explore series list: that a survey is
one row holding one sheets part under its stable key, and that its count and coverage
link say what the survey holds rather than what `maps` happens to know), `tests/ink.spec.ts`
(`inkAlpha` and the footprint fill it now backs — a wrong parse paints a footprint invisible),
`tests/hero-fabric.spec.ts` (the home page
hero's frozen footprints and labels — generated data the hero draws with no runtime filter, so a bad
regeneration would paint the front page's third and fourth beats empty, or off West Africa, without
an error anywhere), `tests/theme.spec.ts` (both faces of the palette, parsed out of `tokens.css` and
checked for WCAG AA — a dark theme fails quietly, so the numbers are asserted rather than eyeballed)
and `tests/ocr-row-save.spec.ts` (one row's status write in the OCR review tables — the counts a
reviewer reads to decide a sheet is done, which the admin tab's hand-copy drove low by always
decrementing `pending`, plus the immutability the canvas controller depends on, since it keeps the
very row objects the sidebar hands it) `tests/map-slug.spec.ts` (how a sheet is addressed in a URL —
the browser's half of migration 088, which is all fallback: which of a row's identifiers becomes the
link when the row reached the UI without a slug, and which shapes an inbound `?map=` still resolves
in. Both failures are silent rather than loud — a label hit and a footprint submission arrive
carrying only `map_id`, so the uuid fallback is a working 301 and not dead code to be tidied away,
and a `?map=` shape that quietly stopped resolving opens /explore on an empty map with no error
anywhere. The three shapes are pinned together because they are three eras of the same link: the
slug /explore writes today, the uuid in every message sent before September 2026, and the
`allmaps_id` saved inside older stories), `tests/palette.spec.ts` (which pages the command palette
offers each role, and the gazetteer key a label resolves to — that key is computed twice, once in
Postgres and once in the client, and a mismatch is a 404; plus that every destination's `group` is
one /directory renders, since an unknown group would drop the row silently),
`tests/ocr-suspects.spec.ts` (the sheet's printed index used as an answer key against the numerals
on the map — a reference that is not a number, a number the index does not list, a number claimed
twice, plus the report the index gives on itself: the run it spans and the lines it is missing),
`tests/ocr-review-keys.spec.ts` (the review controller's keyboard: step, verdict, edit, turn),
`tests/screens.spec.ts` (whether `/screens` is telling the truth — every `ui/` component named
there, every card the inventory claims still in the file it names, and no retired element class back
from the dead; it reads the source rather than the page, because that is where the drift is),
`tests/table-sort.spec.ts` (the one sort behind every `.data-table` — blanks last in **both**
directions, `numeric` collation so `Rue 100` follows `Rue 11`, and that the value function runs once
per row rather than once per comparison, which is what the decorate-sort-undecorate is for),
`tests/facets.spec.ts` (the filter/count/group layer under `FacetFilters` — a chip's count must
ignore its **own** facet, because a reviewer turns `validated` on beside `pending` to see what is
already done, and a count that went to 0 would hide the chip they turned it on to compare; plus that
an empty choice is no constraint, a chosen chip survives a zero count, and groups keep row order),
`tests/ocr-jobs.spec.ts` (the four reading jobs of `?mode=text` — the property is that they
**partition** the loaded rows, because the tabs carry counts and that is a promise that clearing all
four clears the sheet; a row matching two jobs is checked twice and one matching none is never seen,
and neither looks like an error anywhere) and `tests/ocr-regions.spec.ts` (which part of the sheet a
row was read from — the axis /scan?mode=prepare reviews along. Placed by the row's **centre**, and a
printed block beats `main_map`, because the legend is printed inside the neatline and so "inside the
map" is true of it too; the same rule as `in_rects` in `ocr.py`, which is what decides whether the
tile pass writes the row at all. Pinned on one sheet's real `triage.regions`).
`tests/catalog-series.spec.ts` (the series band on /catalog and the drawer it opens — three things
that look right from the outside and were not: that the band is in the **server's HTML**, because
`/catalog/series` spent a day reachable only through a control inside an `ssr = false` tool and the
band is now the crawlable way in; that a band row keeps its `href` while opening a drawer, since
turning it into a `<button>` would have removed that path again with nothing on screen changing;
that the series filter matches `maps.collection` and not the label beside it, the same failure the
compact type `<select>` had when it wrote `map_type` where the filter read `type` and so did
nothing, visibly working; that "Open in map" carries a `#@lat,lng,zoomz` camera, because `?series=`
alone lands a country-sized layer on the reader's last camera and draws one corner of it; and that
the drawer paints **over** the sticky nav rather than under it; and that the series page's map
button replaces a previously selected survey, since the layer stack persists across pages) and
`tests/screens.spec.ts`'s fourth
check (every `var(--token)` is one something declares — an undeclared custom property is not an
error anywhere, the declaration using it is silently dropped, and `gap: var(--space-sm)` against a
numeric scale had been rendering as no gap in three files since Sept 2026; the checker counts
Svelte's `style:--x={…}` as a declaration too, which is how two components legitimately set one from
the template). `tests/i18n.spec.ts` (the Vietnamese dictionary, which is keyed by the English source
string — the choice that makes a missing translation render as English rather than as
`home.hero.title`, and whose cost is that editing an English string silently orphans its Vietnamese
one. Four checks make that loud: every translated key is still called from somewhere, placeholders
match on both sides of a pair, no key carries the same placeholder twice, and a called key absent
from the dictionary is English on purpose rather than by accident. The extractor reads **both**
quote styles, because `.prettierrc` sets singleQuote and so Prettier flips a string to double quotes
exactly when its content holds an apostrophe — the strings most likely to be prose; a
single-quote-only regex was blind to them, reported them unused, and two sat translated-but-English
on production), `tests/series-sheets.spec.ts` (what a survey *contains*, read for display: the
status of a cell, the tally the coverage bar draws, the camera a scan-less cell opens over, and the
paged read behind the index. None of the four fails loudly — a wrong status is a plausible badge, a
dropped page of rows is a smaller denominator, and a bad camera is a map over the wrong ground. The
traps pinned by name: `source` is provenance, not possession, so a cell that arrived without a source URL
(the retired L7014 mosaic's pixels were one such case) is still **held**; the three statuses must partition the survey, because the
bar draws them as three segments of one whole and the prose says "N of TOTAL"; a degenerate cell has
to ask for a zoom a basemap actually has rather than `Infinity`; and a survey that exactly fills a
page still has to stop), `tests/tile-size-segment.spec.ts` (the IIIF **size segment**, and the 404
that hid behind it — the largest single spec here, 31 checks over `worker/src/iiifKeys`.
`vips dzsave --layout iiif3` writes every derivative with an explicit `w,h`; IIIF's canonical "this
width, proportional height" is width-only, and width-only is what @allmaps/render and OpenLayers ask
for, so a width-only request missed R2 for *every* map in the bucket — maps with a `sources/` entry
hid it by proxying each tile to their origin, and maps without one, which is every self-hosted scan,
answered `{"error":"Source not found"}` and drew nothing. The cases are real keys read out of the
bucket, and the rounding is the part worth pinning: dzsave rounds **up**, not to nearest, and `.875`
rounds up under every rule, so the obvious edge tile cannot tell `ceil` from `round` — it did not,
for a year. Also pinned: a corner tile takes its height from the scale factor rather than from the
rounded width, whole-image regions collapse to `full`, `full/max` resolves to the widest derivative
the bucket really holds, a width wider than the image is clamped rather than promised, a
`/v<digits>` prefix becomes a key prefix without disturbing the rest, and anything the rewrite
cannot account for falls through to the proxy rather than being guessed at. Get any of it wrong and
nothing throws — the tile simply is not found again). Pure checks live here rather than in a second
framework because Playwright is already installed.
The four migration-088 checks in `tests/write.spec.ts` are the ones that matter, because the minting
rule lives in Postgres and nothing in the browser can be wrong about it: that a sheet alone gets its
bare name, that a second sheet of the same name pushes **both** onto the year rather than letting
the incumbent keep the bare slug by seniority, that the address the incumbent gave up still 301s to
it, that a true tie (same name, same year) falls back to a counter and only then, that a **rename
does not re-address** a sheet, and that a uuid and a retired slug both redirect while a name that
was never an address still 404s. The demotion is the half worth the test: get only the minting right
and the archive looks correct while every link to the older sheet has quietly moved. They also spell
`status` out on every fixture, because `maps.status` still defaults to `pending_georef` (migration
001) and migration 060 narrowed the check constraint without touching the default, so an insert that
omits it is rejected — which presents as a null row rather than as an error about status.

`tests/footprint-queue.spec.ts` pins the paged read behind the Validate queue
(`readAllPages` in `src/lib/data/supabase/footprints.ts`). PostgREST caps an unbounded select at
1000 rows without saying so; the 1882 colour run puts 1,443 proposals in the queue, parcels first,
so the reviewer saw 1,000 and the 443 that never appeared were buildings. Three checks: a queue past
one page is read whole, one that exactly fills a page still stops, and a failing page throws rather
than returning a short queue.

The migration-103 check saves a neatline through the real `PATCH` route and asserts **two**
`georef_versions` rows, `mirror` then `neatline`, one per history file the route wrote, with
the second as `map_georef_current`. The first row is the one worth the test: it is the snapshot of
the version being replaced, and losing it is how a georeference goes missing from history without
anything failing.

`tests/work-items.spec.ts` (two checks) pins the join between the public pages and the tracker: every
`items: [...]` a `/changelog` release or `/blog` post names must be an open item in `docs/ROADMAP.md`
or appear in backticks in `docs/roadmap-record.md`. A renamed or mistyped item still renders, so
nothing else would notice the page now describes work that does not exist under that name. The first
check asserts ROADMAP still parses into more than 50 names, so a format change cannot turn the second
into a pass on an empty set.

`tests/schemaCheck.ts` holds no tests of its own: it is the ~50-line JSON Schema subset walker
`tests/write.spec.ts` imports to check the shapes in `contracts/`, and it reports anything outside
that subset through `unsupportedKeywords` rather than passing it silently, so adding an unsupported
keyword to a contract fails loudly instead of going unchecked.

Three write checks and `tests/review-upload.spec.ts` pin the review store (mig 122). The write checks:
a worker key upserts a task and its items (idempotent; bad shapes 400; a key scoped to another kind
403; no token 401); `review_events` refuses UPDATE and DELETE from the **service role**, refuses a
duplicate `client_id`, a `decided_at` before `shown_at` and an event for no item, and an item or task
with events cannot be deleted; a reviewer reads only their own events and no client role can read
`review_items` (the blind arm's proposal) or `review_tasks`; and `GET /api/pipeline/review-events`
pages by id and freezes the task's seed once events exist. Events cannot be deleted, so each run uses
its own task key and leaves them behind (`npm run db:test:reset` clears them). The pure spec pins the
shape checks (`blind_frac: 20` would show nobody a proposal and nothing else would notice).
`tests/word-round.spec.ts` and one write check pin `/contribute/read`: which readings match, that a
round leaving out its known word does not count, that the reply never says which word is known, and
that a resent round is stored once. The write check calls Cloudflare's published Turnstile test pair, so
it needs the network. `work/review-kit/word_readings.py --self-check` pins the list staff approve.
`work/review-kit/review_sync.py --self-check` pins the export: events formatted as `review_record`
lines are byte-identical to the originals and give the same `load()`, `sittings()` and `wilson()`.

One write check pins `/api/context`'s `legend[]`: a public fixture map with a validated `px=` legend
entry returns one point (inside the radius and the year window, `src: 'manual'`, passing
`context.schema.json`); the entry's stray `geom` never appears under `labels` (mig 115); and the
same map as a draft gives no `legend` to an anonymous caller or to staff.

**Write paths** are covered separately by `npm run test:write` (`tests/write.spec.ts`, 41 tests)
against a **local** stack, never production: `npm run db:test` runs
`supabase start -x vector -x logflare` and seeds one staff user + one map via
`scripts/seed-test-db.mjs`. The suite throws unless `PUBLIC_SUPABASE_URL` is a loopback address, and
deletes every row it writes. Credentials come from `.env.test` (the CLI's published demo keys,
committed on purpose) which Vite loads for the `--mode test` dev server on port 5199. Server-route
auth is done by letting `@supabase/ssr` mint the session cookies, so chunking and encoding match the
app exactly. The same two commands run on every PR as the `write` job in `.github/workflows/ci.yml`,
which is the only place they are guaranteed to run: a dev machine without Docker cannot start the
stack, and migration 091 reached production that way — schema verified by hand, write path
unexercised until CI ran it.
Local ports are **54421** for the API and **54420** for the shadow DB, not the CLI defaults —
54321/54320 collide with another local project. `-x vector -x logflare` is needed under colima:
those containers bind-mount `/var/run/docker.sock`, which colima cannot provide.

Three more checks run on every PR, each as its own job in `ci.yml`. The `python` job runs
`scripts/run_selfchecks.py`: every offline Python self-check under `scripts/` and `work/` (51 runs,
no network, no key, no GPU). It lists the 10 it skips and why (GDAL or torch is missing, the check
reads files another script wrote, or tesseract reads the test image differently by version), and fails when a new self-check is in neither list, so a check
cannot be added and then never run. The `worker` job type-checks `worker/` (`npm run check`), which
the root `npm run check` never reaches. The `layout` job runs `scripts/check_workspace_layout.py`:
every path in `docs/workspace-model.json` exists and every compatibility link still resolves.

Migrations 105–108 (applied to production 2026-10-04) have a separate database regression fixture at
`tests/sql/l7014-model.sql`. It applies the actual migration files to a small disposable pre-105
schema in local PostgreSQL, including the prior generated-key index and dependent view, then checks
legacy data backfills without changing addresses or scan metadata and without guessed printing
identities; a collection rename preserves series UUID membership;
printings do not inflate the one-cell index; separate institutions and scans retain their own
identities; unresolved/out-of-index source items and standalone maps remain legal; whole, W, E, and
assemblage parts are accepted; and contradictory links are rejected. It also checks verified
evidence requirements, the status default, archive replacement/self/cycle guards, and public/draft
gates as anonymous, signed-in, and actual `service_role` sessions (the latter bypasses RLS). It never
connects to Supabase or production. Create a fresh loopback PostgreSQL database named
`vma_l7014_model`, set `VMA_MODEL_TEST_DATABASE_URL` to its connection URL, then run
`npm run test:model-sql`. The runner refuses any other database name or non-loopback host. This
fixture is a migration regression check, not a full Supabase replay, production rollout or evidence
that catalog records have been reviewed.


Text grouping is also covered by `tests/ocr-review-keys.spec.ts`: ordered Shift-click
selection, member-to-parent selection, and preventing a multi-selection from
validating only its last box. `tests/sql/text-groups.sql` applies migrations 112–114 in
an isolated local PostgreSQL database named `vma_text_groups` and checks reading
order, grouping across runs with original run IDs preserved, one search result,
draft visibility, unchanged original geometry and review
state after ungrouping, rejected nested/cross-map/stale selections, atomic failure,
service-only RPC grants, and subpixel serialization rounding without accepting
a moved envelope. Its spatial functions are explicit stand-ins; it does
not test PostGIS or Allmaps accuracy. Run against a fresh local database with
`psql "$VMA_TEXT_GROUP_TEST_DATABASE_URL" -f tests/sql/text-groups.sql`.

`tests/text-group-schema.spec.ts` pins the migration-112 compatibility boundary:
only a missing grouping column enables the legacy reader; permission, network,
and unrelated schema failures remain errors. The review controller also checks
that grouping availability follows the server and clears when changing maps.
The OCR reader and existing write paths remain usable before migration 112;
grouping reports unavailable until its columns exist.

`tests/ocr-drafts.spec.ts` verifies the shared OCR working copy: zero writes while
staging, coalesced geometry/text patches, batched verdicts, creation and edits before
grouping, temporary-ID remapping, cancellation before Save, existing ungroup before
member edits, partial-save recovery without repeating confirmed writes, cache
restoration, baseline immutability after Save, and external-change conflicts. The
browser check used the actual sidebar, box panel, group panel and OpenLayers tool
with mocked writes: table/panel synchronization, above-neatline label visibility,
Shift-click grouping, refresh recovery, explicit Save, deferred Ungroup, local
presets, and no list reload after writes. It does not validate a production rollout.

Area coverage is pinned by `tests/catalog-areas.spec.ts` (secondary provinces,
empty-list fallback and unknown coverage) and `tests/local-search.spec.ts`
(province names find sheets whose titles omit them, in both boundary sets).
The area check in `tests/catalog-series.spec.ts` compares the server-rendered
map lists with anonymous `/api/search?area=`, checks draft exclusion, sitemap
links and unknown-area 404s, and verifies that the catalog link initializes
the province filter with the same count after hydration. These are read-only.

## Start-up JavaScript budget

`npm run build` ends with `scripts/check-startup-js.mjs` (CI's `verify` job runs it through the
build). For each page it sums the gzipped size of every chunk the browser must fetch before the page
can draw: the two SvelteKit entry files, the route's layout and page nodes, and everything those
import statically, walked through the Vite manifest. A dynamic `import()` is not counted, which is
the point: code that loads on use stays out of the number. For `/explore` the warped-map layer
(`@allmaps/openlayers`) is added by name, because the first sheet awaits it.

| Page | Measured 2026-12-14 | Budget | Before the work |
|---|---|---|---|
| `/explore` (phone, up to the first tile) | 403.9 kB | 445 kB | 528.7 kB |
| `/` (home) | 121.9 kB | 135 kB | 133.3 kB |

Units are gzip, 1 kB = 1024 bytes. A budget is the measure plus about 10%. When the build fails,
the output lists the largest chunks on the way to first draw and which chunk imported each; the fix
is almost always to load the new code on use (`import()` behind the click, key or condition that
needs it). If code truly belongs at start-up, raise `budgetKb` in `scripts/check-startup-js.mjs` in
the same PR and say why in the PR text. The check does not time anything; it does not replace
looking at a real phone trace after a large change.

What loads on use today (2026-12-14): the command palette (the first ⌘K, `/`, nav search or seeded
field; off `/explore` it also arrives in an idle moment), the Vietnamese dictionary (only for a
Vietnamese page, `loadDictionary` in the root `+layout.ts`; the server registers it in
`hooks.server.ts`), the guided tour and its coachmark library, the Archive basemap's vector-tile
code (first time Archive is shown), the legend point editor, the story player, the press panel, the
legend-point and footprint layers, and the phone's Browse, Layers and Info panes (first time a drawer
opens or a `?series=` link needs one). Desktop loads the two rails at once, in parallel with the map.

## Search quality score

`node scripts/search-eval.mjs <base-url> [out.json]` scores the three map searches (⌘K and other
`/api/search` callers, the catalogue's in-browser search, Explore) and the map-text search against
the fixed set in `tests/fixtures/search-golden.json`. Read-only GETs; run it against the live site
and a local server and compare. The map standard is name-based (a map is expected when its name or
province fields carry the place under any spelling), so "hits outside the standard" are not all
wrong: Indochina queries find the whole Indochine series through its collection name. The rule all
three share is `$lib/core/search/` (`query.ts`, `rank.ts`, `labelMatch.ts`), unit-tested in
`tests/search-query.spec.ts`.

Dec 2026, live → this rule: maps found 20% / 53% / 53% → 99% each; queries finding nothing
19 / 8 / 8 → 0; map-text rows containing the word asked for 31% → 88%.
