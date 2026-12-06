# Tasks

Grouped 5-fold cross-validation by person; 95% intervals by resampling people. Code: `scripts/tasks.py`. Design: [DESIGN.md](../docs/DESIGN.md).

## T1 Enactment: will this intention (a goal for the day, or a course deadline) be carried out?

| Dataset | Intentions | People | Enacted | Baseline | AUROC (95%) | AUPRC | Brier |
|---|---|---|---|---|---|---|---|
| college_goals | 4162 | 1953 | 0.42 | person's own past rate | 0.619 (0.603–0.635) | 0.508 | 0.285 |
| college_goals | 4162 | 1953 | 0.42 | logistic regression | 0.67 (0.654–0.687) | 0.579 | 0.221 |
| college_goals | 4162 | 1953 | 0.42 | gradient boosting | 0.706 (0.689–0.723) | 0.602 | 0.212 |
| college_goals | 4162 | 1953 | 0.42 | logistic regression, trained on the other datasets | 0.562 (0.542–0.579) | 0.488 | 0.284 |
| goodreads_toread | 538193 | 93191 | 0.055 | person's own past rate | 0.748 (0.743–0.755) | 0.212 | 0.054 |
| goodreads_toread | 538193 | 93191 | 0.055 | logistic regression | 0.766 (0.758–0.772) | 0.229 | 0.048 |
| goodreads_toread | 538193 | 93191 | 0.055 | gradient boosting | 0.8 (0.793–0.805) | 0.276 | 0.046 |
| goodreads_toread | 538193 | 93191 | 0.055 | logistic regression, trained on the other datasets | 0.696 (0.687–0.703) | 0.107 | 0.29 |
| habitwalk | 2615 | 39 | 0.602 | person's own past rate | 0.765 (0.713–0.799) | 0.79 | 0.195 |
| habitwalk | 2615 | 39 | 0.602 | logistic regression | 0.77 (0.719–0.809) | 0.798 | 0.184 |
| habitwalk | 2615 | 39 | 0.602 | gradient boosting | 0.747 (0.692–0.79) | 0.773 | 0.194 |
| habitwalk | 2615 | 39 | 0.602 | logistic regression, trained on the other datasets | 0.756 (0.701–0.792) | 0.779 | 0.209 |
| leichter_leben | 1849 | 28 | 0.37 | person's own past rate | 0.628 (0.565–0.688) | 0.472 | 0.236 |
| leichter_leben | 1849 | 28 | 0.37 | logistic regression | 0.64 (0.598–0.688) | 0.507 | 0.22 |
| leichter_leben | 1849 | 28 | 0.37 | gradient boosting | 0.578 (0.541–0.616) | 0.46 | 0.247 |
| leichter_leben | 1849 | 28 | 0.37 | intention strength alone | 0.383 (0.349–0.417) | 0.318 | 0.431 |
| leichter_leben | 1849 | 28 | 0.37 | logistic regression, trained on the other datasets | 0.575 (0.49–0.653) | 0.432 | 0.383 |
| lifesnaps | 1439 | 53 | 0.769 | person's own past rate | 0.706 (0.64–0.752) | 0.871 | 0.168 |
| lifesnaps | 1439 | 53 | 0.769 | logistic regression | 0.683 (0.614–0.735) | 0.861 | 0.164 |
| lifesnaps | 1439 | 53 | 0.769 | gradient boosting | 0.631 (0.576–0.677) | 0.834 | 0.184 |
| lifesnaps | 1439 | 53 | 0.769 | logistic regression, trained on the other datasets | 0.673 (0.601–0.726) | 0.86 | 0.192 |
| oulad | 286898 | 32593 | 0.41 | person's own past rate | 0.839 (0.836–0.841) | 0.746 | 0.166 |
| oulad | 286898 | 32593 | 0.41 | logistic regression | 0.867 (0.864–0.869) | 0.816 | 0.142 |
| oulad | 286898 | 32593 | 0.41 | gradient boosting | 0.934 (0.933–0.935) | 0.89 | 0.097 |
| oulad | 286898 | 32593 | 0.41 | logistic regression, trained on the other datasets | 0.831 (0.828–0.834) | 0.769 | 0.239 |
| persuasion_for_good | 237 | 200 | 0.43 | person's own past rate | 0.5 (0.5–0.5) | 0.43 | 0.245 |
| persuasion_for_good | 237 | 200 | 0.43 | logistic regression | 0.679 (0.607–0.749) | 0.554 | 0.221 |
| persuasion_for_good | 237 | 200 | 0.43 | gradient boosting | 0.609 (0.531–0.687) | 0.47 | 0.237 |
| persuasion_for_good | 237 | 200 | 0.43 | logistic regression, trained on the other datasets | 0.299 (0.234–0.372) | 0.33 | 0.382 |
| planning_studying | 9456 | 357 | 0.814 | person's own past rate | 0.802 (0.777–0.823) | 0.927 | 0.114 |
| planning_studying | 9456 | 357 | 0.814 | logistic regression | 0.808 (0.783–0.829) | 0.93 | 0.108 |
| planning_studying | 9456 | 357 | 0.814 | gradient boosting | 0.817 (0.791–0.838) | 0.938 | 0.106 |
| planning_studying | 9456 | 357 | 0.814 | intention strength alone | 0.592 (0.562–0.622) | 0.844 | 0.178 |
| planning_studying | 9456 | 357 | 0.814 | logistic regression, trained on the other datasets | 0.784 (0.757–0.807) | 0.925 | 0.138 |
| procrastination_diaries | 12541 | 538 | 0.597 | person's own past rate | 0.766 (0.749–0.783) | 0.802 | 0.198 |
| procrastination_diaries | 12541 | 538 | 0.597 | logistic regression | 0.774 (0.757–0.789) | 0.816 | 0.187 |
| procrastination_diaries | 12541 | 538 | 0.597 | gradient boosting | 0.798 (0.782–0.812) | 0.842 | 0.178 |
| procrastination_diaries | 12541 | 538 | 0.597 | logistic regression, trained on the other datasets | 0.759 (0.742–0.774) | 0.8 | 0.237 |
| sam_smoking | 2369 | 672 | 0.91 | person's own past rate | 0.616 (0.57–0.658) | 0.93 | 0.085 |
| sam_smoking | 2369 | 672 | 0.91 | logistic regression | 0.635 (0.597–0.668) | 0.934 | 0.075 |
| sam_smoking | 2369 | 672 | 0.91 | gradient boosting | 0.652 (0.61–0.69) | 0.936 | 0.075 |
| sam_smoking | 2369 | 672 | 0.91 | logistic regression, trained on the other datasets | 0.579 (0.53–0.624) | 0.929 | 0.204 |
| smartpa | 846 | 48 | 0.613 | person's own past rate | 0.648 (0.583–0.702) | 0.706 | 0.246 |
| smartpa | 846 | 48 | 0.613 | logistic regression | 0.651 (0.593–0.7) | 0.728 | 0.22 |
| smartpa | 846 | 48 | 0.613 | gradient boosting | 0.542 (0.483–0.598) | 0.65 | 0.269 |
| smartpa | 846 | 48 | 0.613 | logistic regression, trained on the other datasets | 0.586 (0.516–0.646) | 0.68 | 0.342 |
| smoking_lapse_ema | 383 | 38 | 0.697 | person's own past rate | 0.854 (0.772–0.909) | 0.912 | 0.142 |
| smoking_lapse_ema | 383 | 38 | 0.697 | logistic regression | 0.86 (0.785–0.912) | 0.906 | 0.123 |
| smoking_lapse_ema | 383 | 38 | 0.697 | gradient boosting | 0.85 (0.773–0.908) | 0.923 | 0.14 |
| smoking_lapse_ema | 383 | 38 | 0.697 | logistic regression, trained on the other datasets | 0.872 (0.802–0.924) | 0.939 | 0.305 |
| steph_coach | 456 | 117 | 0.667 | person's own past rate | 0.577 (0.514–0.637) | 0.709 | 0.287 |
| steph_coach | 456 | 117 | 0.667 | logistic regression | 0.579 (0.523–0.638) | 0.741 | 0.22 |
| steph_coach | 456 | 117 | 0.667 | gradient boosting | 0.526 (0.47–0.584) | 0.697 | 0.254 |
| steph_coach | 456 | 117 | 0.667 | logistic regression, trained on the other datasets | 0.574 (0.509–0.636) | 0.726 | 0.291 |
| stress_r01 | 12184 | 79 | 0.522 | person's own past rate | 0.7 (0.662–0.734) | 0.703 | 0.222 |
| stress_r01 | 12184 | 79 | 0.522 | logistic regression | 0.721 (0.689–0.751) | 0.721 | 0.213 |
| stress_r01 | 12184 | 79 | 0.522 | gradient boosting | 0.707 (0.67–0.736) | 0.708 | 0.217 |
| stress_r01 | 12184 | 79 | 0.522 | intention strength alone | 0.612 (0.569–0.655) | 0.6 | 0.296 |
| stress_r01 | 12184 | 79 | 0.522 | logistic regression, trained on the other datasets | 0.708 (0.672–0.738) | 0.714 | 0.224 |

## T2 Disengagement: from week 1, will this person answer under half in weeks 2–4?

| Dataset | People | Quiet later | Method | AUROC (95%) |
|---|---|---|---|---|
| drink_less_mrt | 279 | 0.946 | week-1 answer rate (no training) | 0.904 (0.856–0.949) |
| drink_less_mrt | 279 | 0.946 | logistic regression, in-domain | 0.868 (0.785–0.934) |
| drink_less_mrt | 279 | 0.946 | logistic regression, trained on the other datasets | 0.896 (0.843–0.939) |
| heartsteps | 37 | 0.541 | week-1 answer rate (no training) | 0.737 (0.559–0.891) |
| heartsteps | 37 | 0.541 | logistic regression, in-domain | 0.524 (0.322–0.713) |
| heartsteps | 37 | 0.541 | logistic regression, trained on the other datasets | 0.732 (0.554–0.882) |
| leichter_leben | 28 | 0.25 | week-1 answer rate (no training) | 0.612 (0.365–0.84) |
| leichter_leben | 28 | 0.25 | logistic regression, in-domain | 0.354 (0.134–0.625) |
| leichter_leben | 28 | 0.25 | logistic regression, trained on the other datasets | 0.616 (0.348–0.853) |
| lifesnaps | 71 | 0.408 | week-1 answer rate (no training) | 0.892 (0.811–0.965) |
| lifesnaps | 71 | 0.408 | logistic regression, in-domain | 0.879 (0.78–0.959) |
| lifesnaps | 71 | 0.408 | logistic regression, trained on the other datasets | 0.898 (0.812–0.968) |
| openesm | 2659 | 0.179 | week-1 answer rate (no training) | 0.941 (0.928–0.951) |
| openesm | 2659 | 0.179 | logistic regression, in-domain | 0.951 (0.94–0.963) |
| openesm | 2659 | 0.179 | logistic regression, trained on the other datasets | 0.911 (0.896–0.924) |
| planning_studying | 345 | 0.148 | week-1 answer rate (no training) | 0.879 (0.817–0.93) |
| planning_studying | 345 | 0.148 | logistic regression, in-domain | 0.873 (0.81–0.929) |
| planning_studying | 345 | 0.148 | logistic regression, trained on the other datasets | 0.895 (0.839–0.943) |
| procrastination_diaries | 571 | 0.053 | week-1 answer rate (no training) | 0.962 (0.93–0.984) |
| procrastination_diaries | 571 | 0.053 | logistic regression, in-domain | 0.964 (0.94–0.983) |
| procrastination_diaries | 571 | 0.053 | logistic regression, trained on the other datasets | 0.956 (0.917–0.984) |
| procrastination_phone | 215 | 0.06 | week-1 answer rate (no training) | 0.918 (0.829–0.984) |
| procrastination_phone | 215 | 0.06 | logistic regression, in-domain | 0.793 (0.622–0.938) |
| procrastination_phone | 215 | 0.06 | logistic regression, trained on the other datasets | 0.919 (0.831–0.987) |
| smartpa | 52 | 0.231 | week-1 answer rate (no training) | 0.97 (0.922–0.999) |
| smartpa | 52 | 0.231 | logistic regression, in-domain | 0.932 (0.841–0.993) |
| smartpa | 52 | 0.231 | logistic regression, trained on the other datasets | 0.975 (0.926–1.0) |
| smoking_lapse_ema | 38 | 0.079 | week-1 answer rate (no training) | 0.681 (0.351–0.919) |
| smoking_lapse_ema | 38 | 0.079 | logistic regression, in-domain | 0.229 (0.028–0.479) |
| smoking_lapse_ema | 38 | 0.079 | logistic regression, trained on the other datasets | 0.705 (0.351–0.973) |
| staywell_mrt | 822 | 0.344 | week-1 answer rate (no training) | 0.907 (0.884–0.929) |
| staywell_mrt | 822 | 0.344 | logistic regression, in-domain | 0.907 (0.882–0.932) |
| staywell_mrt | 822 | 0.344 | logistic regression, trained on the other datasets | 0.91 (0.886–0.934) |
| stress_r01 | 77 | 0.039 | week-1 answer rate (no training) | 0.827 (0.651–1.0) |
| stress_r01 | 77 | 0.039 | logistic regression, in-domain | 0.473 (0.267–0.751) |
| stress_r01 | 77 | 0.039 | logistic regression, trained on the other datasets | 0.791 (0.612–1.0) |
| uic | 26 | 0.308 | week-1 answer rate (no training) | 0.486 (0.224–0.771) |
| uic | 26 | 0.308 | logistic regression, in-domain | 0.479 (0.238–0.732) |
| uic | 26 | 0.308 | logistic regression, trained on the other datasets | 0.451 (0.19–0.739) |
| wealth_ema | 143 | 0.203 | week-1 answer rate (no training) | 0.859 (0.787–0.918) |
| wealth_ema | 143 | 0.203 | logistic regression, in-domain | 0.773 (0.664–0.863) |
| wealth_ema | 143 | 0.203 | logistic regression, trained on the other datasets | 0.864 (0.79–0.921) |

## T3 Prompt effect (micro-randomized data)

Binary outcomes: difference in probability (points); counts: change in ratio.

| Dataset | Outcome | Decision points | Base rate unprompted | Effect (95%) | Weeks 1–3 | Weeks 4–6 |
|---|---|---|---|---|---|---|
| drink_less_mrt | app_engagement.open, app opened 8-9pm | 10470 | 0.036 | +9.0 pts (+7.4 pts to +10.6 pts) | +10.4 pts (+8.7 pts to +12.1 pts) | +5.9 pts (+4.2 pts to +7.8 pts) |
| heartsteps | physical_activity.walk_after_prompt, 30 min after the decision point | 5599 | 238.431 | +16% (-0% to +35%) | +40% (+17% to +68%) | -6% (-22% to +11%) |
| oralytics_pilot | oral_health.brushing_quality, brushing window after the decision point (evening) | 697 | 91.836 | +14% (-32% to +130%) | +100% (-4% to +376%) | -35% (-65% to +22%) |

## T4 Helper acts: what does this helper turn do?

| Dataset | Coded by | Test turns | Method | Macro-F1 | Kappa |
|---|---|---|---|---|---|
| annomi | experts | 1124 | majority class | 0.114 | 0.0 |
| annomi | experts | 1124 | bag of words, in-domain | 0.684 | 0.62 |
| annomi | experts | 1124 | bag of words, trained on the other datasets | 0.584 | 0.494 |
| annomi | experts | 1124 | reference: LLM panel (Claude Opus + Sonnet), 416 turns, copilot repo | - | 0.774 |
| annomi | experts | 1124 | ceiling: one expert vs the other experts (10 coders, 7 conversations) | - | 0.812 |
| esconv | crowd | 3608 | majority class | 0.089 | 0.0 |
| esconv | crowd | 3608 | bag of words, in-domain | 0.573 | 0.481 |
| esconv | crowd | 3608 | bag of words, trained on the other datasets | 0.468 | 0.358 |
| kmi | synthetic | 1984 | majority class | 0.125 | 0.0 |
| kmi | synthetic | 1984 | bag of words, in-domain | 0.617 | 0.767 |
| kmi | synthetic | 1984 | bag of words, trained on the other datasets | 0.43 | 0.528 |
| mi_welivita | experts | 3315 | majority class | 0.138 | 0.0 |
| mi_welivita | experts | 3315 | bag of words, in-domain | 0.617 | 0.526 |
| mi_welivita | experts | 3315 | bag of words, trained on the other datasets | 0.422 | 0.268 |
| mibot | model | 1182 | majority class | 0.129 | 0.0 |
| mibot | model | 1182 | bag of words, in-domain | 0.654 | 0.725 |
| mibot | model | 1182 | bag of words, trained on the other datasets | 0.594 | 0.55 |
| midas | experts | 269 | majority class | 0.21 | 0.0 |
| midas | experts | 269 | bag of words, in-domain | 0.562 | 0.361 |
| midas | experts | 269 | bag of words, trained on the other datasets | 0.51 | 0.301 |
| persuasion_for_good | experts | 1233 | majority class | 0.123 | 0.0 |
| persuasion_for_good | experts | 1233 | bag of words, in-domain | 0.515 | 0.628 |
| persuasion_for_good | experts | 1233 | bag of words, trained on the other datasets | 0.438 | 0.427 |
| uic | model | 476 | majority class | 0.17 | 0.0 |
| uic | model | 476 | bag of words, in-domain | 0.742 | 0.637 |
| uic | model | 476 | bag of words, trained on the other datasets | 0.35 | 0.236 |

## T5 Forecast: tomorrow's behavior

| Dataset | Person-days | People | Yesterday | 7-day mean | Ridge on lags |
|---|---|---|---|---|---|
| copenhagen_networks | 14919 | 700 | 1.0 | 0.856 | 0.89 |
| drink_less_mrt | 14716 | 566 | 1.0 | 0.967 | 0.939 |
| fitbit_mturk | 1434 | 35 | 1.0 | 0.945 | 0.99 |
| habitwalk | 2517 | 37 | 1.0 | 0.837 | 0.841 |
| kddcup15_mooc | 42083 | 12549 | 1.0 | 0.898 | 0.835 |
| leichter_leben | 830 | 28 | 1.0 | 0.86 | 0.867 |
| lifesnaps | 4250 | 70 | 1.0 | 0.806 | 0.8 |
| lsapp | 1629 | 141 | 1.0 | 0.827 | 0.837 |
| nethealth | 282830 | 615 | 1.0 | 0.979 | 0.952 |
| nhanes_pax | 71644 | 14489 | 1.0 | 1.072 | 0.915 |
| openesm | 1444 | 340 | 1.0 | 1.073 | 0.976 |
| oralytics_pilot | 312 | 9 | 1.0 | 0.962 | 0.923 |
| planning_studying | 11278 | 352 | 1.0 | 1.041 | 0.914 |
| pmdata | 2003 | 16 | 1.0 | 0.776 | 0.781 |
| procrastination_diaries | 24655 | 565 | 1.0 | 0.964 | 0.977 |
| savings_trial | 17327 | 224 | 1.0 | 0.94 | 0.911 |
| smoking_lapse_ema | 231 | 38 | 1.0 | 1.443 | 1.615 |
| steph_coach | 1041 | 117 | 1.0 | 0.805 | 0.797 |
| stress_r01 | 19649 | 79 | 1.0 | 0.887 | 0.907 |
| studentlife | 2851 | 49 | 1.0 | 1.024 | 1.127 |
| xuetangx_mooc | 48622 | 14747 | 1.0 | 0.917 | 0.861 |

MASE: mean absolute error divided by that of "same as yesterday"; under 1 beats it.

## Notes

- T1: for a person's first intention, the past-rate baseline falls back to the overall rate, computed on all data (a small leak; it affects only first days).
- T4: macro-F1 is over the acts the dataset's scheme can code; acts it cannot code count as its "other". The LLM row is a different sample of turns (copilot repo), shown for scale.
- Small datasets give wide intervals; read the intervals first.
