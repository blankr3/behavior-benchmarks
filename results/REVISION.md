# Corrected analyses: dropout, and what counts as an intention

> **Status, Dec 6, 2026.** These redo the analyses that [GAPS.md](../docs/GAPS.md) items 6 and 7 found wrong. They use the datasets that could be rebuilt on the machine that ran them (49 of 49); 16 of those have enough asks or intentions per person to enter at least one table. The questions were chosen after seeing the data. Code: `scripts/revision.py`.

## 1. Is engagement stable, once dropout is taken out?

Spearman rho across people. "Everyone" repeats the earlier method on the same datasets, for comparison. Enactment rate includes only self-set daily or weekly intentions (excluding course deadlines and Goodreads wishlists).

| What | Who | Dataset | People | Estimate (95%) |
|---|---|---|---|---|
| report rate, days 0-13 vs 14-27 | everyone | drink_less_mrt | 342 | 0.627 (0.543 to 0.693) |
| report rate, days 0-13 vs 14-27 | still active on day 28 or later | drink_less_mrt | 19 | 0.339 (-0.153 to 0.802) |
| report rate, days 0-13 vs 14-27 | everyone | habitwalk | 40 | 0.743 (0.532 to 0.873) |
| report rate, days 0-13 vs 14-27 | still active on day 28 or later | habitwalk | 35 | 0.653 (0.333 to 0.83) |
| report rate, days 0-13 vs 14-27 | everyone | heartsteps | 37 | 0.668 (0.398 to 0.853) |
| report rate, days 0-13 vs 14-27 | still active on day 28 or later | heartsteps | 37 | 0.668 (0.371 to 0.854) |
| report rate, days 0-13 vs 14-27 | everyone | leichter_leben | 28 | 0.649 (0.395 to 0.845) |
| report rate, days 0-13 vs 14-27 | still active on day 28 or later | leichter_leben | 24 | 0.669 (0.376 to 0.858) |
| report rate, days 0-13 vs 14-27 | everyone | lifesnaps | 71 | 0.805 (0.69 to 0.89) |
| report rate, days 0-13 vs 14-27 | still active on day 28 or later | lifesnaps | 52 | 0.636 (0.409 to 0.814) |
| report rate, days 0-13 vs 14-27 | everyone | openesm | 734 | 0.821 (0.791 to 0.848) |
| report rate, days 0-13 vs 14-27 | still active on day 28 or later | openesm | 234 | 0.722 (0.637 to 0.787) |
| report rate, days 0-13 vs 14-27 | everyone | planning_studying | 332 | 0.588 (0.506 to 0.66) |
| report rate, days 0-13 vs 14-27 | still active on day 28 or later | planning_studying | 308 | 0.543 (0.454 to 0.629) |
| report rate, days 0-13 vs 14-27 | everyone | pmdata | 16 | 0.529 (0.135 to 0.813) |
| report rate, days 0-13 vs 14-27 | still active on day 28 or later | pmdata | 16 | 0.529 (0.058 to 0.798) |
| report rate, days 0-13 vs 14-27 | everyone | procrastination_diaries | 565 | 0.621 (0.565 to 0.68) |
| report rate, days 0-13 vs 14-27 | still active on day 28 or later | procrastination_diaries | 531 | 0.574 (0.506 to 0.639) |
| report rate, days 0-13 vs 14-27 | everyone | procrastination_phone | 203 | 0.733 (0.644 to 0.796) |
| report rate, days 0-13 vs 14-27 | still active on day 28 or later | procrastination_phone | 187 | 0.733 (0.637 to 0.806) |
| report rate, days 0-13 vs 14-27 | everyone | smartpa | 52 | 0.887 (0.772 to 0.945) |
| report rate, days 0-13 vs 14-27 | everyone | staywell_mrt | 810 | 0.725 (0.685 to 0.768) |
| report rate, days 0-13 vs 14-27 | still active on day 28 or later | staywell_mrt | 647 | 0.529 (0.464 to 0.592) |
| report rate, days 0-13 vs 14-27 | everyone | stress_r01 | 79 | 0.6 (0.401 to 0.731) |
| report rate, days 0-13 vs 14-27 | still active on day 28 or later | stress_r01 | 79 | 0.6 (0.426 to 0.738) |
| report rate, days 0-13 vs 14-27 | everyone | uic | 25 | 0.631 (0.307 to 0.845) |
| report rate, days 0-13 vs 14-27 | still active on day 28 or later | uic | 24 | 0.636 (0.302 to 0.862) |
| enactment rate, days 0-13 vs 14-27 | everyone | habitwalk | 33 | 0.605 (0.261 to 0.801) |
| enactment rate, days 0-13 vs 14-27 | still active on day 28 or later | habitwalk | 33 | 0.605 (0.345 to 0.817) |
| enactment rate, days 0-13 vs 14-27 | everyone | leichter_leben | 26 | 0.521 (0.157 to 0.789) |
| enactment rate, days 0-13 vs 14-27 | still active on day 28 or later | leichter_leben | 23 | 0.559 (0.061 to 0.829) |
| enactment rate, days 0-13 vs 14-27 | everyone | lifesnaps | 23 | 0.597 (0.179 to 0.837) |
| enactment rate, days 0-13 vs 14-27 | still active on day 28 or later | lifesnaps | 21 | 0.595 (0.188 to 0.881) |
| enactment rate, days 0-13 vs 14-27 | everyone | planning_studying | 299 | 0.558 (0.471 to 0.639) |
| enactment rate, days 0-13 vs 14-27 | still active on day 28 or later | planning_studying | 288 | 0.529 (0.435 to 0.617) |
| enactment rate, days 0-13 vs 14-27 | everyone | procrastination_diaries | 327 | 0.751 (0.691 to 0.801) |
| enactment rate, days 0-13 vs 14-27 | still active on day 28 or later | procrastination_diaries | 320 | 0.755 (0.689 to 0.8) |
| enactment rate, days 0-13 vs 14-27 | everyone | stress_r01 | 67 | 0.535 (0.323 to 0.683) |
| enactment rate, days 0-13 vs 14-27 | still active on day 28 or later | stress_r01 | 67 | 0.535 (0.336 to 0.71) |

Pooled (random effects):

| What | Who | Datasets | Pooled (95%) | A new dataset (95% prediction) |
|---|---|---|---|---|
| report rate, days 0-13 vs 14-27 | everyone | 14 | **0.705** (0.632 to 0.765) | 0.421 to 0.863 |
| report rate, days 0-13 vs 14-27 | still active on day 28 or later | 13 | **0.615** (0.551 to 0.671) | 0.448 to 0.74 |
| enactment rate, days 0-13 vs 14-27 | everyone | 6 | **0.616** (0.441 to 0.745) | 0.154 to 0.857 |
| enactment rate, days 0-13 vs 14-27 | still active on day 28 or later | 6 | **0.614** (0.414 to 0.758) | 0.071 to 0.877 |

## 2. Dropout on its own

AUROC: 0.5 = the week-1 rate tells nothing. The first AUROC is still partly mechanical: someone who answered nothing in week 1 has often already left.

| What | Who | Dataset | People | Estimate (95%) |
|---|---|---|---|---|
| share with no answer from day 28 on, of people still being asked | asked on day 28 or later | drink_less_mrt | 209 | 0.923 |
| share with no answer from day 28 on, of people still being asked | asked on day 28 or later | habitwalk | 40 | 0.15 |
| share with no answer from day 28 on, of people still being asked | asked on day 28 or later | heartsteps | 37 | 0.0 |
| share with no answer from day 28 on, of people still being asked | asked on day 28 or later | leichter_leben | 28 | 0.143 |
| share with no answer from day 28 on, of people still being asked | asked on day 28 or later | lifesnaps | 71 | 0.282 |
| share with no answer from day 28 on, of people still being asked | asked on day 28 or later | openesm | 234 | 0.0 |
| share with no answer from day 28 on, of people still being asked | asked on day 28 or later | planning_studying | 309 | 0.003 |
| share with no answer from day 28 on, of people still being asked | asked on day 28 or later | pmdata | 16 | 0.0 |
| share with no answer from day 28 on, of people still being asked | asked on day 28 or later | procrastination_diaries | 557 | 0.043 |
| share with no answer from day 28 on, of people still being asked | asked on day 28 or later | procrastination_phone | 192 | 0.021 |
| share with no answer from day 28 on, of people still being asked | asked on day 28 or later | staywell_mrt | 801 | 0.192 |
| share with no answer from day 28 on, of people still being asked | asked on day 28 or later | stress_r01 | 79 | 0.0 |
| share with no answer from day 28 on, of people still being asked | asked on day 28 or later | uic | 25 | 0.0 |
| week-1 answer rate tells who is gone by day 28 (AUROC) | asked on day 28 or later | drink_less_mrt | 209 | 0.779 (0.657 to 0.887) |
| week-1 answer rate tells who is gone by day 28 (AUROC) | asked on day 28 or later | lifesnaps | 71 | 0.779 (0.665 to 0.874) |
| week-1 answer rate tells who is gone by day 28 (AUROC) | asked on day 28 or later | procrastination_diaries | 557 | 0.904 (0.827 to 0.968) |
| week-1 answer rate tells who is gone by day 28 (AUROC) | asked on day 28 or later | staywell_mrt | 801 | 0.878 (0.839 to 0.91) |
| week-1 answer rate tells who answers under half in weeks 2-4 (AUROC) | still active on day 28 or later | heartsteps | 37 | 0.729 (0.561 to 0.898) |
| week-1 answer rate tells who answers under half in weeks 2-4 (AUROC) | still active on day 28 or later | lifesnaps | 52 | 0.864 (0.704 to 0.968) |
| week-1 answer rate tells who answers under half in weeks 2-4 (AUROC) | still active on day 28 or later | openesm | 234 | 0.904 (0.832 to 0.962) |
| week-1 answer rate tells who answers under half in weeks 2-4 (AUROC) | still active on day 28 or later | planning_studying | 308 | 0.872 (0.809 to 0.932) |
| week-1 answer rate tells who answers under half in weeks 2-4 (AUROC) | still active on day 28 or later | staywell_mrt | 647 | 0.861 (0.821 to 0.902) |

Pooled (random effects):

| What | Who | Datasets | Pooled (95%) | A new dataset (95% prediction) |
|---|---|---|---|---|
| week-1 answer rate tells who is gone by day 28 (AUROC) | asked on day 28 or later | 4 | **0.843** (0.717 to 0.919) | 0.465 to 0.971 |
| week-1 answer rate tells who answers under half in weeks 2-4 (AUROC) | still active on day 28 or later | 5 | **0.861** (0.81 to 0.9) | 0.802 to 0.905 |

## 3. After three misses in a row

The share of such runs after which the person never answers again. The earlier figure counted runs near the end of a person's data, where "never again" is nearly certain.

| What | Who | Dataset | People | Estimate (95%) |
|---|---|---|---|---|
| never answers again after 3+ misses in a row | every run of 3+ misses | drink_less_mrt | 336 | 0.837 (0.807 to 0.867) |
| never answers again after 3+ misses in a row | runs with 14+ more asks over 14+ more days | drink_less_mrt | 187 | 0.77 (0.698 to 0.822) |
| never answers again after 3+ misses in a row | every run of 3+ misses | habitwalk | 33 | 0.681 (0.54 to 0.798) |
| never answers again after 3+ misses in a row | runs with 14+ more asks over 14+ more days | habitwalk | 33 | 0.64 (0.46 to 0.769) |
| never answers again after 3+ misses in a row | every run of 3+ misses | heartsteps | 33 | 0.032 (0.0 to 0.078) |
| never answers again after 3+ misses in a row | runs with 14+ more asks over 14+ more days | heartsteps | 32 | 0.0 (0.0 to 0.0) |
| never answers again after 3+ misses in a row | every run of 3+ misses | leichter_leben | 17 | 0.693 (0.509 to 0.801) |
| never answers again after 3+ misses in a row | runs with 14+ more asks over 14+ more days | leichter_leben | 16 | 0.53 (0.348 to 0.693) |
| never answers again after 3+ misses in a row | every run of 3+ misses | lifesnaps | 53 | 0.64 (0.513 to 0.762) |
| never answers again after 3+ misses in a row | runs with 14+ more asks over 14+ more days | lifesnaps | 51 | 0.571 (0.423 to 0.702) |
| never answers again after 3+ misses in a row | every run of 3+ misses | openesm | 2607 | 0.281 (0.258 to 0.306) |
| never answers again after 3+ misses in a row | runs with 14+ more asks over 14+ more days | openesm | 289 | 0.024 (0.0 to 0.071) |
| never answers again after 3+ misses in a row | every run of 3+ misses | planning_studying | 139 | 0.066 (0.009 to 0.129) |
| never answers again after 3+ misses in a row | runs with 14+ more asks over 14+ more days | planning_studying | 85 | 0.024 (0.0 to 0.061) |
| never answers again after 3+ misses in a row | every run of 3+ misses | procrastination_diaries | 181 | 0.613 (0.505 to 0.729) |
| never answers again after 3+ misses in a row | runs with 14+ more asks over 14+ more days | procrastination_diaries | 113 | 0.405 (0.267 to 0.584) |
| never answers again after 3+ misses in a row | every run of 3+ misses | procrastination_phone | 128 | 0.079 (0.012 to 0.153) |
| never answers again after 3+ misses in a row | runs with 14+ more asks over 14+ more days | procrastination_phone | 100 | 0.0 (0.0 to 0.0) |
| never answers again after 3+ misses in a row | every run of 3+ misses | smartpa | 34 | 0.752 (0.562 to 0.861) |
| never answers again after 3+ misses in a row | runs with 14+ more asks over 14+ more days | smartpa | 15 | 0.545 (0.244 to 0.741) |
| never answers again after 3+ misses in a row | every run of 3+ misses | smoking_lapse_ema | 36 | 0.018 (0.0 to 0.053) |
| never answers again after 3+ misses in a row | every run of 3+ misses | staywell_mrt | 649 | 0.703 (0.662 to 0.739) |
| never answers again after 3+ misses in a row | runs with 14+ more asks over 14+ more days | staywell_mrt | 514 | 0.652 (0.61 to 0.695) |
| never answers again after 3+ misses in a row | every run of 3+ misses | stress_r01 | 79 | 0.028 (0.006 to 0.051) |
| never answers again after 3+ misses in a row | runs with 14+ more asks over 14+ more days | stress_r01 | 79 | 0.012 (0.0 to 0.024) |
| never answers again after 3+ misses in a row | every run of 3+ misses | uic | 24 | 0.011 (0.0 to 0.043) |
| never answers again after 3+ misses in a row | runs with 14+ more asks over 14+ more days | uic | 23 | 0.0 (0.0 to 0.0) |
| never answers again after 3+ misses in a row | every run of 3+ misses | wealth_ema | 598 | 0.027 (0.01 to 0.047) |

## 4. Self-set intentions only, past rate from resolved intentions only

Leaves out course deadlines, books shelved to read and goals set by a coach or a bot. "Within each person" is the mean of per-person AUROCs for people with 10+ intentions and both outcomes; a value under 0.5 there is expected by construction (within one person, a run of successes raises the past rate just before a failure), so read it as "no day-level signal", not as a reversed effect.

| What | Who | Dataset | People | Estimate (95%) |
|---|---|---|---|---|
| past rate tells whether the next self-set intention is carried out (AUROC) | across everyone: mostly who follows through | habitwalk | 37 | 0.776 (0.718 to 0.817) |
| past rate tells whether the next self-set intention is carried out (AUROC) | within each person: which day | habitwalk | 36 | 0.522 (0.468 to 0.58) |
| past rate tells whether the next self-set intention is carried out (AUROC) | across everyone: mostly who follows through | leichter_leben | 28 | 0.59 (0.529 to 0.631) |
| past rate tells whether the next self-set intention is carried out (AUROC) | within each person: which day | leichter_leben | 26 | 0.366 (0.331 to 0.393) |
| past rate tells whether the next self-set intention is carried out (AUROC) | across everyone: mostly who follows through | lifesnaps | 47 | 0.718 (0.638 to 0.767) |
| past rate tells whether the next self-set intention is carried out (AUROC) | within each person: which day | lifesnaps | 31 | 0.36 (0.311 to 0.407) |
| past rate tells whether the next self-set intention is carried out (AUROC) | across everyone: mostly who follows through | planning_studying | 344 | 0.821 (0.796 to 0.845) |
| past rate tells whether the next self-set intention is carried out (AUROC) | within each person: which day | planning_studying | 250 | 0.419 (0.391 to 0.446) |
| past rate tells whether the next self-set intention is carried out (AUROC) | across everyone: mostly who follows through | procrastination_diaries | 495 | 0.779 (0.759 to 0.795) |
| past rate tells whether the next self-set intention is carried out (AUROC) | within each person: which day | procrastination_diaries | 410 | 0.376 (0.355 to 0.39) |
| past rate tells whether the next self-set intention is carried out (AUROC) | across everyone: mostly who follows through | smartpa | 26 | 0.715 (0.6 to 0.801) |
| past rate tells whether the next self-set intention is carried out (AUROC) | across everyone: mostly who follows through | smoking_lapse_ema | 38 | 0.927 (0.866 to 0.966) |
| past rate tells whether the next self-set intention is carried out (AUROC) | across everyone: mostly who follows through | stress_r01 | 79 | 0.704 (0.665 to 0.736) |
| past rate tells whether the next self-set intention is carried out (AUROC) | within each person: which day | stress_r01 | 77 | 0.472 (0.446 to 0.495) |

Pooled (random effects):

| What | Who | Datasets | Pooled (95%) | A new dataset (95% prediction) |
|---|---|---|---|---|
| past rate tells whether the next self-set intention is carried out (AUROC) | across everyone: mostly who follows through | 8 | **0.758** (0.661 to 0.833) | 0.512 to 0.903 |
| past rate tells whether the next self-set intention is carried out (AUROC) | within each person: which day | 6 | **0.417** (0.352 to 0.484) | 0.268 to 0.582 |

