# Five things the physical analogies said to look for

*Exploratory, not pre-specified ([PROTOCOL.md](../docs/PROTOCOL.md)); nothing is corrected for the number of things looked at. Produced by `uv run --with numpy python -I scripts/predictions.py`; numbers in [predictions.json](predictions.json). Background: [PHYSICS.md](PHYSICS.md).*

"Not detected" below means the interval includes zero; the interval says how large an effect could still be there.

## 1. Noise without current: does a prompt change the spread of behavior, apart from the mean?

From the way neutral modes were found in quantum Hall edges: excess noise with no net current. Per person, the SD of the outcome at prompted decision points against unprompted ones (8 or more of each). Only trials with a continuous outcome can be used; the two trials with a mean effect near zero that first suggested this (StayWell, the planning prompt) have yes/no outcomes, where the spread is fixed by the mean.

| Trial | Prompt | Outcome | People | Change in spread: log SD ratio (95%) | Change in mean, in SDs (95%) |
|---|---|---|---|---|---|
| habitwalk | commitment | steps that day | 33 | +0.010 (-0.056 to 0.086) | +0.061 (-0.031 to 0.155) |
| habitwalk | prompts_and_cues | steps that day | 34 | +0.066 (-0.053 to 0.187) | +0.018 (-0.06 to 0.104) |
| heartsteps | walking suggestion | log steps in the next 30 minutes | 37 | -0.004 (-0.033 to 0.022) | +0.052 (0.003 to 0.101) |
| procrastination_diaries | self-regulation prompt | study time that day | 207 | -0.011 (-0.055 to 0.038) | -0.019 (-0.066 to 0.026) |

## 2. Is retention a power law?

A disordered system with an absorbing state loses activity as a power law, not at a constant rate. Time from first ask to going silent (14 or more further days of asks, none answered), fitted three ways; lower AIC is better, and a difference under 2 is a tie. A power law here is S(t) = (1 + t/t0)^-θ, which is also what a population of people with different constant risks gives.

| Dataset | People | Went silent | AIC: constant risk | AIC: stretched exponential (shape k) | AIC: power law (exponent) | Best |
|---|---|---|---|---|---|---|
| college_goals | 2794 | 174 | 2787 | 2772 (k = 0.749) | 2779 (θ = 0.094) | stretched exponential |
| drink_less_mrt | 208 | 91 | 838 | 816 (k = 0.649) | 796 (θ = 0.278) | power law |
| lifesnaps | 63 | 22 | 269 | 271 (k = 1.038) | 270 (θ = 1.261) | constant risk (within 2 of power law) |
| procrastination_diaries | 789 | 103 | 1482 | 1456 (k = 0.651) | 1461 (θ = 0.11) | stretched exponential |
| staywell_mrt | 793 | 153 | 2005 | 1999 (k = 0.805) | 1996 (θ = 0.245) | power law |

## 3. Does memory grow?

If a habit is a growing long-range coupling in time, persistence should rise as weeks pass. Per person, persistence λ = P(yes | yes last time) - P(yes | no last time) in the first and second half of their sequence (40 or more steps), for answering and for carrying out intentions. A slow decline in a person's rate inside one half also raises λ, so a rise is not by itself evidence of habit.

| Dataset | Sequence | People | Persistence, first half | Second half | Change (95%) |
|---|---|---|---|---|---|
| goodreads_toread | follow-through | 1692 | 0.323 | 0.342 | +0.018 (0.009 to 0.028) |
| habitwalk | answering | 34 | 0.01 | -0.03 | -0.040 (-0.113 to 0.024) |
| habitwalk | follow-through | 27 | 0.061 | 0.036 | -0.025 (-0.079 to 0.032) |
| heartsteps | answering | 37 | 0.033 | 0.043 | +0.009 (-0.05 to 0.065) |
| leichter_leben | answering | 20 | 0.266 | 0.227 | -0.039 (-0.152 to 0.098) |
| leichter_leben | follow-through | 20 | 0.014 | 0.026 | +0.012 (-0.064 to 0.088) |
| lifesnaps | answering | 47 | 0.376 | 0.313 | -0.064 (-0.14 to 0.011) |
| lifesnaps | follow-through | 18 | 0.101 | 0.015 | -0.085 (-0.203 to 0.025) |
| openesm | answering | 3347 | 0.224 | 0.214 | -0.010 (-0.017 to -0.002) |
| pmdata | answering | 16 | 0.191 | 0.043 | -0.148 (-0.28 to -0.034) |
| procrastination_diaries | answering | 537 | 0.247 | 0.283 | +0.036 (0.015 to 0.056) |
| procrastination_phone | answering | 218 | 0.061 | 0.069 | +0.008 (-0.014 to 0.032) |
| smartpa | answering | 45 | 0.082 | 0.06 | -0.022 (-0.082 to 0.037) |
| smoking_lapse_ema | answering | 38 | 0.124 | 0.148 | +0.024 (-0.051 to 0.096) |
| staywell_mrt | answering | 613 | 0.261 | 0.186 | -0.075 (-0.094 to -0.055) |
| stress_r01 | answering | 79 | 0.127 | 0.108 | -0.019 (-0.046 to 0.009) |
| stress_r01 | follow-through | 72 | 0.043 | 0.076 | +0.034 (-0.001 to 0.07) |
| uic | answering | 24 | -0.016 | -0.074 | -0.058 (-0.145 to 0.036) |
| wealth_ema | answering | 622 | 0.084 | 0.111 | +0.027 (0.008 to 0.047) |

## 4. Do teammates move together?

Order in more than one dimension needs coupling between chains: here, between people. In the gym team trial, the correlation between teammates' mean weekly visits, against chance pairings within the same arm (2,000 shuffles). Teams were paid only when all members went, so some coupling is built into the incentive.

| Arm | Teams | People | Before the incentive: r (95%), chance p | During | After |
|---|---|---|---|---|---|
| purple | 19 | 38 | +0.631 (0.124 to 1.311), p = 0.006 | -0.028 (-0.555 to 0.563), p = 0.497 | +0.271 (-0.125 to 0.719), p = 0.132 |
| team of three | 18 | 49 | +0.049 (-0.224 to 0.299), p = 0.286 | +0.070 (-0.232 to 0.379), p = 0.244 | -0.098 (-0.345 to 0.105), p = 0.674 |
| team of two | 24 | 48 | +0.033 (-0.299 to 0.303), p = 0.377 | +0.341 (0.021 to 0.685), p = 0.047 | +0.332 (-0.047 to 0.892), p = 0.051 |

## 5. Is there slow noise?

Independent two-state units with a broad spread of timescales give a power spectrum that rises at low frequency (1/f noise: slope -1). No memory gives slope 0. Slope of the spectrum of answering over periods of 8 asks and longer.

| Dataset | Segments of 128 asks | Slope (95%) | Same sequences shuffled |
|---|---|---|---|
| habitwalk | 23 | -0.322 (-0.463 to -0.173) | -0.003 |
| openesm | 376 | -0.682 (-0.734 to -0.636) | +0.025 |
| procrastination_diaries | 197 | -0.420 (-0.507 to -0.327) | +0.040 |
| procrastination_phone | 188 | -0.245 (-0.327 to -0.163) | -0.004 |
| smoking_lapse_ema | 38 | -0.166 (-0.28 to -0.033) | +0.014 |
| stress_r01 | 956 | -0.296 (-0.329 to -0.26) | -0.015 |

## Reading

1. **Noise without current: not detected.** In HeartSteps a prompt changes the spread of steps by under about 3% either way, so there the idea is close to ruled out; the other three intervals are wider (5 to 19%).
2. **Retention is heavy-tailed, and the data cannot tell a power law from a stretched exponential.** A constant risk fits worst in four of five datasets. The power-law exponent differs between studies (0.09 to 0.28 where the tail is heavy), as a disordered absorbing-state picture expects, but it has no interval here and a mix of different people gives the same curve.
3. **No general growth of memory.** Measured per person, persistence rises between the first and second half in three datasets, falls in three, and cannot be told from no change in the rest. In the one habit-formation study, persistence in doing the walk changes by -0.03 (-0.08 to +0.03; 27 people): growth larger than about +0.03 is ruled out there over the study's length.
4. **Pairs moved together during and after the incentive; teams of three are not shown to.** For pairs the correlation goes from about 0 before to 0.34 during (chance p = 0.047) and 0.33 after (p = 0.051), with 24 pairs. For teams of three it stays near zero with wide intervals. One arm of the second experiment was already correlated before the incentive, which suggests those pairs were not formed at random.
5. **There is slow noise.** The spectrum rises at low frequency in all six datasets (slopes -0.17 to -0.68; shuffled sequences give 0). So although one ask says little about the next, a person's level wanders slowly over many asks. Daily rhythm and gradual disengagement also produce this, and are not separated here.

**Together.** Short-range memory is weak, but there are slow modes: a person's propensity drifts over weeks, and people leave on a heavy-tailed clock. That is the signature of a disordered system with many timescales, not of a system near an ordering transition. The one hint of order from coupling is between two people, and it lasted after the money stopped; it rests on 24 pairs and one borderline test.

**For a coach.** Watch the slow level, not the last answer. Expect the early weeks to carry most of the loss. A prompt does not seem to buy anything hidden in the variance. Pairing people is the lead most worth a planned test.

