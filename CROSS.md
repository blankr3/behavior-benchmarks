# Cross-domain analytics

Built from `data/*/events.jsonl` only (`scripts/cross.py`). 95% intervals: bootstrap over people or conversations.

![Cross-domain chart](cross.png)

Hover details: [cross.svg](cross.svg) (desktop browser).

## 1. Answering when asked

| Dataset | Domain | Asked by | Counted as answered | People | Answered | Week 4 ÷ week 1 | Answering as a trait (split-half) | Week 1 predicts weeks 2–4 (rho, 95%) | Weeks 2–4 if week 1 under half / half or more |
|---|---|---|---|---|---|---|---|---|---|
| heartsteps | physical activity | app | until the next prompt | 37 | 52% (45–57) | 0.858 | 0.935 (37 people) | 0.626 (0.343 to 0.814), 37 people | 32% (12 people) / 57% |
| lifesnaps | physical activity | app | the same day | 71 | 47% (39–57) | 1.041 | 0.99 (71 people) | 0.707 (0.555 to 0.832), 71 people | 25% (34 people) / 84% |
| uic | health coaching | person | 24 hours | 26 | 59% (54–64) | 0.792 | 0.78 (26 people) | 0.097 (-0.307 to 0.578), 26 people | 62% (1 people) / 58% |

## 2. What helpers do

| Source | Domain | Coded by | Conversations | question | reflection | advice_or_information | affirmation | other |
|---|---|---|---|---|---|---|---|---|
| annomi, high-quality MI | counselling | experts | 110 | 28% | 28% | 11% | 0% | 33% |
| annomi, low-quality MI | counselling | experts | 23 | 32% | 7% | 33% | 0% | 28% |
| esconv | emotional support | crowd | 1300 | 21% | 14% | 23% | 15% | 28% |
| uic | health coaching | model | 26 | 32% | 0% | 52% | 7% | 9% |

## 3. Does listening go with a better outcome?

| Dataset | Outcome | Conversations | Questions + reflections vs outcome (rho, 95%) | Advice or information vs outcome |
|---|---|---|---|---|
| annomi | high-quality MI (1) vs low (0) | 133 | 0.491 (0.347 to 0.614) | -0.552 (-0.653 to -0.432) |
| esconv | drop in distress, 1-5 scale | 1150 | 0.03 (-0.031 to 0.089) | -0.025 (-0.079 to 0.029) |

## Read with care

- "Answered" means different things: a thumbs up or down before the next prompt (HeartSteps), a reply within 24 hours (UIC), any check-in that day (LifeSnaps). Compare shapes over time more than levels.
- Helper acts come from experts (AnnoMI), the helpers themselves (ESConv) and a model (UIC). The map from each dataset's codes to the five shared acts is `CROSSWALK` in `scripts/common.py`. AnnoMI has no affirmation code: its affirmations sit in "other".
- LifeSnaps ran its daily surveys in two rounds with a pause of about three months; only days when the survey was running count as asks.
- AnnoMI is staged demonstrations, chosen to contrast good and poor practice; ESConv is observational. Neither shows cause.
