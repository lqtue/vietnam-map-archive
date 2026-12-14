# Round 6, seat 1: journal fit (CaGIS associate editor)

Manuscript: `docs/paper-placement/draft.md`, draft 10, "Georeferencing a map series by machine, and measuring the
result: two editions of the Indochina 1:100,000". Read with `claim-ledger.md`, `supplement.md` (skimmed),
`docs/research/` records and `work/placement/ARCHITECTURE.md`. No earlier review rounds read.

## 1 Summary

The paper builds a staged pipeline that places both editions of the SGI 1:100,000 map of Indochina, and pairs it with
a measurement design: every step may abstain, every accept rule is run on planted wrong answers, and final positions
are tested blind against current imagery with rules fixed first. On the second edition the packaged run places 314 of
359 records with no person; a router built from several checks catches 19 of 21 "harm" sheets under nested
cross-validation. On the first edition 154 of 218 sheets are placed by machine and 34 from typed values; a blind harm
test finds 0 of 30 automatic sheets worse than the operator's. Side results: 16 catalogue errors, one self-contradicting
sheet (Thakhek), and a ~500 m east offset that SGI and Survey of India records explain in part. A section on failed
ideas and a time account (560 minutes) close the results.

The topic fits CaGIS well. The journal has just published Vaienti et al. (2025) and Burt et al. (2020) on the same
problem, and the paper speaks to both. The reframe as "machine placement plus a way to measure it" is the right one,
and it is stronger than earlier framings built around the datum story. But the reframe is not yet carried through to
the evidence. The headline ground accuracy (~200 m on both editions) does not measure the machine's output, the
router's "harm" label rests on an operator placement the paper itself cannot show is better, and the statistical
bounds treat correlated plants as independent trials. These are fixable, mostly by rewording and by one more blind
test, but they go to the heart of the stated contribution.

## 2 Strengths

- **A real gap, clearly named.** Table 1 shows that published series georeferencing reports fit, symbol-read rates or
  agreement with other placements, not blind ground error on random sheets. The paper's design answers that gap
  directly, and the related-work section is fair to the four routes.
- **Honest grading.** Labelling every number T or D (§5, Tables 3-4) is unusual and valuable. The paper reports its
  own failures (registered twin check failed; corner detector v2 failed its bar; repeat test failed; worker did not
  transfer) and keeps the failed version visible. §10 is a model for the field.
- **Planted errors as a cheap bound on accept rules.** This is the most portable idea. It is simple, uses only the
  sheets in hand, and §10 shows it doing real work (three readers dropped for letting one plant through).
- **Findings that a fit cannot make.** Sixteen misfiled records (Table 5) and the Thakhek frame contradiction are
  concrete, checkable and useful to the holders. The point that a same-size cell fits a wrong cell "with no residual"
  is the paper's best argument.
- **Sources for the offset.** Quoting SGI (1931) and Survey of India (1948) on the kept longitude, with page numbers,
  turns a nuisance shift into a historical finding.
- **Reproducibility in intent.** One runner, byte-identical `verify --all`, a claim ledger with a command per number.

## 3 Weaknesses

### W1 CRITICAL: The ground accuracy in the abstract and conclusion does not measure the machine

Location: Abstract ("After one correction per edition, blind tests on random sheets measured a median error of about
200 m on both editions"); §13; Table 3 last row; Table 4 last row.

- Table 3 reports "Blind ground test of the published placement | median 201 m". The published second-edition
  placement used the operator's corners on 38 sheets. It agrees with the automatic run only because "None of these 14
  was in the blind sample" (§6). That is luck of the draw (ledger: P = 0.33), not a test of the machine.
- Table 4 reports "median 190 m (135-260) on 20 of the 46 best-fitting sheets". That test (`docs/research/grid-test-325.md`)
  scored the 6 December grid placement, before the pipeline, on sheets "whose grade-line fit passed the 30 m bar". That
  is neither the pipeline's output nor a random draw from the 218 sheets. Calling it "random sheets" in the abstract
  overstates it.
- The only blind ground figure for first-edition machine output is the harm test (146.5 m on 30 automatic sheets). The
  34 typed sheets and the 30 routed sheets have no ground test at all.

Fix: in the abstract and §13 say which placement each ground figure measures. Move the 190 m result out of Table 4 or
label it "earlier grid placement, 46 eligible sheets". Report the harm test's 146.5 m as the machine's first-edition
ground figure. Better: run one blind ground test of the frozen packaged output (both editions, typed sheets included,
drawn from the full placed population). The title promises "measuring the result" of the machine; this test is what
the title needs.

### W2 CRITICAL: "Harm" is defined against the operator, whom the paper cannot show is right

Location: Abstract ("caught 19 of the 21 sheets that would otherwise have been placed wrongly"); §6 Router paragraph
("14 sheets whose automatic placement lies more than 50 m from the published one"); §6 "Without the operator" ("the
blind test cannot say whether the operator's corrections improved positions on the ground"); §11 "What a person is
for".

Fourteen of the 21 harm sheets are harm only because they differ from the operator's placement. §6 then concedes no
evidence that the operator was closer to the ground. §7 adds that "About 5% of the operator's first-edition corners
turned out to be 100-270 m off". So "placed wrongly" is unproven for two thirds of the harm set, and the router's 19/21
is a rate of agreement with the operator, not a rate of catching errors.

Fix: rename the 14 as "disagreements with the operator" and say "placed wrongly" only for the 7 misfiled sheets
(the router figure for those alone should be stated). Then either (a) run a small targeted blind ground test on the 14
sheets (3 points each, about 40 minutes at the paper's own rates) to learn which placement is right, or (b) state in
the abstract that the router is scored against operator agreement.

### W3 MAJOR: Planted-error bounds treat correlated plants as independent trials, and plant only foreseen faults

Location: §5 ("The count of planted errors accepted, with an exact one-sided 95% upper bound, is the rule's
wrong-accept rate"); Table 4 ("0 of 1,568 planted cells placed"); Table 3 ("misfiled cells 97.2% caught").

- The 1,568 plants are 8 neighbours plus W/E swaps on about 196 sheets. Plants on one sheet share the scan, the OCR
  read and the corners, so they are not independent. An exact binomial bound on 1,568 would be far too tight; the
  effective n is closer to the number of sheets. The paper wisely does not quote a bound for 1,568, but §5 implies
  the method yields one.
- Plants cover only the faults the authors imagined. The real faults that appeared were different: false-origin
  sheets with turned labels "which the rule had not foreseen" (§7 Typing), a misprint (Thakhek), whole odd frames,
  and the two exchanged pairs that came with the scans. A planted-error rate bounds accepts of planted faults, not the
  rate of wrong accepts in use.

Fix: in §5 say the bound is per planted-fault type and per sheet (cluster by sheet, or report "0 of N sheets had any
plant accepted"). Add one sentence in §11 that planted errors bound only the fault types planted, and list the real
faults that fell outside them.

### W4 MAJOR: The per-edition correction is not justified, and the paper's own data argue against the first-edition value

Location: Table 2 ("514 m E, 27 m S | 480 m E, 26 m S"); §7 Blind harm test ("The registered score had put the
automatic placement on the second edition's correction (514 m east), which made it look better (130.5 m)").

The ledger (row "1st-edition correction source") says the 480 m first-edition correction comes from the feature
rounds measured on the second edition (n = 59). The first edition's own blind test fitted +509, -11 (ledger row "Blind
test of the grid placement"), the 1:25,000 fitted +505, and the harm test scored better at 514 than at 480 (130.5 vs
146.5 m). The paper argues for one shared origin error, yet uses two corrections 34 m apart, and the one applied to the
first edition is the one its own evidence fits least well. A reader will ask why.

Fix: state the source of each correction in Table 2 or §8. Either justify 480 for the first edition, or move to one
correction for both editions (decided by a rule fixed now, and labelled D). Report the harm-test result under both and
say which the paper adopts and why.

### W5 MAJOR: The twin is not fully independent of the catalogue

Location: §4 The twin ("It is a witness independent of both the catalogue and the sheet's own print"); Table 5
("Kralanh (E) is misfiled in both editions").

The second-edition mosaic is placed in its catalogue cell "unless contradicted" (§4). Where both catalogues share an
error that the second edition's checks did not catch, the twin will confirm the wrong cell. Table 5 shows that shared
errors exist. The claim of independence needs a qualifier and a count: how many of the 173 twin pairs rest on a
second-edition cell confirmed by print (ticks or sheet number) rather than by the catalogue alone?

Fix: soften to "independent of the first edition's catalogue and print", report that count, and treat twin confirms
on catalogue-only second-edition cells as weaker.

### W6 MAJOR: Internal contradictions on the T/D split and the abstract's grading

Location: §5 ("On the first edition ... most numbers are D; one is T"); Table 4 (four rows graded T: twin on typed
sheets, harm test, frozen worker, blind ground test); §12 ("The blind harm test is the one first-edition test with its
rule fixed before the data").

Table 4 grades four rows T; §5 and §12 say one. Also, the abstract reports the router's 19/21 and 3.7% as "scored on
held-out sheets" without saying it is D (Table 3 grades it D; the folds come from the 348 sheets used to build the
checks). Fix: reconcile the count (the frozen-worker and twin rows are T tests of parts; say so), and mark the router
figure as development in the abstract.

### W7 MAJOR: Reproducibility for a CaGIS reader

Location: Data and code ("the automatic runs reported here are not yet published"; "A DOI-versioned archive will
follow"); Table 6 source.

The paper's main outputs (packaged runs `unify-b-2nd`, `unify-b-1st`) are not public; the code is on a branch, not a
release; the time account (Table 6) comes from a private script (ledger: `~/Work/knowledge/human-cost-sittings-2026-12-13.py`,
grade B); the companion bound of 0 of 299 rests on an unpublished self-citation (Lê 2026). CaGIS reviewers will ask
for a citable deposit before review.

Fix: deposit the code at a tagged commit, the two run folders, the blind-test answer files and a script for Table 6
on Zenodo before submission; post Lê 2026 as a preprint and cite it with a DOI.

### W8 MAJOR: Scope and length dilute the contribution

Location: §3 (survey history), §8 (offset sources, 1:25,000, Thakhek), §9, §10, Supplement.

The paper carries four papers' worth of material: pipeline, measurement design, catalogue audit and datum history.
For CaGIS, the contribution is the measurement design applied to a machine pipeline. The datum material is good but
secondary, and the 1:25,000 paragraph adds a third series whose role is unclear (it "played no part in estimating the
offset" but the test used the 480 m correction). Fix: keep §8's catalogue errors and Thakhek (they show what the
design finds), cut the offset story to one paragraph with a pointer to the supplement, and move the 1:25,000 test to
the supplement. Check the word count against the journal's limit.

### W9 MINOR: Number mismatches

- Second-edition count: §3 says series 561 has "360 records"; abstract and Table 3 say "359". ARCHITECTURE.md
  (line 84) uses 359 "in the run". Say why one record is out.
- Abstract "routes 33 to one, plus 12 drafts it refuses" vs contribution 1 "routes 45". ARCHITECTURE.md (line 179)
  says 45 "go to a person". Use one wording.
- Typed sheets: §7 says the typing "fixed 20 standard sheets and confirmed the frames of 21 odd ones" (41); Table 4
  says "38 sheets fixed". `type-odd-325.md` (Result) shows 21 typed-fixed of which 3 stop at frame checks, so 18 placed.
  Say 18.
- Odd frames: §3 "About 23 first-edition sheets have odd frames"; §7 "21 odd ones"; `type-odd-325.md` line 4 has 21
  odd whole sheets plus Phan-Thiet (W) and (E). Use one count and definition.
- Table 6 rows do not add: 106+118+69 = 293 (total says 292); 50+139+78 = 267 (268); 156+257+146 = 559 (560). Add a
  rounding note.
- Table 6 denominator "Per sheet placed (348; 219)" uses published sheets, not the pipeline's 314 and 188 placed. The
  abstract's "567 sheets" inherits this. State which set.
- §8 "On 131 hilly second-edition sheets, 127 matched": ledger shows 127 of 131 under the old placement and 125 of 131
  under the grid placement, which is the one the 119-sheet pool uses. Pick the one that feeds the correction.
- §8 "480 m west, 30 m north" (displacement) beside "514 m east" (correction): give the sign convention once.
- §9 "about 55 minutes for 97 points" vs §7 "89 points": say the 8 extra are repeats.
- §11 "median ground error at 209 m" is a per-point median; Table 3's 201 m is per sheet. Label both.

### W10 MINOR: Claims a little wider than the evidence

- §10 end: "The planted-error test caught each of these before the witness was used." Not true of every row in
  Table 7: the southern Laos offsets were caught by an edge tear, the sheet-name witness by false flags, MapEdge by
  missing shifted sheets. Fix: "Each was caught by a test before use; most by planted errors."
- §2 "Our searches found no georeferencing study that uses either idea": keep, but cite the search record path here,
  as §2 later does for accuracy assessment.
- §6: the refined detector "failed its bar by one corner" yet is the production detector. Say plainly that it is used
  because the frame checks sit behind it, and give the check's measured catch rate at 13.5 px (between the 15 px and
  30 px plant rates, so near 14-69%).
- §6: "The test met its pass marks, but the upper end ... exceeds its 20% limit." Say whether the 20% limit was a
  pass mark or a reporting target, so the reader knows if the test passed.

### W11 MINOR: References and form

- Cheng et al. 2026 (arXiv:2609.34781) is cited from its abstract only (ledger "abstracts only"); either read it or
  soften "found that all 15 models".
- Jenny and Hurni (2011) is cited second-hand via Jongepier; Liu and Yang (2026) review aerial and satellite images,
  not maps; say so where quoted in §1.
- Survey of India page images are still marked "[CHECK]" in the ledger (rows 24, 306); close before submission.
- Figure 1 file is `figure5.png`; renumber.

## 4 Recommendation signal

**Major revision.** The fit with CaGIS is good, the problem is real, and the measurement design (abstain, plant,
test blind with rules first, grade every number) is original for map-series georeferencing and worth publishing. The
paper is also unusually honest about its failures. But the reframe promises a measured machine, and the main
measurements still describe something else: the ~200 m ground figures test the operator's or an earlier placement
(W1), and the router's catch rate is scored against the operator whom the paper cannot show is right (W2). The
statistical bounds need clustering and a plain statement of what plants cover (W3), and the two-correction choice
conflicts with the paper's own first-edition data (W4). None needs new methods; W1 and W2 need about one or two hours
of blind clicks on the frozen output and the 14 disputed sheets, and the rest is rewording, reconciliation of counts
and a deposit. With those done, I would expect the paper to go out to referees with a fair chance.
