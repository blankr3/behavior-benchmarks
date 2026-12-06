# Across datasets: what holds, and how far

> **⚠ Under revision (Dec 6, 2026).** Two independent reviews found serious problems in the claims and methods here. Read [GAPS.md](GAPS.md) before citing or acting on any result.

Each dataset gives one estimate per question; here they are pooled, with how much the datasets disagree. Read the **prediction interval**: it is where a new dataset, from a domain not in the pool, would be expected to land. A pooled interval that leaves out "no effect" says the average is real; a prediction interval that leaves it out says the result should hold in the next dataset too. Method and code: `scripts/synthesis.py`.

Grade: **A** = 5+ datasets from 3+ domains, and both intervals leave out "no effect". **B** = 3+ datasets and the pooled interval leaves it out, but a new dataset could show nothing. **C** = too few datasets, or the pooled interval includes "no effect".

| Grade | Question | Datasets (domains) | Pooled (95%) | Range | Disagreement (I2) | A new dataset (95% prediction) |
|---|---|---|---|---|---|---|
| A | How strongly does week-1 answering go with answering in weeks 2-4, across people? (Spearman rho) | 15 (8) | **0.614** (0.53 to 0.686) | 0.097 to 0.821 | 87% | 0.292 to 0.811 |
| A | Report rate in days 0-13 vs days 14-27 (Spearman rho across people) | 14 (7) | **0.707** (0.635 to 0.767) | 0.529 to 0.887 | 84% | 0.428 to 0.863 |
| A | Does the week-1 answer rate tell who will answer under half in weeks 2-4? (AUROC, no training; datasets with 10+ people in each class) | 10 (6) | **0.907** (0.865 to 0.937) | 0.737 to 0.97 | 73% | 0.772 to 0.966 |
| A | Enactment rate in days 0-13 vs days 14-27 (Spearman rho across people) | 8 (3) | **0.585** (0.433 to 0.705) | 0.469 to 0.751 | 79% | 0.137 to 0.834 |
| A | Early return-after-a-miss vs later enactment rate (Spearman rho across people) | 8 (3) | **0.427** (0.276 to 0.558) | 0.065 to 0.755 | 51% | 0.089 to 0.677 |
| B | Does a model trained only on other datasets do the same? (AUROC, logistic regression, none of the test dataset seen) | 14 (5) | **0.673** (0.582 to 0.753) | 0.299 to 0.872 | 99% | 0.344 to 0.89 |
| B | Does a person's own past rate of carrying out intentions tell which intention will be carried out next? (AUROC) | 13 (4) | **0.72** (0.655 to 0.777) | 0.577 to 0.854 | 99% | 0.457 to 0.887 |
| B | Early report rate vs still active later (Spearman rho across people) | 9 (6) | **0.429** (0.203 to 0.611) | 0.048 to 0.691 | 97% | -0.321 to 0.848 |
| B | Early report rate vs later enactment rate (Spearman rho across people) | 7 (2) | **0.24** (0.073 to 0.394) | -0.019 to 0.464 | 56% | -0.123 to 0.547 |
| C | StepUp megastudy: the average program arm vs placebo (gym visits per week, change from the 8 weeks before) | 53 (1) | **0.111** (0.094 to 0.128) | 0.0 to 0.269 | 34% | 0.038 to 0.184 |
| C | Does return-after-a-miss add anything beyond the enactment rate? (partial rho with later enactment) | 8 (3) | **0.082** (-0.012 to 0.176) | -0.079 to 0.523 | 0% | -0.016 to 0.179 |
| C | Does rated intention strength alone tell which intention will be carried out? (AUROC) | 3 (2) | **0.529** (0.236 to 0.803) | 0.383 to 0.612 | 98% | 0.001 to 1.0 |
| C | Early rated intention strength vs later enactment rate (Spearman rho across people) | 3 (2) | **-0.006** (-0.706 to 0.7) | -0.479 to 0.153 | 78% | -0.999 to 0.999 |
| C | Do people who rate their intentions stronger carry out more of them? (rho across people) | 3 (2) | **0.071** (-0.791 to 0.839) | -0.465 to 0.328 | 91% | -1.0 to 1.0 |

"No effect" is 0.5 for AUROC and 0 for rho. Notes:

- Does a person's own past rate of carrying out intentions tell which intention will be carried out next: Mostly a between-person signal: who follows through, not which day. "Intention" covers self-set daily goals, course deadlines and books shelved to read.
- Does a model trained only on other datasets do the same: The model leans on the past-rate feature, which means the same thing everywhere. This shows the feature transfers, not that anything richer does.
- Does the week-1 answer rate tell who will answer under half in weeks 2-4: 4 of 14 datasets have fewer than 10 people in one class and are left out. Partly mechanical: someone who stopped in week 1 is already quiet.
- Report rate in days 0-13 vs days 14-27: People who stop entirely count as answering nothing later, so part of this is dropout, not a steady habit of answering.
- Early report rate vs later enactment rate: People who stop entirely count as answering nothing later, so part of this is dropout, not a steady habit of answering.
- Early return-after-a-miss vs later enactment rate: It predicts, but not beyond the plain enactment rate: see the partial rho below.
- StepUp megastudy: the average program arm vs placebo: One trial, many arms: this is the spread across interventions in one population, not across datasets.

## Shown as spread, not pooled

These have no interval per dataset yet, so only the middle and the range are given.

| What | Datasets | Median | Range | Note |
|---|---|---|---|---|
| Reliability of report rate (odd vs even days, stepped up) | 16 | 0.938 | 0.78 to 0.993 | 16 of 16 at 0.7 or more |
| Reliability of enactment rate (odd vs even days, stepped up) | 10 | 0.877 | 0.561 to 0.955 | 8 of 10 at 0.7 or more |
| Reliability of lapse recovery (odd vs even days, stepped up) | 10 | 0.869 | 0.455 to 0.996 | 9 of 10 at 0.7 or more |
| Reliability of reply latency (odd vs even days, stepped up) | 9 | 0.819 | 0.446 to 0.96 | 7 of 9 at 0.7 or more |
| Reliability of prompt burden (odd vs even days, stepped up) | 8 | 0.575 | 0.0 to 0.733 | 2 of 8 at 0.7 or more |
| Tomorrow's behavior: best simple forecast, error relative to "same as yesterday" | 21 | 0.911 | 0.776 to 1.443 | 19 of 21 beat it |
| Enactment: best model trained here minus model trained elsewhere (AUROC) | 14 | 0.065 | -0.012 to 0.38 | the cost of never having seen the dataset |
| Helper acts: bag of words trained here minus trained elsewhere (kappa) | 8 | 0.201 | 0.06 to 0.401 | |
| Share of intentions carried out | 14 | 0.602 | 0.055 to 0.91 | levels are not comparable: each dataset defines "carried out" its own way |

## Randomized moves: many comparisons

81 arm-vs-control comparisons in 11 trials. 32 have a 95% interval that leaves out 0; about 4 would by chance alone. Holding the share of false discoveries to 5% (Benjamini-Hochberg), **23** remain:

| Trial | Move | vs | Outcome | Effect (95%) |
|---|---|---|---|---|
| drink_less_mrt | standard | none | app opened in the hour after 8pm (0/1) | +0.097 (0.079 to 0.117) |
| drink_less_mrt | new | none | app opened in the hour after 8pm (0/1) | +0.085 (0.068 to 0.105) |
| gym_team | team of three | control | gym visits per week, 3 incentive weeks | +0.679 (0.212 to 1.179) |
| planning_studying | planning_prompt | none | used the vocabulary app the next day (0/1) | +0.037 (0.013 to 0.063) |
| stepup_gym | Rigidity Rewarded a | Placebo Control | gym visits per week, 4 program weeks minus the 8 weeks before | +0.269 (0.2 to 0.357) |
| stepup_gym | Choice of Gain- or Loss-Framed Micro-Incentives | Placebo Control | gym visits per week, 4 program weeks minus the 8 weeks before | +0.259 (0.171 to 0.354) |
| stepup_gym | Loss-Framed Micro-Incentives | Placebo Control | gym visits per week, 4 program weeks minus the 8 weeks before | +0.249 (0.148 to 0.345) |
| stepup_gym | Higher Incentives a | Placebo Control | gym visits per week, 4 program weeks minus the 8 weeks before | +0.22 (0.143 to 0.289) |
| stepup_gym | Higher Incentives b | Placebo Control | gym visits per week, 4 program weeks minus the 8 weeks before | +0.187 (0.122 to 0.255) |
| stepup_gym | Gain-Framed Micro-Incentives | Placebo Control | gym visits per week, 4 program weeks minus the 8 weeks before | +0.174 (0.059 to 0.282) |
| stepup_gym | Exercise Social Norms Shared (Low) | Placebo Control | gym visits per week, 4 program weeks minus the 8 weeks before | +0.165 (0.054 to 0.284) |
| stepup_gym | Planning Benefits Explained | Placebo Control | gym visits per week, 4 program weeks minus the 8 weeks before | +0.153 (0.037 to 0.272) |
| stepup_gym | Free Audiobook Provided, Temptation Bundling Explained | Placebo Control | gym visits per week, 4 program weeks minus the 8 weeks before | +0.15 (0.042 to 0.246) |
| stepup_gym | Exercise Encouraged with Typed Pledge | Placebo Control | gym visits per week, 4 program weeks minus the 8 weeks before | +0.15 (0.029 to 0.255) |
| stepup_gym | Fitness Questionnaire | Placebo Control | gym visits per week, 4 program weeks minus the 8 weeks before | +0.145 (0.041 to 0.248) |
| stepup_gym | Free Audiobook Provided | Placebo Control | gym visits per week, 4 program weeks minus the 8 weeks before | +0.135 (0.029 to 0.234) |
| stepup_gym | Reflecting on Workouts Encouraged | Placebo Control | gym visits per week, 4 program weeks minus the 8 weeks before | +0.126 (0.031 to 0.226) |
| stepup_gym | Exercise Commitment Contract Explained | Placebo Control | gym visits per week, 4 program weeks minus the 8 weeks before | +0.126 (0.031 to 0.226) |
| stepup_gym | Planning Workouts Rewarded | Placebo Control | gym visits per week, 4 program weeks minus the 8 weeks before | +0.123 (0.034 to 0.221) |
| stepup_gym | Rigidity Rewarded b | Placebo Control | gym visits per week, 4 program weeks minus the 8 weeks before | +0.121 (0.046 to 0.19) |
| stepup_gym | Planning, Reminders & Micro-Incentives to Exercise | Placebo Control | gym visits per week, 4 program weeks minus the 8 weeks before | +0.117 (0.07 to 0.166) |
| stepup_gym | Bonus for Returning after Missed Workouts b | Placebo Control | gym visits per week, 4 program weeks minus the 8 weeks before | +0.114 (0.044 to 0.209) |
| stepup_gym | Rigidity Rewarded c | Placebo Control | gym visits per week, 4 program weeks minus the 8 weeks before | +0.104 (0.031 to 0.183) |

The p-values come from the bootstrap intervals under a normal approximation, so treat the cut as approximate. StepUp arms share one control group, so they are not independent.
