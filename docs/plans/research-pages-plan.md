# Research pages and a Swiss editorial style

Updated: 2026-12-01 · Status: plan, not started · Branch: `research-pages` (from `home-refresh`)

## Question → so what

The site shows the product (catalog, viewer, contribute) but not the studies behind it: the datum
audit, the OCR scores, the series placements, the ones that failed. A reader who wants to know how
the work is done finds a blog sorted by date and nothing else. This plan adds one page that lists
the studies, gives the editorial pages a plainer look, and writes two or three posts on finished
studies.

## Idea gate

1. **Bet:** none of the current bets directly; it shows the results of bet 2 (measured gates) to
   readers outside the repo.
2. **Smallest test:** a `/research` page with 6 study cards, each number checked against a file in
   this repo, in the new style.
3. **Kill:** fewer than 6 public studies have a number that traces to a repo file → no page; write
   one strong post instead.

## Two models (read 2026-12-01)

| | EPFL DHLAB | Digitizing Vietnam | VMA, proposed |
|---|---|---|---|
| Top level | People, Research, Projects, Datasets, Tools, Interfaces, Publications, … (16) | Collections, Research, Pedagogy, Outreach, Resources, About | **Maps · Research · Tools · Blog · About** |
| Research | 11 named lines; a flat grid of ~14 project cards (picture, title, funder and years) | "hubs" by topic (Hán-Nôm, folklore), each with its collections, tools and resources; a separate tool list | four topics and a few projects; one card per study, with its result |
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

## 1. `/research`: the studies

- **Scope rule (decided 2026-12-01):** the page shows only work built on VMA's maps. Studies that
  use other data (satellite series, decrees, model tests) are not VMA's and stay off it; a separate
  personal research page may list them later. Words: "an archive and the research built on it",
  "projects", "studies"; not "lab" (one owner), "platform" or "branch".
- **Two levels, as DHLAB has them:**
  - **Topics** (research lines), four, named in the field's words with one plain line under
    each (decided 2026-12-01). Each topic page has a paragraph on what the field is and why it
    matters, then its studies. The seven keys of `~/Work/KNOWLEDGE.md` §3b stay underneath, so the
    index and the notebooks do not change; the page only groups them:

    | Topic | Plain line | Keys |
    |---|---|---|
    | **Source Discovery and Criticism** | Which maps, texts and photos exist, which copy which, and how far each can be trusted | `discovery`, `verification` |
    | **Georeferencing and Information Extraction** | Putting sheets in place, and reading their names and shapes as data | `georeferencing`, `text-spotting`, `segmentation` |
    | **Historical Gazetteers and Multimodal Linking** | One place across names, regimes, maps, texts and photos | `entity-linking` |
    | **Spatial History and Urban Change** | When streets, blocks and canals changed, with Saigon–Ho Chi Minh City as the worked case | `change` |

    Verification is VMA's contribution, so in the first topic the checking studies come first and
    the paragraph says that checking is the part VMA measures. Georeferencing covers series
    placement, datum shifts and single-sheet refits (sheets in pieces, seams, honest error
    numbers). Multimodal linking is new and early: the canal case is its model; new work there
    goes through the idea gate.
  - **Projects**: work that crosses topics, one card each, linking to its studies. Vietnam Map
    Archive itself; HCMC buildings (if the owner agrees to a public card; data stays private);
    the Khánh Hội chain (stopped). A study sits under one topic and at most one project.
- **Outreach** is not a section yet: HACW (a related project, linked out; not part of VMA), the
  press and the one public story go in a short list on About until there are about five items.
- **Data** in `src/routes/(editorial)/research/studies.ts`, shaped like `blog/posts.ts`:
  `key`, `title`, `topic`, `project?`, `question`, `status` (`done · partial · waiting · stopped`), `result` (one
  sentence, one number), `source` (repo path), `post?` (blog slug), `years`.
- **A test** (`tests/studies.spec.ts`) fails if a `source` path does not exist or a `post` slug is
  unknown. This makes the claim check one that can fail.
- **Card:** a new component `features/research/StudyCard.svelte`, styled through the existing
  `.section-card` tokens; no second card class (`tests/screens.spec.ts`).
- **Stopped studies stay on the page** with their kill result. "A check counts only if it could
  have failed" applies to studies too.
- Page chrome goes through `work/copy/translate-vi.md`; card bodies stay English, as blog posts do.
  Run the i18n test after `gen-i18n` (it rebuilds `vi.ts` whole).

**Candidates** (public repo work only; each number re-checked before it goes in, because
`studies.md`-style registers copy numbers rather than measure them, and some paths have moved):

| Key | Topic (old verb) | Where to check |
|---|---|---|
| `l7014-datum` | place | `work/research/zenodo/package/regen/REGEN.md`, `docs/journals/261003-l7014-audit.md` |
| `indochine-100k` | place | `work/indochine-100k/` |
| `tonkin-1950` | place | `work/tonkin-1950/` |
| `ocr-names` | read | `work/ocr/EVAL-BASELINE.md` |
| `shapes-1882` | read | `docs/journals/260919-seg-audit.md` |
| `mapsam2-upstream` | read | `docs/journals/261116-mapsam2-upstream-repro.md` |
| `admin-lines` | link | `work/image-processing/experiments/admin-lines/` |
| `review-cost` | check | `docs/journals/261012-manual-baseline.md` |
| `copy-detect`, `panorama-match` | check, place | path not found on `main`; find or drop |

Not on the page without the owner's yes: studies whose files sit outside this repo.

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

## 3. Posts

Two or three, only on studies that survive §1 and are not covered yet (the September posts already
cover the L7014 datum). First picks: OCR names scored against the street index; the review-cost
baseline; one stopped study and why it stopped.

## Order

1. Check each candidate's number against its file; count survivors (the kill check).
2. `studies.ts` + its test + `/research` + `StudyCard`; nav regrouped to Maps · Research · Tools ·
   Blog · About (today's Explore and Contribute menus fold into Tools).
3. Scoped tokens and the type scale; home, about, blog, research restyled.
4. Posts.
5. `npm run check`, `npm run build`, smoke and i18n tests; screenshots of each page, light and dark.

One PR after `home-refresh` merges. Nothing pushed without the owner's yes.

## Open

- CONCEPT.md's Words row "a small volunteer project" no longer appears on any page: change or keep.
- Use "research" and "studies", not "lab": CONCEPT's Words rule out "institution".
