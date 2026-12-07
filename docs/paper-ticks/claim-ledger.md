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
| 6 | Gate 2 labels | 265 labelled (18 typed as a bare grade; by eye 6 print a bare grade, 12 print `,00′`), 33 none, 2 cut; median 2.2 s, 18.4 min | `tick-labels-blind300-2.json` | A |
| 6 | Gate 2 paired | both 227; v2w only 3; v2 only 5 | `paired_blind.py` on the `DUMP` files | A |
| 6 | Gate 3: v3 / v2w / Tesseract | 243 of 261, 0 of 299 (1.00%) / 230, 0 (1.00%) / 210, 11 (6.0%) | `LABELS=tick-labels-blind300-3-checked.json`, `tick-blind-3/out-*.json` (u); `tick-blind-gate-3.md` §Result | A |
| 6 | Gate 3 labels and check | 261 labelled, 38 none, 1 cut; median 2.1 s, 10.9 min; #89 and #283 none → cut (no note: scored as no-label; 0 of 297 if left out, same 1.0% bound; v3, v2w, Tesseract accept nothing on either) | `tick-labels-blind300-3[-checked].json`; `tick-blind-3/out-{v3,v2w,tess}.json` (u) | A; B (one viewer) |
| 6 | Gate 3 paired v3 vs v2w | both 228; v3 only 15; v2w only 2 | `paired_blind.py` on `out-v3.json`, `out-v2w.json` | A |
| 4 | v3 settings | gain 2.0, window 121; τ 3, g −1; 77.1%, 0 of 686 (upper 0.44%) | `ENHANCE=1 ZERO_FA=1 NOWHOLE=1 calibrate_nn_v2.py` → `tick-nn3v3/calibration.json` (u); `tick-blind-gate-3.md` | A |
| Abs, 6 | Series run | 4,086 of 5,319 crops; 261 of 348 sheets 2+ ticks both axes; test 2,331 of 2,887, 148 of 179; other 1,755 of 2,432, 113 of 169 | `run_v3_all.py` → `tick-v3-all/accepts.json` (u); `tick-v3-all-sheets.md` | A |
| 6 | Tesseract harvest, sheets | 0 of 360 sheets 2+ both axes; latitude 0 of 868 | `tick-harvest-notes.md` | B |
| 6 | Late sheets | 24 sheets, 191 crops, 39.3% accepted; 41 crops on 19 sheets used in training | `tick-v3-all/accepts.json`, `tick-nn3/tess-v2.json` + `attribute()` | A |
| 7 | Gemini training pool | 614 crops, 106 sheets; 107 expected, 110 other, 107 whole, 290 empty; $0.19 (724,099 in + 5,739 out) | `tick-gemini-train/reads-gemini31.json`, `gemini-calls.jsonl` (u) | A |
| 7 | Yes/no | 103 y, 4 s, 0 n; median 1.0 s | `tick-gemini-train/answers.json` (u) | A |
| 7 | v3 on the 103 | far value 71, expected with small margin 15, no chain 9, neighbour 7, whole form 1 | `claim_rows_r.py g103` → `claim-rows-r.json` (u) | A |
| 7 | v4 / v4s | 103: 29 / 28 / 24 at τ 3 / 4 / 6; validation (353): v3 77.05%, v4 75.35%, v4s 78.19%, all 0 false accepts; series: +20 crops, +3 sheets | `calibration-353.json`, `calibration-v4s-353.json`, `tick-v4s-all/accepts.json` (u); `tick-v4-stack-join.md` | A (103: `claim_rows_r.py g103v4`) |
| 8 | Crops needed for 0 wrong accepts | 149 at 95%; 183 at 97.5% | `scipy.stats.beta.ppf` | A |
| 9 | Series-325 probe | 84 crops on 11 sheets; v3 36 accepted; 0 neighbour accepts; Tesseract 7, Gemini 49 right | `claim_rows_r.py probe` on `325-graticule/label-compare.json` (u) | A |
| Abs, 6, 9 | Series 325 stage 1 | v3 49 of 96, 0 of 184 (97.5% bound 1.98%); v2w 46, 3; Tesseract 40, 11 | `LABELS=tick-labels-325-stage1-checked.json`, `tick-325-blind/out-*-s1.json`, `tess-s1.log` (u); `tick-blind-gate-325.md` | A |
| 6 | Series 325 labels | 133 labelled, 128 none, 39 cut (41 after check); median 1.6 s, 17.7 min | `tick-labels-325-blind300[-checked].json` | A |
| 6 | Series 325 v4s (exploratory) | 51 of 96, 1 false accept of 183 (#192) | `claim_rows_r.py v4s` | A |
| Abs, 9 | Series 325 longitude crop boxes | old 15 / 1 cut / 107 none; new 116 / 3 / 4 of 123 (Claude's eye) | `refetch_325_lon_v2.py`, `tick-325-lon-v2-eyecheck.json` | A (one reader) |
| Abs, 9 | v3 on new longitude crops (exploratory) | 87 of 116, 1 false accept of 120 (#120); stage-1 lon 66 vs 12 | `LABELS=tick-labels-325-lon-v2-claude.json` false_accept.py on `tick-325-lon-v2` (u) | A (labels not blind) |
| 8 | Catalogue faults found by refusals | sheets 84, 85, 88 W/E boxes swapped (3 of 108); 159 W box 112.69–113.08 vs print 112.2; 35 E misprint 115G,20 (Tuệ) | `claim_rows_r.py catalogue` on `grid-325/map-crosswalk.json`, `sources/serie-325.json` (u) | A (misprint: Tuệ's eye) |
| Abs, 8 | Faults confirmed by printed corner km (7 Dec, after scoring) | 84, 85, 88: W cell 37.5 km west of E cell, as named (84 W -375..-337.5, E -337.5..-300; 85 W -300..-262.5, E -262.5..-225; 88 W -75..-37.5, E -37.5..0 km); 159 W moved 77.9 km from its old live place; 159 bis E 77.8 km (not flagged by refusals) | `python3 $S/dryrun_325.py` with SHIFT 0 → `dryrun-325/unshifted/report.json` (moves); cells from `join2_325.placements()`; corner km read by Claude from crops (`offgrid-325/printkm/readings.json`, `rest12/labels.json`); `place-61-325.md` | A (moves, cells); km readings by Claude's eye, cross-checked by joins (Tuệ) |
| 9 | Frame finder | 47 of 220 sheets pass; 0 of 9 problem crops fixed | `frame325.py`, `eval_frame325.py`, `frame325-eval.json` | A |
| 9 | Gate pass odds at 1/120 | about 0.29 (Poisson λ 2.5, ≤1) | arithmetic | A |
| Abs, 7 | Window rule | removes #120; costs #61 (sheet 35 E misprint); gates 2, 3, 325 stage 1 unchanged | `NN_WIN=1.0 false_accept.py`; `tick-edge-window-runs.log`; `tick-edge-window.md` | A |
| 7 | Whole-grade guard | 0 false accepts on 5 sets; 9 attack crops stopped; 325 whole-only 2 → 6 of 32 by note, 0 → 4 of 30 true bare grades (#77, #108 print `,00′`); 325 coverage 123 → 127 of 200 (61.5% → 63.5%) | `NN_WHOLE_GUARD=1`; `whole-guard/final.log`, `report.log`, `attack.log` (u); `tick-whole-guard.md` | A |
| 7 | Retrain with 325 crops (tick-nn5) | 786 train-half crops, 253 Tesseract-labelled; 325 test half stage 1 23 → 24 of 49, lon 45 → 43 of 55; 0 false accepts all sets | `harvest_325_train.py`, `tick-325-split.json`, `tick-nn5-compare.log`; `tick-nn5-325.md` | A (lon labels not blind) |
| 7, 9 | Sheet gate, series 561 | 9 of 30,720 shifted accepts (upper 0.051%); independence fails (5 of 9 on both copies); placed 261 = old rule; stop test fails, 1 of 179 (upper 2.6%) | `sheet_gate.py` → `tick-v3-all/sheet-gate.json` (u); `tick-sheet-gate.md` | A |
| 8 | Series-561 sheets where print and catalogue disagree | rule-confirmed shifts: Phu Diên Châu (W, test) lat −1.0, 10 of 10 crops; Ban Khana (W, train_val) lon −0.4, 7 of 7; one crop only: Kralanh (W, test) lon −0.8 | `claim_rows_r.py shift561` → `claim-rows-r.json` (u); print checked by eye | A |
| Abs, 8 | Which side is wrong (5 Dec, after scoring) | Phu Diên Châu (W): **misprint**, not a misplacement: sheet 88 W, north neighbour Thanh Hóa Ouest, relief 0.113 at the catalogue cell against 0.013 at the printed one. Ban Khana (W): misplaced, relief 0.406 at the printed cell against 0.01 | `grid_faults_561.py` → `grid-faults-561.json`; `terrain-coast-561.md`; margin read by Claude | A; relief method is not the paper's; **author to look at the margin** |
| 8 | What the shift search missed (5 Dec) | 7 sheets filed 37.5–77 km wrong; flagged 2 (Ban Khana W, Kralanh W); on Khong W, Kralanh E, Banteai Srei W/E, Plei Ku E none of 17 longitude crops holds a label (4, 2, 4, 6, 1); no expected longitude accepted on any of the 7 | `terrain-coast-561.md` (the seven); `tick-v3-all/accepts.json` (u); crops viewed by Claude | A; **author to look at the crops** |
| 7 | 325 coverage ceiling | 170 of 200 without whole-grade-only (lat 67 of 84, lon 103 of 116) | `tick-blind-gate-325.md` §Coverage ceiling | A (lon by Claude's eye) |

| 3 | Figure 1 | 7 panels: gate 3 #39, #0, #235, #93; gate 1 #132; series-325 lon #150 old and wide box | `make_fig1.py` → `fig1-label-forms.png` (local only, not committed: map crops wait on a rights check) | A |
| 7 | Whole-grade-only counts | counted by the label note, which `label_page.py` sets for any bare grade typed (`24g`), including labels printed `24ᴳ,00′`. Gate 3: most of the 28 noted print `,00′` (by eye); series-325 stage 1: 17 of 19 print no minutes (by eye; #77, #108 print `,00′`). Values and gate scores unaffected | `label_page.py` line 113; contact sheet by eye | A (two readers: Claude by eye, then Tuệ blind on a shuffled page, agree 52 of 52, `whole-bare-check-blind.json`); recount in `tick-whole-guard.md` (Recount): bare grades 6 / 6 / 8 on gates 1 / 2 / 3 (noted 6 / 18 / 28), `whole-bare-recount.tsv`; page fixed |
| 7 | Guard on true bare grades, gates 1–3 | 0 → 8 of 20 read (1 of 6, 4 of 6, 3 of 8); the 32 `,00′` labels read with and without it | `whole-guard/out-g{1,2,3}-{off-old,on}.json` via `whole_guard_report.py`; `work/indochine-100k/whole-bare-recount.tsv` | A (split agreed by two readers, 52 of 52) |
| 2, Refs | References read 2026-12-02 | Graves 2006 §4.1 "calculating the conditional probabilities p(l\|x) of individual labellings"; Strauß 2016 §2.2 P(z\|X) per word by forward probabilities, regex decoder; Geifman 2017 §2 risk–coverage curve, test error ≤ r* with probability ≥ 1−δ; Jaderberg 2014 "trained solely on data produced by a synthetic text generation engine"; Desolneux 2000 §2.3 "expectation of the number of ε-meaningful segments … less than ε"; Moisan 2012 "NFA = Ntests P(k, n)"; Lê 2026 §7.8 (catalogue box gates share the placing input) | PDFs read locally with pdftotext (Claude); Li 2021 abstract only; Moisan & Stival 2004 replaced (PDF unreadable); Weinman not read (site timeout) | A (Claude read; author to spot-check) |
| 8, Refs | Weinman 2013 | gazetteer alignment + generalized RANSAC reranks OCR hypotheses; "eliminated 9% of word errors"; "nearly 19%" on words in the gazetteer and in the OCR list; test set manually annotated (so it does not cut annotation; the draft no longer says it does) | `~/Downloads/weinman2013.pdf` (Tuệ fetched), §IV; DOI 10.1109/ICDAR.2013.209 | A |
| 1, 2 | Yu 2016; mapKurator 2023 | Yu: nine OS map areas, "153% increase in precision, a 31% percent increase in recall" vs Strabo, averages, no intervals; mapKurator: "over 60,000 maps and over 100 million text/place names", no error rate in the paper | `Library/01-hgis-methods/map-vectorization/Yu et al … (2016).pdf` §IV, `Kim et al … (2023).pdf` abstract | A |
| 2 | Anegawa 1995 | elevation strings, 1:50,000 Sasebo sheet; 102 strings / 249 numerals; operator confirms every displayed string; 95.1% correct; "about 0.7 non-numeric strings per correct displayed string were over-recognized" | Library PDF §4 (Tuệ fetched) | A |
| 2 | Vaienti 2025 | 86 Jerusalem maps, 71 RMSE < 1% diagonal; >50 keypoints 78.1%, >100 86.9% (max 2.64%); threshold read off the evaluation set; 86 of 113 new maps accepted, no ground truth | Library PDF §results, Fig. 15, conclusion | A |
| 2 | Favretto 2012 | independent check points: mean error distance, SD, % of map area covered by a control grid | Library PDF abstract | A |
| 8 | Weinman 2017 | 30 maps 1866–1927; word error −36% vs OCR alone; toponym matching error −32% | Library PDF abstract | A |
| Abs, 1, 10 | Blind labels in all | 1,200 crops in four sets; 22.1 + 18.4 + 10.9 + 17.7 = 69.1 min (sum of per-crop seconds) | `tick-labels-blind300{,-2,-3}.json`, `tick-labels-325-blind300.json` | A |
| 2 | Search protocol | OpenAlex, 10 fixed queries, 2 Dec 2026; 217 unique hits; 7 kept or already cited, 12 to read | `lit-search/search.py`, `hits.json`, `screen.md` | A |
| 2 | Bahgat & Runfola 2021 | 6,430 simulated maps; 26.9% within 5% error (77.7% within 100%) | PLoS ONE PDF, results | A |
| 2 | Arundel 2022 | benchmark-only model reads no HTMC spot heights; 350 custom pairs + augmentation, accuracy up to ~95% | Frontiers PDF abstract | A |
| 2 | Lonkar 2026 | framework; threshold set on calibration and evaluated once on held-out; exact one-sided Clopper–Pearson bound; synthetic exemplars only | arXiv 2611.02775 §4 | A |
| 2, 9 | Gurram 2026 | 13,859 fields, 800 CORD receipts; Clopper–Pearson; design effect 1.84–2.45 from document clustering | arXiv 2608.14639 abstract, §3 | A |
| 9 | Sheet-level bound, gate 3 | 299 scored crops on 178 sheets, at most 2 per sheet; 0 of 178 → 1 − 0.05^(1/178) = 1.67% | `tick-labels-blind300-3-checked.json` (crop name prefix = map id; scored = note not "label cut"/"unreadable") | A |
| 10 | Dataset contents | 1,200 blind labels in four sets (264 + 265 + 261 + 133 labelled; none 36 / 33 / 36 / 126; cut 0 / 2 / 3 / 41), plus 240 dev labels; 52 noted-whole crops tagged by eye | `labels.csv` in the local package `vma-snapshots/261201-tick-label-dataset/`, built by `build_tick_dataset.py`; `docs/research/tick-label-dataset.md` | A |
| 6 | Gate 2 Gemini | 3.1 Flash-Lite 242 of 265, 8 false-accept crops of 298 (4.8%); 3.5 Flash-Lite 214 of 265, 3 (2.6%); empty replies 19 / 24; `112g00` copied on 3 no-label crops by 3.1, none by 3.5; cost $0.0935 + $0.1172 = $0.21 | `GEMINI_STRICT=1 gemini_read_blind.py` → `tick-blind-2/reads-gemini31.json`, `reads-gemini35.json`, `gemini-calls.jsonl`, `calls-gemini-3.5-flash-lite.jsonl` (u); `LABELS=tick-labels-blind300-2-checked.json false_accept.py`; `tick-blind-gate-2.md` | A, from cache; the API is not deterministic |
| Abs, 7, 9 | Series-325 gate B | pre-registered `5f20f97c`; 300 new crops, 186 sheets; 246 labelled, 19 none, 35 cut (26 minutes-only); PP-OCRv5 det + v3: 175/246 (71.1%, CI 65.0–76.7%), 1 FA in 265 (#258), bound 1.78%; v3 alone 160/246; by sheet 172 → 2.73%; fails on coverage | `docs/research/tick-blind-gate-325b.md`; `tick-labels-325b-checked.json`; `tick-325b-score.json`; `tick_325b_gate.py` | A |
| 7 | Exploratory local models (spent 200) | PP-OCRv5 det + v3 136/200, 0 FA; v3 123; Qwen3-VL-4B free read 158/200, 26 FA in 217, example value on 10 of 17 no-label crops | `docs/research/tick-local-models-325.md` (commit 1bbf71f9) | A |
| Abs, 1, 10 | Blind labels in all (with gate B) | 1,500 crops in five sets; 69.1 + 20.9 = 90.0 min | the four files above + `tick-labels-325b-blind300.json` | A |
| 8, 9 | Sheet 51 W latitude misprint | #240 left edge prints `25G,20` (Tuệ); right edge of the same line prints `23G,20'`; line above `40'` both edges; catalogue 23.2 right | `tick-blind-gate-325b.md` (#240 settled); image `vma-snapshots/261202-bare-grade-check/sheet51W-lat-labels-both-edges.png` (local) | A (two readers: Tuệ, Claude) |
