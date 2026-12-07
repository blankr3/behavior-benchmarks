# Answer sequences as spin chains: an exploratory reading

*Exploratory. None of this was pre-specified ([PROTOCOL.md](../docs/PROTOCOL.md)), nothing is pooled or graded, and several tables rest on one to five datasets. Produced by `python3 -I scripts/physics.py` from the rebuilt datasets; numbers in [physics.json](physics.json).*

**The mapping.** Each person is a binary sequence in time: +1 if answered (section 1) or enacted (section 1b), -1 if not. Modeled as a two-state Markov chain (closely analogous to a 1D Ising chain in a field, with the caveat that `h = 0.25 ln(p11 p01 / (p00 p10))` is a directed logistic drift parameter rather than an equilibrium Ising field), each person has two parameters: a drift *h* (their general propensity) and a nearest-neighbor coupling *J* (how much one success makes the next more likely). The persistence λ = P(1 | 1) - P(1 | 0) is the second eigenvalue of the transition matrix; Markov correlations decay as λ^lag. Because a 1D nearest-neighbor chain has no finite-*J* thermodynamic phase transition, λ < 0.25 and λ > 0.60 are **empirical persistence regimes** (weak-memory vs. self-reinforcing), not thermodynamic phases. Going silent for good is an absorbing state, treated separately (section 3). Sections 1 and 2 use each person's sequence up to their last answer.

**What it shows, in short.**
1. **Weak-memory regime dominated by person-level drift.** Coupling is weak on both EMA answering (median λ is -0.033 to 0.396 across 15 datasets; middle 0.107; under 0.25 in 14 of 15) and **just as weak on actual self-set behavioral enactments** (section 1b: median λ = 0.088, all 6 longitudinal goal studies ≤ 0.125; notably LifeSnaps drops from λ = 0.396 on check-ins to 0.000 on daily step-goal enactment). What differs is the person-level baseline: 4 to 34% of variance in answering lies between people. One miss says little about the next step beyond what the person's usual rate already says.
2. **No heavy tails while people are active.** Long runs of misses occur about as often as the chain predicts. Correlations at long lags mostly disappear once slow drift in a person's rate is removed (LifeSnaps is the exception): the field moves slowly; the coupling is not long-ranged.
3. **The risk of going silent falls with time** in four of five datasets (Weibull shape under 1), consistent with frailty / unobserved heterogeneity (stratifying `staywell_mrt` by week-1 rate pushes *k* above 1 to 1.22–1.30).
4. **No slowing down detected before people go silent**, in the one dataset that can show it (52 people). The change in persistence is +0.02 with an interval from -0.12 to +0.14, so a moderate change is not ruled out. What clearly differs is the level, and it was already low 28 asks earlier.
5. **Two channels, no leader detected.** Answering and sensed behavior are weakly locked together day to day. Which one leads is within about 0.06 of zero either way in each of four datasets: a strong lead is ruled out, a weak one is not.

## 1. Field and coupling

People with 30+ asks and at least 3 answers and 3 misses.

| Dataset | People | Coupling J (95%) | Persistence λ | Share of people with J > 0 | Variance between people |
|---|---|---|---|---|---|
| habitwalk | 35 | -0.011 (-0.084 to 0.164) | -0.009 | 49% | 23% |
| heartsteps | 37 | 0.051 (0.007 to 0.069) | 0.044 | 68% | 14% |
| leichter_leben | 17 | 0.232 (0.133 to 0.379) | 0.226 | 88% | 13% |
| lifesnaps | 36 | 0.538 (0.39 to 0.777) | 0.396 | 97% | 34% |
| openesm | 3844 | 0.188 (0.171 to 0.199) | 0.115 | 77% | 17% |
| planning_studying | 229 | 0.078 (0.071 to 0.12) | 0.056 | 66% | 15% |
| pmdata | 16 | 0.289 (0.07 to 0.35) | 0.132 | 81% | 14% |
| procrastination_diaries | 265 | 0.136 (0.104 to 0.186) | 0.051 | 70% | 18% |
| procrastination_phone | 211 | 0.073 (0.044 to 0.105) | 0.038 | 62% | 10% |
| smartpa | 43 | 0.057 (-0.002 to 0.118) | 0.044 | 63% | 15% |
| smoking_lapse_ema | 38 | 0.174 (0.139 to 0.325) | 0.124 | 90% | 4% |
| staywell_mrt | 558 | 0.302 (0.277 to 0.335) | 0.233 | 90% | 28% |
| stress_r01 | 79 | 0.156 (0.139 to 0.194) | 0.117 | 99% | 17% |
| uic | 25 | -0.036 (-0.141 to 0.039) | -0.033 | 44% | 7% |
| wealth_ema | 619 | 0.129 (0.112 to 0.146) | 0.107 | 78% | 14% |

### 1b. Self-set behavioral enactments (actual goals, not EMA answering)

To verify that weak persistence is not merely an artifact of survey/EMA compliance, we run the exact same two-state Markov persistence model on **self-set daily/weekly behavioral enactments** (`set_by == "self"`, `horizon in ("day", "week")`, people with 15+ intentions and at least 3 enacted and 3 missed). Enactment persistence is **even weaker** than EMA answering across all studies.

| Dataset | People | Coupling J (95%) | Persistence λ (95%) | Share of people with J > 0 | Variance between people |
|---|---|---|---|---|---|
| habitwalk | 34 | 0.163 (0.03 to 0.213) | 0.095 (0.043 to 0.175) | 74% | 23% |
| leichter_leben | 26 | 0.101 (-0.002 to 0.176) | 0.088 (-0.002 to 0.163) | 62% | 7% |
| lifesnaps | 26 | 0.0 (-0.042 to 0.142) | 0.0 (-0.039 to 0.092) | 46% | 13% |
| planning_studying | 170 | 0.139 (0.093 to 0.193) | 0.125 (0.051 to 0.152) | 70% | 23% |
| procrastination_diaries | 338 | 0.095 (0.054 to 0.122) | 0.077 (0.048 to 0.117) | 64% | 20% |
| stress_r01 | 76 | 0.086 (0.04 to 0.114) | 0.071 (0.038 to 0.107) | 75% | 14% |

## 2. Memory beyond the chain

Within-person autocorrelation of answering (person mean removed, lag in asks). A chain predicts lag-1 raised to the power of the lag, so near zero by lag 4 for every dataset here. "Drift removed" recomputes it within thirds of each person's sequence (people with 90+ asks). Datasets with several asks a day carry a time-of-day rhythm in these lags. Runs of misses exclude the final run.

| Dataset | Lag 1 | Lag 2 | Lag 4 | Lag 8 | Lag 16 | Lag 8, drift removed | Runs of 10+ misses: seen / expected from the chain |
|---|---|---|---|---|---|---|---|
| habitwalk | -0.02 | +0.10 | +0.05 | +0.01 | -0.01 | -0.03 | 20 / 22 |
| heartsteps | +0.05 | +0.01 | +0.01 | -0.04 | +0.01 | -0.07 | 17 / 15 |
| leichter_leben | +0.19 | +0.11 | -0.02 | -0.06 | -0.01 | - | 1 / 1 |
| lifesnaps | +0.45 | +0.34 | +0.23 | +0.15 | +0.06 | +0.16 | 22 / 24 |
| openesm | +0.17 | +0.07 | +0.01 | -0.02 | -0.01 | -0.06 | 429 / 575 |
| planning_studying | +0.05 | +0.02 | -0.02 | -0.02 | -0.06 | - | 8 / 10 |
| pmdata | +0.10 | +0.07 | +0.05 | +0.03 | +0.01 | -0.02 | 1 / 0 |
| procrastination_diaries | +0.10 | +0.14 | +0.09 | +0.06 | +0.06 | +0.02 | 43 / 39 |
| procrastination_phone | +0.04 | +0.02 | +0.01 | -0.01 | +0.02 | -0.04 | 17 / 10 |
| smartpa | +0.02 | -0.05 | +0.07 | +0.07 | +0.04 | - | 3 / 3 |
| smoking_lapse_ema | +0.15 | +0.06 | +0.03 | -0.01 | +0.13 | -0.04 | 1 / 1 |
| staywell_mrt | +0.21 | +0.07 | +0.02 | -0.01 | -0.04 | - | 108 / 97 |
| stress_r01 | +0.14 | +0.11 | +0.11 | +0.08 | +0.07 | +0.04 | 450 / 415 |
| uic | -0.05 | -0.00 | +0.01 | +0.01 | +0.01 | -0.06 | 0 / 1 |
| wealth_ema | +0.11 | +0.04 | -0.01 | -0.01 | -0.02 | -0.05 | 88 / 93 |

## 3. Going silent as an absorbing state

Time is days from the first ask to the last answer. "Went silent" means at least 14 more days of asks followed, none answered; everyone else is censored at their last answer. Shape k = 1 is a constant risk per day; k under 1 means the risk falls the longer a person has stayed. If a falling risk came only from mixing people with different constant risks (the fragile leave first), k would return to about 1 within groups of similar people. Thirds are by first-week answer rate, which uses part of the follow-up; a third with fewer than 10 events has no estimate.

| Dataset | People | Went silent | Shape k (95%) | k in the low / middle / high third of first-week answering |
|---|---|---|---|---|
| college_goals | 2794 | 174 | 0.749 (0.638 to 0.871) | - |
| drink_less_mrt | 208 | 91 | 0.649 (0.579 to 0.726) | 0.647 (0.536 to 0.813) / 0.652 (0.561 to 0.77) / 0.837 (0.72 to 0.988) |
| lifesnaps | 63 | 22 | 1.038 (0.788 to 1.398) | - / - / - |
| procrastination_diaries | 789 | 103 | 0.651 (0.546 to 0.758) | 0.489 (0.394 to 0.665) / - / - |
| staywell_mrt | 793 | 153 | 0.805 (0.712 to 0.903) | 0.787 (0.69 to 0.912) / 1.303 (1.022 to 1.653) / 1.217 (0.907 to 1.905) |

## 4. Is there a warning in the dynamics?

Near a transition, systems often slow down: fluctuations last longer before the change. Here: persistence in the 14 asks before a person's last answer, against the 14 before those; for people who stayed, the same windows before a random answered ask. Only datasets with 15+ people in each group.

| Dataset | Who | People | Answer rate, earlier → later window | Persistence λ, earlier → later | Change in λ (95%) |
|---|---|---|---|---|---|
| staywell_mrt | about to go silent | 52 | 0.36 → 0.246 | 0.352 → 0.374 | +0.02 (-0.116 to 0.161) |
| staywell_mrt | stayed | 572 | 0.794 → 0.759 | 0.391 → 0.428 | +0.04 (-0.005 to 0.067) |

## 5. Two channels: shared activity vs. divergence

For each person-day: a = share of asks answered, b = log of the sensed behavior, each standardized within the person. The sum a + b (shared day-to-day activity) and difference a - b (answering without acting, or acting without answering) have lag-1 autocorrelations whose numerators differ by exactly X_ab + X_ba, the two cross-lag correlations ("coupling"). X_ba - X_ab says which channel leads ("which leads": positive means behavior leads answering).

| Dataset | Sensed behavior | People | Answering today → behavior tomorrow | Behavior today → answering tomorrow | Cross-lag sum (95%) | Which leads (95%) | Day-to-day persistence: sum / diff |
|---|---|---|---|---|---|---|---|
| habitwalk | brisk_walk_minutes | 34 | +0.07 | +0.08 | +0.15 (0.09 to 0.231) | +0.01 (-0.064 to 0.08) | +0.13 / -0.01 |
| lifesnaps | steps | 51 | +0.01 | +0.03 | +0.03 (-0.044 to 0.107) | +0.02 (-0.041 to 0.064) | +0.21 / +0.20 |
| pmdata | steps | 16 | +0.05 | +0.03 | +0.08 (0.009 to 0.158) | -0.02 (-0.092 to 0.046) | +0.14 / +0.09 |
| stress_r01 | exercise_30min | 79 | +0.03 | +0.02 | +0.05 (0.014 to 0.075) | -0.01 (-0.035 to 0.007) | +0.19 / +0.15 |

## What this adds, and what it does not

- It restates the paper's main dataset finding in a sharper form: stability is in the field (who), not in the coupling (which day). That fits the within-person result in [REVISION.md](../results/REVISION.md), where a person's past rate does not tell which day they follow through.
- It gives the survival result that [GAPS.md](../docs/GAPS.md) item 6 left open, in a simple form: the risk of going silent is highest early.
- For a coach: a single miss is weak evidence; a low or falling rate over two weeks is the signal. Streak mechanics would have to create persistence; they would not be building on persistence that is already there.
- Not detected: any critical behavior, glassiness, or a directional lead between self-reporting and sensed behavior. "Not detected" here means the samples would have shown a large effect and did not; small ones are open.
- Limits: drift and time-of-day rhythm are handled crudely; the chain ignores uneven gaps between asks; section 4 is one dataset; nothing is corrected for the number of things looked at.
- One prediction worth testing next: in a chain like this the response to a small push is largest where the answer probability is near one half (susceptibility goes as p(1-p)). Tested in [SUSCEPTIBILITY.md](SUSCEPTIBILITY.md): it fits the one trial with a clear effect, where everyone is under one half; the other trials cannot test it.

