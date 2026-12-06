# Metric cards: how much signal each metric carries

Reliability = odd vs even days, stepped up to full length (Spearman-Brown): the share of the difference between people that is real, not day-to-day noise. 0.7 or more is usually needed to compare people; 0.9 to act on one person. Test-retest = days 0–13 vs 14–27. Code: `scripts/cards.py`.

| Metric | Dataset | People | Mean | SD | At 0 / at 1 | Reliability | Test-retest | Read |
|---|---|---|---|---|---|---|---|---|
| enactment rate | goodreads_toread | 14605 | 0.058 | 0.123 | 0.635 / 0.001 | 0.665 (8721) | 0.429 | noisy |
| enactment rate | habitwalk | 37 | 0.54 | 0.255 | 0.0 / 0.0 | 0.955 (37) | 0.492 | strong |
| enactment rate | leichter_leben | 28 | 0.354 | 0.131 | 0.0 / 0.0 | 0.755 (28) | 0.521 | usable for groups |
| enactment rate | lifesnaps | 41 | 0.755 | 0.207 | 0.0 / 0.146 | 0.842 (40) | 0.597 | usable for groups |
| enactment rate | oulad | 21650 | 0.369 | 0.361 | 0.299 / 0.124 | 0.866 (11738) | - | usable for groups |
| enactment rate | planning_studying | 325 | 0.779 | 0.252 | 0.006 / 0.16 | 0.877 (320) | 0.566 | usable for groups |
| enactment rate | procrastination_diaries | 463 | 0.568 | 0.279 | 0.024 / 0.03 | 0.925 (458) | 0.751 | strong |
| enactment rate | smartpa | 39 | 0.582 | 0.187 | 0.0 / 0.0 | 0.561 (37) | 0.545 | noisy |
| enactment rate | smoking_lapse_ema | 38 | 0.696 | 0.361 | 0.105 / 0.342 | 0.893 (38) | - | usable for groups |
| enactment rate | stress_r01 | 79 | 0.523 | 0.195 | 0.0 / 0.0 | 0.951 (79) | 0.528 | strong |
| lapse recovery | goodreads_toread | 23150 | 0.066 | 0.152 | 0.76 / 0.002 | 0.776 (13745) | 0.292 | usable for groups |
| lapse recovery | habitwalk | 37 | 0.653 | 0.31 | 0.0 / 0.243 | 0.967 (36) | 0.768 | strong |
| lapse recovery | leichter_leben | 28 | 0.535 | 0.191 | 0.0 / 0.0 | 0.781 (28) | 0.664 | usable for groups |
| lapse recovery | lifesnaps | 28 | 0.876 | 0.171 | 0.0 / 0.5 | 0.742 (24) | -0.269 | usable for groups |
| lapse recovery | oulad | 18073 | 0.223 | 0.34 | 0.603 / 0.095 | 0.845 (14022) | - | usable for groups |
| lapse recovery | planning_studying | 150 | 0.641 | 0.334 | 0.04 / 0.32 | 0.869 (117) | 0.463 | usable for groups |
| lapse recovery | procrastination_diaries | 393 | 0.634 | 0.29 | 0.043 / 0.191 | 0.889 (371) | 0.657 | usable for groups |
| lapse recovery | smartpa | 36 | 0.787 | 0.225 | 0.0 / 0.361 | 0.455 (26) | 0.488 | mostly noise |
| lapse recovery | smoking_lapse_ema | 12 | 0.286 | 0.285 | 0.333 / 0.083 | 0.996 (11) | - | strong |
| lapse recovery | stress_r01 | 78 | 0.695 | 0.211 | 0.0 / 0.077 | 0.94 (76) | 0.364 | strong |
| prompt burden | drink_less_mrt | 349 | 0.591 | 0.085 | 0.0 / 0.0 | 0.0 (349) | -0.019 | mostly noise |
| prompt burden | habitwalk | 38 | 0.94 | 0.015 | 0.0 / 0.0 | 0.0 (38) | -0.228 | mostly noise |
| prompt burden | heartsteps | 37 | 2.366 | 0.309 | - | 0.594 (37) | 0.233 | noisy |
| prompt burden | oralytics_pilot | 9 | 0.798 | 0.081 | 0.0 / 0.0 | 0.0 (9) | -0.349 | mostly noise |
| prompt burden | planning_studying | 332 | 0.397 | 0.127 | 0.0 / 0.0 | 0.575 (332) | 0.157 | noisy |
| prompt burden | procrastination_diaries | 226 | 0.45 | 0.055 | 0.0 / 0.0 | 0.0 (226) | -0.141 | mostly noise |
| prompt burden | staywell_mrt | 824 | 0.802 | 0.143 | - | 0.733 (824) | 0.58 | usable for groups |
| prompt burden | uic | 26 | 1.527 | 0.541 | - | 0.707 (26) | 0.542 | usable for groups |
| reply latency | drink_less_mrt | 14 | 0.213 | 0.15 | 0.0 / 0.0 | 0.446 (12) | 0.273 | mostly noise |
| reply latency | habitwalk | 17 | 1.4 | 0.64 | - | 0.869 (16) | - | usable for groups |
| reply latency | leichter_leben | 28 | 0.208 | 0.204 | 0.0 / 0.0 | 0.819 (27) | 0.331 | usable for groups |
| reply latency | openesm | 585 | 752.905 | 18188.507 | - | 0.96 (581) | 0.734 | strong |
| reply latency | procrastination_phone | 30 | 0.118 | 0.075 | 0.0 / 0.0 | 0.819 (30) | - | usable for groups |
| reply latency | smartpa | 16 | 0.151 | 0.122 | 0.0 / 0.0 | 0.751 (16) | 0.405 | usable for groups |
| reply latency | smoking_lapse_ema | 38 | 0.109 | 0.158 | 0.0 / 0.0 | 0.936 (38) | - | strong |
| reply latency | staywell_mrt | 438 | 0.324 | 0.509 | - | 0.836 (434) | 0.525 | usable for groups |
| reply latency | uic | 26 | 0.137 | 0.141 | 0.0 / 0.0 | 0.615 (26) | 0.341 | noisy |
| report rate | drink_less_mrt | 347 | 0.128 | 0.173 | 0.403 / 0.0 | 0.792 (340) | 0.614 | usable for groups |
| report rate | habitwalk | 40 | 0.447 | 0.298 | 0.0 / 0.0 | 0.992 (40) | 0.667 | strong |
| report rate | heartsteps | 37 | 0.508 | 0.193 | 0.0 / 0.0 | 0.935 (37) | 0.66 | strong |
| report rate | leichter_leben | 28 | 0.689 | 0.266 | 0.0 / 0.071 | 0.968 (28) | 0.649 | strong |
| report rate | lifesnaps | 71 | 0.484 | 0.378 | 0.113 / 0.028 | 0.99 (71) | 0.805 | strong |
| report rate | openesm | 4932 | 0.776 | 0.206 | 0.005 / 0.068 | 0.86 (4802) | 0.821 | usable for groups |
| report rate | planning_studying | 345 | 0.738 | 0.227 | 0.003 / 0.055 | 0.909 (345) | 0.578 | strong |
| report rate | pmdata | 16 | 0.748 | 0.155 | 0.0 / 0.0 | 0.963 (16) | 0.529 | strong |
| report rate | procrastination_diaries | 777 | 0.84 | 0.262 | 0.0 / 0.238 | 0.861 (772) | 0.621 | usable for groups |
| report rate | procrastination_phone | 251 | 0.839 | 0.15 | 0.0 / 0.108 | 0.938 (251) | 0.733 | strong |
| report rate | smartpa | 52 | 0.676 | 0.285 | 0.0 / 0.019 | 0.941 (52) | 0.887 | strong |
| report rate | smoking_lapse_ema | 38 | 0.769 | 0.09 | 0.0 / 0.0 | 0.83 (38) | - | usable for groups |
| report rate | staywell_mrt | 824 | 0.577 | 0.356 | 0.092 / 0.0 | 0.957 (824) | 0.725 | strong |
| report rate | stress_r01 | 79 | 0.646 | 0.201 | 0.0 / 0.0 | 0.993 (79) | 0.607 | strong |
| report rate | uic | 26 | 0.603 | 0.128 | 0.0 / 0.0 | 0.78 (26) | 0.631 | usable for groups |
| report rate | wealth_ema | 626 | 0.634 | 0.191 | 0.003 / 0.0 | 0.905 (626) | - | strong |
| retention | college_goals | 2825 | 0.0 | - | - | - (0) | - | - |
| retention | drink_less_mrt | 349 | 0.252 | - | - | - (0) | - | - |
| retention | habitwalk | 40 | 0.875 | - | - | - (0) | - | - |
| retention | heartsteps | 37 | 1.0 | - | - | - (0) | - | - |
| retention | leichter_leben | 28 | 1.0 | - | - | - (0) | - | - |
| retention | lifesnaps | 71 | 0.648 | - | - | - (0) | - | - |
| retention | openesm | 237 | 1.0 | - | - | - (0) | - | - |
| retention | planning_studying | 327 | 0.979 | - | - | - (0) | - | - |
| retention | pmdata | 16 | 1.0 | - | - | - (0) | - | - |
| retention | procrastination_diaries | 763 | 0.925 | - | - | - (0) | - | - |
| retention | procrastination_phone | 198 | 0.99 | - | - | - (0) | - | - |
| retention | smartpa | 4 | 1.0 | - | - | - (0) | - | - |
| retention | staywell_mrt | 808 | 0.78 | - | - | - (0) | - | - |
| retention | stress_r01 | 79 | 0.987 | - | - | - (0) | - | - |
| retention | uic | 26 | 1.0 | - | - | - (0) | - | - |

Definitions:

- **enactment rate**: intentions met by the measured behavior / intentions (1 - intention-behavior gap)
- **lapse recovery**: lapses followed by an enacted intention within the next 2 intentions / lapses
- **prompt burden**: prompts or helper messages per day
- **reply latency**: median hours to reply
- **report rate**: answered asks / asks (EMA compliance)
- **retention**: any answer on days 21-29 of being asked

## The intention-behavior link (where intentions are rated)

Within a person: on days the intention is stronger than usual, is it done more? Across people: do stronger intenders do more? Gap: intentions in the upper half of the scale that were not carried out. Literature: r about 0.5; about half of intenders do not act. Where the target is the intention itself (Leichter Leben: done = did at least what was intended), "done" falls with strength by construction; read "amount done" there.

| Dataset | Intentions | People | Within person: done (rho) | Within person: amount done (rho) | Across people: done (rho, 95%) | Gap: strong intention, not done |
|---|---|---|---|---|---|---|
| leichter_leben | 1849 | 28 | -0.149 | 0.387 | -0.465 (-0.662 to -0.119) | 0.671 (1546) |
| planning_studying | 9034 | 352 | 0.008 | 0.067 | 0.328 (0.225 to 0.425) | 0.179 (8643) |
| stress_r01 | 12184 | 79 | 0.18 | 0.179 | 0.284 (0.066 to 0.489) | 0.377 (5844) |

## Do person-level scales predict behavior? (the intention-behavior gap)

First measurement of each scale vs what the person then did. Spearman rho across people, 95% interval by resampling people. An interval that crosses 0 is no evidence either way.

| Dataset | Scale | Predicts | People | rho (95%) |
|---|---|---|---|---|
| drink_less_mrt | alcohol_use_risk | report rate | 347 | -0.085 (-0.195 to 0.017) |
| habitwalk | activity_level | enactment rate | 35 | -0.071 (-0.412 to 0.291) |
| habitwalk | activity_level | report rate | 38 | -0.05 (-0.364 to 0.29) |
| habitwalk | habit_automaticity | enactment rate | 37 | 0.205 (-0.093 to 0.477) |
| habitwalk | habit_automaticity | report rate | 39 | 0.276 (-0.071 to 0.572) |
| heartsteps | activity_level | report rate | 37 | -0.126 (-0.469 to 0.236) |
| heartsteps | conscientiousness | report rate | 37 | 0.091 (-0.261 to 0.415) |
| heartsteps | self_efficacy | report rate | 37 | -0.206 (-0.537 to 0.141) |
| leichter_leben | activity_level | enactment rate | 28 | -0.082 (-0.456 to 0.351) |
| leichter_leben | activity_level | report rate | 28 | 0.039 (-0.354 to 0.385) |
| leichter_leben | alcohol_use | enactment rate | 23 | 0.139 (-0.274 to 0.503) |
| leichter_leben | alcohol_use | report rate | 23 | -0.315 (-0.68 to 0.09) |
| leichter_leben | compensatory_health_beliefs | enactment rate | 20 | 0.55 (0.164 to 0.78) |
| leichter_leben | compensatory_health_beliefs | report rate | 20 | 0.152 (-0.28 to 0.568) |
| leichter_leben | fatigue | enactment rate | 28 | 0.237 (-0.197 to 0.634) |
| leichter_leben | fatigue | report rate | 28 | 0.182 (-0.207 to 0.533) |
| leichter_leben | mood | enactment rate | 28 | -0.141 (-0.543 to 0.297) |
| leichter_leben | mood | report rate | 28 | -0.292 (-0.633 to 0.14) |
| leichter_leben | perceived_stress | enactment rate | 28 | -0.006 (-0.401 to 0.382) |
| leichter_leben | perceived_stress | report rate | 28 | -0.072 (-0.43 to 0.297) |
| leichter_leben | self_efficacy | enactment rate | 28 | -0.031 (-0.5 to 0.391) |
| leichter_leben | self_efficacy | report rate | 28 | -0.177 (-0.568 to 0.227) |
| leichter_leben | transfer_cognitions | enactment rate | 21 | -0.396 (-0.789 to 0.131) |
| leichter_leben | transfer_cognitions | report rate | 21 | -0.033 (-0.408 to 0.343) |
| leichter_leben | wellbeing | enactment rate | 27 | -0.132 (-0.53 to 0.345) |
| leichter_leben | wellbeing | report rate | 27 | -0.269 (-0.615 to 0.15) |
| leichter_leben | willpower_theory | enactment rate | 21 | 0.159 (-0.356 to 0.563) |
| leichter_leben | willpower_theory | report rate | 21 | 0.046 (-0.377 to 0.451) |
| lifesnaps | anxiety | enactment rate | 35 | -0.18 (-0.473 to 0.171) |
| lifesnaps | anxiety | report rate | 53 | -0.273 (-0.52 to -0.01) |
| lifesnaps | conscientiousness | enactment rate | 34 | 0.306 (-0.063 to 0.615) |
| lifesnaps | conscientiousness | report rate | 50 | 0.17 (-0.139 to 0.442) |
| lifesnaps | motivation_autonomy | enactment rate | 34 | 0.257 (-0.113 to 0.563) |
| lifesnaps | motivation_autonomy | report rate | 52 | -0.016 (-0.276 to 0.246) |
| lifesnaps | negative_affect | enactment rate | 33 | 0.017 (-0.361 to 0.406) |
| lifesnaps | negative_affect | report rate | 51 | 0.032 (-0.274 to 0.315) |
| lifesnaps | positive_affect | enactment rate | 33 | -0.0 (-0.363 to 0.376) |
| lifesnaps | positive_affect | report rate | 51 | -0.144 (-0.385 to 0.127) |
| lifesnaps | stage_of_change | enactment rate | 35 | 0.284 (-0.017 to 0.591) |
| lifesnaps | stage_of_change | report rate | 53 | -0.069 (-0.346 to 0.225) |
| openesm | negative_affect | report rate | 4221 | -0.076 (-0.108 to -0.046) |
| openesm | positive_affect | report rate | 2982 | -0.015 (-0.052 to 0.024) |
| planning_studying | behavioral_expectation | enactment rate | 325 | 0.149 (0.031 to 0.266) |
| planning_studying | behavioral_expectation | report rate | 341 | 0.111 (-0.003 to 0.22) |
| planning_studying | goal_commitment | enactment rate | 325 | 0.104 (-0.002 to 0.206) |
| planning_studying | goal_commitment | report rate | 341 | 0.133 (0.025 to 0.245) |
| planning_studying | goal_importance | enactment rate | 325 | 0.057 (-0.053 to 0.176) |
| planning_studying | goal_importance | report rate | 341 | 0.056 (-0.061 to 0.169) |
| planning_studying | self_efficacy | enactment rate | 325 | 0.131 (0.02 to 0.238) |
| planning_studying | self_efficacy | report rate | 341 | 0.112 (0.002 to 0.227) |
| pmdata | mood | report rate | 16 | -0.096 (-0.617 to 0.467) |
| pmdata | sleep_quality | report rate | 16 | 0.253 (-0.327 to 0.685) |
| pmdata | training_readiness | report rate | 16 | -0.096 (-0.513 to 0.359) |
| pmdata | wellness_fatigue | report rate | 16 | -0.293 (-0.706 to 0.198) |
| pmdata | wellness_soreness | report rate | 16 | -0.274 (-0.719 to 0.215) |
| pmdata | wellness_stress | report rate | 16 | 0.108 (-0.456 to 0.6) |
| procrastination_diaries | procrastination | enactment rate | 463 | -0.388 (-0.464 to -0.304) |
| procrastination_diaries | procrastination | report rate | 772 | -0.274 (-0.336 to -0.212) |
| procrastination_diaries | self_efficacy | enactment rate | 463 | 0.061 (-0.035 to 0.15) |
| procrastination_diaries | self_efficacy | report rate | 775 | -0.074 (-0.137 to -0.003) |
| procrastination_diaries | task_value | enactment rate | 463 | 0.132 (0.037 to 0.217) |
| procrastination_diaries | task_value | report rate | 775 | -0.024 (-0.096 to 0.049) |
| procrastination_phone | procrastination | report rate | 251 | -0.149 (-0.264 to -0.036) |
| smartpa | fatigue | enactment rate | 39 | -0.293 (-0.505 to 0.001) |
| smartpa | fatigue | report rate | 52 | 0.011 (-0.274 to 0.293) |
| smartpa | intention_strength | enactment rate | 39 | 0.155 (-0.136 to 0.451) |
| smartpa | intention_strength | report rate | 52 | -0.297 (-0.528 to -0.045) |
| smartpa | motivation | enactment rate | 39 | 0.172 (-0.137 to 0.442) |
| smartpa | motivation | report rate | 52 | -0.206 (-0.491 to 0.096) |
| smartpa | negative_affect | enactment rate | 39 | 0.05 (-0.266 to 0.378) |
| smartpa | negative_affect | report rate | 52 | 0.371 (0.121 to 0.591) |
| smartpa | perceived_barriers | enactment rate | 39 | 0.331 (-0.002 to 0.631) |
| smartpa | perceived_barriers | report rate | 52 | -0.063 (-0.349 to 0.183) |
| smartpa | perceived_stress | enactment rate | 39 | 0.078 (-0.295 to 0.445) |
| smartpa | perceived_stress | report rate | 52 | -0.097 (-0.373 to 0.214) |
| smartpa | positive_affect | enactment rate | 39 | 0.146 (-0.172 to 0.418) |
| smartpa | positive_affect | report rate | 52 | 0.029 (-0.266 to 0.316) |
| smoking_lapse_ema | abstinence_motivation | enactment rate | 38 | 0.372 (0.063 to 0.636) |
| smoking_lapse_ema | abstinence_motivation | report rate | 38 | 0.372 (0.058 to 0.607) |
| smoking_lapse_ema | craving | enactment rate | 38 | -0.174 (-0.431 to 0.09) |
| smoking_lapse_ema | craving | report rate | 38 | 0.011 (-0.307 to 0.333) |
| smoking_lapse_ema | mood_item | enactment rate | 38 | -0.036 (-0.327 to 0.25) |
| smoking_lapse_ema | mood_item | report rate | 38 | 0.137 (-0.17 to 0.466) |
| smoking_lapse_ema | perceived_stress | enactment rate | 38 | -0.077 (-0.346 to 0.218) |
| smoking_lapse_ema | perceived_stress | report rate | 38 | -0.169 (-0.5 to 0.166) |
| smoking_lapse_ema | self_efficacy | enactment rate | 38 | 0.368 (0.061 to 0.633) |
| smoking_lapse_ema | self_efficacy | report rate | 38 | 0.07 (-0.256 to 0.394) |
| staywell_mrt | mood | report rate | 740 | 0.053 (-0.014 to 0.13) |
| stress_r01 | activity_level | enactment rate | 79 | 0.104 (-0.116 to 0.328) |
| stress_r01 | activity_level | report rate | 79 | 0.204 (-0.03 to 0.398) |
| stress_r01 | anticipated_stress | enactment rate | 79 | -0.005 (-0.219 to 0.205) |
| stress_r01 | anticipated_stress | report rate | 79 | -0.167 (-0.346 to 0.03) |
| stress_r01 | anxiety | enactment rate | 79 | 0.004 (-0.218 to 0.227) |
| stress_r01 | anxiety | report rate | 79 | -0.225 (-0.421 to 0.006) |
| stress_r01 | anxiety_sensitivity | enactment rate | 77 | -0.048 (-0.278 to 0.169) |
| stress_r01 | anxiety_sensitivity | report rate | 77 | -0.053 (-0.273 to 0.161) |
| stress_r01 | life_events | enactment rate | 79 | -0.263 (-0.458 to -0.047) |
| stress_r01 | life_events | report rate | 79 | 0.009 (-0.188 to 0.212) |
| stress_r01 | mastery | enactment rate | 79 | 0.01 (-0.235 to 0.232) |
| stress_r01 | mastery | report rate | 79 | -0.225 (-0.415 to -0.017) |
| stress_r01 | optimism | enactment rate | 78 | -0.085 (-0.296 to 0.153) |
| stress_r01 | optimism | report rate | 78 | 0.191 (-0.015 to 0.404) |
| stress_r01 | perceived_stress | enactment rate | 79 | -0.04 (-0.266 to 0.173) |
| stress_r01 | perceived_stress | report rate | 79 | -0.132 (-0.337 to 0.08) |
| stress_r01 | self_esteem | enactment rate | 79 | -0.061 (-0.262 to 0.164) |
| stress_r01 | self_esteem | report rate | 79 | 0.22 (-0.008 to 0.42) |
| stress_r01 | social_support | enactment rate | 79 | -0.168 (-0.391 to 0.042) |
| stress_r01 | social_support | report rate | 79 | 0.129 (-0.101 to 0.35) |
