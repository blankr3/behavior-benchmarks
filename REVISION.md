# Corrected analyses: dropout, and what counts as an intention

> **Status, Dec 6, 2026.** These redo the analyses that [GAPS.md](GAPS.md) items 6 and 7 found wrong. They cover only the datasets whose events were on the machine that ran them (5 of 49); the others wait for a rebuild. The questions were chosen after seeing the data. Code: `scripts/revision.py`.

## 1. Is engagement stable, once dropout is taken out?

Spearman rho across people. "Everyone" repeats the earlier method on the same datasets, for comparison.

| What | Who | Dataset | People | Estimate (95%) |
|---|---|---|---|---|
| report rate, days 0-13 vs 14-27 | everyone | heartsteps | 37 | 0.668 (0.392 to 0.842) |
| report rate, days 0-13 vs 14-27 | still active on day 28 or later | heartsteps | 37 | 0.668 (0.388 to 0.85) |
| report rate, days 0-13 vs 14-27 | everyone | lifesnaps | 71 | 0.805 (0.68 to 0.884) |
| report rate, days 0-13 vs 14-27 | still active on day 28 or later | lifesnaps | 52 | 0.636 (0.411 to 0.795) |
| report rate, days 0-13 vs 14-27 | everyone | pmdata | 16 | 0.529 (0.088 to 0.828) |
| report rate, days 0-13 vs 14-27 | still active on day 28 or later | pmdata | 16 | 0.529 (0.104 to 0.82) |
| report rate, days 0-13 vs 14-27 | everyone | smartpa | 52 | 0.887 (0.795 to 0.947) |
| enactment rate, days 0-13 vs 14-27 | everyone | lifesnaps | 23 | 0.597 (0.177 to 0.869) |
| enactment rate, days 0-13 vs 14-27 | still active on day 28 or later | lifesnaps | 21 | 0.595 (0.177 to 0.873) |
| enactment rate, days 0-13 vs 14-27 | everyone | smartpa | 27 | 0.545 (0.184 to 0.77) |

Pooled (random effects):

| What | Who | Datasets | Pooled (95%) | A new dataset (95% prediction) |
|---|---|---|---|---|
| report rate, days 0-13 vs 14-27 | everyone | 4 | **0.77** (0.444 to 0.916) | -0.281 to 0.981 |
| report rate, days 0-13 vs 14-27 | still active on day 28 or later | 3 | **0.627** (0.226 to 0.847) | -0.642 to 0.977 |
| enactment rate, days 0-13 vs 14-27 | everyone | 2 | **0.563** (-0.914 to 0.993) | - |

## 2. Dropout on its own

AUROC: 0.5 = the week-1 rate tells nothing. The first AUROC is still partly mechanical: someone who answered nothing in week 1 has often already left.

| What | Who | Dataset | People | Estimate (95%) |
|---|---|---|---|---|
| share with no answer from day 28 on, of people still being asked | asked on day 28 or later | heartsteps | 37 | 0.0 |
| share with no answer from day 28 on, of people still being asked | asked on day 28 or later | lifesnaps | 71 | 0.282 |
| share with no answer from day 28 on, of people still being asked | asked on day 28 or later | pmdata | 16 | 0.0 |
| week-1 answer rate tells who is gone by day 28 (AUROC) | asked on day 28 or later | lifesnaps | 71 | 0.779 (0.689 to 0.869) |
| week-1 answer rate tells who answers under half in weeks 2-4 (AUROC) | still active on day 28 or later | heartsteps | 37 | 0.729 (0.521 to 0.889) |
| week-1 answer rate tells who answers under half in weeks 2-4 (AUROC) | still active on day 28 or later | lifesnaps | 52 | 0.864 (0.708 to 0.976) |

Pooled (random effects):

| What | Who | Datasets | Pooled (95%) | A new dataset (95% prediction) |
|---|---|---|---|---|
| week-1 answer rate tells who answers under half in weeks 2-4 (AUROC) | still active on day 28 or later | 2 | **0.782** (0.018 to 0.999) | - |

## 3. After three misses in a row

The share of such runs after which the person never answers again. The earlier figure counted runs near the end of a person's data, where "never again" is nearly certain.

| What | Who | Dataset | People | Estimate (95%) |
|---|---|---|---|---|
| never answers again after 3+ misses in a row | every run of 3+ misses | heartsteps | 33 | 0.032 (0.0 to 0.074) |
| never answers again after 3+ misses in a row | runs with 14+ more asks over 14+ more days | heartsteps | 32 | 0.0 (0.0 to 0.0) |
| never answers again after 3+ misses in a row | every run of 3+ misses | lifesnaps | 53 | 0.64 (0.51 to 0.769) |
| never answers again after 3+ misses in a row | runs with 14+ more asks over 14+ more days | lifesnaps | 51 | 0.571 (0.418 to 0.717) |
| never answers again after 3+ misses in a row | every run of 3+ misses | smartpa | 34 | 0.752 (0.514 to 0.879) |
| never answers again after 3+ misses in a row | runs with 14+ more asks over 14+ more days | smartpa | 15 | 0.545 (0.247 to 0.764) |
| never answers again after 3+ misses in a row | every run of 3+ misses | smoking_lapse_ema | 36 | 0.018 (0.0 to 0.053) |

## 4. Self-set intentions only, past rate from resolved intentions only

Leaves out course deadlines, books shelved to read and goals set by a coach or a bot. "Within each person" is the mean of per-person AUROCs for people with 10+ intentions and both outcomes; a value under 0.5 there is expected by construction (within one person, a run of successes raises the past rate just before a failure), so read it as "no day-level signal", not as a reversed effect.

| What | Who | Dataset | People | Estimate (95%) |
|---|---|---|---|---|
| past rate tells whether the next self-set intention is carried out (AUROC) | across everyone: mostly who follows through | lifesnaps | 47 | 0.718 (0.653 to 0.768) |
| past rate tells whether the next self-set intention is carried out (AUROC) | within each person: which day | lifesnaps | 31 | 0.36 (0.306 to 0.413) |
| past rate tells whether the next self-set intention is carried out (AUROC) | across everyone: mostly who follows through | smartpa | 26 | 0.715 (0.57 to 0.802) |
| past rate tells whether the next self-set intention is carried out (AUROC) | across everyone: mostly who follows through | smoking_lapse_ema | 38 | 0.927 (0.857 to 0.97) |

Pooled (random effects):

| What | Who | Datasets | Pooled (95%) | A new dataset (95% prediction) |
|---|---|---|---|---|
| past rate tells whether the next self-set intention is carried out (AUROC) | across everyone: mostly who follows through | 3 | **0.798** (0.306 to 0.973) | 0.0 to 1.0 |

