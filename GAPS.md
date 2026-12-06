# Known gaps: read before using any result here

> **Status, Dec 6, 2026: under revision.** Two independent reviews of [PAPER.md](PAPER.md) and the analyses behind it found problems serious enough that its headline claims should **not** be cited or acted on yet. One was a behavioral-science postdoc role run on Claude ("major revision"). The other was a journal-reviewer role run on Gemini ("reject"). The data, the format and the loader are fine to use. The conclusions are not settled.

Each gap below gives where it shows, what is wrong, and the fix planned. Most were found by both reviewers independently.

## Claims that do not hold as written

1. **"Intention strength does not predict action."**
   - In Leichter Leben the target *is* the strength rating, so stronger intentions are harder to "carry out" by construction.
   - Without it, two datasets are left: no evidence either way, not evidence of no effect.
   - The core literature (Sheeran 2002; Sheeran & Webb 2016; Rhodes & de Bruijn 2013) is not cited.
   - *Fix:* drop Leichter Leben from the strength questions; call the result inconclusive; cite the literature.
   - **Status (Dec 6):** confirmed from the adapter (target and strength are the same number). Wording changed to "inconclusive" in PAPER.md, FOUNDATION.md and figure 4. Still open: Leichter Leben is still in the pooled strength numbers in SYNTHESIS.md, and the three papers are not yet cited.
2. **"Setting a goal alone does little" (college goals).**
   - Two experiments were pooled. Task goals (complete N practice exams) raised the work done; only performance goals had no effect.
   - *Fix:* report the two experiments separately.
   - **Status (Dec 6):** confirmed and fixed in PAPER.md and FOUNDATION.md. From the data: task goals +0.48 practice exams (0.07 to 0.87) and +0.7 course points (-0.2 to 1.7); performance goals -0.2 course points (-1.2 to 0.7). Still open: T6 and the dataset page still give the pooled number.
3. **"Prompt to come back after a miss" (StepUp, +27%).**
   - That arm was a small cash bonus, not a prompt.
   - Our re-analysis ranks it about 23rd of 53, and the paper's authors warn that top arms in a megastudy are overestimated.
   - *Fix:* relabel it as an incentive, and report it as one noisy estimate.
   - **Status (Dec 6):** fixed in PAPER.md and ENGAGEMENT.md. The come-back message in the product notes is now marked as a design judgment, not a finding.
4. **"What does not hold up: wanting."**
   - Webb & Sheeran 2006 (intention change d = 0.66, behavior change d = 0.36) shows that intentions *do* matter causally.
   - *Fix:* reframe it as "intentions matter, but leave a gap".
   - **Status (Dec 6):** fixed in PAPER.md and FOUNDATION.md.
5. **"About half of intenders fail" was dropped as untraceable.**
   - It is traceable: Sheeran 2002 (47%), Rhodes & de Bruijn 2013 (46%).
   - *Fix:* restore it with the sources.
   - **Status (Dec 6):** restored with Rhodes & de Bruijn 2013 (46%; checked against the abstract as returned by search). Sheeran 2002 (47%) is cited as reported; the paper could not be opened from the review machine.

## Measurement

6. **Dropout inflates the stability numbers.**
   - People who stop count as answering nothing later. That inflates "early predicts later" (report rate rho 0.71, week-1 AUROC 0.91), which is partly tautological.
   - "Never again after 3+ misses" mostly reflects how close a run is to the end of a person's data. It is descriptive, not a finding about lapses, and not a reason to act at a given miss.
   - *Fix:* compute everything up to each person's last activity; model dropout separately (survival analysis); for runs of misses, condition on the follow-up time left.
7. **"Intention" mixes different things.**
   - Self-set daily goals, course deadlines set by others, and books shelved on Goodreads are pooled (I² 99%).
   - The past-rate predictor may use outcomes not yet known at prediction time.
   - *Fix:* pool only self-set, dated intentions; compute the past rate only from intentions already resolved.

## Methods

8. **Not pre-specified; no sensitivity analyses.**
   - The 14 synthesis questions were chosen after seeing the data.
   - There is no locked test set, and no leave-one-dataset-out or leave-one-domain-out results.
   - 22 of 49 datasets were not rebuilt on the checking machine.
   - *Fix:* register the questions and grading rules; rebuild all 49; add sensitivity analyses.
9. **The within-person trial estimator (T6) is non-standard.**
   - It ignores randomization probabilities and availability.
   - StayWell's outcome goes missing when people drop out.
   - StePH's 7-day windows overlap.
   - *Fix:* use the weighted, centered least-squares estimator (Boruvka et al. 2018), with standard errors robust to clustering by person.
10. **The StepUp re-analysis is not Milkman et al.'s model.**
    - It lacks their fixed effects and their 52-week baseline.
    - Its multiple-comparison correction treats 53 arms that share one control as independent.
    - 19 of the "23 surviving" effects come from this one trial.
    - *Fix:* replicate their specification first; report results with and without StepUp.

## Scope and framing

11. **Claims about AI coaching and the workplace go past the data.**
    - None of the 49 datasets is from a workplace.
    - The paper's own review finds no trial where a language-model coach beats a structured app.
    - Jones, Woods & Guillaume 2016 left out manager and peer coaching, and found that feedback from several sources *lowered* effects.
    - *Fix:* keep conclusions to the populations and designs tested; move product design principles out of the paper.
    - **Status (Dec 6):** design principles and the leadership section removed from PAPER.md; they remain in FOUNDATION.md and ENGAGEMENT.md as product notes. The Jones, Woods & Guillaume caveats are not yet added.
12. **The literature review was not systematic.**
    - It was a one-day search, with many sources checked only through search snippets.
    - The figures mix outcomes that cannot be compared, and the captions of figures 4 and 5 are swapped.
    - *Fix:* either a planned, registered review, or drop the review and publish the benchmark alone.
    - **Status (Dec 6):** the captions matched their images; the file names were out of order (fig5 shown as Figure 4). Files renamed so numbers match. The rest is open.

## What is not affected

- The data, the one-schema format, the adapters, the loader and the person-wise splits.
- The reliability cards (CARDS.md), read with gap 6 in mind.
- Results that are counts or descriptions, not claims of cause.

## Plan

1. A dataset paper on the benchmark itself (Scientific Data or Behavior Research Methods).
2. A focused empirical paper on carrying out intentions and keeping up check-ins, after gaps 6 to 10 are fixed.
3. A literature review only as a planned, registered review.
