# Tasks

Grouped 5-fold cross-validation by person; 95% intervals by resampling people. Code: `scripts/tasks.py`. Design: [DESIGN.md](DESIGN.md).

## T1 Enactment: will today's self-set intention be carried out?

| Dataset | Intentions | People | Enacted | Baseline | AUROC (95%) | AUPRC | Brier |
|---|---|---|---|---|---|---|---|
| lifesnaps | 1439 | 53 | 0.769 | person's own past rate | 0.706 (0.64–0.754) | 0.871 | 0.168 |
| lifesnaps | 1439 | 53 | 0.769 | logistic regression | 0.704 (0.636–0.758) | 0.878 | 0.162 |
| lifesnaps | 1439 | 53 | 0.769 | gradient boosting | 0.65 (0.601–0.691) | 0.858 | 0.182 |

## T2 Disengagement: from week 1, will this person answer under half in weeks 2–4?

| Dataset | People | Quiet later | Method | AUROC (95%) |
|---|---|---|---|---|
| heartsteps | 37 | 0.541 | week-1 answer rate (no training) | 0.737 (0.568–0.887) |
| heartsteps | 37 | 0.541 | logistic regression, in-domain | 0.524 (0.327–0.727) |
| heartsteps | 37 | 0.541 | logistic regression, trained on the other datasets | 0.706 (0.506–0.866) |
| lifesnaps | 71 | 0.408 | week-1 answer rate (no training) | 0.892 (0.805–0.958) |
| lifesnaps | 71 | 0.408 | logistic regression, in-domain | 0.879 (0.764–0.959) |
| lifesnaps | 71 | 0.408 | logistic regression, trained on the other datasets | 0.828 (0.714–0.918) |
| uic | 26 | 0.308 | week-1 answer rate (no training) | 0.486 (0.181–0.746) |
| uic | 26 | 0.308 | logistic regression, in-domain | 0.479 (0.237–0.729) |
| uic | 26 | 0.308 | logistic regression, trained on the other datasets | 0.438 (0.21–0.702) |

## T3 Prompt effect (micro-randomized data)

| Dataset | Decision points | Effect on behavior (95%) | Weeks 1–3 | Weeks 4–6 |
|---|---|---|---|---|
| heartsteps | 5599 | +16% (+2% to +35%) | +40% (+12% to +72%) | -6% (-22% to +10%) |

## T4 Helper acts: what does this helper turn do?

| Dataset | Coded by | Test turns | Method | Macro-F1 | Kappa |
|---|---|---|---|---|---|
| annomi | experts | 1124 | majority class | 0.114 | 0.0 |
| annomi | experts | 1124 | bag of words, in-domain | 0.684 | 0.62 |
| annomi | experts | 1124 | bag of words, trained on the other datasets | 0.495 | 0.384 |
| annomi | experts | 1124 | reference: LLM panel (Claude Opus + Sonnet), 416 turns, copilot repo | - | 0.774 |
| annomi | experts | 1124 | ceiling: one expert vs the other experts (10 coders, 7 conversations) | - | 0.812 |
| esconv | crowd | 3608 | majority class | 0.089 | 0.0 |
| esconv | crowd | 3608 | bag of words, in-domain | 0.573 | 0.481 |
| esconv | crowd | 3608 | bag of words, trained on the other datasets | 0.323 | 0.231 |
| uic | model | 476 | majority class | 0.17 | 0.0 |
| uic | model | 476 | bag of words, in-domain | 0.742 | 0.637 |
| uic | model | 476 | bag of words, trained on the other datasets | 0.412 | 0.28 |

## T5 Forecast: tomorrow's behavior

| Dataset | Person-days | People | Yesterday | 7-day mean | Ridge on lags |
|---|---|---|---|---|---|
| lifesnaps | 4250 | 70 | 1.0 | 0.806 | 0.8 |

MASE: mean absolute error divided by that of "same as yesterday"; under 1 beats it.

## Notes

- T1: for a person's first intention, the past-rate baseline falls back to the overall rate, computed on all data (a small leak; it affects only first days).
- T4: macro-F1 is over the acts the dataset's scheme can code; acts it cannot code count as its "other". The LLM row is a different sample of turns (copilot repo), shown for scale.
- Small datasets give wide intervals; read the intervals first.
