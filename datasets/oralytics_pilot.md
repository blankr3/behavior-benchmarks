# oralytics_pilot

Oralytics pilot: RL-chosen engagement prompts and sensor-measured toothbrushing

| | |
|---|---|
| Domain | oral health |
| Design | micro-randomized trial with an online RL policy (pilot, phase 1 of NCT05624489) |
| Size | 9 units (people or conversations), 2,470 events |
| Source | https://github.com/StatisticalReinforcementLearningLab/oralytics_pilot_data |
| License | GPL-3.0 (repository license; the data file is in the repository, no separate data license) (commercial_ok: `unknown`) |
| Access | open download (GitHub, pinned to commit 932e35500075) |
| In this repo | no (license or size): `python3 -I scripts/build.py oralytics_pilot` fetches and builds it |
| Cite | Nahum-Shani I, Greer ZM, Trella AL, Zhang KW, Carpenter SM, Ruenger D, Elashoff D, Murphy SA, Shetty V. Optimizing an adaptive digital oral health intervention for promoting oral self-care behaviors: Micro-randomized trial protocol. Contemporary Clinical Trials 139, 107464 (2024). Trella AL et al. Oralytics Reinforcement Learning Algorithm. arXiv:2406.13127 (2024). |

## In the standard format

| Kind | Events |
|---|---|
| opportunity | 707 |
| prompt | 707 |
| behavior | 1,056 |

Each unit is observed for a median of 37.3 days. Moments the person was available: 100%. Prompt rows where a prompt was sent: 40%.

**behavior: name, unit, source, window**

- `oral_health.brushing_quality, seconds (quality), sensor, brushing window after the decision point (morning)`: 358
- `oral_health.brushing_quality, seconds (quality, morning + evening), sensor, day`: 349
- `oral_health.brushing_quality, seconds (quality), sensor, brushing window after the decision point (evening)`: 349

**prompt: probability of prompting**

- `0.4819`: 6
- `0.4886`: 6
- `0.4823`: 4
- `0.4856`: 4
- `0.4905`: 4
- `0.485`: 3
- `(other)`: 680

## What a reader must know

Each row of the source is a decision point (user_decision_t 0..~88; 69-89 per person; one person misses one). Decision points are the person's own morning and evening brushing times (state_tod 0 = morning, 1 = evening); t = days since the date of the person's first decision point + clock time of decision_time / 24. prompt.prompted = action (engagement message sent), p_prompt = prob, the RL policy's probability of sending (0.20-0.76, clipped Thompson sampling; it depends on the state, so the centered estimator must use it per row). behavior oral_health.brushing_quality, window "brushing window after the decision point" = quality: brushing seconds (duration minus time brushed with too much pressure, per the reward-design paper), stated as truncated at 180, but 10 of 707 values are 184-283 (kept as given); 0 = no brushing recorded (278 of 707). before = quality at the person's previous decision point (the window before), None at the first and after a missing one. A daily row (window "day") sums both windows when both exist. Algorithm state is kept on the opportunity row: b_bar / a_bar (normalized 7-day exponential averages of brushing and of prompts), app_engage_prior_day (app opened the day before). No self-report is collected, so there are no report rows. License: the GitHub repository is GPL-3.0, a software license; it does not clearly grant data redistribution, so redistribute is False.

## What it shows

- **What does a prompt change? (T3)** oral_health.brushing_quality, brushing window after the decision point (evening); 697 randomized moments; unprompted level 91.836. Effect +14% (-32% to +130%); weeks 1-3 +100% (-4% to +376%); weeks 4-6 -35% (-65% to +22%).
- **Tomorrow's behavior (T5)** 312 person-days, 9 people. Error relative to "same as yesterday" (1.0): 7-day mean 0.962, ridge on lags 0.923.
- **How reliable each metric is here** (share of between-person differences that is signal; 0.7 to compare groups, 0.9 to act on one person): prompt burden 0.0 (9 people, first vs second two weeks -0.349).

Intervals are 95%, by resampling people. Definitions and all datasets side by side: [TASKS.md](../results/TASKS.md), [CARDS.md](CARDS.md), [CROSS.md](../results/CROSS.md), [VALIDITY.md](../results/VALIDITY.md).
