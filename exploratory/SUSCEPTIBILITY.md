# Does a prompt move people most when they are near one half?

*Exploratory, not pre-specified ([PROTOCOL.md](../docs/PROTOCOL.md)). Produced by `uv run --with numpy python -I scripts/susceptibility.py`; numbers in [susceptibility.json](susceptibility.json).*

![Linear-response susceptibility curve vs Drink Less MRT thirds](../visuals/physics/susceptibility.png)

**The prediction** ([PHYSICS.md](PHYSICS.md)). If a prompt acts like a small push on the field of a two-state chain, it shifts the log-odds of acting by a constant. The change in probability is then proportional to 4p(1-p): largest for a person who acts half the time, small for people who rarely or nearly always act, and never negative.

**The result: it holds in the one trial that can test it, and the other three cannot test it.** In drink_less_mrt, the only trial here with a clear effect, the effect grows with a person's usual rate much as predicted (about +7 points for people who open the app 6 to 9% of evenings, +15 at 22%), and the effect in log-odds is nearly the same in every third (1.5, 1.4, 1.3). But everyone in that trial is under one half, so it cannot separate "largest near one half" from "larger the more often you act anyway". In the two trials whose people span the whole range (staywell_mrt, planning_studying) the overall effect cannot be told from zero (within about 2 to 3 points either way), so the prediction expects almost nothing to see there, and nothing is seen. That is no information, not evidence of no effect. In heartsteps everyone sits near one half.

**How it was tested.** Each person's usual rate p is their outcome rate at unprompted decision points, taken from every second decision point; the effect of a prompt is estimated on the other half, then the halves are swapped. Each half of a person's data is placed in a band or third by the rate from the other half, so no outcome is used both to place a person and to measure the effect. A check with prompt labels shuffled within each person gives effects of zero in every band (a first version that placed both halves by one rate did not pass this check and showed a false change of sign). Effects are differences in probability, weighted by the recorded randomization probabilities; intervals by resampling people.

| Trial | Outcome (yes/no) | People | Usual rate without a prompt: lowest / median / highest | Effect of a prompt, everyone (95%) |
|---|---|---|---|---|
| drink_less_mrt | opened the app in the hour after 8pm | 349 | 0.038 / 0.083 / 0.75 | +0.091 (0.074 to 0.109) |
| heartsteps | 100+ steps in the 30 minutes after (our cut-off; the trial's outcome is the step count) | 37 | 0.181 / 0.444 / 0.742 | +0.017 (-0.009 to 0.044) |
| planning_studying | used the vocabulary app the next day | 297 | 0.071 / 0.875 / 0.95 | +0.008 (-0.014 to 0.029) |
| staywell_mrt | answered the next mood question | 262 | 0.033 / 0.688 / 0.964 | +0.002 (-0.02 to 0.022) |

## Effect by fixed bands of the usual rate

The same cut-offs for every trial. Bands with fewer than 15 people are left out.

| Trial | Usual rate | People | Mean rate | Effect of a prompt (95%) |
|---|---|---|---|---|
| drink_less_mrt | under 0.25 | 341 | 0.087 | +0.080 (0.066 to 0.097) |
| drink_less_mrt | 0.25 to 0.75 | 47 | 0.303 | +0.219 (0.139 to 0.288) |
| heartsteps | 0.25 to 0.75 | 37 | 0.458 | +0.019 (-0.009 to 0.045) |
| planning_studying | under 0.25 | 18 | 0.108 | +0.087 (-0.047 to 0.208) |
| planning_studying | 0.25 to 0.75 | 98 | 0.56 | +0.013 (-0.045 to 0.068) |
| planning_studying | over 0.75 | 234 | 0.891 | +0.007 (-0.014 to 0.027) |
| staywell_mrt | under 0.25 | 69 | 0.094 | +0.020 (-0.005 to 0.048) |
| staywell_mrt | 0.25 to 0.75 | 115 | 0.533 | +0.003 (-0.032 to 0.035) |
| staywell_mrt | over 0.75 | 142 | 0.864 | -0.000 (-0.021 to 0.019) |

## Effect by thirds, against the prediction

"The prediction gives" scales the trial's overall effect by each third's 4p(1-p). A constant push would also give the same log-odds effect in every third.

| Trial | Third | People | Mean rate p | 4p(1-p) | Effect seen (95%) | Effect the prediction gives | Effect in log-odds |
|---|---|---|---|---|---|---|---|
| drink_less_mrt | low | 242 | 0.062 | 0.233 | +0.074 (0.055 to 0.096) | +0.059 | +1.452 |
| drink_less_mrt | middle | 166 | 0.09 | 0.328 | +0.071 (0.047 to 0.096) | +0.083 | +1.426 |
| drink_less_mrt | high | 121 | 0.22 | 0.654 | +0.152 (0.109 to 0.196) | +0.166 | +1.254 |
| heartsteps | low | 21 | 0.335 | 0.877 | -0.030 (-0.078 to 0.013) | +0.016 | -0.123 |
| heartsteps | middle | 21 | 0.443 | 0.985 | +0.013 (-0.035 to 0.073) | +0.018 | +0.055 |
| heartsteps | high | 18 | 0.567 | 0.957 | +0.063 (0.023 to 0.111) | +0.017 | +0.252 |
| planning_studying | low | 136 | 0.55 | 0.816 | +0.015 (-0.038 to 0.072) | +0.013 | +0.073 |
| planning_studying | middle | 168 | 0.887 | 0.399 | +0.022 (-0.01 to 0.054) | +0.006 | +0.284 |
| planning_studying | high | 105 | 0.924 | 0.279 | -0.008 (-0.031 to 0.018) | +0.004 | -0.223 |
| staywell_mrt | low | 103 | 0.199 | 0.543 | +0.029 (-0.004 to 0.058) | +0.002 | +0.182 |
| staywell_mrt | middle | 119 | 0.697 | 0.816 | -0.008 (-0.041 to 0.022) | +0.003 | -0.045 |
| staywell_mrt | high | 106 | 0.902 | 0.346 | +0.002 (-0.018 to 0.026) | +0.001 | +0.024 |

## Slopes

Change in the effect per unit of the moderator, from one weighted regression per trial. Where the two moderators are highly correlated (everyone under one half, as in drink_less_mrt) the data cannot tell them apart.

| Trial | Slope of the effect on 4p(1-p) (95%) | Slope of the effect on p itself (95%) | Correlation of the two across people |
|---|---|---|---|
| drink_less_mrt | +0.242 (0.129 to 0.349) | +0.588 (0.313 to 0.919) | 0.953 |
| heartsteps | +0.249 (-0.16 to 0.626) | +0.300 (0.094 to 0.582) | 0.414 |
| planning_studying | +0.020 (-0.084 to 0.116) | -0.049 (-0.168 to 0.102) | -0.61 |
| staywell_mrt | +0.001 (-0.071 to 0.069) | -0.029 (-0.072 to 0.011) | 0.017 |

## Reading

- **drink_less_mrt** fits a constant push in log-odds: the prompt multiplies the odds of opening the app by about four whatever the person's usual rate, so in points it adds more for people who open it more. Seen: +0.074, +0.071, +0.152 by thirds; predicted: +0.059, +0.083, +0.166.
- **staywell_mrt** and **planning_studying**: not informative. With an average effect near zero the prediction gives effects of under 1 point in every third, far below what these samples can detect (intervals of 2 to 6 points either way). A real pattern of that size, or opposite effects in different people that cancel, would both look like this. The planning prompt shows +9 points for the 18 children who rarely used the app, with an interval from -5 to +21.
- **heartsteps**: the effect on this yes/no outcome rises with the usual rate (slope on p +0.30, 0.09 to 0.58; the top third +6 points). Since 4p(1-p) barely varies here, this is not evidence for the prediction; it says the suggestion works better for people who already walk more. The outcome is our cut-off, not the trial's.
- Together: where a prompt works, it works in proportion to how often the person already acts, over the range under one half. Nothing here can show whether the effect falls again above one half, which is the part of the prediction that would matter most for design. Testing it needs a trial with a real effect and people on both sides of one half.
- Limits: four trials, three kinds of outcome, thirds and bands chosen by us, nothing corrected for the number of looks, and each usual rate is measured with error, which blurs differences between groups. People counted in a band are those with at least one half of their data in it, so a person can appear in two.
- For a coach, with that caution: a prompt is not a rescue tool. In the trial where it worked, it added least for the people who almost never acted.

