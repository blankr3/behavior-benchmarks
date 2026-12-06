# Known gaps: read before using any result here

> **Status, Dec 6, 2026: under revision.** Gaps 1 to 5, 7 and 11 are fixed; 6, 8, 9 and 10 are fixed in the main and have a named remainder (see the status line under each); 12 stands. Two independent reviews of [PAPER.md](../paper/PAPER.md) and the analyses behind it found problems serious enough that its headline claims should **not** be cited or acted on yet. One was a behavioral-science postdoc role run on Claude ("major revision"). The other was a journal-reviewer role run on Gemini ("reject"). The data, the format and the loader are fine to use. The conclusions are not settled.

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
   - **Status (Dec 6):** fixed in PAPER.md and ENGAGEMENT.md: called a cash bonus and one estimate that is likely too high. Note that "ranks about 23rd in our re-analysis" was our error, not evidence against the arm: our re-analysis does not reproduce the authors' coefficients (gap 10), and in theirs it is the top arm.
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
   - **Status (Dec 6):** fixed for stability and runs of misses; survival model not done. `scripts/revision.py` ([REVISION.md](../results/REVISION.md)) redoes the analyses on the 48 rebuilt datasets, only among people still active after day 28. Answer-rate stability: rho 0.61 (0.55 to 0.67) across 13 datasets in 7 domains, against 0.71 with dropouts counted as silent. Week-1 rate telling who answers under half later, among stayers: AUROC 0.86 (5 datasets), against 0.91. Both still grade A and hold with any dataset or domain left out. "Never again after three misses", with 14+ more asks to come: 0 to 2% in six studies, 41 to 77% in seven; reported as dependent on setting. The uncorrected rows stay in SYNTHESIS.md, marked, and are capped at grade B. Still open: dropout as a survival curve (specified in PROTOCOL.md); a first, exploratory version (Weibull shape of the time to going silent, 5 datasets) is in [PHYSICS.md](../exploratory/PHYSICS.md), section 3.
7. **"Intention" mixes different things.**
   - Self-set daily goals, course deadlines set by others, and books shelved on Goodreads are pooled (I² 99%).
   - The past-rate predictor may use outcomes not yet known at prediction time.
   - *Fix:* pool only self-set, dated intentions; compute the past rate only from intentions already resolved.
   - **Status (Dec 6):** fixed. On self-set day or week intentions only, with the past rate taken from resolved intentions: AUROC 0.76 (0.66 to 0.83) across 8 datasets in 3 domains, grade A; within a person there is no day-level signal. The mixed rows stay in SYNTHESIS.md, marked, capped at grade B.

## Methods

8. **Not pre-specified; no sensitivity analyses.**
   - The 14 synthesis questions were chosen after seeing the data.
   - There is no locked test set, and no leave-one-dataset-out or leave-one-domain-out results.
   - 22 of 49 datasets were not rebuilt on the checking machine.
   - *Fix:* register the questions and grading rules; rebuild all 49; add sensitivity analyses.
   - **Status (Dec 6):** mostly fixed. 48 of 49 datasets rebuilt. Not rebuilt: StudentLife, whose only full copy is on the Internet Archive, a host the review machine could not reach (the Zenodo copy in R format lacks the deadlines and grades). Leave-one-dataset-out and leave-one-domain-out are in SYNTHESIS.md for every pooled question. [PROTOCOL.md](PROTOCOL.md) fixes questions, measures and grading for the next run; it cannot make these results pre-specified and is not yet lodged with a third party. Still open: `tasks.py`, `cards.py`, `validity.py` and `cross.py` were not rerun (they would drop the 5 missing datasets), and the test split is still unused.
9. **The within-person trial estimator (T6) is non-standard.**
   - It ignores randomization probabilities and availability.
   - StayWell's outcome goes missing when people drop out.
   - StePH's 7-day windows overlap.
   - *Fix:* use the weighted, centered least-squares estimator (Boruvka et al. 2018), with standard errors robust to clustering by person.
   - **Status (Dec 6):** fixed, except StayWell's missing outcomes. All within-person trials in `scripts/t6.py` use that estimator, with randomization probabilities, person-clustered errors, and only decision points that were actually randomized. Check: HeartSteps gives +0.15 log steps (-0.00 to 0.30) against the published 0.13. This changed one result: the evening planning prompt goes from +3.7 points to +1.4 (-0.7 to 3.6) once the non-randomized day and the days with unknown probabilities are left out. StePH keeps overlapping windows, which the clustered errors allow for. Still open: StayWell's outcome is missing when people stop answering.
10. **The StepUp re-analysis is not Milkman et al.'s model.**
    - It lacks their fixed effects and their 52-week baseline.
    - Its multiple-comparison correction treats 53 arms that share one control as independent.
    - 19 of the "23 surviving" effects come from this one trial.
    - *Fix:* replicate their specification first; report results with and without StepUp.
    - **Status (Dec 6):** attempted; replication failed, so the authors' numbers are used. `scripts/stepup_replication.py` computes each person's change from the 52-week baseline with cohort fixed effects from the raw file. It does not reproduce the authors' coefficients (correlation 0.52; their top arm ranks 14th in ours). Their own coefficient table ships in their archive (24 of 53 arms at p < .05, as in the paper), and T6.md, SYNTHESIS.md and Figure 6 now report those, with ours kept beside them in `stepup_replication.json`. Results are given with and without StepUp: 18 comparisons survive correction, 3 of them outside StepUp. Still open: why ours differs.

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
