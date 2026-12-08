# vma-place: placing a map series, with checks that could fail

Written 8 Dec 2026. Built from the 1:100,000 Indochina work (both editions, 3-7 Dec; record:
`docs/paper-placement/record.md`; review: the private retro of 8 Dec) and the five changes that review asked for.
This file is the contract. Code that does not follow it is a bug.

## What it claims
A series is placed from what each sheet prints, every stage ends in a gate that could fail, and the final placement is
tested blind on randomly drawn sheets with pass marks set first. A run leaves a record from which anyone can rerun every
number and get the same answer. That record is the paper's evidence; the paper quotes only numbers `verify` reproduces.

## Stages
Each stage reads the previous stage's outputs and writes its own, plus a gate verdict. A stage never reads a later
stage's output. No stage writes to the live site; only `publish` does, and only after `verify` passes.

| # | Stage | Automatic | Gate (fixed before it runs) | Person |
|---|---|---|---|---|
| 0 | **Scout**: read each sheet before processing | card per sheet: frame type, printed coordinates and their kind, lineage (survey key, surveyors, years, source note, revision), edition, neighbours, oddities; group sheets; route each group | cards against the person's blind reading on a random sample (agreement bar) | y/n on cards (with plants); one-off sheets |
| 1 | **Place from the print** | per frame group, a finder that may say "no answer"; corners -> printed values -> placement | finder scored on blind corner clicks: answered corners within a px bar, refusal allowed | clicks or y/n where the finder refuses |
| 2 | **Catalogue check** | printed cell vs catalogue box vs neighbours' cells; list faults | machine reads of printed values against blind typed labels | yes before any fault fix |
| 3 | **Witnesses** | independent of the placement and of each other: ground points (OSM, imagery), heights, written sources | each witness has its own rule (e.g. heights accepted against nulls) | clicks on imagery; source reading |
| 4 | **One correction, fixed first** | a shared shift (series, or lineage group if stage 0 shows one) | **join score** on every shared edge must pass before any sheet moves | look at the flagged joins only |
| 5 | **Blind test** | random draw, page, score, both-ways count of unscored sheets | pass marks committed before the draw | blind clicks |

`publish`: refuses unless (a) every stage's gate passed, (b) every input of the publish files was made by a component
version not older than the last one that passed its gate, (c) a rollback snapshot of the live rows is written first,
(d) the person says yes. After writing, it reads back and compares.

## Human pages
One module (`vma_place.pages`). Every yes/no page carries **planted wrong items** (about 1 in 10, seeded, the plant list
committed before the page starts and never sent to the browser). The run reports how many plants were accepted; a page
whose plant acceptance passes its bar is not used as evidence (gate C, 2 Dec: 5 of 36 planted wrong values accepted).
Clicks are used where a wrong "yes" would cost more than a click. Answers carry time and are written at once.

## The run record
`runs/<series>/<run-id>/`:
- `manifest.json`: code commit, series config hash, each input file's sha256, each stage's outputs' sha256, gate verdicts
  with their rule file and its commit, page answer files' sha256, plant acceptance;
- one folder per stage with its outputs.
`vma-place verify <run>` reruns every scorer from the stored inputs and answers, and fails if any number differs.
`vma-place reproduce <series>` rebuilds the paper's tables and figures from a run.

## Where it runs
Locally from the CLI today. Each stage is a job the VMA worker (`work/worker/vma_worker.py`) can claim later, with
the person's yes/no moved to the app's review page (bet 2); nothing in a stage may assume a local terminal.

## Series config
`series/<key>.toml`: catalogue query, scale, coordinate system printed (grades of Paris / km Bonne / degrees), frame
groups, shared shift if fixed in advance, witness list, pass marks per gate. A new series is a new file, not new code,
when its sheets fall in known frame groups; stage 0 says when they do not.

## What stays human
Decisions to publish; the blind clicks of stage 5; sheets stage 0 routes to a person; any fault fix. Everything else is
automatic once its gate has passed on that series.

## Build order (8 Dec)
1. Package skeleton: CLI, run record, `verify`, the refusing writer (no live write yet).
2. Join score (stage 4 gate), tested on the 92 join answers of the 1st edition and planted tears.
3. Pages module with plants (from `yesno_page.py`, `corner_clicks_561.py`, `blind_561.py`).
4. Stage 0 scout card (from the 1:25k cards).
5. Catalogue check by machine reading (from `printkm`), tested on blind typed labels.
6. Wrap stages 1, 3, 5 around the proven 1:100k scripts; `reproduce indochine-100k` must give the claim ledger's A rows.
7. Run the 1:25k end to end as the second series.
