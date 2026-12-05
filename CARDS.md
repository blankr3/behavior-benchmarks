# Metric cards: how much signal each metric carries

Reliability = odd vs even days, stepped up to full length (Spearman-Brown): the share of the difference between people that is real, not day-to-day noise. 0.7 or more is usually needed to compare people; 0.9 to act on one person. Test-retest = days 0–13 vs 14–27. Code: `scripts/cards.py`.

| Metric | Dataset | People | Mean | SD | At 0 / at 1 | Reliability | Test-retest | Read |
|---|---|---|---|---|---|---|---|---|
| enactment rate | leichter_leben | 28 | 0.354 | 0.131 | 0.0 / 0.0 | 0.755 (28) | 0.521 | usable for groups |
| enactment rate | lifesnaps | 41 | 0.755 | 0.207 | 0.0 / 0.146 | 0.842 (40) | 0.597 | usable for groups |
| enactment rate | oulad | 21650 | 0.369 | 0.361 | 0.299 / 0.124 | 0.866 (11738) | - | usable for groups |
| enactment rate | stress_r01 | 79 | 0.523 | 0.195 | 0.0 / 0.0 | 0.951 (79) | 0.528 | strong |
| lapse recovery | leichter_leben | 28 | 0.535 | 0.191 | 0.0 / 0.0 | 0.781 (28) | 0.664 | usable for groups |
| lapse recovery | lifesnaps | 28 | 0.876 | 0.171 | 0.0 / 0.5 | 0.742 (24) | -0.269 | usable for groups |
| lapse recovery | oulad | 18073 | 0.223 | 0.34 | 0.603 / 0.095 | 0.845 (14022) | - | usable for groups |
| lapse recovery | stress_r01 | 78 | 0.695 | 0.211 | 0.0 / 0.077 | 0.94 (76) | 0.364 | strong |
| prompt burden | drink_less_mrt | 349 | 0.591 | 0.085 | 0.0 / 0.0 | 0.0 (349) | -0.019 | mostly noise |
| prompt burden | heartsteps | 37 | 2.366 | 0.309 | - | 0.594 (37) | 0.233 | noisy |
| prompt burden | oralytics_pilot | 9 | 0.798 | 0.081 | 0.0 / 0.0 | 0.0 (9) | -0.349 | mostly noise |
| prompt burden | uic | 26 | 1.527 | 0.541 | - | 0.707 (26) | 0.542 | usable for groups |
| reply latency | drink_less_mrt | 14 | 0.213 | 0.15 | 0.0 / 0.0 | 0.446 (12) | 0.273 | mostly noise |
| reply latency | leichter_leben | 28 | 0.208 | 0.204 | 0.0 / 0.0 | 0.819 (27) | 0.331 | usable for groups |
| reply latency | uic | 26 | 0.137 | 0.141 | 0.0 / 0.0 | 0.615 (26) | 0.341 | noisy |
| report rate | drink_less_mrt | 347 | 0.128 | 0.173 | 0.403 / 0.0 | 0.792 (340) | 0.614 | usable for groups |
| report rate | heartsteps | 37 | 0.508 | 0.193 | 0.0 / 0.0 | 0.935 (37) | 0.66 | strong |
| report rate | leichter_leben | 28 | 0.689 | 0.266 | 0.0 / 0.071 | 0.968 (28) | 0.649 | strong |
| report rate | lifesnaps | 71 | 0.484 | 0.378 | 0.113 / 0.028 | 0.99 (71) | 0.805 | strong |
| report rate | stress_r01 | 79 | 0.646 | 0.201 | 0.0 / 0.0 | 0.993 (79) | 0.607 | strong |
| report rate | uic | 26 | 0.603 | 0.128 | 0.0 / 0.0 | 0.78 (26) | 0.631 | usable for groups |
| report rate | wealth_ema | 626 | 0.634 | 0.191 | 0.003 / 0.0 | 0.905 (626) | - | strong |
| retention | drink_less_mrt | 349 | 0.252 | - | - | - (0) | - | - |
| retention | heartsteps | 37 | 1.0 | - | - | - (0) | - | - |
| retention | leichter_leben | 28 | 1.0 | - | - | - (0) | - | - |
| retention | lifesnaps | 71 | 0.648 | - | - | - (0) | - | - |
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
| leichter_leben | 1849 | 28 | -0.149 | 0.387 | -0.465 (-0.659 to -0.142) | 0.671 (1546) |
| stress_r01 | 12184 | 79 | 0.18 | 0.179 | 0.284 (0.052 to 0.485) | 0.377 (5844) |

## Do person-level scales predict behavior? (the intention-behavior gap)

First measurement of each scale vs what the person then did. Spearman rho across people, 95% interval by resampling people. An interval that crosses 0 is no evidence either way.

| Dataset | Scale | Predicts | People | rho (95%) |
|---|---|---|---|---|
| drink_less_mrt | alcohol_use_risk | report rate | 347 | -0.085 (-0.195 to 0.017) |
| heartsteps | activity_level | report rate | 37 | -0.126 (-0.483 to 0.241) |
| heartsteps | conscientiousness | report rate | 37 | 0.091 (-0.24 to 0.415) |
| heartsteps | self_efficacy | report rate | 37 | -0.206 (-0.529 to 0.139) |
| leichter_leben | activity_level | enactment rate | 28 | -0.082 (-0.451 to 0.323) |
| leichter_leben | activity_level | report rate | 28 | 0.039 (-0.344 to 0.432) |
| leichter_leben | alcohol_use | enactment rate | 23 | 0.139 (-0.261 to 0.492) |
| leichter_leben | alcohol_use | report rate | 23 | -0.315 (-0.701 to 0.114) |
| leichter_leben | compensatory_health_beliefs | enactment rate | 20 | 0.55 (0.162 to 0.767) |
| leichter_leben | compensatory_health_beliefs | report rate | 20 | 0.152 (-0.304 to 0.568) |
| leichter_leben | fatigue | enactment rate | 28 | 0.237 (-0.237 to 0.662) |
| leichter_leben | fatigue | report rate | 28 | 0.182 (-0.218 to 0.529) |
| leichter_leben | mood | enactment rate | 28 | -0.141 (-0.563 to 0.265) |
| leichter_leben | mood | report rate | 28 | -0.292 (-0.624 to 0.089) |
| leichter_leben | perceived_stress | enactment rate | 28 | -0.006 (-0.401 to 0.379) |
| leichter_leben | perceived_stress | report rate | 28 | -0.072 (-0.436 to 0.308) |
| leichter_leben | self_efficacy | enactment rate | 28 | -0.031 (-0.446 to 0.406) |
| leichter_leben | self_efficacy | report rate | 28 | -0.177 (-0.553 to 0.25) |
| leichter_leben | transfer_cognitions | enactment rate | 21 | -0.396 (-0.773 to 0.114) |
| leichter_leben | transfer_cognitions | report rate | 21 | -0.033 (-0.401 to 0.369) |
| leichter_leben | wellbeing | enactment rate | 27 | -0.132 (-0.582 to 0.314) |
| leichter_leben | wellbeing | report rate | 27 | -0.269 (-0.606 to 0.108) |
| leichter_leben | willpower_theory | enactment rate | 21 | 0.159 (-0.32 to 0.628) |
| leichter_leben | willpower_theory | report rate | 21 | 0.046 (-0.362 to 0.454) |
| lifesnaps | anxiety | enactment rate | 35 | -0.18 (-0.488 to 0.142) |
| lifesnaps | anxiety | report rate | 53 | -0.273 (-0.516 to -0.006) |
| lifesnaps | conscientiousness | enactment rate | 34 | 0.306 (-0.058 to 0.619) |
| lifesnaps | conscientiousness | report rate | 50 | 0.17 (-0.119 to 0.468) |
| lifesnaps | motivation_autonomy | enactment rate | 34 | 0.257 (-0.107 to 0.572) |
| lifesnaps | motivation_autonomy | report rate | 52 | -0.016 (-0.301 to 0.256) |
| lifesnaps | negative_affect | enactment rate | 33 | 0.017 (-0.347 to 0.36) |
| lifesnaps | negative_affect | report rate | 51 | 0.032 (-0.271 to 0.329) |
| lifesnaps | positive_affect | enactment rate | 33 | -0.0 (-0.329 to 0.37) |
| lifesnaps | positive_affect | report rate | 51 | -0.144 (-0.385 to 0.116) |
| lifesnaps | stage_of_change | enactment rate | 35 | 0.284 (-0.013 to 0.558) |
| lifesnaps | stage_of_change | report rate | 53 | -0.069 (-0.343 to 0.222) |
| stress_r01 | activity_level | enactment rate | 79 | 0.104 (-0.146 to 0.347) |
| stress_r01 | activity_level | report rate | 79 | 0.204 (-0.031 to 0.397) |
| stress_r01 | anticipated_stress | enactment rate | 79 | -0.005 (-0.214 to 0.213) |
| stress_r01 | anticipated_stress | report rate | 79 | -0.167 (-0.346 to 0.036) |
| stress_r01 | anxiety | enactment rate | 79 | 0.004 (-0.223 to 0.239) |
| stress_r01 | anxiety | report rate | 79 | -0.225 (-0.439 to -0.022) |
| stress_r01 | anxiety_sensitivity | enactment rate | 77 | -0.048 (-0.26 to 0.181) |
| stress_r01 | anxiety_sensitivity | report rate | 77 | -0.053 (-0.271 to 0.161) |
| stress_r01 | life_events | enactment rate | 79 | -0.263 (-0.454 to -0.049) |
| stress_r01 | life_events | report rate | 79 | 0.009 (-0.196 to 0.228) |
| stress_r01 | mastery | enactment rate | 79 | 0.01 (-0.193 to 0.234) |
| stress_r01 | mastery | report rate | 79 | -0.225 (-0.406 to -0.016) |
| stress_r01 | optimism | enactment rate | 78 | -0.085 (-0.314 to 0.133) |
| stress_r01 | optimism | report rate | 78 | 0.191 (-0.03 to 0.382) |
| stress_r01 | perceived_stress | enactment rate | 79 | -0.04 (-0.256 to 0.191) |
| stress_r01 | perceived_stress | report rate | 79 | -0.132 (-0.336 to 0.081) |
| stress_r01 | self_esteem | enactment rate | 79 | -0.061 (-0.27 to 0.149) |
| stress_r01 | self_esteem | report rate | 79 | 0.22 (0.011 to 0.417) |
| stress_r01 | social_support | enactment rate | 79 | -0.168 (-0.365 to 0.046) |
| stress_r01 | social_support | report rate | 79 | 0.129 (-0.103 to 0.346) |
