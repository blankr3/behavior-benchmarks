# Corrected analyses: dropout, and what counts as an intention

> **Status, Dec 6, 2026.** These redo the analyses that [GAPS.md](../docs/GAPS.md) items 6 and 7 found wrong. They use the datasets that could be rebuilt on the machine that ran them (48 of 49); 17 of those have enough asks or intentions per person to enter at least one table. The questions were chosen after seeing the data. Code: `scripts/revision.py`.

## 1. Is engagement stable, once dropout is taken out?

Spearman rho across people. "Everyone" repeats the earlier method on the same datasets, for comparison.

| What | Who | Dataset | People | Estimate (95%) |
|---|---|---|---|---|
| report rate, days 0-13 vs 14-27 | everyone | drink_less_mrt | 342 | 0.627 (0.546 to 0.691) |
| report rate, days 0-13 vs 14-27 | still active on day 28 or later | drink_less_mrt | 19 | 0.339 (-0.103 to 0.809) |
| report rate, days 0-13 vs 14-27 | everyone | habitwalk | 40 | 0.743 (0.518 to 0.875) |
| report rate, days 0-13 vs 14-27 | still active on day 28 or later | habitwalk | 35 | 0.653 (0.367 to 0.835) |
| report rate, days 0-13 vs 14-27 | everyone | heartsteps | 37 | 0.668 (0.384 to 0.839) |
| report rate, days 0-13 vs 14-27 | still active on day 28 or later | heartsteps | 37 | 0.668 (0.409 to 0.846) |
| report rate, days 0-13 vs 14-27 | everyone | leichter_leben | 28 | 0.649 (0.389 to 0.841) |
| report rate, days 0-13 vs 14-27 | still active on day 28 or later | leichter_leben | 24 | 0.669 (0.362 to 0.875) |
| report rate, days 0-13 vs 14-27 | everyone | lifesnaps | 71 | 0.805 (0.687 to 0.894) |
| report rate, days 0-13 vs 14-27 | still active on day 28 or later | lifesnaps | 52 | 0.636 (0.433 to 0.784) |
| report rate, days 0-13 vs 14-27 | everyone | openesm | 734 | 0.821 (0.792 to 0.847) |
| report rate, days 0-13 vs 14-27 | still active on day 28 or later | openesm | 234 | 0.722 (0.642 to 0.788) |
| report rate, days 0-13 vs 14-27 | everyone | planning_studying | 332 | 0.588 (0.506 to 0.662) |
| report rate, days 0-13 vs 14-27 | still active on day 28 or later | planning_studying | 308 | 0.543 (0.459 to 0.626) |
| report rate, days 0-13 vs 14-27 | everyone | pmdata | 16 | 0.529 (0.078 to 0.824) |
| report rate, days 0-13 vs 14-27 | still active on day 28 or later | pmdata | 16 | 0.529 (0.095 to 0.812) |
| report rate, days 0-13 vs 14-27 | everyone | procrastination_diaries | 565 | 0.621 (0.56 to 0.679) |
| report rate, days 0-13 vs 14-27 | still active on day 28 or later | procrastination_diaries | 531 | 0.574 (0.513 to 0.642) |
| report rate, days 0-13 vs 14-27 | everyone | procrastination_phone | 203 | 0.733 (0.638 to 0.793) |
| report rate, days 0-13 vs 14-27 | still active on day 28 or later | procrastination_phone | 187 | 0.733 (0.636 to 0.809) |
| report rate, days 0-13 vs 14-27 | everyone | smartpa | 52 | 0.887 (0.772 to 0.945) |
| report rate, days 0-13 vs 14-27 | everyone | staywell_mrt | 810 | 0.725 (0.682 to 0.761) |
| report rate, days 0-13 vs 14-27 | still active on day 28 or later | staywell_mrt | 647 | 0.529 (0.463 to 0.592) |
| report rate, days 0-13 vs 14-27 | everyone | stress_r01 | 79 | 0.6 (0.372 to 0.739) |
| report rate, days 0-13 vs 14-27 | still active on day 28 or later | stress_r01 | 79 | 0.6 (0.417 to 0.746) |
| report rate, days 0-13 vs 14-27 | everyone | uic | 25 | 0.631 (0.25 to 0.842) |
| report rate, days 0-13 vs 14-27 | still active on day 28 or later | uic | 24 | 0.636 (0.271 to 0.843) |
| enactment rate, days 0-13 vs 14-27 | everyone | goodreads_toread | 454 | 0.469 (0.357 to 0.573) |
| enactment rate, days 0-13 vs 14-27 | still active on day 28 or later | goodreads_toread | 400 | 0.471 (0.353 to 0.585) |
| enactment rate, days 0-13 vs 14-27 | everyone | habitwalk | 33 | 0.605 (0.305 to 0.826) |
| enactment rate, days 0-13 vs 14-27 | still active on day 28 or later | habitwalk | 33 | 0.605 (0.313 to 0.794) |
| enactment rate, days 0-13 vs 14-27 | everyone | leichter_leben | 26 | 0.521 (0.113 to 0.798) |
| enactment rate, days 0-13 vs 14-27 | still active on day 28 or later | leichter_leben | 23 | 0.559 (0.167 to 0.834) |
| enactment rate, days 0-13 vs 14-27 | everyone | lifesnaps | 23 | 0.597 (0.216 to 0.859) |
| enactment rate, days 0-13 vs 14-27 | still active on day 28 or later | lifesnaps | 21 | 0.595 (0.131 to 0.852) |
| enactment rate, days 0-13 vs 14-27 | everyone | planning_studying | 299 | 0.558 (0.473 to 0.639) |
| enactment rate, days 0-13 vs 14-27 | still active on day 28 or later | planning_studying | 288 | 0.529 (0.424 to 0.622) |
| enactment rate, days 0-13 vs 14-27 | everyone | procrastination_diaries | 327 | 0.751 (0.692 to 0.798) |
| enactment rate, days 0-13 vs 14-27 | still active on day 28 or later | procrastination_diaries | 320 | 0.755 (0.698 to 0.799) |
| enactment rate, days 0-13 vs 14-27 | everyone | smartpa | 27 | 0.545 (0.159 to 0.797) |
| enactment rate, days 0-13 vs 14-27 | everyone | stress_r01 | 67 | 0.535 (0.325 to 0.704) |
| enactment rate, days 0-13 vs 14-27 | still active on day 28 or later | stress_r01 | 67 | 0.535 (0.29 to 0.706) |

Pooled (random effects):

| What | Who | Datasets | Pooled (95%) | A new dataset (95% prediction) |
|---|---|---|---|---|
| report rate, days 0-13 vs 14-27 | everyone | 14 | **0.705** (0.632 to 0.766) | 0.422 to 0.863 |
| report rate, days 0-13 vs 14-27 | still active on day 28 or later | 13 | **0.614** (0.552 to 0.67) | 0.45 to 0.739 |
| enactment rate, days 0-13 vs 14-27 | everyone | 8 | **0.587** (0.439 to 0.704) | 0.164 to 0.828 |
| enactment rate, days 0-13 vs 14-27 | still active on day 28 or later | 7 | **0.59** (0.409 to 0.726) | 0.068 to 0.858 |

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
| week-1 answer rate tells who is gone by day 28 (AUROC) | asked on day 28 or later | drink_less_mrt | 209 | 0.779 (0.63 to 0.892) |
| week-1 answer rate tells who is gone by day 28 (AUROC) | asked on day 28 or later | lifesnaps | 71 | 0.779 (0.689 to 0.865) |
| week-1 answer rate tells who is gone by day 28 (AUROC) | asked on day 28 or later | procrastination_diaries | 557 | 0.904 (0.834 to 0.963) |
| week-1 answer rate tells who is gone by day 28 (AUROC) | asked on day 28 or later | staywell_mrt | 801 | 0.878 (0.838 to 0.911) |
| week-1 answer rate tells who answers under half in weeks 2-4 (AUROC) | still active on day 28 or later | heartsteps | 37 | 0.729 (0.565 to 0.904) |
| week-1 answer rate tells who answers under half in weeks 2-4 (AUROC) | still active on day 28 or later | lifesnaps | 52 | 0.864 (0.722 to 0.966) |
| week-1 answer rate tells who answers under half in weeks 2-4 (AUROC) | still active on day 28 or later | openesm | 234 | 0.904 (0.828 to 0.96) |
| week-1 answer rate tells who answers under half in weeks 2-4 (AUROC) | still active on day 28 or later | planning_studying | 308 | 0.872 (0.8 to 0.929) |
| week-1 answer rate tells who answers under half in weeks 2-4 (AUROC) | still active on day 28 or later | staywell_mrt | 647 | 0.861 (0.821 to 0.896) |

Pooled (random effects):

| What | Who | Datasets | Pooled (95%) | A new dataset (95% prediction) |
|---|---|---|---|---|
| week-1 answer rate tells who is gone by day 28 (AUROC) | asked on day 28 or later | 4 | **0.844** (0.717 to 0.921) | 0.451 to 0.973 |
| week-1 answer rate tells who answers under half in weeks 2-4 (AUROC) | still active on day 28 or later | 5 | **0.862** (0.814 to 0.899) | 0.806 to 0.903 |

## 3. After three misses in a row

The share of such runs after which the person never answers again. The earlier figure counted runs near the end of a person's data, where "never again" is nearly certain.

| What | Who | Dataset | People | Estimate (95%) |
|---|---|---|---|---|
| never answers again after 3+ misses in a row | every run of 3+ misses | drink_less_mrt | 336 | 0.837 (0.809 to 0.868) |
| never answers again after 3+ misses in a row | runs with 14+ more asks over 14+ more days | drink_less_mrt | 187 | 0.77 (0.702 to 0.823) |
| never answers again after 3+ misses in a row | every run of 3+ misses | habitwalk | 33 | 0.681 (0.521 to 0.809) |
| never answers again after 3+ misses in a row | runs with 14+ more asks over 14+ more days | habitwalk | 33 | 0.64 (0.495 to 0.782) |
| never answers again after 3+ misses in a row | every run of 3+ misses | heartsteps | 33 | 0.032 (0.0 to 0.074) |
| never answers again after 3+ misses in a row | runs with 14+ more asks over 14+ more days | heartsteps | 32 | 0.0 (0.0 to 0.0) |
| never answers again after 3+ misses in a row | every run of 3+ misses | leichter_leben | 17 | 0.693 (0.492 to 0.808) |
| never answers again after 3+ misses in a row | runs with 14+ more asks over 14+ more days | leichter_leben | 16 | 0.53 (0.308 to 0.685) |
| never answers again after 3+ misses in a row | every run of 3+ misses | lifesnaps | 53 | 0.64 (0.521 to 0.758) |
| never answers again after 3+ misses in a row | runs with 14+ more asks over 14+ more days | lifesnaps | 51 | 0.571 (0.426 to 0.716) |
| never answers again after 3+ misses in a row | every run of 3+ misses | openesm | 2607 | 0.281 (0.257 to 0.304) |
| never answers again after 3+ misses in a row | runs with 14+ more asks over 14+ more days | openesm | 289 | 0.024 (0.0 to 0.069) |
| never answers again after 3+ misses in a row | every run of 3+ misses | planning_studying | 139 | 0.066 (0.01 to 0.14) |
| never answers again after 3+ misses in a row | runs with 14+ more asks over 14+ more days | planning_studying | 85 | 0.024 (0.0 to 0.062) |
| never answers again after 3+ misses in a row | every run of 3+ misses | procrastination_diaries | 181 | 0.613 (0.498 to 0.721) |
| never answers again after 3+ misses in a row | runs with 14+ more asks over 14+ more days | procrastination_diaries | 113 | 0.405 (0.243 to 0.563) |
| never answers again after 3+ misses in a row | every run of 3+ misses | procrastination_phone | 128 | 0.079 (0.01 to 0.146) |
| never answers again after 3+ misses in a row | runs with 14+ more asks over 14+ more days | procrastination_phone | 100 | 0.0 (0.0 to 0.0) |
| never answers again after 3+ misses in a row | every run of 3+ misses | smartpa | 34 | 0.752 (0.553 to 0.866) |
| never answers again after 3+ misses in a row | runs with 14+ more asks over 14+ more days | smartpa | 15 | 0.545 (0.294 to 0.721) |
| never answers again after 3+ misses in a row | every run of 3+ misses | smoking_lapse_ema | 36 | 0.018 (0.0 to 0.061) |
| never answers again after 3+ misses in a row | every run of 3+ misses | staywell_mrt | 649 | 0.703 (0.666 to 0.74) |
| never answers again after 3+ misses in a row | runs with 14+ more asks over 14+ more days | staywell_mrt | 514 | 0.652 (0.608 to 0.692) |
| never answers again after 3+ misses in a row | every run of 3+ misses | stress_r01 | 79 | 0.028 (0.005 to 0.054) |
| never answers again after 3+ misses in a row | runs with 14+ more asks over 14+ more days | stress_r01 | 79 | 0.012 (0.001 to 0.027) |
| never answers again after 3+ misses in a row | every run of 3+ misses | uic | 24 | 0.011 (0.0 to 0.038) |
| never answers again after 3+ misses in a row | runs with 14+ more asks over 14+ more days | uic | 23 | 0.0 (0.0 to 0.0) |
| never answers again after 3+ misses in a row | every run of 3+ misses | wealth_ema | 598 | 0.027 (0.009 to 0.046) |

## 4. Self-set intentions only, past rate from resolved intentions only

Leaves out course deadlines, books shelved to read and goals set by a coach or a bot. "Within each person" is the mean of per-person AUROCs for people with 10+ intentions and both outcomes; a value under 0.5 there is expected by construction (within one person, a run of successes raises the past rate just before a failure), so read it as "no day-level signal", not as a reversed effect.

| What | Who | Dataset | People | Estimate (95%) |
|---|---|---|---|---|
| past rate tells whether the next self-set intention is carried out (AUROC) | across everyone: mostly who follows through | habitwalk | 37 | 0.776 (0.721 to 0.815) |
| past rate tells whether the next self-set intention is carried out (AUROC) | within each person: which day | habitwalk | 36 | 0.522 (0.472 to 0.572) |
| past rate tells whether the next self-set intention is carried out (AUROC) | across everyone: mostly who follows through | leichter_leben | 28 | 0.59 (0.524 to 0.636) |
| past rate tells whether the next self-set intention is carried out (AUROC) | within each person: which day | leichter_leben | 26 | 0.366 (0.336 to 0.4) |
| past rate tells whether the next self-set intention is carried out (AUROC) | across everyone: mostly who follows through | lifesnaps | 47 | 0.718 (0.649 to 0.761) |
| past rate tells whether the next self-set intention is carried out (AUROC) | within each person: which day | lifesnaps | 31 | 0.36 (0.307 to 0.412) |
| past rate tells whether the next self-set intention is carried out (AUROC) | across everyone: mostly who follows through | planning_studying | 344 | 0.821 (0.795 to 0.842) |
| past rate tells whether the next self-set intention is carried out (AUROC) | within each person: which day | planning_studying | 250 | 0.419 (0.391 to 0.445) |
| past rate tells whether the next self-set intention is carried out (AUROC) | across everyone: mostly who follows through | procrastination_diaries | 495 | 0.779 (0.761 to 0.798) |
| past rate tells whether the next self-set intention is carried out (AUROC) | within each person: which day | procrastination_diaries | 410 | 0.376 (0.359 to 0.391) |
| past rate tells whether the next self-set intention is carried out (AUROC) | across everyone: mostly who follows through | smartpa | 26 | 0.715 (0.554 to 0.794) |
| past rate tells whether the next self-set intention is carried out (AUROC) | across everyone: mostly who follows through | smoking_lapse_ema | 38 | 0.927 (0.863 to 0.963) |
| past rate tells whether the next self-set intention is carried out (AUROC) | across everyone: mostly who follows through | stress_r01 | 79 | 0.704 (0.668 to 0.739) |
| past rate tells whether the next self-set intention is carried out (AUROC) | within each person: which day | stress_r01 | 77 | 0.472 (0.444 to 0.497) |

Pooled (random effects):

| What | Who | Datasets | Pooled (95%) | A new dataset (95% prediction) |
|---|---|---|---|---|
| past rate tells whether the next self-set intention is carried out (AUROC) | across everyone: mostly who follows through | 8 | **0.758** (0.662 to 0.834) | 0.52 to 0.901 |
| past rate tells whether the next self-set intention is carried out (AUROC) | within each person: which day | 6 | **0.418** (0.353 to 0.486) | 0.268 to 0.585 |

