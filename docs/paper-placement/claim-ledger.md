# Claim ledger: placement preprint (both editions)

Every number in `record.md`, `outline.md` and the draft gets a row here before the draft uses it. Labels as
`docs/paper/CLAUDE.md`:
- **A**: reproduced now from the repo (rerun 7 Dec 2026; output equal to the committed file, or as stated);
- **B**: recorded run or recorded reading, not rerun;
- **C**: checked against a retrieved publication;
- **D**: a logical statement under the stated inputs;
- **R**: revise or remove.

`S=<worktree>/scripts/indochine100k`, `T=<worktree>/work/indochine-100k`. "(main)" = run from the main checkout,
because the script reads the per-sheet records there (untracked, `work/indochine-100k/<id>.json`); its outputs are
written to the worktree. Rerun check, 7 Dec: every A command below was run; all outputs came back byte-identical to
the committed files, except the two OSM scores (floating-point noise, largest difference 2e-8 m).

## 2nd edition
| Claim | Value | Source | Label |
|---|---|---|---|
| Edge finder round 1 | 78 corners; median 3.6 px / 31 m; p90 8.0 px; max 31.2 px; click noise 0.9 px; fail | (main) `python3 $S/corner_clicks_561.py score` -> `$T/corner-clicks-561-score.json` | A |
| Edge finder round 2, refined | 77 corners; median 1.0 px; p90 2.2 px; max 13.5 px; fail on max | (main) `CORNER_ROUND=2 python3 $S/corner_clicks_561.py score` -> `...-r2-score.json` | A |
| OSM round 1 | 41 items; 480 m west, 30 m north; 88% within 45° | (main) `python3 $S/osm_check_561.py score` | A |
| OSM round 2 | 18 items; corrected medians -43 E, -22 N | (main) `OSM_ROUND=2 python3 $S/osm_check_561.py score` | A |
| Shift in arc-seconds | R1 -16.29" (-17.15 to -14.95); R2 -17.66" | `python3 $S/origin_shift_561.py` -> `$T/origin-shift-561.json` | A |
| Source: 1902 origin longitude 11.25" in error, found 1930-33, never corrected; 325-341 m | Survey of India, *Technical Report 1947*, Part III, printed Dehra Dun 1948 (title page); ch. II §4 starts p. 10 (contents), the 11.25" text on pp. 10-11, "good enough for mapping on 1/100,000" p. 12, "needs increasing by 11" p. 16. The earlier "pp. 11-14" here was wrong; the draft uses pp. 10-12, 16 | `~/Downloads/1947 Technical Report Part 3 Geodetic Work of Survey of India s.pdf` (156 pp.), running heads and contents read 8 Dec; metres from `origin-shift-561.json` | C (page numbers read on the OCR text of the scan, 8 Dec; page image still to look at before posting) |
| "About two-thirds" of the shift | 325-341 of 480-523 m | D from the two rows above | D |
| Heights: accepted against nulls | 127 of 131; pooled east 471 m (455-498), 16.0" (15.55-16.98) | (main) `python3 $S/terrain_pool_561.py read` -> `terrain-pool-read-561.json` | A |
| Coast killed | 1 of 3 within 300 m | `terrain-coast-561.md` Results; `coast-fit-561.json` | B |
| Turn | slope 1.128 (0.985-1.777); 22 of 24 | `python3 $S/grid_turn_561.py` -> `grid-turn-561.json` | A |
| Lattice | 291 standard sheets; centre 15 m median, 0.31 km max | (main) `python3 $S/grid_cells_561.py` -> `grid-cells-561.json` | A |
| Grid vs live (24 sheets) | 266 -> 173 m; 22 of 24 | (main) `python3 $S/grid_place_561.py` -> `grid-place-561.json` | A |
| Heights under the grid | spread 103 -> 66 m; over 250 m 20 -> 11; shift +514, -27 | (main) `python3 $S/grid_terrain_read_561.py` -> `terrain-grid-read-561.json` | A |
| Tick check on all sheets | 86 of 112 pairs (76.8%), bar 80%: fail | (main) `python3 $S/tick_report_561.py` -> `tick-report-561.json` | A |
| Trial on hand points | 654 / 415 / 231 m (live / D / trial), 126 points, 35 sheets | `grid-trial-test-561.json` (not rerun: the build rewrites the trial file) | B |
| Published, on hand points (not blind) | 223 m (35 sheets); 29 on the site: 565 -> 210 m, closer 29 of 29 | `python3 $S/blind_561.py check-score` | A |
| Published 5 Dec | 348 written; 337 public, 11 draft; read back 348/348; centre move median 503 m | `publish-561-verify.json` (read from production at the time) | B |
| Filing faults | 7 sheets: Kralanh W/E, Banteai Srei W/E, Khong (W) (75 km), Ban Khana (W) (37.5 km) moved to their printed cell; Plei Ku (E) filed as Ya Li (E) (75 km, placed by scan size); six public moved 74.5-75.5 km | `grid-trial-561-hand.4f8a9adeaf0d.json` rule "moved to its printed cell"; `grid-faults-561.json` cells; `publish-561-verify.json` `six_moved_km` | B. The private report's "37.5-77 km" was wrong: 37.5-75.5 |
| Blind test | median 201 m (123-304); 4 of 27 over 600 m; 25 of 27 closer; 8 of 35 left; 12 of 35 if left count bad | `python3 $S/blind_561.py score` -> `$T/blind-561/score.txt` | A |
| Source grouping (after the result) | survey 11 sheets, median 217 m, worst 321 m; mosaic 3, median 1,380 m | `blind-test-561.md` table; header reads by Claude, no script | B (exploratory; one reader of the headers) |
| Own-shift tear | 1.26-1.35 km east, 540 m south of the join; shared shift 12-105 m | `terrain-coast-561.md` §"The own shifts tear" | B |
| Flat shift kept | three-parameter datum: leave-one-out miss 67 -> 61 m (9%), bar 10% | (main) `python3 $S/grid_terrain_read_561.py` `datum` | A |
| OSM round 1 sheets | 41 points on 21 sheets with a click | `osm-check-561.md` Result (from `osm-check-561-score.json` rows) | B |
| Pixel size | about 8.5 m per px (2nd edition, full scan) | `edge-finder-561.md` (`m_per_px` in the sheet records) | B |
| Tick reader flagged three of the four 1st-edition faults (85, 88, 159 W; not 159 bis E) | | `docs/paper-ticks/draft.md` §8 | D |

## 1st edition
| Claim | Value | Source | Label |
|---|---|---|---|
| Ground check of the old placement | 18 of 20 closer; 512 -> 177 m; p90 995 -> 1,015 m; fitted +465, +43; left: 18 of 25 | `python3 $S/first_325.py score` -> `$T/first-325/score.json` | A |
| Reader repeat (ground check) | median 86 m; two at 3.2 and 7.3 km | same | A |
| Corner finder v1 | median 8.1 px (bar 8): fail | `$T/place-61-325/corner-test-score.json` | B (finder not rerun) |
| Corner finder v2 | median 2.0 px; p90 999 px; 17 of 22: fail | `corner-test2-score.json` | B |
| Corner finder v3 | 9 of 15 answered; median 1.6 px; p90 2.7; worst 3.3; no wrong answer | `python3 $S/v3_test_325.py score` -> `$T/v3-test-325/score.json` | A |
| Km grid | 47 sheets, 188 corners; median 32 m E, 30 m N from a grid line; 174 within 200 m | (main) `python3 $S/km_grid_check_325.py` -> `place-61-325/km-grid-check.json` | A. The note `place-61-325.md` says 31 m and 172: written before two corners were re-clicked; the rerun reads today's clicks. Use 30 / 174 |
| Grade crossings vs grid placement | median 31 m per sheet (49 sheets); one over 100 m (265 m) | (main) `python3 $S/place_grid_325.py` -> `place-61-325/grid-place.json` `A_grade_miss_m` | A |
| Blind test of the grid placement | 20 sheets, 60 points; 190 m (135-260); 2 of 20 over 600 m; 20 of 20 closer than unshifted (562 m); 8 of 28 left; 10 of 28 if bad; fitted +509, -11; repeat 60 m | `python3 $S/grid_test_325.py score` -> `$T/grid-test-325/score.json` | A |
| Edge check of the left sheets | 6 of 8 join, median gap 32-101 m | `python3 $S/edge_test_325.py score` -> `$T/edge-test-325/score.json` | A |
| Printed km read at corners | cell agrees on 139 of 140; graticule sheets 48 of 48 | `$T/printkm49/readings.json`, `place-61-325.md` (crop reads by Claude) | B (one reader) |
| Faults | 85 W, 88 W 37.9 km; Kralanh (W), Pnom Koulen (E) 78 km | `python3 $S/dryrun_325.py unshifted` -> `$T/dryrun-325/unshifted/report.json` | A |
| Live write | 159 moved, centre median 477 m (p90 523); 50 m without the shift; 59 new | `dryrun-325/package-report.json`; unshifted report above | A (package); write logs B |
| 219 of 220 live | 218 + sheet 22 W, read back equal | `dryrun-325/write-apply-*.log`, `dryrun-325/sheet22/write-apply.log` | B (production state at the time) |
| Two records on the wrong scan | Nakala file names `22W_24.jpg`, `114W_12.jpg` | Nakala API records 10.34847/nkl.d7adbi2a, nkl.06bf35q5 | C |

## Added for draft 2 (7 Dec)
| Claim | Value | Source | Label |
|---|---|---|---|
| Errors at map scale | 201 m = 2.0 mm, 190 m = 1.9 mm, ~500 m = 5 mm at 1:100,000; 200 m = 0.4% of a 50 km sheet height | arithmetic from the rows above | D |
| Source test, rule first | explained if 14-20", dropped if under 5" or opposite sign; source 11.25" in the measured direction: partly explained | `docs/research/osm-check-561.md` (pre-set test, verdict) | B |
| Source direction and wording | "need increasing by 11″"; "good enough for mapping on 1/100,000 scale" | Survey of India 1947, as quoted in `osm-check-561.md` | C (one reading; page image before posting) |
| Failed or withdrawn checks | 8 rows | `record.md` §Checks that failed | D (count) |
| Barthelme et al. 2025 | 16 grid points; Indian 1960 datum; held back pixel-to-pixel statistics | ERL 20:124014, §2 and §4 | C |
| USGS HTMC | about 190,000 maps; original datum; residual gate one line width (~4 px) | Allord et al. 2014, Introduction and Georeferencing | C |
| Affek 2013 | "several hundred meters ... very often blamed on inaccuracy of old maps" | Geographia Polonica 86(4), datum section | C |
| Gede et al. 2022 | parameters to "minimize the misplacement"; under 1% of sheet size for 89% | e-Perimetron 17(4), abstract | C |
| Luft & Schiewe 2021; Janata & Cajthaml 2020 | 101 m (corner metric); ~250 m on ~50 held-out points | as quoted in Lê 2026a §2 | C (second-hand from our own review; recheck before posting) |
| Molnár & Timár 2009 | networks disagree by up to 250 m | via Affek 2013 | R until the original is read |
| SGI 1931 own account | origin Mirador d'Hanoi, Clarke 1880; Bonne, Y = 115 g E of Paris, X tangent to 19 g N; km grid bounds the sheets; Mirador longitude should move east "0 seconde de temps 848, soit 400 mètres environ"; original longitudes kept | SGI 1931, pp. 18-19, 34 (Gallica bpt6k9744970m), read on the page images 7 Dec | C |
| 12.72" in metres and shares | 0.848 s x 15 = 12.72"; 367-386 m (21-11°N); 78-80% of 16.0-16.3"; leaves 3.3-3.6" | arithmetic (spherical, 30.92 m per arc-second at the equator) | D |
| Source test applied to SGI value | rule written with only the Survey of India in hand; applied unchanged: 12.72" < 14", partly explained | `osm-check-561.md` rule; this row | D (stated in the draft) |
| Solichon 1939 | "malheureusement ... partout la même valeur" | typescript f. 4 (Gallica btv1b108703022), page image | C |

## 1:25,000 out-of-sample test and lineage check (8 Dec)
`W25=<repo>/.claude/worktrees/placement-25k` (branch `placement-25k`, local, commit 860658f6). Rerun 8 Dec: both scorers' outputs byte-identical to the committed files.

| Claim | Value | Source | Label |
|---|---|---|---|
| Rule fixed before the draw | pass: B closer on 8+ of 10 and median <= 150 m; kill: 5 or fewer | `$W25/docs/research/blind-test-25k.md`, commit ef53d5b1 | B |
| Draw | 10 of 143 public half-sheets, seed 20261208 | `python3 $W25/scripts/indochine25k/blind_25k.py draw` -> `work/indochine-25k/draw.json` | B |
| Corner sitting | 64 corners, 19 clicked, 4.5 min; plants: 5 of 5 crosshairs refused, 1 of 1 value accepted | `blind_25k.py checked` -> `work/indochine-25k/checked-log.json` | A |
| Lach Truong E longitude | from the frame scale, not printed | `blind_25k.py place` -> `placement-A.json` notes | A |
| Blind test | 10 scored (30 points), 1 left; A 534 m, B 77 m; B closer 10 of 10; fitted +505 / -16 | `blind_25k.py score` -> `work/indochine-25k/score.json` | A |
| Interval, far sheets, points, repeat | 61-712 m; far sheets 712, 927, 1,216 m; 30 points median 75, 20 within 200, 8 over 500; repeat median 53 m, far 1.8 and 4.5 km | `python3 $W25/scripts/indochine25k/claims_25k.py` -> `work/indochine-25k/claims.json` | A |
| "Wrong matches on flat delta ground" | per-point offsets disagree in direction within each far sheet | `blind-test-25k.md` exploratory note; read by eye | B (exploratory) |
| Survey-key sitting not evidence | 16 of 16 yes, both plants accepted | `work/indochine-25k/check-answers.json`, `blind-test-25k.md` | B |
| Lineage rule | classes and pass/kill fixed first | `$W25/docs/research/lineage-100k.md`, commit 2b71ef2f; classes committed 5bb63e19 before scoring | B |
| Lineage test 1 | A+M 84 m vs S 64 m, ratio 1.31, p 0.070: unclear; mixed out 1.28, p 0.13 | `python3 $W25/scripts/indochine25k/lineage_100k.py score` -> `work/lineage-100k/score.json` | A |
| Lineage test 2 | survey decade 0.4% of spread, shuffle p 1.0 | same | A |
| Tail by class (exploratory) | over 300 m: S 1/49, SU 1/19, A 8/51, M 2/4; RAF sketches median 206 m (5/13 over 300), IGN 56 m (3/38) | `claims_25k.py` -> `claims.json` | A (exploratory) |
| 1:25k shares the triangulation | not claimed; no source found | D: the draft states it as what the test checks | D |

## Method constants and appendices (draft 3, 8 Dec)
| Claim | Value | Source | Label |
|---|---|---|---|
| Grade to degree; Paris meridian | 0.9 G; 2.3372291667° | `scripts/indochine100k/grid_turn_561.py`, `grid_cells_561.py` constants | D |
| Bonne parameters | clrk80ign, lon_0 105.8372291667, lat_1 17.1, x_0 700 km, y_0 1,000 km | `grid_cells_561.py` line 10, `serve_trial_561.py` line 40 (PROJ string) | A (code) |
| Clarke 1880 IGN a, 1/f | 6,378,249.2 m; 293.4660213 | PROJ `clrk80ign` definition | C (PROJ docs) **[CHECK]** |
| 5 x 5 TPS grid | linspace(0,1,5) both ways | `grid_trial_561.py` line 93 | A (code) |
| Height fit constants | reduce 3; G2 line field from R-B minus 15 px median; DoG 4/12; inset 25; search ±80 px; nulls 6, 9, 12 km x 8; bootstrap 5,000 | `terrain_pool_561.py` lines 90-95, 166-181, 243-245 | A (code) |
| Finder v3 on 1st edition | 9 of 15 answered, median 1.6 px, worst 3.3 px, no wrong answer | MAP 7 Dec; `docs/research/place-61-325.md` | B |
| Join-score gate fail | 52 of 81 y-joins unscored, 12 of 29 scored flagged | `$WP/work/placement/runs/indochine-100k/2026-12-08/manifest.json`, `vma-place verify` | A |
| One-field page | 7 items, 49 s (sum of answer times), plant refused | `$W25/work/indochine-25k/field-check/answers.json` | B |

## Removed or open
- "Sheets fit their own print at median 31 m (p90 51 m)": the p90 had no source. Replaced by the grade-crossing row above.
- Survey of India page numbers: settled 8 Dec on the scan's running heads (pp. 10-12, 16; printed 1948); look at the page image before any quote leaves the repo.

## Draft 4 (8 Dec): automation framing

| Claim | Value | Source / rerun | Grade |
|---|---|---|---|
| 2nd-ed. sheets with no person on the corners | 310 of 348 (348 minus the 38 hand-corner sheets) | `docs/research/terrain-coast-561.md` §Hand corners (`corner-shape-561.json` to_click, + Phnom Penh duplicate) | A (derived) |
| 1st-ed. cells from the sheet's own print | 217 (200 corner km/graticule + 7 odd frames + 9 of the 12 + Vientiane grade crossings) | `docs/research/place-61-325.md` state table 7 Dec | B (count from the note) |
| Vaienti et al. 2025: abstains below 100 keypoints; threshold set on the 86 evaluation maps; 86 of 113 new maps accepted, not checked | | Library PDF, abstract and §4 (text after Fig. 17) | read |
| Milleville et al. 2022: 316 m (1.67%) on 16 historical maps against correct corner coordinates | | Library PDF, abstract, §3 | read |
| Heitzler et al. 2018: 95.6% of symbols; 2 of 20 sheets need no fix | | `~/Work/knowledge/lit/edge-read-lit-answers-2026-11-30.md` (pp. 93, 98) | read |
| Mapathon 1571: QA by viewing overlays and organiser edits; no error rate | | ugent biblio PDF, p. ~105 | read |
| 2nd-ed. hand corners: 187 answers, median 2.5 s, 11.1 min answer time without one 829 s pause | | `python3 -c` over `work/indochine-100k/corner-fix{,2,3}-561-answers.json` (field `secs`) | A |
| Wu et al. 2026 judge by error at matched control points | | OSF code release README (`rmse_feet`, `hits_misses_control`); paper not read | C |
| Hettiachchi et al. 2021: gold questions "a fundamental and widely used quality control mechanism in crowdsourcing" | | arXiv 2105.09457 §2 | read |
| Cheng et al. 2026; Gong et al. 2026 | | abstracts only | C |
| Meijers & Schoonman 2025 e-Perimetron 20(1) 12-24; Snyder 1987 Bonne pp. 138-140 (ellipsoid p. 140) | | PDFs checked 8 Dec | read |
| 1:25k shift in arc-seconds (Fig. 2) | 17.5" = 505 m at median sheet latitude 20.53 N (28.91 m per arc-second) | `figs_placement.py` fig3 from `placement-25k/work/indochine-25k/{score,placement-A}.json` | A (derived) |

## Draft 5 (8 Dec): review fixes 1-8

Derivations below use only the rows above. `python3` one-liners are in the Source column.

| Claim | Value | Source / rerun | Grade |
|---|---|---|---|
| Finder v3, wrong-accept bound | 0 of 9 answered: one-sided exact 95% upper bound 1 - 0.05^(1/9) = 28.3% (two-sided 97.5% would be 33.6%) | `python3 -c "print(1-0.05**(1/9))"` from the v3 row (9 answered, 0 wrong). Same convention as 0 of 299 -> 1.0% in Lê 2026b | D |
| Exact (Clopper-Pearson) 95% intervals | 4 of 27: 4.2-33.7%; 2 of 20: 1.2-31.7%; 10 of 10: 69.2-100%; 25 of 27: 75.7-99.1%; 20 of 20: 83.2-100%; 3 of 10: 6.7-65.2% | `python3 -c "from scipy.stats import beta; cp=lambda k,n:(0 if k==0 else beta.ppf(.025,k,n-k+1), 1 if k==n else beta.ppf(.975,k+1,n-k)); print(cp(4,27),cp(2,20),cp(10,10),cp(25,27),cp(20,20),cp(3,10))"` (scipy 1.x); counts from the blind-test rows | D |
| 1:25k sheets over 600 m under B | 3 of 10: Gia Binh (W) 712, Hoai Duc Phu (E) 927, Nam Dinh (W) 1,216 m; no pass mark was set for it | `$W25/docs/research/blind-test-25k.md` result table (the "far sheets" 712, 927, 1,216 above); rule file items 5 | B (table in the rule file; `score.json` rerun gives the same medians) |
| Viet Tri (W) replaced | rule allowed replacement only for an unreadable corner (item 1); Viet Tri had 1 point; counted as not closer B is closer on 10 of 11 | `blind-test-25k.md` rule item 1 and Result ("Left: Viet Tri (W)... still a pass"); reserve Nam Dinh (W) | B |
| 1:25k scale check | 4.23-4.27 m/px across, 4.24-4.26 down, all 16 sheets | `blind-test-25k.md` Result, "Placement A scale check" | B |
| 2nd-edition departure | 35 tried (30 drawn + reserves 1-5), 27 scored, 8 left; reserves 6-8 (Siem Reap (E), Thanh-Ba (E), Poste Deshayes (W)) never shown; stop written before any miss computed; floor 25 | `docs/research/blind-test-561.md` §"Stopped at 27 scored sheets" | B |
| 1st-edition pass marks accepted by implication | marks put to Tuệ before the first click; no separate "ok" | `docs/research/grid-test-325.md` Result header | B |
| 2nd-edition eligible population | 310 sheets with no earlier ground click (draw 30, seed 561) | `blind-test-561.md` §Draw | B |
| 1st-edition eligible population | 46 placed sheets whose grade-line fit passed the 30 m bar (after the re-click: `eligible` 46; 20 drawn, 26 reserve) | `work/indochine-100k/grid-test-325/draw.json` (`eligible`: 46); `grid-test-325.md` §Draw | A (draw file) |
| 2nd-edition per-point 90th percentile | 1,061 m over 80 points (median 209 m, 75th 410 m) | `blind-test-561.md` Result (not in `score.txt`; per-point list in `points.json`) | B |
| Heights under the grid placement | 125 of 131 pass the null test; pool 119; spread 103 -> 66 m; 11 of 119 over 250 m east or north of the pool median, all in one region (south Laos and the central highlands next to it); +514, -27 m has no interval computed | `python3 $S/grid_terrain_read_561.py` -> `terrain-grid-read-561.json` (`accepted_all`, `set`, `live`, `grid`, `old_outliers`); `terrain-coast-561.md` | A |
| Measured shift range in arc-seconds | 16.0" (heights, old placement, 471 m); 16.29" (feature round 1); 17.66" (feature round 2); 17.5" (1:25k fit); +514 m is about 17.8" at 28.91 m per arc-second (median latitude of the 1:25k sheets); the draft says only that +514 m "is of the same size" as 17.7" | rows "Shift in arc-seconds", "Heights: accepted", "1:25k shift in arc-seconds" above | D |
| Share of the shift explained | SGI 12.72": 12.72/16.0 = 79.5%, 12.72/17.66 = 72.0%; Survey of India 11.25": 11.25/16.0 = 70.3%, 11.25/17.66 = 63.7%. Range 64-80% | `python3 -c "print(12.72/16.0,12.72/17.66,11.25/16.0,11.25/17.66)"` | D |
| Unsourced remainder | after SGI: 16.0 - 12.72 = 3.3" to 17.66 - 12.72 = 4.9" (95-143 m at 28.91 m/"); after Survey of India: 4.8" to 6.4". Replaces "3-5" (100-190 m)" | `python3 -c "print(16.0-12.72,17.66-12.72,16.0-11.25,17.66-11.25)"`; metres use the 28.91 m/" of the 1:25k row | D |
| Vaienti et al. 2025a: 86 evaluation maps; 113 new maps, 86 accepted (76.11%); 27 below the threshold examined | | Library PDF, abstract and §4 (re-read 8 Dec) | read |
| Vaienti et al. 2025a: RMSE under 1% of diagonal for 71 of 86 | | Library PDF abstract | read |
| Vaienti, di Lenardo, Kaplan 2024, CaGIS 52(5): 557-577, doi 10.1080/15230406.2024.2424891 (copying relationships by deformation analysis) | | Crossref 8 Dec; Library PDF abstract | C |
| Vaienti, di Lenardo, Kaplan 2025b, ISPRS IJGI 14(3): 132, doi 10.3390/ijgi14030132 (local planimetric distortion in maps of Jerusalem) | | Crossref 8 Dec (title and bibliographic data only; paper not read) | C |
| Jenny & Hurni 2011, Computers & Graphics 35(2): 402-411, doi 10.1016/j.cag.2011.01.005 | | Crossref 8 Dec (title and bibliographic data only; paper not read) | C |
| 310 appears twice | 310 eligible second-edition sheets (no earlier ground click) and 310 sheets with no person on the corners (348 - 38) are two filters with the same count; whether the sets are equal was not checked, and the draft does not say they are | the two rows above | D |


## Draft 5: origin-pattern test (9)

| Claim | Value | Command / source | Grade |
|---|---|---|---|
| Pattern set: grid-placement accepted sheets | 125; 112 within 250 m of the pooled median; pooled median +514.3, -24.1 m | `python3 scripts/indochine100k/origin_pattern_561.py` -> `work/indochine-100k/origin-pattern-561.json` (`primary_grid`, `no_far`, `pooled_median_m`) | A |
| East offset, main body | 17.5" median, sd 1.7" (n = 112) | same, `no_far.east_as_median`, `east_as_sd` | A |
| East on distance, main body | +0.02" per 100 km (-0.10 to +0.14), 5,000 resamples, seed 20261208 | same, `no_far.M1_east_on_dist100` | A |
| East on distance, all 125 | +0.43" per 100 km (+0.03 to +1.02); rule outcome kill | same, `primary_grid.M1_east_on_dist100` | A |
| North on distance, main body | +0.40" per 100 km (+0.27 to +0.52); 3.6" over the 5th-95th range | same, `no_far.M3_north_on_dist100` | A |
| Radial scale, main body | -7.6e-5 (-1.0e-4 to -5.1e-5); -81 m at 1,067 km | same, `no_far.M5_rot_scale.scale` | A |
| Rotation, main body | +8.9" (+4.0 to +13.7); 46 m at 1,067 km; unclear | same, `no_far.M5_rot_scale.theta_arcsec` | A |
| Rule committed before data | `docs/research/origin-pattern-561.md`, commit f4a19440 | `git show f4a19440 --stat` | A |
| Model km reads saw the expected value (agree/disagree), not blind | contact sheets drew the expected km per row | `docs/research/km-read-blind-325.md` §Finding | A |

## Draft 5.1: km-read blind check (10)

| Claim | Value | Command / source | Grade |
|---|---|---|---|
| Km-read blind check | 40 sampled corners of 152 sheets; 36 agree, 3 swapped (agree), 1 disagree; bound 11.3%; plants 4/4 | `python3 scripts/indochine100k/km_read_blind_325.py score` (local answers) | A |
| The disagreement | Kompong-Cham (E): print reads 550K = model; typed 500 = misread (third look, Tuệ) | `docs/research/km-read-blind-325.md` §Result | A |
| Rule before data | `docs/research/km-read-blind-325.md`, commit 3c8f6f50 | `git show 3c8f6f50 --stat` | A |

## Draft 6 (10 Dec): the question first, human time, corners as published

| Claim | Value | Source / rerun | Grade |
|---|---|---|---|
| Human answer time, both editions | 52 sittings, 3,716 answers, 468 min (7.8 h), 0.82 min per placed sheet (348 + 219 = 567); fix 142, check placement 193, check readers/finders 132 (parts round to 467) | `python3 ~/Work/knowledge/human-cost-sittings-2026-12-09.py` (private, reads the answer files; 120 s cap) | A (rerun 10 Dec: same totals) |
| Timer share | 193 of 468 min from page timers; 275 from gaps | same | B |
| Seconds per answer, medians | y/n 1.4 (with plants) and 2.0 (without); typed 2.2; blind click 9.0 | same, "By task type" | B |
| Blind test cost | 1.5 min per sheet drawn (2nd), 1.3 (1st); 2.2 on the 1:25,000 | same, "Per sheet" | B |
| Corner clicks with no time | 51 first-edition sheets | same, "Weak and missing" | B |
| Printed against drawn corner, 2nd edition | 12 m median, 25 m p90 | `docs/research/corner-fix-325.md`, note 10 Dec | B |
| Side gaps and blind points, 2nd edition rebuild | sides 7.0 -> 2.5 m median; blind points (80) 209.3 -> 209.1 m | `docs/research/four-corner-rebuild.md`, Round 4 result | B |
| 1st-edition corners moved by the author's look | 153 corners on 73 of 218 sheets; median 9.0 px, max 39.9 | same, Round 1 "1st edition" (candidate A) | B |
| 1st-edition ground after that fix | pooled 197.3 -> 194.6 m (50 points); `grid-test-325` 197.8 -> 219.7 m (25 points): mark failed | same, Round 1 table and marks | B |
| Public on the site | 2nd: 337 public, 11 + 12 drafts; 1st: 219 | `docs/research/indochine-series.md` table; corrects draft 5.2 §9 ("all 360 rows live") | B |
| A shared shift cancels at a join | both sides move by the same vector | logical | D |
| Control points per published sheet | 2nd edition 9 (348 of 348 files); 1st edition 25 | `publish-561-live.json` counted 10 Dec; 1st: `four-corner-rebuild.md` §Why. Corrects the "5 x 5" row above for the 2nd edition | A / B |

## After Tuệ's question on the abstract's first claim (10 Dec)

| Claim | Value | Source | Grade |
|---|---|---|---|
| "Most studies judge the result by how well each map fits its own control points" | removed: not true of the works in Table 1 (Milleville: official outlines; Vaienti 2025a: hand placements; Luft and Schiewe: corners in an assumed frame; Gede: frame proportions; Heitzler: share of symbols read) | PDFs; S7 | R |
| "most studies report control-point residuals rather than independent checkpoint validation" | Liu and Yang 2026, *Remote Sensing* 18(7):1052, p. 1 (Highlights); same point in §3.3: residuals "typically represent internal fitting errors rather than independent validation". 205 articles, aerial and satellite images, **not maps**; the review gives no count behind "most" | PDF read 10 Dec (Highlights, §3.3, conclusions) | C |
| A fit made with the map's own printed coordinates cannot show an error in them | the same constant is on both sides of the fit; a fit to points on modern imagery would absorb the shift, so the sentence is limited to printed coordinates | logic | D |
| Gede et al. 2022: under 1% on 89% is corner detection by side ratios, not error on the ground | p. 200 of the article | PDF | C |
| Heitzler et al. 2018 Fig. 11: a stream across two adjacent sheets | shown as a sign of better placement | PDF page 13 | C |


## Draft 7 (10 Dec): full revision for academic register and paragraph roles

Plan: `paragraph-map.md` (one job per paragraph; one term per thing). No number changed. New or re-sourced statements:

| Claim | Value | Source | Grade |
|---|---|---|---|
| Favretto 2012: check points against the ground, stored as metadata | *Cartographica* 47(3): 161-167, doi 10.3138/carto.47.3.1147 | Library PDF, abstract; pages from Crossref 10 Dec | C |
| Jenny and Hurni 2011, p. 409, via Jongepier et al. 2016: the geodetic system "can often be neglected" because planimetric distortions are larger | quoted second-hand; draft says "quoted in Jongepier et al. 2016" | Jongepier PDF | C (second-hand) |
| Offset larger than the remaining error | ~500 m against ~200 m median | rows above | D |
| Heitzler et al. 2018: 20 randomly selected sheets; no ground error | "applied to 20 randomly selected Siegfried map sheets"; precision per module only | PDF p. 97 | C |
| Hettiachchi et al. 2021 quote is in §2.3 (was §2) | "2.3 Gold Standard Questions" | arXiv PDF | C |
| Records range written before either source was read | 14-20" rule in `osm-check-561.md` written 4 Dec before the Survey of India text; SGI 1931 read 7 Dec | `osm-check-561.md` "Source search, option B" | B |
| Margins of three sheets name Bonne and Clarke, no datum or origin | Pursat (W), Qui Nhon (E), Muong Het (W) | `osm-check-561.md` "What the sheets print" | B (one reader) |
| Answer time per blind test | 51 min (2nd), 36 (1st), 24 (1:25,000); gap basis, weak | `~/Work/knowledge/human-cost-sittings-2026-12-09.md` rows 561-blind, 325-gridtest, 25k-blind | B |
| 23 of 25 closer without the two ~75 km sheets | | `blind-test-561.md` Result | B |
| Upper bounds 28% (finder v3) and 11% (km reads) in §6 | | rows above | D |
| Removed: Solichon 1939 (no longer cited); Kaim et al. 2014 and Gong et al. 2026 (no longer cited) | | | - |

## Draft 7.1 (10 Dec): MapEdge sentence in §6; wording pass (no number changed)

| Claim | Value | Source | Grade |
|---|---|---|---|
| MapEdge on the round-2 sheets | 13 of 20 with four corners; checks accept 10 (4 with the point limit); 0 of 40 accepted corners over 12 px; all 6 corners over 12 px rejected; ours 1 px closer (median +0.99, 95% +0.73 to +1.64), answers 20 of 20, one corner 13.5 px | `docs/research/edge-finder-561.md` result (10 Dec, commit 68438225); `score_r2.py` -> `score_r2.json` beside the MapEdge checkout | A (scored once by the committed rule) |
| Two of MapEdge's checks reconstructed by us | size and straightness | rule text, `run_mapedge.py` `checks()` | B |

## Draft 7.2 (10 Dec): review analyses and wording

| Claim | Value | Source / rerun | Grade |
|---|---|---|---|
| Records explain 64-73% | 11.25/17.5 = 64%, 12.72/17.5 = 73%, 12.72/17.7 = 72%; remainder 4.8-5.0" (147-154 m); 16.0" (rectangle positions) dropped as superseded | `origin-pattern-561.json` `no_far.east_as_median` 17.48; feature round 2 17.7" | A |
| View pull | 2nd -0.07 (-0.18 to 0.01); 1st 0.12 (-0.04 to 0.37); 1:25k 0.09 (0.00 to 0.21); pooled 0.02 | `python3 scripts/indochine100k/review_analyses.py` (from main checkout) -> `review-analyses.json`; rule commit 4f0cab11 | A |
| Pool overlap | 10 of 27 scored in the 119 pool; outside 17 sheets 187 m (108-480), 3 over 600 | same | A |
| Pool definition | accepted under both placements and frame within 2.5% of 37.5 x 50 km (125 -> 119) | `grid_terrain_read_561.py` lines 44-53 | A (code) |
| Clarke-as-WGS84 field | north slope 0.32" (0.30-0.34), east 0.04"; measured 0.39", 0.12" | same script | A (model) |
| Distribution-free median intervals | 2nd 110-316 (27), 1st 128-272 (20), 1:25k 50-927 (10); coverage >= 95% | order statistics on sheet errors from `score.txt`, `grid-test-325/score.json`, `indochine-25k/score.json` | A |
| 1:25k B closer when east error > 240 m | B = A + (480, -26): closer iff projection on the shift > half its length | geometry | A |
| Four planted km crops bound missed disagreements at 53% | 1 - 0.05^(1/4) | arithmetic | A |
| 1st-edition correction source | +480 / -26 from both feature rounds pooled, n = 59 (option C) | `docs/research/osm-check-561.md` l. 427-436 | A |
| Thanh Hoa latitude | 41 centesimal seconds (~13", ~410 m), redone 1924 | `osm-check-561.md` l. 438 (Survey of India 1947 Part III) | B (page image unchecked) |
| Indian 1960 (EPSG:4131), Hanoi 1972 (EPSG:4147) belong to later networks | reviewer checked epsg.io; "later networks" from general knowledge | review `03-domain.md` | C (check before submission) |
| Survey-key page in Table 7 | 16 of 16 yes, both plants accepted | `docs/research/blind-test-25k.md` l. 85-90 | A |

## Draft 8 (10 Dec): full revision after the citation check

| Claim | Value | Source / rerun | Grade |
|---|---|---|---|
| Vaienti years by print issue | genealogies CaGIS 52(5) print 2025 (online 2024-11-26) -> 2025a; georeferencing CaGIS online 2025 -> 2025b; Jerusalem IJGI 2025 -> 2025c | Crossref API, 10 Dec | A |
| Burt et al. 2020 | CaGIS 47(1) print 2020-01-02, online 2019-05-29 | Crossref API, 10 Dec | A |
| Geifman & El-Yaniv arXiv:1705.08500 | title matches | arXiv API, 10 Dec | A |
| Gede, Heitzler, Meijers e-Perimetron URLs | HTTP 200, application/pdf | curl, 10 Dec | A |
| Pass marks set after the non-blind 223 m | 35 sheets, 223 m, written before the blind draw | `docs/research/blind-test-561.md` "Where the marks come from" | A |
| Share over 600 m needs ~400 sheets | at 15%, exact upper bound: n 27 -> 33.7%, 200 -> 20.7%, 400 -> 18.9% | `scipy.stats.beta.ppf(.975, k+1, n-k)`, k = round(.15 n) | A |
| Primary 125-sheet east trend | +0.43" per 100 km (0.03-1.02), fails | supplement S6 (`origin_pattern_561.py`) | A |
| 2nd-edition repeat drawn, not run; holds all four >600 m sheets | 20 sheets, seed "561:repeat" | `docs/research/repeat-561.md` l. 18-20, 76 | A |
| Lê 2026 (was 2026b) | only one Lê 2026 work is cited | draft reference list | A |

## Draft 9 (10 Dec): round-3 fixes

| Claim | Value | Source / rerun | Grade |
|---|---|---|---|
| Records explain 64-72% | on the primary median 17.65" (125 sheets): 11.25/17.65 = 64%, 12.72/17.65 = 72%; 12.72/17.7 = 72%; remainder 4.9-5.0" | `origin-pattern-561.json` `primary_grid.east_as_median` | A |
| Origin pattern: all models | primary KILL (M1, M2, M5 rotation killed); 112: M3 north and M5 scale killed | `docs/research/origin-pattern-561.md` l. 100-124 | A |
| 11 of 119 far pool sheets are among the 13 of 125 | 11 / 13, intersection 11 | recomputed 10 Dec from `terrain-grid-561.part*.json` and `origin-pattern-561.json` | A |
| Earlier 1st-edition test | 20 of 155 grade-line sheets; 512 -> 177 m (59 points); 18 of 20 closer; 18 of 25 if left count; p90 995 -> 1,015 | `docs/research/first-edition-325.md` Result; `first_325.py score` | A |
| Worst-case medians | 266 (187-1,050), 260 (175-761) | `python3 scripts/indochine100k/review_analyses_r3.py` (main checkout); rule d4c85a84 | A |
| Without Pha Bo (E) | 200 m (117-284), 26 sheets | same | A |
| Repeats over 500 m | 2 of 16 (1:25k 1,827 and 4,470 m; 1st edition 0 of 8) | same | A |
| New-sheet bounds | 2nd 1,380 m at 25/28 = 89%; 1st 311 m at 18/21 = 86% | same | A |
| Sample size | exact two-sided upper bound below 20% at n = 242 (k = 36) for a 15% share | `scipy.stats.beta` scan | A |
| 152 km-read sheets | 96 + 44 (= the 140) + 12 name-check sheets | `docs/research/km-read-blind-325.md` l. 26-33 | A |
| Indian 1960 / Hanoi 1972 sentence | removed (no source) | - | - |
| Deflection at the Mirador | eta -3.9", astro minus geodetic longitude -4.2"; xi +2.4"; records + term 15.4-16.9" = 87-96% of 17.65-17.7"; remainder 0.7-2.3" | `PROJ_NETWORK=ON python3 scripts/indochine100k/deflection_mirador.py`; `docs/research/review-analyses-2026-12-10.md` | B (post hoc model estimate) |
| Repeat test, 2nd edition | median 56 m (19 answered), 3 of 20 over 500 m (882, 653 m, 1 x): FAIL part 2; sheets over 600 m 4 -> 5 of 27; median sheet 201 -> 201 m; pooled repeats 7 of 44 (7-30%) | `python3 scripts/indochine100k/repeat_561.py score`; rule `docs/research/repeat-561.md` | A |

## Draft 9.2 (11 Dec): automation results added

| Claim | Value | Source / rerun | Grade |
|---|---|---|---|
| No-operator rerun, 2nd edition | blind 27 sheets: 201 m (123-304) both, 4 over 600 m both; 14 of 348 moved > 50 m, median 142 m; 3 at 817-1,179 m | `docs/research/automatic-rerun-561.md` Result; `work/indochine-100k/automatic-rerun-561.json` | A |
| Expected misses in sample | 14/348 x 27 = 1.09 | arithmetic | A |
| No-operator rerun, 1st edition | 9 of 20 placed; 142 vs 146 m on those 9 | `docs/research/automatic-rerun-325.md` Result | A |
| Two witnesses flag all 7 2nd-edition misfiled sheets | each of the 7 carries S7 or S12 in run 6 | `work/indochine-100k/flag6-561.json` per_sheet; `work/placement/PLAN-100k.md` run 6 | A (development) |
| Planted catalogue errors | 1,272 of 1,308 flagged (97.2%) | `work/indochine-100k/plant-test6-561.json`; rule bad79c91 | A |
| 1:25k frame checks | 16 of 16 sheets bad (10 missing a corner, 6 > 12 px), all flagged | `work/indochine-25k/flag25k.json`; rule in PLAN-100k.md | A |
| L7014 frame checks | 38 sheets, 0 bad, 0 flagged, bound 7.6% | `work/benchmark/flag-l7014.json`; `scripts/placement/flag_l7014.py` | A |
| Slip detection | 30 px 69%, 15 px 8% (run 6); 30 px x 8.5 m/px = 255 m | `plant-test6-561.json`; 2nd-edition m/px from §4 | A |
| Table 7 moved to Supplement S8 | unchanged content | `supplement.md` S8 | - |

## Draft 9.3 (12 Dec): round-4 fixes

| Claim | Value | Source / rerun | Grade |
|---|---|---|---|
| Deflection at Phu Liên (EGM2008) | astronomic minus geodetic longitude -8.9" (steps 0.02-0.1 deg: -8.89 to -9.00") | `scripts/indochine100k/deflection_phulien.py` (station 20.8058 N, 106.6300 E, OSM, `osm-check-561.md` l. 150) | A (model) |
| Records + Phu Liên term | 11.25 + 8.9 = 20.15"; 12.72 + 8.9 = 21.62" | arithmetic | A |
| Longitude carried from Haiphong; 1930/33 radio fix at Phu Liên | | `docs/research/osm-check-561.md` l. 384-395 (Survey of India 1948, ch. II §4) | B (secondary) |
| Network never adjusted; misclosures 1/6,000 scale, 30" azimuth | | `osm-check-561.md` l. 397 (Survey of India 1948, ch. II §4); page image not checked | B [CHECK page] |
| The one first-edition disagreement among 140 | Kralanh (W) | `docs/research/place-61-325.md` l. 344 | A |
| Sheets needed for the 600 m share bound < 20% | about 140 of 310 (hypergeometric, two-sided exact, k = 15%: n = 135 -> 20.0%, 140 -> 20.0%, 150 -> 19.4%); binomial gave 242 | scipy, 12 Dec (in review notes) | A |
| Hours for 140 sheets | 51 min / 27 sheets x 140 = 264 min (about 4.5 h) | arithmetic | A (estimate) |
| None of the 14 moved sheets drawn | P = 0.33 (hypergeometric, 12 eligible of 310, 27 drawn); 3 large: 0.76 | scipy, 12 Dec | A |
| Mismatches alone over 600 m | p = 0.16 per point, 3-point sheet median off if >= 2 of 3: 3p^2(1-p)+p^3 = 0.069; x 27 = 1.9 | arithmetic | A (approx.) |
| Constant angle vs metres | 17.65" = 538 m at 9 N, 502 m at 23 N: about +-18 m | arithmetic (30.87 m per arc-second x cos lat) | A |
| Indian 1954 and Indian 1960 in modern datum tables | | NIMA TR8350.2 (2000), from memory | [CHECK before submission] |

## Added 13 Dec (draft 9.4): later first-edition results
| Claim | Number | Source (rerun) | Grade |
|---|---|---|---|
| Catalogue errors, 1st edition | 9 records: 85 W/E, 88 W/E, 84 W/E exchanged (37.5-37.9 km); Kralanh (W), Pnom Koulen (E) 78 km; Kralanh (E) 75 km | `work/indochine-100k/cells-325.json` (reader v11 verdict "disagree"), `km-plant11-325.json`; grade labels `docs/research/km-reader-local-325.md` (v7 section); Kralanh (W), Pnom Koulen (E), Kralanh (E) by Tuệ's blind look (`km-cells-325/look-suspects`, `look-v8v10`); first-placed 5 from `dryrun-325/unshifted/report.json` (live_georef false) | A for the three Tuệ looked at; B for the exchanged E halves and Vang-Vieng (reader + grade labels, no person) |
| Total catalogue errors | 16 (7 + 9) | rows above and the 2nd-edition row | A/B |
| Thakhek misprint | west 112.5 K, east 75 K; frame 6,374 x 6,060 px = 52.5 x 49.9 km at 121.5 px/km | `docs/research/type-odd-325.md` (Thakhek section); `scripts/indochine100k/km_type_odd_325.py score` | A (print typed by Tuệ, looked at by Claude; geometry from corner finder v2) |
| Corner detector v2 | trained on 100 sheets; test 97.4% answered, 7 of 382 wrong after blind clicks, bound 3.4% | `docs/research/corner-finder2-325.md` | A |
| Reader v11 planted cells | 0 of all plants (12 shifts on 196 sheets + W/E swaps) | `python3 scripts/indochine100k/km_plant11_325.py` -> `km-plant11-325.json` | A (development) |
| Automatic placement | 150 of 218 placed by itself | `runs/indochine-100k/2026-12-13-stage-1st-v10b/routing.json` (cell "auto") | A |
| Harm test | 30 sheets, 89 points, 0 harmed (bound 9.5%), same shift both sides (480 E): median 146.5 vs 140.1 m, paired -5.9 m (13 sheets the finder never saw: 135.9 vs 135.9 m); registered score (514 E for auto) was 130.5 vs 140 m; repeats 12-90 m on 8 of 8 | `python3 scripts/indochine100k/harm_test_325.py score` -> `harm-test-325/score.json`; `python3 scripts/indochine100k/harm_matched_325.py` -> `score-matched.json`; rule `docs/research/harm-test-325.md` (7351ef67, before the draw 72a3e426) | A |
| Typed values | 38 sheets (20 cells + 18 frames), fillers 18 of 18 | `km_type_score_325.py`, `km_type_odd_325.py score` | A (typing rule amended after the result for false-origin sheets and one slip, recorded) |

## Draft 10 additions (13 Dec)

| Claim | Value | Source | Grade |
|---|---|---|---|
| 2nd edition packaged run | 359 in run, 314 placed, 33 to a person (corner 1, frame 17, cell 15), 12 drafts refused | `work/placement/runs/indochine-100k/unify-b-2nd/routing.json`; `vma-place verify --all` | A |
| Router held out | 19 of 21 harm sheets, 3.7% false flags (nested CV); in sample 21 of 21, 4.0% | `scripts/placement/flag_cv_561.py`, `flag6_561.py`; `work/placement/PLAN-100k.md` | A (development) |
| Router on planted faults | misfiles 97.2%, 50 px slips 99.9%, 30 px 69% | `work/placement/PLAN-100k.md` (run 6 plants) | A (development) |
| 1st edition run v0.11 | 154 automatic (150 print, 4 twin), 34 typed, 30 to a person | `runs/indochine-100k/unify-b-1st/routing.json` (`how`) | A |
| Twin check, fresh | 15 of 18 confirmed, 0 contradicted, 0 of 97 plants | `docs/research/twin-check-325.md`; `work/indochine-100k/twin-check-325-fresh.json` | A |
| Corpus cell rule | 0 of 1,568 and 0 of 2,784 plants; +4 / -12 | `docs/research/cell-rule-corpus.md`; `cell-rule-corpus-325.json`, `-561.json` | A (development) |
| Worker transfer | corners 19 of 108 over 12 px; cells 0 of 720 plants, 11 of 73 fixed | `docs/research/worker-transfer-561.md`; `scripts/indochine100k/worker_transfer_561.py` | A |
| Corner detector v2 | registered 26 of 382 wrong; 7 of 382 after blind clicks (bound 3.4%) | `docs/research/corner-finder2-325.md` | A (amended) |
| 1:25k transfer of detector v2 | 40 of 64 answered, median 118 px | `docs/research/profile-25k.md`; `work/indochine-25k/.../t1.json` | A |
| Person's time to 13 Dec | 560 min (fix 156, check 257, tools 146); 4,304 items, 64 sittings; 334 min weak | `python3 -I ~/Work/knowledge/human-cost-sittings-2026-12-13.py` (private) | B (estimate) |

## Draft 11 additions (14 Dec, round-6 revision)

| Claim | Value | Source | Grade |
|---|---|---|---|
| 2nd edition reference run | 360 records: 311 placed, 37 to a person (corner 1, frame 21, cell 15), 12 drafts | `work/placement/runs/indochine-100k/2026-12-14-ref-2nd/routing.json` (route-561 0.5.0) | A |
| Hand-list frames | 19 placed sheets; 15 confirmed by the catalogue record within 0.5 km, 4 to a person | `docs/research/hand-lists-561.md` | A (plant bar amended after the result, no outcome changed) |
| 1st edition reference run | 188 placed (150 auto, 4 twin, 16 typed cell, 18 typed frame), 30 to a person; every placed frame = live | `runs/indochine-100k/2026-12-14-frame-own-1st` (route-325 0.5.0); `docs/research/frame-own-325.md` | A |
| Prey Veng (W) title error | record 2b6b8fad titled "Phnom Penh (W)" | `docs/research/hand-lists-561.md`; `holder-report-indochine-100k.md` | A |
| Router held-out interval | 19 of 21: Clopper-Pearson 95% 69.6-98.8% | arithmetic | A |
| Corner detector per sheet | 6 of 98 sheets with a wrong corner; bound 11.7% | review r6 seat R1 count; arithmetic | B (count not rerun by Claude) |
| Reader v11 per sheet | 0 of 196 sheets; bound 1.5% | `km-plant11-325.json`; arithmetic | A |
| Harm test, informative sheets | 10 of 30 differ by > 50 m; 0 harmed (bound 25.9%); auto closer on 7 | review r6 seat R1 from `unify-c-1st`; arithmetic | B |
| Person's plants | typed 22 of 22 (fillers 10, 8; blind value check 4); corner y/n 27 of 27 (21 + 6); tick y/n 31 of 36; 1:25k 0 of 3 | `type-cells-325.md`, `type-odd-325.md`, `km-read-blind-325.md`, `corner-fix-325.md`, `four-corner-rebuild.md`, `tick-blind-gate-325c.md`, `blind-test-25k.md` | A |
| Unshifted medians | 586 m (2nd), 562 m (1st grid placement) | ledger rows above (blind tests) | A |
| Relief matches feeding the pool | 125 of 131 under the grid placement | ledger (relief) | A |
| Blind sheets outside the relief pool | 187 m on 17 | `docs/research/review-analyses-2026-12-10.md` | A |
| Operating time | 156 min over 499 placed sheets (0.31 min each) | Table 6 rows; reference runs | B (estimate) |
| River check, 80 held sheets | 53 answered; 51 of 53 flagged and recovered; 0 of 80 half-sheet; 0 of 36 good; of 13 bad: 1 flagged, 5 passed, 7 no answer | `river-check.md`; `river_sweep.py test` | B |
| River check, 556 public sheets | 1st 162/2/0, 55 cannot tell; 2nd 243/4/6, 84 cannot tell | `river-check.md`; `river_sweep.py sweep` | B |
| Blind test of the river flags (rule before draw) | 4 of 5 flagged over 600 m (579 m on the fifth); 1 of 7 controls (Muong Khoua (W), points disagree); offsets agree with river shift within 500 m on 4 of 5; repeats 29, 40, 69 m | `blind-test-flags.md`; `blind_flags.py score`; `blind-flags/score.json` | B |
| Blind test of four neighbours of flagged sheets (rule before draw) | all 4 over 600 m (1,230 / 1,202 / 791 / 3,367 m); check cannot tell on all 4; repeats 18, 141, 217 m | `blind-test-neighbours.md`; `blind_neighbours.py score`; `blind-neighbours/score.json` | B |
| Blind test of the patch warning rule (rule before draw) | 7 of 10 warned over 600 m, 1 of 5 not warned; 3 of 5 warned surveyed-or-not-stated; repeats 54, 72, 170, 195 m | `blind-test-windows.md`; `blind_windows.py score`; `blind-windows/score.json` | B |
| Moving sheets (simulation) | 173 -> 151 m; edges 345 -> 441 m | `river-move.md`; `river_move.py` | B |
| Roads, sharper check, click audit | failed their marks | `road-check.md`, `river-v2.md`, `river-check.md` | B |
| Fresh blind test, print-placed sheets | 30 sheets, 89 points; 173 m (145-227); 2 of 30 over 600 m; 7 over 300 m, 2 over 1 km | `blind-test-print.md`; `blind-print/score.json` | B |
| Fresh blind test, typed and twin-placed sheets | 32 of 35, 90 points; 190 m (140-277); 3 over 600 m; 9 over 300 m, 2 over 1 km | `blind-test-source-and-typed.md`; `blind-mixed/score.json` | B |
| Router, planted misfiles accepted | 36 of 1,308 plants on 11 of 327 sheets; bound 5.5% per sheet; bar 90% caught | `plant-test7-561.json`; `PLAN-100k.md` | B |
| Public against run positions | 86 first-edition sheets over 50 m (up to 326 m), 31 not placed; 2nd within 20 m, 29 not placed; public 168 m on the typed and twin points | `live-vs-run.md` | B |
| Model-read kilometre values | 152 sheets, expected value seen; blind check 1 of 40 wrong accepts (bound 11%) | `km-read-blind-325.md` | B |
