# Cross-domain analytics

Built from `data/*/events.jsonl` only (`scripts/cross.py`). 95% intervals: bootstrap over people or conversations.

![Cross-domain chart](cross.png)

Hover details: [cross.svg](cross.svg) (desktop browser).

## 1. Answering when asked

| Dataset | Domain | Asked by | Counted as answered | People | Answered | Week 4 ÷ week 1 | Answering as a trait (split-half) | Week 1 predicts weeks 2–4 (rho, 95%) | Weeks 2–4 if week 1 under half / half or more |
|---|---|---|---|---|---|---|---|---|---|
| college_goals | study | course | the survey window before the exam | 2825 | 88% (87 to 88) | None | None (0 people) | None, 0 people | - (0 people) / - |
| drink_less_mrt | alcohol reduction | app | 1 hour (app opened 8-9pm) | 349 | 13% (11 to 15) | 0.429 | 0.898 (61 people) | 0.479 (0.39 to 0.586), 279 people | 8% (232 people) / 29% |
| habitwalk | physical activity | app | the evening (daily diary) | 40 | 45% (36 to 55) | 0.616 | 0.992 (40 people) | None, 0 people | - (0 people) / - |
| heartsteps | physical activity | app | until the next prompt | 37 | 52% (46 to 58) | 0.858 | 0.935 (37 people) | 0.626 (0.34 to 0.827), 37 people | 32% (12 people) / 57% |
| leichter_leben | physical activity | app | the evening (21:00 push, reminder if unanswered) | 28 | 69% (60 to 78) | 1.025 | 0.968 (28 people) | 0.376 (-0.022 to 0.714), 28 people | 79% (4 people) / 79% |
| lifesnaps | physical activity | app | the same day | 71 | 47% (39 to 55) | 1.041 | 0.99 (71 people) | 0.707 (0.518 to 0.835), 71 people | 25% (34 people) / 84% |
| openesm | experience sampling (mixed) | app | prompt window | 5037 | 75% (74 to 76) | 0.972 | 0.855 (4733 people) | 0.745 (0.724 to 0.764), 2659 people | 28% (235 people) / 80% |
| planning_studying | study | app | the evening (intervention app after 6 pm) | 357 | 76% (74 to 78) | 0.925 | 0.898 (324 people) | 0.534 (0.448 to 0.617), 345 people | 35% (33 people) / 78% |
| pmdata | physical activity | app | the day | 16 | 75% (68 to 82) | 0.888 | 0.963 (16 people) | 0.594 (0.255 to 0.834), 16 people | - (0 people) / 88% |
| procrastination_diaries | study | app | learning diary before studying (same day) | 789 | 86% (84 to 88) | 0.987 | 0.853 (568 people) | 0.582 (0.515 to 0.639), 571 people | 32% (23 people) / 92% |
| procrastination_phone | procrastination | app | 50 minutes (ESM survey, reminder at 45) | 251 | 83% (81 to 85) | 0.944 | 0.94 (249 people) | 0.696 (0.613 to 0.771), 215 people | 56% (4 people) / 81% |
| sam_smoking | smoking cessation | bot | 2-5 days (session invitation) | 717 | 92% (91 to 93) | None | None (0 people) | None, 0 people | - (0 people) / - |
| smartpa | physical activity | app | until the next prompt | 52 | 68% (59 to 75) | None | 0.941 (52 people) | 0.821 (0.703 to 0.916), 52 people | 3% (7 people) / 74% |
| smoking_lapse_ema | smoking cessation | app | hourly EMA (next prompt an hour later) | 38 | 77% (74 to 80) | None | 0.83 (38 people) | 0.429 (0.101 to 0.684), 38 people | - (0 people) / 73% |
| staywell_mrt | mental health | bot | mood question 3 hours after the message (text reply) | 949 | 58% (56 to 60) | 0.823 | 0.956 (810 people) | 0.717 (0.678 to 0.757), 822 people | 10% (192 people) / 75% |
| steph_coach | physical activity | bot | the next day (session invitation) | 117 | 90% (88 to 93) | None | None (0 people) | None, 0 people | - (0 people) / - |
| stress_r01 | physical activity | app | the morning (on rising) | 79 | 66% (62 to 70) | 0.905 | 0.993 (79 people) | 0.566 (0.402 to 0.684), 77 people | 52% (3 people) / 78% |
| uic | health coaching | person | 24 hours | 26 | 59% (54 to 64) | 0.792 | 0.78 (26 people) | 0.097 (-0.378 to 0.508), 26 people | 62% (1 people) / 58% |
| wealth_ema | physical activity | app | the survey window (length not given) | 626 | 64% (62 to 65) | None | 0.905 (626 people) | 0.606 (0.484 to 0.704), 143 people | 44% (34 people) / 76% |

## 2. What helpers do

| Source | Domain | Coded by | Conversations | question | reflection | advice_or_information | affirmation | other |
|---|---|---|---|---|---|---|---|---|
| annomi, high-quality MI | counselling | experts | 110 | 28% | 28% | 11% | 0% | 33% |
| annomi, low-quality MI | counselling | experts | 23 | 32% | 7% | 33% | 0% | 28% |
| esconv | emotional support | crowd | 1300 | 21% | 14% | 23% | 15% | 28% |
| hlqc | counselling | experts | 10 | 21% | 22% | 19% | 3% | 35% |
| kmi | counselling | synthetic | 1000 | 36% | 45% | 1% | 10% | 8% |
| mi_welivita | counselling | experts | 2000 | 8% | 11% | 51% | 13% | 16% |
| mibot | smoking cessation | model | 106 | 27% | 34% | 2% | 0% | 36% |
| midas | counselling | experts | 74 | 48% | 22% | 0% | 0% | 30% |
| persuasion_for_good | charitable giving | experts | 300 | 17% | 0% | 37% | 4% | 42% |
| uic | health coaching | model | 26 | 32% | 0% | 52% | 7% | 9% |

## 3. Does listening go with a better outcome?

| Dataset | Outcome | Conversations | Questions + reflections vs outcome (rho, 95%) | Advice or information vs outcome |
|---|---|---|---|---|
| annomi | high-quality MI (1) vs low (0) | 133 | 0.491 (0.346 to 0.61) | -0.552 (-0.664 to -0.421) |
| esconv | drop in distress, 1-5 scale | 1150 | 0.03 (-0.031 to 0.094) | -0.025 (-0.088 to 0.033) |

## Read with care

- "Answered" means different things: a thumbs up or down before the next prompt (HeartSteps), a reply within 24 hours (UIC), any check-in that day (LifeSnaps). Compare shapes over time more than levels.
- Helper acts come from experts (AnnoMI), the helpers themselves (ESConv) and a model (UIC). The map from each dataset's codes to the five shared acts is `CROSSWALK` in `scripts/taxonomy.py` (adapters add their own). AnnoMI has no affirmation code: its affirmations sit in "other".
- LifeSnaps ran its daily surveys in two rounds with a pause of about three months; only days when the survey was running count as asks.
- AnnoMI is staged demonstrations, chosen to contrast good and poor practice; ESConv is observational. Neither shows cause.
- The AnnoMI listening result is partly circular: experts rate MI quality largely by reflections and absence of unasked advice. It shows the scheme is consistent, not that listening works.
- UIC's labels come from a model whose scheme has no reflection label, so its 0% reflection is guaranteed, not a finding (`CANNOT_CODE` in `taxonomy.py`).
