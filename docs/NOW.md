# Now — what matters this month, and why
Updated: 2026-12-25 · Review by: 2027-01-31 · Indexes: `docs/` (bets, board), `plans/`

**Read this first, every session.** It holds the bets that serve the goal, what only Tue can do,
and who is working on what. What VMA is, and the goal itself, is `CONCEPT.md`. `ROADMAP.md` is the
backlog behind it; nothing here repeats its detail. Keep this file under 70 lines: when a bet closes,
replace it, and when an idea arrives, put it through the gate before it gets a branch. Public repo:
no application dates, referees or contacts here — those live in `docs/private/`.

## Goal

**Link** maps that never agree, **measure** what it costs and how often it is right, and count only
**checks that could have failed**. Full text: `CONCEPT.md` §The goal.

## Bets

| Bet | So what | Done when |
|---|---|---|
| **1a. Place links, 1882** (`place-links`, `then-now-blocks`) | One owner sitting gives a measured linkage result now. | Owner-confirmed links with measured accuracy and seconds per item. Plan: `plans/digest-pipeline-plan.md` |
| **2. Measured gates** (`review-events`, `paper-audit-100k`) | Turns "it works" into numbers: error rate with an interval, seconds per item. The paper's contribution. | The baseline's "unmeasured" cells have numbers |
| **1b. 1882 full extraction** — parcels → roads → lots | The worked example every claim points to. Needs owner reference tracing and a GPU run. | **Later**, after 1a and 2. Plan: `plans/image-processing-1882-plan.md`. Code parked on `1882-extraction` (one commit, unreviewed; mig 120–121 not applied; renumber past 130 before it merges) |
| **3. Corpus to link against** — series georef, OCR drain | Serves the product, not the next weeks. | **Later**, after 1a and 2. ROADMAP *Do next* |

## Tue only — the bottleneck

1. Place-links and then-now sittings (local pages on ports 8792 / 8793)
2. G1: merge and deploy `ingest-auto-queue`
3. 1971 series: credit line and scan date
4. Look at the 15 placed L909 sheets (merged in #59)
5. 1882 river: ship the approved water, or park it — `feat/1882-1898-processing`; crops in `../vma-snapshots/261017-1882-river-crops/`

## The idea gate

Before an idea gets a branch, answer three lines:

1. **Which bet does it serve?**
2. **Smallest test** — one afternoon, one sheet, one number.
3. **Kill result** — what outcome means stop?

No bet → it goes to *Parked* below, not into code. A finished experiment's journal opens with
**Question → Answer → So what** (which bet moved, and how).

## Board

One row per open stream. Owner is Tue or Claude. Prune when merged.

| Stream | Owner | Where | Next step |
|---|---|---|---|
| Place links + then-now (offline, ports 8792/8793) | Claude | merged (#64); `work/image-processing/experiments/{place-links,then-now}/` | Tue's sittings, then Opus scores |
| Paper audits (pushed, no worktree) | Claude | `paper-audit-100k` (§9 audit), `paper-claim-rows` (R rows 23 and 99, 1 commit), `indochine-printed-audit` | Rebase onto main (scripts moved in #77), then Tue's sittings. `indochine-printed-audit`: check against the placement run below, likely overtaken |
| Ingest (auto-queue; OCR sizing) | Claude (Sonnet) | `ingest-auto-queue` @ a57c8746 (pushed, no worktree); OCR sizing merged | Auto-queue done and checked; waits on Tue (G1) and Gallica 403. OCR: cap tiles by a pixel target |
| Small open work | Claude · **Tue** | `l909-sources` and `press-image-proxy` (pushed, no worktree); PRs #135 (`series-seams`) and #106 (`admin-2025-resolutions`, settles 21 open name rows) | L909: rebase onto main (#77), then PR with scripts and records only. Press proxy: idea gate, then PR or park. #135, #106: review and merge, or close |
| Review page in the app (bet 2, `review-events`) | Claude | PR 1 merged (#82; mig 122 live 2026-10-18); page PR #101 (`review-page`) open; #128 (`aerial-label-1950`, a 1950 aerial label task) open | Review and merge #101, then #128 (`docs/plans/review-page-plan.md` §8) |
| Data model: activities (bets 1a, 2) | Claude | plans and dedup 1–2 merged (#85; mig 123–124 live 2026-10-18) | `activities` table, per `plans/data-model-target.md` |
| PhD applications | Tue + Claude | `docs/private/applications/` (private; its own `CLAUDE.md` and claims ledger) | Every factual claim checked against a page image before anything is sent |
| Corpus: every map of Vietnam we know of (bet 3) | Claude | merged (#108); `plans/corpus-plan.md`; Rumsey 52 → 243 in the queue 2026-10-21 | Step 2 of `plans/corpus-plan.md`: check each scout reads all its pages |
| MapSAM2 the upstream way (bet 1b, Later) | Tue + an outside infrastructure helper | merged (#117, #118, #124); `work/MapSAM2/TECHNICAL.md` §7 | Tue: was the ask sent? If yes, the helper builds the harness only (prompt-free, memory on, fp16, logged runs); Tue traces ~10 full tiles after 1a sittings |
| Two map books as series (bet 3) | Claude | merged (#107); `work/tonkin-1950/`, `work/cochinchina-1889/` | Tonkin 1950: 11 sheets placed from the printed graticule and public 2026-10-21 (15 rows). Cochinchina: river-match (rivers vs OpenStreetMap, no graticule) placed 4 of 11 plates that pass a rule fixed beforehand (Mỹ Tho, Vĩnh Long, Bến Tre, Gò Công; pushed to Allmaps); the other 7 fail or lack checks, so the series still needs hand points or chaining from placed plates. River-match results are kept outside the repo (private research, moved 2026-11-17) |
| Indochina 1:100,000 placement (bets 2, 3) | Claude | Branch `tick-publish` (the copy on GitHub is far behind the local one); data and code: `lqtue/indochina-100k`, Zenodo 10.5281/zenodo.25566719; post live (#182) | Add the preprint DOI when EarthArXiv gives it; decide how the code comes to `main`. #133 and #134 were closed 2026-12-08, overtaken by it |
| Read words without an account | Claude · **Tue** | #183 (`contribute-words`) open | Tue: Turnstile keys, migration 130, merge, load the word crops |

## Parked

Ideas with a plan but no current bet. Reopen by moving one into a bet, not by starting it.

- Admin units for Saigon (was bet 1c): closed 2026-11-30 at its kill date by Tuệ. Plan: `plans/series-admin-saigon-plan.md`; groundwork `experiments/admin-lines/`.
- Walk (`plans/walk-plan.md`): first ask people for photo sets of standing buildings (place, date, CC BY); 3D later, from those sets. Test: one landmark, two weeks. Kill: under ~5 usable sets, or no clear licence.
- The 4D city, behind Walk (`CONCEPT.md` §The horizon; `city-reconstruction-plan.md` only on branch `docs/city-reconstruction-plan`; `panorama-match` killed at 131 m) · admin units for all of Vietnam (follows the Saigon test above; name key: the 1950 Tonkin book, Rumsey 14320, 1:100k, public domain, ingested as drafts 2026-10-20; Hà Nội patch, one reader: 23 of 50 names fully readable, 50 of 50 at least partly, the misses are tone marks, so match without them; a second reader would firm it up; also needs a line-type model for 1:25k bounds — test: trace one Sơn Tây tile per legend class, train, score a second tile; kill: commune dots unreadable at scan resolution; `experiments/admin-lines/`) · Gallica text harvest · street-name pairs.
- Clearance watch, Hà Nội and HCMC (idea 2026-11-03, after datacenterbuildout.com's method): Sentinel-2 before/after pairs, scored for built-up loss and bare-soil gain rather than gain; each cleared block then shown on the old sheets that record what stood there (*keep*). Test: the Hoàn Kiếm east block, a 2024 against a 2026 dry-season scene, built-up loss only. Kill: a known cleared block of about 2 ha does not stand out from its neighbours at 10 m (then it needs paid imagery).
