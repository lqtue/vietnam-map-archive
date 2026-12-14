# Reviewer 3: map user and human-in-the-loop researcher

Confidence 4 of 5.

## Summary

Two editions of a colonial map series are placed by machine, with one person for refused cases, and carefully tested. But a map user cannot tell which sheet to trust, the account of who read what is wrong in one important place, and much of the cited code is not on the public branch.

## Strengths

1. **Honest labels:** test or development, with failed ideas listed (§5, §10).
2. **A blind click design others can copy:** no outline or error shown, shifted imagery, repeats, unscorable sheets counted (§5, §12).
3. **A useful review-work lesson:** planted items were missed on yes-or-no pages, so values are now typed (§9).
4. **Refusals with a reason** give an archive a work list, and the catalogue errors are useful to the holder (§4, §8).

## Weaknesses

**1. CRITICAL. An AI model read values that the published placement stands on.**
Where: §3, "An operator (the author) later marked corners and printed values by hand on both editions"; §9; Use of AI; Supplement S6.
What is wrong: `docs/research/km-read-blind-325.md` says Claude read the kilometre values for 152 first-edition sheets, seeing the expected value and answering agree or disagree. Seventeen more sheets also used model reads. S6 says only "a model" and does not name the edition. "Read values from image crops during development" does not say that these reads hold public placements. The same placement is the "operator" baseline in the harm test and the "published frame" that every first-edition frame equals. Seeing the answer and saying yes or no is the style §9 calls unsafe.
Fix: Correct §3. In the main text, say that Claude read these values, on which edition, report the blind check (1 of 40, bound 11%), and say which comparisons have AI reads on both sides.

**2. CRITICAL. "Data and code" does not match what a reader can get.**
Where: Data and code; §1 (rules "committed to the repository before its data existed"); Use of AI ("Record").
What is wrong: In the local copy of the repository, `origin/tick-publish` stops on 11 December, 273 commits behind (web not queried). It holds 9 of 205 files under `work/placement/`. The river check, harm-test and pipeline-output records and `ARCHITECTURE.md` are not there. So `verify --all` and later rules cannot be reused. Ground points, said in §11 to be released, are not listed.
Fix: Push and archive with a DOI before submission, including points, answers, draws and model weights. Give the commit hash of each rule. Authors set commit dates, so lodge the next test's rule with an outside time stamp.

**3. MAJOR. What a user sees online is neither described nor warned.**
Where: §1 contribution 1; §8; §11; Data and code.
What is wrong: Contribution 1 says "Each sheet's record says how it was placed". §11 says VMA does not yet show this. The site holds 337 and 219 records; the runs place 311 and 188; the online first edition uses a different correction (480 m). Sheets known to be 0.7-2.5 km off carry no warning. The draft warning note covers only the six river-check sheets, not those the blind tests found. Its distances are untested estimates, and its method line is optional.
Fix: Table "online now" against "measured here". Publish a per-sheet status and warnings before submission. In each warning, name the source (river estimate or blind clicks), say it is rough, and say that no warning does not mean the sheet is good: the river check flagged 1 of 13 bad test sheets.

**4. MAJOR. The advice on use is too generous.**
Where: §11, "Use of the corrected maps".
What is wrong: A 200 m median does not support comparison "at the scale of fields". One point in ten on the second edition is over 1,061 m off; no first-edition tail is given. Risky sheets are not identified.
Fix: Drop "fields". Add a box by edition and group: median, share of points over 300 m, 600 m and 1 km. Say that large errors seen so far often fall on sheets printed as having no ground survey, and that this is a hypothesis. Say how to check a sheet against rivers or roads.

**5. MAJOR. The person's time reads lower than it is.**
Where: Table 6, §9, §13 ("under three hours").
What is wrong: The window is 1-13 December. The two fresh blind tests (179 points) were run on 14 December, so they are outside it. Earlier corner work, including the detector's training corners, is left out. Finishing the 67 refused sheets is not costed. Most minutes are inferred from gaps.
Fix: Extend the window, or say what is missing beside the total and in the conclusion. Separate training labels, running and refused sheets.

**6. MAJOR. The AI's part in judging is not separated from the author's.**
Where: §1 ("must not depend on our judgement"), §8, Use of AI, S6.
What is wrong: The AI wrote the pipeline and scoring code, ran the experiments and drafted the text. The guards in §1 ignore this. The visual support for the six river shifts is the AI's own look at overlays. It also proposed the 1:25,000 corners. "We" hides that there is one human author.
Fix: State who drafted each rule, who reviewed the scoring code, and what the author checked by hand, including numbers and references. Have a person judge the six overlays blind, mixed with good sheets.

**7. MAJOR. Another archive cannot tell what it needs to reuse the method.**
Where: §11 "Implications for archives"; §7 Transfer.
What is wrong: No entry conditions are given. Trained parts did not transfer, and cell rules need printed ticks, printed values or a second edition.
Fix: Add a table: step, what the series must have, labels needed to train, person time, and what to do if it is missing. Say which parts work with no training.

**8. MINOR. The supplement is out of step.** S7 says "not yet for the pipeline's output", against Table 1. S6 repeats the Clarke and frame paragraphs. References to §4 steps, §5.3 and §5.4 lead nowhere.

**9. MINOR. Typed against yes-or-no is stated too firmly** (§9). The pages showed different items, and the typed bound (12.7%) is close to the yes-or-no miss rate on ticks (14%). It is an observation only.

**10. MINOR. Hard going for map users.** "Twin", "harm", "router" and "worker" need a short glossary. Table 8 comes before Table 7. The abstract promises the person's misses but gives no figure.

## Recommendation

**Major revision.** Weaknesses 1 and 2 are cheap to fix.
