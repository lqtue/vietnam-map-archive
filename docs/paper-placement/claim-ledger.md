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
| Source: 1902 origin longitude 11.25" in error, found 1930-33, never corrected; 325-341 m | Survey of India, *Technical Report 1947*, Part III, ch. II §4, pp. 11-14 | local download, not committed; metres from `origin-shift-561.json` | C (one reading; page check before posting) |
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
- Survey of India page numbers: check against the page image before any quote leaves the repo.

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
