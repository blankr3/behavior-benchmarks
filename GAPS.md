# Known gaps: read before using any result here

> **Status, Dec 6, 2026: under revision.** Gaps 1 to 5 and 11 are fixed in the text; 6 to 10 are partly fixed (see the status line under each); 12 stands. Two independent reviews of [PAPER.md](PAPER.md) and the analyses behind it found problems serious enough that its headline claims should **not** be cited or acted on yet. One was a behavioral-science postdoc role run on Claude ("major revision"). The other was a journal-reviewer role run on Gemini ("reject"). The data, the format and the loader are fine to use. The conclusions are not settled.

Each gap below gives where it shows, what is wrong, and the fix planned. Most were found by both reviewers independently.

## Claims that do not hold as written

1. **"Intention strength does not predict action."**
   - In Leichter Leben the target *is* the strength rating, so stronger intentions are harder to "carry out" by construction.
   - Without it, two datasets are left: no evidence either way, not evidence of no effect.
   - The core literature (Sheeran 2002; Sheeran & Webb 2016; Rhodes & de Bruijn 2013) is not cited.
   - *Fix:* drop Leichter Leben from the strength questions; call the result inconclusive; cite the literature.
   - **Status (Dec 6):** fixed. Confirmed from the adapter (target and strength are the same number). Leichter Leben is out of all three strength questions in SYNTHESIS.md; two datasets remain (rho 0.33 and 0.28 across people, both positive; pooled interval too wide to conclude). Called inconclusive everywhere. Sheeran 2002 and Sheeran & Webb 2016 are listed in FOUNDATION.md as not opened; Rhodes & de Bruijn 2013 is cited from its abstract.
2. **"Setting a goal alone does little" (college goals).**
   - Two experiments were pooled. Task goals (complete N practice exams) raised the work done; only performance goals had no effect.
   - *Fix:* report the two experiments separately.
   - **Status (Dec 6):** fixed in PAPER.md, FOUNDATION.md, T6.md and the dataset page. Task goals: +0.47 practice exams (0.12 to 0.87) and +0.06 grade points (-0.03 to 0.15). Performance goals: -0.02 grade points (-0.11 to 0.06).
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
   - **Status (Dec 6):** partly fixed. `scripts/revision.py` and [REVISION.md](REVISION.md) redo stability only among people still active after day 28, report dropout on its own, and condition runs of misses on 14+ more asks. On the datasets that could be rebuilt: the early-to-later answer-rate link falls from 0.81 to 0.64 in LifeSnaps and holds in two studies without dropout; "never again after three misses" falls from 64% and 75% to 57% and 55%. The affected rows in SYNTHESIS.md are marked and no longer graded A. Still open: only 3 or 4 of the 27 rebuilt datasets have what each question needs; the other 22 could not be rebuilt; no survival model yet (specified in PROTOCOL.md).
7. **"Intention" mixes different things.**
   - Self-set daily goals, course deadlines set by others, and books shelved on Goodreads are pooled (I² 99%).
   - The past-rate predictor may use outcomes not yet known at prediction time.
   - *Fix:* pool only self-set, dated intentions; compute the past rate only from intentions already resolved.
   - **Status (Dec 6):** partly fixed. REVISION.md, section 4, does this for the three rebuilt datasets that qualify: AUROC 0.72, 0.72 and 0.93 across people, and no day-level signal within a person. The pooled mixed rows in SYNTHESIS.md are marked and no longer graded A. Still open: the remaining intention datasets could not be rebuilt.

## Methods

8. **Not pre-specified; no sensitivity analyses.**
   - The 14 synthesis questions were chosen after seeing the data.
   - There is no locked test set, and no leave-one-dataset-out or leave-one-domain-out results.
   - 22 of 49 datasets were not rebuilt on the checking machine.
   - *Fix:* register the questions and grading rules; rebuild all 49; add sensitivity analyses.
   - **Status (Dec 6):** partly fixed. [PROTOCOL.md](PROTOCOL.md) fixes the questions, measures and grading rule for the next run (it cannot make the existing results pre-specified, and it is not yet lodged with a third party). SYNTHESIS.md now has leave-one-dataset-out and leave-one-domain-out for every pooled question; the graded results hold under both. Still open: the 22 datasets could not be rebuilt, because the review machine's network settings refuse their hosts; the test split is still unused.
9. **The within-person trial estimator (T6) is non-standard.**
   - It ignores randomization probabilities and availability.
   - StayWell's outcome goes missing when people drop out.
   - StePH's 7-day windows overlap.
   - *Fix:* use the weighted, centered least-squares estimator (Boruvka et al. 2018), with standard errors robust to clustering by person.
   - **Status (Dec 6):** fixed for the trials that could be rebuilt. `scripts/t6.py` now uses that estimator, with randomization probabilities, available decision points only, and person-clustered errors. Check: HeartSteps gives +0.15 log steps (-0.00 to 0.30) against the published 0.13 (p = .06). The smoking coach is restricted to its two randomized sessions. StePH keeps overlapping 7-day windows, which the clustered errors allow for. Still open: StayWell, Drink Less, HabitWalk, planning and the procrastination diary keep the earlier estimator and are marked so in T6.md; StayWell's missing-outcome problem is untouched.
10. **The StepUp re-analysis is not Milkman et al.'s model.**
    - It lacks their fixed effects and their 52-week baseline.
    - Its multiple-comparison correction treats 53 arms that share one control as independent.
    - 19 of the "23 surviving" effects come from this one trial.
    - *Fix:* replicate their specification first; report results with and without StepUp.
    - **Status (Dec 6):** partly fixed. SYNTHESIS.md and the paper now report with and without StepUp (4 of 31 survive without it) and say that the 53 arms share a control and are not independent findings. Not done: replicating the authors' specification, because the data could not be rebuilt on the review machine. PROTOCOL.md requires it.

## Scope and framing

11. **Claims about AI coaching and the workplace go past the data.**
    - None of the 49 datasets is from a workplace.
    - The paper's own review finds no trial where a language-model coach beats a structured app.
    - Jones, Woods & Guillaume 2016 left out manager and peer coaching, and found that feedback from several sources *lowered* effects.
    - *Fix:* keep conclusions to the populations and designs tested; move product design principles out of the paper.
    - **Status (Dec 6):** fixed in the paper. Design principles and the leadership section are out of PAPER.md (kept in FOUNDATION.md and ENGAGEMENT.md as product notes); section 4.1 and the conclusion are rewritten to stay within the populations tested; the Jones, Woods & Guillaume caveats are added (from the abstract as returned by search).
12. **The literature review was not systematic.**
    - It was a one-day search, with many sources checked only through search snippets.
    - The figures mix outcomes that cannot be compared, and the captions of figures 4 and 5 are swapped.
    - *Fix:* either a planned, registered review, or drop the review and publish the benchmark alone.
    - **Status (Dec 6):** figure files renamed to match their numbers (the captions were not swapped). Figure 6 shows literature, our trials and the megastudy in separate panels. Not fixed: the review is still a one-day, unregistered search, and the paper says so.

## What is not affected

- The data, the one-schema format, the adapters, the loader and the person-wise splits.
- The reliability cards (CARDS.md), read with gap 6 in mind.
- Results that are counts or descriptions, not claims of cause.

## Plan

1. A dataset paper on the benchmark itself (Scientific Data or Behavior Research Methods).
2. A focused empirical paper on carrying out intentions and keeping up check-ins, after gaps 6 to 10 are fixed.
3. A literature review only as a planned, registered review.
