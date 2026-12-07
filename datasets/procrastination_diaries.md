# procrastination_diaries

Learning diaries of university students (4 studies): beliefs, procrastination, study time and goal achievement, with a logged daily practice-question goal and randomized prompts in one study

| | |
|---|---|
| Domain | study |
| Design | daily / weekly learning diaries (observational); Study 3 adds a between-person control group and daily micro-randomized prompts |
| Size | 789 units (people or conversations), 254,007 events |
| Source | https://osf.io/wg9km/ |
| License | none stated (commercial_ok: `unknown`) |
| Access | open download (OSF) |
| In this repo | no (license or size): `python3 -I scripts/build.py procrastination_diaries` fetches and builds it |
| Cite | Theobald M, Bäulke L, Bellhäuser H, Breitwieser J, Mattes B, Brod G, Daumiller M, Dresel M, Liborius P, Nückles M. A multi-study examination of intra-individual feedback loops between competence and value beliefs, procrastination, and goal achievement. Contemporary Educational Psychology 74, 102208 (2023). Data: OSF https://osf.io/wg9km/. Study 3 design: Breitwieser J, Neubauer AB, Schmiedek F, Brod G. Self-regulation prompts promote the achievement of learning goals - but only briefly. Learning and Instruction 80, 101560 (2022). |

## In the standard format

| Kind | Events |
|---|---|
| intention | 12,606 |
| prompt | 10,566 |
| report | 73,966 |
| behavior | 66,876 |
| measure | 89,993 |

Each unit is observed for a median of 39.5 days. Asks answered: 78%. Asks reconstructed from the protocol, not logged: 10%. Intentions with a rated strength: 0%. Prompt rows where a prompt was sent: 33%.

**report: asked by, counted as answered within**

- `app, learning diary before studying (same day)`: 35,102
- `app, learning diary after studying (same day)`: 35,102
- `app, weekly learning diary`: 3,762

**measure: construct**

- `self_efficacy`: 30,197
- `task_value`: 30,191
- `procrastination`: 29,605

**behavior: name, unit, source, window**

- `study.time, minutes, self, day`: 17,766
- `study.goal_achievement_self, rating 1-6, self, day`: 14,567
- `study.practice_questions, questions, log, day`: 10,500
- `study.goal_achievement_self, rating 1-5, self, day`: 9,974
- `study.time, minutes, log, day`: 9,627
- `study.time, minutes, self, week`: 2,339
- `(other)`: 2,103

**intention: behavior, horizon, set by**

- `study.practice_questions, day, self`: 10,503
- `study.goal_achievement_self, week, self`: 2,103

**prompt: probability of prompting**

- `0.5`: 7,048
- `0.0`: 3,518

**prompt: arm**

- `none`: 7,044
- `self-regulation prompt`: 3,522

## What a reader must know

Four of the paper's five studies are shared (Study 1 is not on OSF). Units s<k>:<id>. The files are the complete grids (every person x day or week, missing entries as NA) before the paper's exclusions; no rows are excluded here. Study 2 (s2, 105 people in the file, 154 days, technical university): diary before studying (competence and value beliefs) and after (study time in hours -> minutes, procrastination "Today, I have postponed unpleasant tasks" 1-6, goal achievement = mean of "satisfied with my study-related achievements" and "achieved my study-related goals for today", 1-6). Study 3 (s3, 359 medical students preparing for the state exam on the AMBOSS platform, 40 days; rows exist only for days with a pre-learning diary): before studying people set a goal in practice questions (goal_qs) -> intention study.practice_questions, horizon day, target = goal_qs, set_by self (goal 0 = no study planned and 999 = missing: no intention); the platform log gives questions answered (qs_achieved) -> behavior study.practice_questions, and time on the platform (minutes) -> study.time. The logged behavior rows sit at the pre-learning diary time (same day as the goal). Enacted = answered >= goal, as the paper's objective goal achievement. The experimental group (240) got a self-regulation prompt on a random half of days (prompt 1/0, p_prompt 0.5; the paper calls it a daily self-regulation prompt before studying); the control group (119) never did (prompted False, p_prompt 0, arm_policy control). Self-rated goal achievement in s3 = mean of "Today, I studied as much as intended" and "I am satisfied with today's study day" (1-5). Study 4 (s4, 198 forestry students, 19 weekly diaries): each week people rated last week (beliefs, study hours -> minutes, placed on the week it describes; week 1's, about the week before the study, is left out; 4 procrastination items 1-5) and set up to three goals for next week; the next diary rates each goal ("I have achieved my first/second/third goal", 1-5). Intention rows: one per week in which goals were later rated, at the start of the planned week, behavior study.goal_achievement_self, horizon week, target 4 (agree, on 1-5: our threshold, the paper uses the rating as continuous); the behavior row (mean rating of that week's goals) sits at the start of the week it rates, window week. Study 5 (s5, 127 people, 36 days): as Study 2, time in minutes, goal achievement "satisfied with my study-related achievements" 1-6; studyday 0 = did not study. Goal achievement ratings in s2, s3 and s5 are behavior study.goal_achievement_self with no intention row (the goals set in the morning are not in the data). Reports: s2, s3, s5 two asks a day (before / after studying), answered = the part has data; s4 one ask a week, answered = entry. In s3 the pre-learning diary exists on every row, so missing days are inferred asks over days 1-40; latency unknown everywhere. Measures: self_efficacy (competence beliefs; s3 = mean of 4 items with the first reversed, as in the authors' script), task_value (value beliefs), procrastination. t: s3 = days since midnight of day 1 with the diary clock time; s2/s5 = day index; s4 = 7 x (week - 1). Sanity: s3 days with a goal > 0 met per log 64.8%.

## What it shows

- **Will an intention be carried out? (T1)** 12,541 intentions of 538 people, 60% carried out. AUROC: the person's own past rate 0.766 (0.749 to 0.783); best model here (gradient boosting) 0.798; a model trained only on the other datasets 0.759 (0.742 to 0.774).
- **Will this person go quiet? (T2)** 571 people, 5% answer under half in weeks 2-4. Week-1 answer rate alone: AUROC 0.962 (0.93 to 0.984).
- **Tomorrow's behavior (T5)** 24,655 person-days, 565 people. Error relative to "same as yesterday" (1.0): 7-day mean 0.964, ridge on lags 0.977.
- **Answering when asked** (app; answered = learning diary before studying (same day)): 86% (84 to 88%) of 66,378 asks, 789 people. Week 4 is 0.987 of week 1. Week 1 vs weeks 2-4 across people: rho 0.582 (0.515 to 0.639).
- **How reliable each metric is here** (share of between-person differences that is signal; 0.7 to compare groups, 0.9 to act on one person): report rate 0.861 (772 people, first vs second two weeks 0.621); enactment rate 0.925 (458 people, first vs second two weeks 0.751); lapse recovery 0.889 (371 people, first vs second two weeks 0.657); prompt burden 0.0 (226 people, first vs second two weeks -0.141).
- **Do the first two weeks predict the next two?** report rate → report rate: rho 0.621 (0.561 to 0.679), 565 people; report rate → enactment rate: rho 0.321 (0.228 to 0.428), 327 people; enactment rate → enactment rate: rho 0.751 (0.699 to 0.799), 327 people; return after a miss → enactment rate: rho 0.521 (0.405 to 0.607), 238 people; report rate → still active: rho 0.261 (0.162 to 0.343), 568 people; enactment rate → still active: rho -0.001 (-0.019 to 0.017), 334 people; return after a miss → still active: rho -0.105 (-0.174 to -0.071), 245 people.
- **Randomized moves (T6)**: 1 comparisons, 0 with an interval that leaves out 0 (not adjusted for the number of comparisons). 
  - self-regulation prompt vs none, study time that day: -1.321 (-7.85 to 5.208)

Intervals are 95%, by resampling people. Definitions and all datasets side by side: [TASKS.md](../results/TASKS.md), [CARDS.md](CARDS.md), [CROSS.md](../results/CROSS.md), [VALIDITY.md](../results/VALIDITY.md).
