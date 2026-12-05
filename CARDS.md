# Metric cards: how much signal each metric carries

Reliability = odd vs even days, stepped up to full length (Spearman-Brown): the share of the difference between people that is real, not day-to-day noise. 0.7 or more is usually needed to compare people; 0.9 to act on one person. Test-retest = days 0–13 vs 14–27. Code: `scripts/cards.py`.

| Metric | Dataset | People | Mean | SD | At 0 / at 1 | Reliability | Test-retest | Read |
|---|---|---|---|---|---|---|---|---|
| enactment rate | lifesnaps | 41 | 0.755 | 0.207 | 0.0 / 0.146 | 0.842 (40) | 0.597 | usable for groups |
| lapse recovery | lifesnaps | 28 | 0.876 | 0.171 | 0.0 / 0.5 | 0.742 (24) | -0.269 | usable for groups |
| prompt burden | heartsteps | 37 | 2.366 | 0.309 | - | 0.594 (37) | 0.233 | noisy |
| prompt burden | uic | 26 | 1.527 | 0.541 | - | 0.707 (26) | 0.542 | usable for groups |
| reply latency | uic | 26 | 0.137 | 0.141 | 0.0 / 0.0 | 0.615 (26) | 0.341 | noisy |
| report rate | heartsteps | 37 | 0.508 | 0.193 | 0.0 / 0.0 | 0.935 (37) | 0.66 | strong |
| report rate | lifesnaps | 71 | 0.484 | 0.378 | 0.113 / 0.028 | 0.99 (71) | 0.805 | strong |
| report rate | uic | 26 | 0.603 | 0.128 | 0.0 / 0.0 | 0.78 (26) | 0.631 | usable for groups |
| retention | heartsteps | 37 | 1.0 | - | - | - (0) | - | - |
| retention | lifesnaps | 71 | 0.648 | - | - | - (0) | - | - |
| retention | uic | 26 | 1.0 | - | - | - (0) | - | - |

Definitions:

- **enactment rate**: intentions met by the measured behavior / intentions (1 - intention-behavior gap)
- **lapse recovery**: lapses followed by an enacted intention within the next 2 intentions / lapses
- **prompt burden**: prompts or helper messages per day
- **reply latency**: median hours to reply
- **report rate**: answered asks / asks (EMA compliance)
- **retention**: any answer on days 21-29 of being asked

## Do person-level scales predict behavior? (the intention-behavior gap)

First measurement of each scale vs what the person then did. Spearman rho across people, 95% interval by resampling people. An interval that crosses 0 is no evidence either way.

| Dataset | Scale | Predicts | People | rho (95%) |
|---|---|---|---|---|
| heartsteps | activity_level | report rate | 37 | -0.126 (-0.489 to 0.219) |
| heartsteps | conscientiousness | report rate | 37 | 0.091 (-0.232 to 0.437) |
| heartsteps | self_efficacy | report rate | 37 | -0.206 (-0.523 to 0.166) |
| lifesnaps | anxiety | enactment rate | 35 | -0.18 (-0.457 to 0.178) |
| lifesnaps | anxiety | report rate | 53 | -0.273 (-0.538 to 0.005) |
| lifesnaps | conscientiousness | enactment rate | 34 | 0.306 (-0.039 to 0.637) |
| lifesnaps | conscientiousness | report rate | 50 | 0.17 (-0.116 to 0.45) |
| lifesnaps | motivation_autonomy | enactment rate | 34 | 0.257 (-0.104 to 0.582) |
| lifesnaps | motivation_autonomy | report rate | 52 | -0.016 (-0.298 to 0.274) |
| lifesnaps | negative_affect | enactment rate | 33 | 0.017 (-0.309 to 0.377) |
| lifesnaps | negative_affect | report rate | 51 | 0.032 (-0.283 to 0.306) |
| lifesnaps | positive_affect | enactment rate | 33 | -0.0 (-0.39 to 0.365) |
| lifesnaps | positive_affect | report rate | 51 | -0.144 (-0.411 to 0.098) |
| lifesnaps | stage_of_change | enactment rate | 35 | 0.284 (-0.039 to 0.577) |
| lifesnaps | stage_of_change | report rate | 53 | -0.069 (-0.372 to 0.224) |
