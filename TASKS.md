# Tasks

Grouped 5-fold cross-validation by person; 95% intervals by resampling people. Code: `scripts/tasks.py`. Design: [DESIGN.md](DESIGN.md).

## T1 Enactment: will today's self-set intention be carried out?

| Dataset | Intentions | People | Enacted | Baseline | AUROC (95%) | AUPRC | Brier |
|---|---|---|---|---|---|---|---|
| leichter_leben | 1849 | 28 | 0.37 | person's own past rate | 0.628 (0.56–0.694) | 0.472 | 0.236 |
| leichter_leben | 1849 | 28 | 0.37 | logistic regression | 0.64 (0.598–0.683) | 0.507 | 0.22 |
| leichter_leben | 1849 | 28 | 0.37 | gradient boosting | 0.578 (0.537–0.613) | 0.46 | 0.247 |
| leichter_leben | 1849 | 28 | 0.37 | intention strength alone | 0.383 (0.348–0.418) | 0.318 | 0.431 |
| leichter_leben | 1849 | 28 | 0.37 | logistic regression, trained on the other datasets | 0.595 (0.522–0.668) | 0.436 | 0.264 |
| lifesnaps | 1439 | 53 | 0.769 | person's own past rate | 0.706 (0.639–0.751) | 0.871 | 0.168 |
| lifesnaps | 1439 | 53 | 0.769 | logistic regression | 0.683 (0.612–0.738) | 0.861 | 0.164 |
| lifesnaps | 1439 | 53 | 0.769 | gradient boosting | 0.631 (0.577–0.676) | 0.834 | 0.184 |
| lifesnaps | 1439 | 53 | 0.769 | logistic regression, trained on the other datasets | 0.691 (0.623–0.742) | 0.864 | 0.244 |
| oulad | 286898 | 32593 | 0.41 | person's own past rate | 0.839 (0.837–0.841) | 0.746 | 0.166 |
| oulad | 286898 | 32593 | 0.41 | logistic regression | 0.867 (0.864–0.869) | 0.816 | 0.142 |
| oulad | 286898 | 32593 | 0.41 | gradient boosting | 0.934 (0.933–0.935) | 0.891 | 0.096 |
| oulad | 286898 | 32593 | 0.41 | logistic regression, trained on the other datasets | 0.846 (0.843–0.848) | 0.746 | 0.294 |
| stress_r01 | 12184 | 79 | 0.522 | person's own past rate | 0.7 (0.663–0.734) | 0.703 | 0.222 |
| stress_r01 | 12184 | 79 | 0.522 | logistic regression | 0.721 (0.691–0.751) | 0.721 | 0.213 |
| stress_r01 | 12184 | 79 | 0.522 | gradient boosting | 0.707 (0.675–0.736) | 0.708 | 0.217 |
| stress_r01 | 12184 | 79 | 0.522 | intention strength alone | 0.612 (0.569–0.655) | 0.6 | 0.296 |
| stress_r01 | 12184 | 79 | 0.522 | logistic regression, trained on the other datasets | 0.589 (0.559–0.617) | 0.591 | 0.431 |

## T2 Disengagement: from week 1, will this person answer under half in weeks 2–4?

| Dataset | People | Quiet later | Method | AUROC (95%) |
|---|---|---|---|---|
| drink_less_mrt | 279 | 0.946 | week-1 answer rate (no training) | 0.904 (0.852–0.948) |
| drink_less_mrt | 279 | 0.946 | logistic regression, in-domain | 0.868 (0.783–0.936) |
| drink_less_mrt | 279 | 0.946 | logistic regression, trained on the other datasets | 0.891 (0.824–0.952) |
| heartsteps | 37 | 0.541 | week-1 answer rate (no training) | 0.737 (0.553–0.889) |
| heartsteps | 37 | 0.541 | logistic regression, in-domain | 0.524 (0.333–0.711) |
| heartsteps | 37 | 0.541 | logistic regression, trained on the other datasets | 0.735 (0.544–0.898) |
| leichter_leben | 28 | 0.25 | week-1 answer rate (no training) | 0.612 (0.38–0.831) |
| leichter_leben | 28 | 0.25 | logistic regression, in-domain | 0.354 (0.121–0.617) |
| leichter_leben | 28 | 0.25 | logistic regression, trained on the other datasets | 0.588 (0.339–0.828) |
| lifesnaps | 71 | 0.408 | week-1 answer rate (no training) | 0.892 (0.81–0.966) |
| lifesnaps | 71 | 0.408 | logistic regression, in-domain | 0.879 (0.768–0.965) |
| lifesnaps | 71 | 0.408 | logistic regression, trained on the other datasets | 0.899 (0.82–0.966) |
| stress_r01 | 77 | 0.039 | week-1 answer rate (no training) | 0.827 (0.64–1.0) |
| stress_r01 | 77 | 0.039 | logistic regression, in-domain | 0.473 (0.28–0.747) |
| stress_r01 | 77 | 0.039 | logistic regression, trained on the other datasets | 0.84 (0.671–1.0) |
| uic | 26 | 0.308 | week-1 answer rate (no training) | 0.486 (0.206–0.742) |
| uic | 26 | 0.308 | logistic regression, in-domain | 0.479 (0.225–0.733) |
| uic | 26 | 0.308 | logistic regression, trained on the other datasets | 0.417 (0.205–0.662) |
| wealth_ema | 143 | 0.203 | week-1 answer rate (no training) | 0.859 (0.79–0.922) |
| wealth_ema | 143 | 0.203 | logistic regression, in-domain | 0.773 (0.673–0.861) |
| wealth_ema | 143 | 0.203 | logistic regression, trained on the other datasets | 0.706 (0.603–0.81) |

## T3 Prompt effect (micro-randomized data)

Binary outcomes: difference in probability (points); counts: change in ratio.

| Dataset | Outcome | Decision points | Base rate unprompted | Effect (95%) | Weeks 1–3 | Weeks 4–6 |
|---|---|---|---|---|---|---|
| drink_less_mrt | app_engagement.open, app opened 8-9pm | 10470 | 0.036 | +9.0 pts (+7.5 pts to +10.6 pts) | +10.4 pts (+8.5 pts to +12.4 pts) | +5.9 pts (+4.2 pts to +7.7 pts) |
| heartsteps | physical_activity.walk_after_prompt, 30 min after the decision point | 5599 | 238.431 | +16% (+2% to +35%) | +40% (+15% to +68%) | -6% (-22% to +11%) |
| oralytics_pilot | oral_health.brushing_quality, brushing window after the decision point (evening) | 697 | 91.836 | +14% (-31% to +105%) | +100% (-2% to +336%) | -35% (-67% to +24%) |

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
| drink_less_mrt | 14716 | 566 | 1.0 | 0.967 | 0.939 |
| leichter_leben | 830 | 28 | 1.0 | 0.86 | 0.867 |
| lifesnaps | 4250 | 70 | 1.0 | 0.806 | 0.8 |
| nethealth | 282830 | 615 | 1.0 | 0.979 | 0.952 |
| oralytics_pilot | 312 | 9 | 1.0 | 0.962 | 0.923 |
| oulad | 15 | 14 | None | None | None |
| stress_r01 | 19649 | 79 | 1.0 | 0.887 | 0.907 |

MASE: mean absolute error divided by that of "same as yesterday"; under 1 beats it.

## Notes

- T1: for a person's first intention, the past-rate baseline falls back to the overall rate, computed on all data (a small leak; it affects only first days).
- T4: macro-F1 is over the acts the dataset's scheme can code; acts it cannot code count as its "other". The LLM row is a different sample of turns (copilot repo), shown for scale.
- Small datasets give wide intervals; read the intervals first.
