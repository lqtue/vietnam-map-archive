# Research pages and a Swiss editorial style

Updated: 2026-12-01 · Status: plan, not started · Branch: `research-pages` (from `home-refresh`)

## Question → so what

The site shows the product (catalog, viewer, contribute) but not the studies behind it: the datum
audit, the OCR scores, the series placements, the ones that failed. A reader who wants to know how
the work is done finds a blog sorted by date and nothing else. This plan adds research topics,
cards and projects, sorts the blog to match, and gives the editorial pages a plainer look.

## Idea gate

1. **Bet:** none of the current bets directly; it shows the results of bet 2 (measured gates) to
   readers outside the repo.
2. **Smallest test:** a `/research` page with 6 cards, each number checked against a file in
   this repo, in the new style.
3. **Kill:** fewer than 6 cards have a number that traces to a repo file → no page; write
   one strong post instead.

## Two models (read 2026-12-01)

| | EPFL DHLAB | Digitizing Vietnam | VMA, proposed |
|---|---|---|---|
| Top level | People, Research, Projects, Datasets, Tools, Interfaces, Publications, … (16) | Collections, Research, Pedagogy, Outreach, Resources, About | **Maps · Research · Tools · Blog · About** |
| Research | 11 named lines; a flat grid of ~14 project cards (picture, title, funder and years) | "hubs" by topic (Hán-Nôm, folklore), each with its collections, tools and resources; a separate tool list | four topics, twelve cards, two projects |
| Tools | own page | own list, each tool "Learn more" | viewer, read, place, check, each one line and a link |
| Others' work | partners named | Resources: indexes of other archives and journals | the corpus sources (`plans/corpus-plan.md`) as a "Where the maps are" list, later |

What VMA takes: DHLAB's flat card grid and its separation of research from tools; DV's hub idea in
small form (a line page shows its studies, the tool it uses and the maps it rests on). What VMA
does not take: Pedagogy and Outreach as sections (no material yet), and a people page (one owner).
DV's Resources lists "collections about Vietnam maps"; VMA could be one of them later.

## Scope

In: the editorial register only (`docs/guides/design-system.md` §Philosophy): `/`, `/about`,
`/blog`, the new `/research`. Out: tool pages (`/explore`, `/scan`), the catalog's tables, admin.
NavBar lives in `(editorial)/+layout.svelte`, so the change stays inside that group.

## 1. Three kinds of page (decided 2026-12-01)

| | **Research** (topics → cards) | **Projects** | **Blog** |
|---|---|---|---|
| Answers | What do we study, and what is known? | What are we building? | What happened, and why does it matter? |
| Unit | 4 topics; a card is one line of work, its studies inside, one result each | a named effort that runs for years and feeds several cards | one dated story |
| Changes? | yes: status and results update | yes, slowly | no; a later correction is a dated note at the top |
| Length | 3–4 lines a card | one page: aim, scope, the cards it feeds | 800–1,500 words |

Sorting rule: a question with a result → a **card**; a thing people use that feeds several cards →
a **project**; a story worth telling once → a **post**, which links to its card. Example: the 1923
sheet in pieces is a study on the card *Single sheets* (topic 2), was needed by the project *HCMC
buildings*, and is told in a post *A map in four pieces*.

**Scope rule:** only work built on VMA's maps. Studies on other data (satellite series, decrees,
model tests) stay off; a personal research page may list them later. Words: "an archive and the
research built on it", "projects", "studies", "cards"; not "lab" (one owner), "platform" or
"branch".

### 1a. Research: four topics, twelve cards

Topics are named in the field's words with one plain line under each, as DHLAB names its research
lines. Each topic page has a paragraph on what the field is and why it matters, then its cards. The
seven keys of `~/Work/KNOWLEDGE.md` §3b stay underneath, so the index and the notebooks do not
change.

| Topic | Plain line | Keys |
|---|---|---|
| **1. Source Discovery and Criticism** | Which maps, texts and photos exist, which copy which, and how far each can be trusted | `discovery`, `verification` |
| **2. Georeferencing and Information Extraction** | Putting sheets in place, and reading their names and shapes as data | `georeferencing`, `text-spotting`, `segmentation` |
| **3. Historical Gazetteers and Multimodal Linking** | One place across names, regimes, maps, texts and photos | `entity-linking` |
| **4. Spatial History and Urban Change** | When streets, blocks and canals changed, with Saigon–Ho Chi Minh City as the worked case | `change` |

Verification is VMA's contribution: in topic 1 the checking cards come first and the paragraph says
checking is the part VMA measures. Multimodal linking is new and early; new work there goes through
the idea gate.

Cards (study keys from `~/Work/knowledge/studies.md`; † = files outside this repo, on the page only
with the owner's yes):

| Topic | Card | Studies inside |
|---|---|---|
| 1 | Checks that could fail | `georef-blind`, `indochine-tick-audit`, `paper-audit-100k`, `review-cost` |
| 1 | Copies and independent witnesses | `copy-detect`, `agreement-not-confirmation`† |
| 1 | Every map of Vietnam, and who holds it | `corpus`, `virtual-saigon`, `l909-sources` |
| 2 | Placing whole map series | `l7014-datum`, `indochine-100k`, `tonkin-1950`, `cochinchina-1889`† |
| 2 | Single sheets: pieces, seams, honest errors | 1923 four pieces†, 1942 Chợ Lớn†, 1959†, 1947 / 1968 fits†, `aerial-1950`†, `kh9-1972`† (stopped), `panorama-match` (stopped) |
| 2 | Reading place names | `ocr-names`, `tonkin-names`, `ocr-ingest-sizing` |
| 2 | Tracing shapes | `shapes-1882`, `mapsam2-upstream`, `river-1882`, `admin-lines`, `semap-blocks`† |
| 3 | Old places, today's city | `hcmc-streets`†, `place-links` |
| 3 | Administrative units through time | `khanh-hoi-chain` (stopped), `biggest-admin-change` |
| 3 | One place, every source | `canal-case`† |
| 4 | Dating a city block by block | `hcmc-dating`†, anchor decay†, `urban-expansion`† |
| 4 | Then and now | `then-now`, `dong-ngac` |

Stopped studies stay on their card with their kill result: "a check counts only if it
could have failed" applies to studies too.

### 1b. Projects

Three: **Vietnam Map Archive** (the catalog and tools) and **HCMC buildings** (every
block dated from maps; a public card only if the owner agrees, data stays private) and **Temporal Fabric, Saigon** (the `work/proto/fabric` viewer, served as a static page at `/projects/fabric/`; added 2026-12-01). A card sits
under one topic and feeds at most one project. The Khánh Hội chain is a card, not a project (one
question, a result, stopped).

**Outreach** is not a section yet: HACW (a related project, linked out; not part of VMA), the press
and the one public story go in a short list on About until there are about five items.

### 1c. Data, test, components

- `src/routes/(editorial)/research/cards.ts`, shaped like `blog/posts.ts`: `key`, `title`, `topic`,
  `project?`, `question`, `status` (`done · partial · waiting · stopped`), `result` (one sentence,
  one number), `studies[]` (each `key`, `source` repo path), `posts[]` (blog slugs), `years`.
- `tests/research.spec.ts` fails if a `source` path does not exist, a post slug is unknown, or a
  post's `topic` is not one of the four. The claim check can fail.
- `features/research/ResearchCard.svelte`, styled through the existing `.section-card` tokens; no
  second card class (`tests/screens.spec.ts`).
- Page chrome goes through `work/copy/translate-vi.md`; card bodies stay English, as posts do. Run
  the i18n test after `gen-i18n` (it rebuilds `vi.ts` whole).

## 2. Swiss editorial style

One rule: type, grid and rules carry the page; no decoration.

- **Tokens, scoped:** under the editorial layout wrapper, set `--shadow-*` to `none`,
  `--radius-sm/md/lg` to `0`, borders to 1px. No new token names, no change to `:root`, so tool
  pages keep their look.
- **Type:** Inter for headings and body (drop the display face on editorial pages); a fixed scale
  (for example 14 / 17 / 24 / 40 / 64); flush left, ragged right; numbers as tabular figures.
- **Grid:** 12 columns, a fixed gutter; section heads in the left 3, text in the next 6.
- **Colour:** ink, ground, and `--color-primary` used once per page, as `tokens.css` already says.
- **Hover:** underline or a colour change; no movement (drops the `translate(-3px,-3px)` lift).
- `design-system.md` §Philosophy is rewritten in the same PR; `/screens` is checked for both
  registers.

## 3. Blog: aligned and cleaned

Posts record what was believed on their date (`posts.ts`): the cleanup sorts, tags and corrects,
it does not rewrite.

| Action | Posts | How |
|---|---|---|
| Move product notes to `/changelog` | 9: six-layer method, March update, both April platform notes, layer stack, explore and trip, cleanup, basemap, sixteen pages | Fold each into its version in `changelog/releases.ts`; old URLs 301 to it. Read each first: one that holds a method story (the six-layer post may) stays as research |
| Tag research posts with one topic | 9: GCP propagation, buildings as ground control, two map series, what we are doing now, nine OCR faults, the gate, searching inside the sheets (topic 2); scouting 3,373 maps, 62 Tonkin sheets (topic 1) | New `topic` field; each links to its card |
| Correction notes | any claim since changed (the 470 m note is the model); stale counts; words CONCEPT now rules out ("platform", "time machine", "AI-powered") | A dated note at the top; the text stays |
| Press | Saigoneer | Stays as a post tagged Press; also listed in Outreach on About |

The blog page gets filter chips: the four topics, and Press. About 10 posts remain, all tied to a
topic.

**New posts, topics 3 and 4 first** (they have none):
1. Khánh Hội: why the chain stopped at 3 of 7 (public; can be written now)
2. A map in four pieces: the 1923 sheet (needs the owner's yes)
3. One canal, every source (needs the owner's yes)
4. Dating a city block by block (needs the owner's yes)

## Order

1. Check each card's number against its file; count the cards that survive (the kill check).
2. `cards.ts` + its test + `/research` (topic pages, cards) + project pages; nav regrouped to
   Maps · Research · Tools · Blog · About (today's Explore and Contribute menus fold into Tools).
3. Blog cleanup: read the 9 product notes, move them to `/changelog` with redirects, tag the rest,
   add correction notes, filter chips.
4. Scoped tokens and the type scale; home, about, blog, research restyled.
5. New posts, Khánh Hội first.
6. `npm run check`, `npm run build`, smoke and i18n tests; screenshots of each page, light and dark.

One PR after `home-refresh` merges. Nothing pushed without the owner's yes.

## Open

- **Decided 2026-12-01:** all † studies go on the page for now (results and text only; data,
  third-party images and survey outlines stay private). Each card is then checked one by one with
  the owner before the PR. A † card's `source` is a private path the repo test cannot see, so it
  carries `private: true` and the test skips its path check.
- CONCEPT.md's Words row "a small volunteer project" no longer appears on any page: change or keep.
