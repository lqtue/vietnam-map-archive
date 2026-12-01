# Claim ledger: printed-graticule reader preprint

Every number in `draft.md` has a row here. Labels follow `docs/paper/CLAUDE.md`:

- **A**: reproduced now from the repo;
- **B**: recorded run, not reproduced;
- **C**: checked against a retrieved publication;
- **D**: a logical statement under the stated inputs;
- **R**: revise or remove.

Commands are run from the main checkout with `S=<worktree>/scripts/indochine100k`. Untracked
files are marked (u): weights, read caches and crops, to be deposited with the dataset.

| § | Claim | Value | Source | Label |
|---|---|---|---|---|
| Abs, 6 | v2 gate 1, fixed labels | 235 of 264; 3 of 300 | `LABELS=tick-labels-blind300-adjudicated.json READER=nnlex2 NN_TAU=2 NN_G=-0.2 false_accept.py … tick-blind/reads-v2.json` (u) | A |
| 6 | v2 gate 1, as typed | 233; 5 (3.5%) | same, `LABELS=tick-labels-blind300.json` | A |
| 6 | v2.1 as typed / fixed | 234, 6 / 236, 4 | `READER=nnlex21 NN_TAU=1.5 NN_G=-0.2`, `reads-v21.json` (u) | A |
| Abs, 6 | Tesseract as typed / fixed | 187, 24 / 189, 22 | default reader, `reads-tess.json` (u) | A |
| 6 | v2 with a Tesseract veto, as typed | 177, 3 | two caches given to `false_accept.py` | A |
| 8 | v2 with a Tesseract veto, fixed | 179, 1 | same | A |
| Abs, 6 | Gemini 3.1 Flash-Lite, fixed | 244, 16 (8.0%) | `gemini_read_blind.py`; `reads-gemini.json` (u); scored with default gate | A, from cache; the API is not deterministic |
| 4 | Gemini cost | $0.09; 353,148 input + 3,449 output tokens; 0 thinking | `tick-blind/gemini-calls.jsonl` (u) × list price $0.25 / $1.50 per 1M | A |
| 6 | Gemini error classes | 11 whole grade; 3 × `112g00`; `118g50`; `17g690` | `false_accept.py` per-crop list; raw replies in the cache | A |
| 6 | Gemini 3.5 Flash-Lite as typed / fixed | 210, 6 / 212, 4 (3.0%); 29 empty replies; $0.12 (353,148 + 4,452 tokens, 0 thinking) | `GEMINI_MODEL=gemini-3.5-flash-lite gemini_read_blind.py`; `reads-gemini35lite.json`, `calls-gemini-3.5-flash-lite.jsonl` (u) | A, from cache |
| 6 | Bounds | 2.1% (2/298), 2.6% (3/300), 3.5% (5/300), 3.9% (6/300), 3.0% (4/300, 3.5 Flash-Lite), 8.0% (16/300), 10.3% (22/300), 11.1% (24/300) | `scipy.stats.beta.ppf(.95, x+1, n-x)` | A |
| 6 | Paired v2 / v2.1 | both 227; v2 only 6; v2.1 only 7 | `DUMP=` and `paired_blind.py` | A |
| 6 | Label check | 2 slips (#79, #186); 2 cut labels among the no-label crops (#60, #157) | by eye, `tick-labels-blind300-adjudicated.json` | B (one viewer) |
| 6 | v2w on spent gate-1 crops | 235, 0 | `NN_NOWHOLE=1 NN_TAU=1.5 NN_G=-2` | A (indicative) |
| 5 | Blind draw | 300 from 2,649 on 179 sheets; 121 sheets give a second | `blind_sample.py` seed 20261205 | A |
| 5 | Labelling time | median 3.0 s; 22.1 min | `secs` in `tick-labels-blind300.json` | A |
| 3 | Sheets and crops | 360 sheets; 5,795 crops on 348 sheets | `tick-harvest-all/attempts*.csv` (u) | A |
| 3 | Crop size | 800 × 400 (lon), 620 × 500 (lat) | crop files | A |
| 4 | Parameters | 439,116 | `sum(p.numel() for p in tick_nn.Net().parameters())` | A |
| 4 | Training | 1,306 real (144 sheets); 1,306 synthetic per epoch; 30% plain numbers; 80 epochs; 2,008 s; best epoch 34; 97.7% on 177 | `tick-nn3/meta.json` (u), ledger row v2 | B |
| 4 | Glyph bank | 382 zeros … 54 fours; 338 G | `tick-nn3/meta.json` (u) | B |
| 4 | v2 thresholds | τ 2, g -0.2; 76.5%; 6 of 686 | `tick-nn3/calibration.json` (u); rerun `tick-nn3w/calibration-whole-rerun.json` | A |
| 4 | v2w thresholds | τ 1.5, g -2; 75.4%; 2 of 686 (upper 0.91%) | `NOWHOLE=1 MAX_UPPER=0.01 calibrate_nn_v2.py` → `tick-nn3w/calibration.json` (u) | A |
| 4 | v2.1 pseudo-labels | 743 | `tick-nn3/pseudo-v21.json` (u) | B |
| 7 | Spent dev set | Tesseract 162, 12; model 1 170, 2 + 1 no-label; v2 188, 0 | `false_accept.py` on the four `sample60` files | A (Tesseract, v2); B (model 1, `tick-nn-reads/`) |
| 7 | Eraser misses | 137 of 2,898; 16 of a seeded 20 | `diagnose_nn_mask.py`, `diagnose_nn_sample.py` | B |
| 7 | Top chain not the label | 197 of 2,898; 16 of 20 | same | B |
| 7 | Label-only accuracy | model 1 62%, retrain 45% | `diagnose_nn.py` | B |
| 1 | A tenth of a grade is about 10 km | 0.1 × 0.9° ≈ 0.09° ≈ 10 km | arithmetic | D |
| 1, 2 | Heitzler 2018 | 460 of 481 (95.6%); 2 of 20 sheets; 9,562 symbols | paper pp. 93, 98 (read in full) | C |
| 1, 2 | Gede & Varga 2021 | 75.9%; 1.4% | §3.2 per one note; a second note gives 261 of 1,148 and 1.4% for Gede, Kerkovits & Varga 2022 (*e-Perimetron*). Find which paper holds 75.9% | **[CHECK]** |
| 2 | Milleville 2022: no edge-read accuracy | — | §3.1 (read in full) | C |
| 2 | Graves 2006; Strauß 2016; Jaderberg 2014; Geifman 2017 | method claims only | **not read in full** | R until read |
| 1 | Companion paper section | §6 | `docs/paper/draft.md` | **[CHECK]** |
| 6 | Gate 2: v2w / v2 / Tesseract | 230 of 265, 2 of 298 (2.1%) / 232, 4 (3.0%) / 204, 8 (4.8%) | `LABELS=tick-labels-blind300-2-checked.json`, `tick-blind-2/reads-*.json` (u); `tick-blind-gate-2.md` §Result | A |
| 6 | Gate 2 labels | 265 labelled (18 whole only), 33 none, 2 cut; median 2.2 s, 18.4 min | `tick-labels-blind300-2.json` | A |
| 6 | Gate 2 paired | both 227; v2w only 3; v2 only 5 | `paired_blind.py` on the `DUMP` files | A |
| 6 | Gate 3: v3 / v2w / Tesseract | 243 of 261, 0 of 299 (1.00%) / 230, 0 (1.00%) / 210, 11 (6.0%) | `LABELS=tick-labels-blind300-3-checked.json`, `tick-blind-3/out-*.json` (u); `tick-blind-gate-3.md` §Result | A |
| 6 | Gate 3 labels and check | 261 labelled, 38 none, 1 cut; median 2.1 s, 10.9 min; #89 and #283 none → cut | `tick-labels-blind300-3[-checked].json` | A; B (one viewer) |
| 6 | Gate 3 paired v3 vs v2w | both 228; v3 only 15; v2w only 2 | `paired_blind.py` on `out-v3.json`, `out-v2w.json` | A |
