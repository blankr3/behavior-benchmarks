# Corrected analyses: dropout, and what counts as an intention

> **Status, Dec 6, 2026.** These redo the analyses that [GAPS.md](GAPS.md) items 6 and 7 found wrong. They use the datasets that could be rebuilt on the machine that ran them (44 of 49); 15 of those have enough asks or intentions per person to enter at least one table. The questions were chosen after seeing the data. Code: `scripts/revision.py`.

## 1. Is engagement stable, once dropout is taken out?

Spearman rho across people. "Everyone" repeats the earlier method on the same datasets, for comparison.

| What | Who | Dataset | People | Estimate (95%) |
|---|---|---|---|---|
| report rate, days 0-13 vs 14-27 | everyone | drink_less_mrt | 342 | 0.627 (0.55 to 0.699) |
| report rate, days 0-13 vs 14-27 | still active on day 28 or later | drink_less_mrt | 19 | 0.339 (-0.274 to 0.781) |
| report rate, days 0-13 vs 14-27 | everyone | habitwalk | 40 | 0.743 (0.542 to 0.878) |
| report rate, days 0-13 vs 14-27 | still active on day 28 or later | habitwalk | 35 | 0.653 (0.346 to 0.835) |
| report rate, days 0-13 vs 14-27 | everyone | heartsteps | 37 | 0.668 (0.388 to 0.832) |
| report rate, days 0-13 vs 14-27 | still active on day 28 or later | heartsteps | 37 | 0.668 (0.368 to 0.833) |
| report rate, days 0-13 vs 14-27 | everyone | leichter_leben | 28 | 0.649 (0.348 to 0.859) |
| report rate, days 0-13 vs 14-27 | still active on day 28 or later | leichter_leben | 24 | 0.669 (0.339 to 0.862) |
| report rate, days 0-13 vs 14-27 | everyone | lifesnaps | 71 | 0.805 (0.679 to 0.898) |
| report rate, days 0-13 vs 14-27 | still active on day 28 or later | lifesnaps | 52 | 0.636 (0.407 to 0.804) |
| report rate, days 0-13 vs 14-27 | everyone | openesm | 734 | 0.821 (0.789 to 0.847) |
| report rate, days 0-13 vs 14-27 | still active on day 28 or later | openesm | 234 | 0.722 (0.639 to 0.787) |
| report rate, days 0-13 vs 14-27 | everyone | planning_studying | 332 | 0.588 (0.51 to 0.671) |
| report rate, days 0-13 vs 14-27 | still active on day 28 or later | planning_studying | 308 | 0.543 (0.446 to 0.626) |
| report rate, days 0-13 vs 14-27 | everyone | pmdata | 16 | 0.529 (0.083 to 0.815) |
| report rate, days 0-13 vs 14-27 | still active on day 28 or later | pmdata | 16 | 0.529 (0.094 to 0.832) |
| report rate, days 0-13 vs 14-27 | everyone | procrastination_diaries | 565 | 0.621 (0.557 to 0.673) |
| report rate, days 0-13 vs 14-27 | still active on day 28 or later | procrastination_diaries | 531 | 0.574 (0.499 to 0.628) |
| report rate, days 0-13 vs 14-27 | everyone | procrastination_phone | 203 | 0.733 (0.651 to 0.8) |
| report rate, days 0-13 vs 14-27 | still active on day 28 or later | procrastination_phone | 187 | 0.733 (0.64 to 0.803) |
| report rate, days 0-13 vs 14-27 | everyone | smartpa | 52 | 0.887 (0.786 to 0.945) |
| report rate, days 0-13 vs 14-27 | everyone | staywell_mrt | 810 | 0.725 (0.681 to 0.762) |
| report rate, days 0-13 vs 14-27 | still active on day 28 or later | staywell_mrt | 647 | 0.529 (0.458 to 0.59) |
| report rate, days 0-13 vs 14-27 | everyone | stress_r01 | 79 | 0.6 (0.411 to 0.749) |
| report rate, days 0-13 vs 14-27 | still active on day 28 or later | stress_r01 | 79 | 0.6 (0.384 to 0.743) |
| enactment rate, days 0-13 vs 14-27 | everyone | habitwalk | 33 | 0.605 (0.345 to 0.795) |
| enactment rate, days 0-13 vs 14-27 | still active on day 28 or later | habitwalk | 33 | 0.605 (0.28 to 0.813) |
| enactment rate, days 0-13 vs 14-27 | everyone | leichter_leben | 26 | 0.521 (0.062 to 0.789) |
| enactment rate, days 0-13 vs 14-27 | still active on day 28 or later | leichter_leben | 23 | 0.559 (0.148 to 0.821) |
| enactment rate, days 0-13 vs 14-27 | everyone | lifesnaps | 23 | 0.597 (0.152 to 0.864) |
| enactment rate, days 0-13 vs 14-27 | still active on day 28 or later | lifesnaps | 21 | 0.595 (0.172 to 0.873) |
| enactment rate, days 0-13 vs 14-27 | everyone | planning_studying | 299 | 0.558 (0.46 to 0.64) |
| enactment rate, days 0-13 vs 14-27 | still active on day 28 or later | planning_studying | 288 | 0.529 (0.425 to 0.618) |
| enactment rate, days 0-13 vs 14-27 | everyone | procrastination_diaries | 327 | 0.751 (0.693 to 0.796) |
| enactment rate, days 0-13 vs 14-27 | still active on day 28 or later | procrastination_diaries | 320 | 0.755 (0.698 to 0.8) |
| enactment rate, days 0-13 vs 14-27 | everyone | smartpa | 27 | 0.545 (0.198 to 0.771) |
| enactment rate, days 0-13 vs 14-27 | everyone | stress_r01 | 67 | 0.535 (0.309 to 0.707) |
| enactment rate, days 0-13 vs 14-27 | still active on day 28 or later | stress_r01 | 67 | 0.535 (0.328 to 0.701) |

Pooled (random effects):

| What | Who | Datasets | Pooled (95%) | A new dataset (95% prediction) |
|---|---|---|---|---|
| report rate, days 0-13 vs 14-27 | everyone | 13 | **0.708** (0.634 to 0.77) | 0.423 to 0.866 |
| report rate, days 0-13 vs 14-27 | still active on day 28 or later | 12 | **0.616** (0.549 to 0.676) | 0.436 to 0.749 |
| enactment rate, days 0-13 vs 14-27 | everyone | 7 | **0.612** (0.456 to 0.731) | 0.204 to 0.839 |
| enactment rate, days 0-13 vs 14-27 | still active on day 28 or later | 6 | **0.614** (0.411 to 0.759) | 0.058 to 0.879 |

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
| week-1 answer rate tells who is gone by day 28 (AUROC) | asked on day 28 or later | drink_less_mrt | 209 | 0.779 (0.656 to 0.91) |
| week-1 answer rate tells who is gone by day 28 (AUROC) | asked on day 28 or later | lifesnaps | 71 | 0.779 (0.668 to 0.878) |
| week-1 answer rate tells who is gone by day 28 (AUROC) | asked on day 28 or later | procrastination_diaries | 557 | 0.904 (0.827 to 0.96) |
| week-1 answer rate tells who is gone by day 28 (AUROC) | asked on day 28 or later | staywell_mrt | 801 | 0.878 (0.842 to 0.912) |
| week-1 answer rate tells who answers under half in weeks 2-4 (AUROC) | still active on day 28 or later | heartsteps | 37 | 0.729 (0.56 to 0.895) |
| week-1 answer rate tells who answers under half in weeks 2-4 (AUROC) | still active on day 28 or later | lifesnaps | 52 | 0.864 (0.688 to 0.968) |
| week-1 answer rate tells who answers under half in weeks 2-4 (AUROC) | still active on day 28 or later | openesm | 234 | 0.904 (0.828 to 0.962) |
| week-1 answer rate tells who answers under half in weeks 2-4 (AUROC) | still active on day 28 or later | planning_studying | 308 | 0.872 (0.807 to 0.924) |
| week-1 answer rate tells who answers under half in weeks 2-4 (AUROC) | still active on day 28 or later | staywell_mrt | 647 | 0.861 (0.817 to 0.899) |

Pooled (random effects):

| What | Who | Datasets | Pooled (95%) | A new dataset (95% prediction) |
|---|---|---|---|---|
| week-1 answer rate tells who is gone by day 28 (AUROC) | asked on day 28 or later | 4 | **0.848** (0.724 to 0.922) | 0.486 to 0.97 |
| week-1 answer rate tells who answers under half in weeks 2-4 (AUROC) | still active on day 28 or later | 5 | **0.861** (0.81 to 0.9) | 0.799 to 0.906 |

## 3. After three misses in a row

The share of such runs after which the person never answers again. The earlier figure counted runs near the end of a person's data, where "never again" is nearly certain.

| What | Who | Dataset | People | Estimate (95%) |
|---|---|---|---|---|
| never answers again after 3+ misses in a row | every run of 3+ misses | drink_less_mrt | 336 | 0.837 (0.802 to 0.864) |
| never answers again after 3+ misses in a row | runs with 14+ more asks over 14+ more days | drink_less_mrt | 187 | 0.77 (0.698 to 0.831) |
| never answers again after 3+ misses in a row | every run of 3+ misses | habitwalk | 33 | 0.681 (0.535 to 0.782) |
| never answers again after 3+ misses in a row | runs with 14+ more asks over 14+ more days | habitwalk | 33 | 0.64 (0.48 to 0.788) |
| never answers again after 3+ misses in a row | every run of 3+ misses | heartsteps | 33 | 0.032 (0.0 to 0.081) |
| never answers again after 3+ misses in a row | runs with 14+ more asks over 14+ more days | heartsteps | 32 | 0.0 (0.0 to 0.0) |
| never answers again after 3+ misses in a row | every run of 3+ misses | leichter_leben | 17 | 0.693 (0.52 to 0.806) |
| never answers again after 3+ misses in a row | runs with 14+ more asks over 14+ more days | leichter_leben | 16 | 0.53 (0.29 to 0.692) |
| never answers again after 3+ misses in a row | every run of 3+ misses | lifesnaps | 53 | 0.64 (0.516 to 0.755) |
| never answers again after 3+ misses in a row | runs with 14+ more asks over 14+ more days | lifesnaps | 51 | 0.571 (0.414 to 0.721) |
| never answers again after 3+ misses in a row | every run of 3+ misses | openesm | 2607 | 0.281 (0.259 to 0.305) |
| never answers again after 3+ misses in a row | runs with 14+ more asks over 14+ more days | openesm | 289 | 0.024 (0.0 to 0.078) |
| never answers again after 3+ misses in a row | every run of 3+ misses | planning_studying | 139 | 0.066 (0.011 to 0.139) |
| never answers again after 3+ misses in a row | runs with 14+ more asks over 14+ more days | planning_studying | 85 | 0.024 (0.0 to 0.06) |
| never answers again after 3+ misses in a row | every run of 3+ misses | procrastination_diaries | 181 | 0.613 (0.498 to 0.729) |
| never answers again after 3+ misses in a row | runs with 14+ more asks over 14+ more days | procrastination_diaries | 113 | 0.405 (0.238 to 0.58) |
| never answers again after 3+ misses in a row | every run of 3+ misses | procrastination_phone | 128 | 0.079 (0.009 to 0.145) |
| never answers again after 3+ misses in a row | runs with 14+ more asks over 14+ more days | procrastination_phone | 100 | 0.0 (0.0 to 0.0) |
| never answers again after 3+ misses in a row | every run of 3+ misses | smartpa | 34 | 0.752 (0.512 to 0.859) |
| never answers again after 3+ misses in a row | runs with 14+ more asks over 14+ more days | smartpa | 15 | 0.545 (0.289 to 0.726) |
| never answers again after 3+ misses in a row | every run of 3+ misses | smoking_lapse_ema | 36 | 0.018 (0.0 to 0.057) |
| never answers again after 3+ misses in a row | every run of 3+ misses | staywell_mrt | 649 | 0.703 (0.667 to 0.743) |
| never answers again after 3+ misses in a row | runs with 14+ more asks over 14+ more days | staywell_mrt | 514 | 0.652 (0.599 to 0.694) |
| never answers again after 3+ misses in a row | every run of 3+ misses | stress_r01 | 79 | 0.028 (0.005 to 0.051) |
| never answers again after 3+ misses in a row | runs with 14+ more asks over 14+ more days | stress_r01 | 79 | 0.012 (0.0 to 0.027) |
| never answers again after 3+ misses in a row | every run of 3+ misses | wealth_ema | 598 | 0.027 (0.01 to 0.046) |

## 4. Self-set intentions only, past rate from resolved intentions only

Leaves out course deadlines, books shelved to read and goals set by a coach or a bot. "Within each person" is the mean of per-person AUROCs for people with 10+ intentions and both outcomes; a value under 0.5 there is expected by construction (within one person, a run of successes raises the past rate just before a failure), so read it as "no day-level signal", not as a reversed effect.

| What | Who | Dataset | People | Estimate (95%) |
|---|---|---|---|---|
| past rate tells whether the next self-set intention is carried out (AUROC) | across everyone: mostly who follows through | habitwalk | 37 | 0.776 (0.724 to 0.808) |
| past rate tells whether the next self-set intention is carried out (AUROC) | within each person: which day | habitwalk | 36 | 0.522 (0.469 to 0.571) |
| past rate tells whether the next self-set intention is carried out (AUROC) | across everyone: mostly who follows through | leichter_leben | 28 | 0.59 (0.528 to 0.636) |
| past rate tells whether the next self-set intention is carried out (AUROC) | within each person: which day | leichter_leben | 26 | 0.366 (0.326 to 0.402) |
| past rate tells whether the next self-set intention is carried out (AUROC) | across everyone: mostly who follows through | lifesnaps | 47 | 0.718 (0.641 to 0.772) |
| past rate tells whether the next self-set intention is carried out (AUROC) | within each person: which day | lifesnaps | 31 | 0.36 (0.303 to 0.412) |
| past rate tells whether the next self-set intention is carried out (AUROC) | across everyone: mostly who follows through | planning_studying | 344 | 0.821 (0.791 to 0.848) |
| past rate tells whether the next self-set intention is carried out (AUROC) | within each person: which day | planning_studying | 250 | 0.419 (0.388 to 0.446) |
| past rate tells whether the next self-set intention is carried out (AUROC) | across everyone: mostly who follows through | procrastination_diaries | 495 | 0.779 (0.76 to 0.796) |
| past rate tells whether the next self-set intention is carried out (AUROC) | within each person: which day | procrastination_diaries | 410 | 0.376 (0.36 to 0.393) |
| past rate tells whether the next self-set intention is carried out (AUROC) | across everyone: mostly who follows through | smartpa | 26 | 0.715 (0.569 to 0.796) |
| past rate tells whether the next self-set intention is carried out (AUROC) | across everyone: mostly who follows through | smoking_lapse_ema | 38 | 0.927 (0.855 to 0.965) |
| past rate tells whether the next self-set intention is carried out (AUROC) | across everyone: mostly who follows through | stress_r01 | 79 | 0.704 (0.663 to 0.735) |
| past rate tells whether the next self-set intention is carried out (AUROC) | within each person: which day | stress_r01 | 77 | 0.472 (0.448 to 0.494) |

Pooled (random effects):

| What | Who | Datasets | Pooled (95%) | A new dataset (95% prediction) |
|---|---|---|---|---|
| past rate tells whether the next self-set intention is carried out (AUROC) | across everyone: mostly who follows through | 8 | **0.757** (0.662 to 0.832) | 0.52 to 0.899 |
| past rate tells whether the next self-set intention is carried out (AUROC) | within each person: which day | 6 | **0.418** (0.353 to 0.487) | 0.264 to 0.591 |

