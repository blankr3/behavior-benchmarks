# gym_team

Gym Use Behavioral Economics Experiment: team-based incentives and gym visits

| | |
|---|---|
| Domain | physical activity |
| Design | RCT (two field experiments, randomized incentive arms) |
| Size | 389 units (people or conversations), 3,890 events |
| Source | https://doi.org/10.5281/zenodo.18866086 |
| License | CC-BY-4.0 (commercial_ok: `True`) |
| Access | open download |
| In this repo | yes: `data/gym_team/events.jsonl` |
| Cite | Condliffe S, Isgin E, Saboe M. Gym Use Behavioral Economics Experiment. Zenodo (2026), 10.5281/zenodo.18866086. |

## In the standard format

| Kind | Events |
|---|---|
| prompt | 389 |
| behavior | 3,501 |

Each unit is observed for a median of 56 days. Prompt rows where a prompt was sent: 88%.

**behavior: name, unit, source, window**

- `physical_activity.gym_visits, visits, log, week`: 3,501

**prompt: probability of prompting**

- `None`: 389

**prompt: arm**

- `blue`: 52
- `individual incentive`: 52
- `team of two`: 50
- `team of three`: 49
- `community group`: 49
- `orange`: 49
- `(other)`: 88

First row of each kind, as stored:

```json
{"dataset": "gym_team", "domain": "physical activity", "unit": "gym_team:000", "t": 0, "seq": 1, "kind": "behavior", "behavior": "physical_activity.gym_visits", "value": 0, "unit_of_measure": "visits", "source": "log", "window": "week", "phase": "before"}
{"dataset": "gym_team", "domain": "physical activity", "unit": "gym_team:000", "t": 21, "seq": 0, "kind": "prompt", "prompted": true, "p_prompt": null, "arm": "team of three", "colour": "aqua", "experiment": 1, "team": "K", "content": "incentive for gym visits during weeks 1-3"}
```

## What a reader must know

Undergraduates; weekly gym visits for 3 weeks before (prewk1-3), 3 incentive weeks (week1-3) and 3 weeks after (week4-6). Dates are not in the file: t assumes the 9 weeks are back to back (prewk1 = day 0, week1 = day 21). expvisits/postvisits/previsits are the means of week1-3/week4-6/prewk1-3 (checked on every row): measured visits, not expected visits, so there are no intention rows. Arms by colour from the flags in the file: red individual incentive, yellow teams of two, aqua teams of three (experiment 1), grey community group (experiment 2), green control (flagged in both). blue, orange and purple (144 people) carry no arm or experiment flag; the record describes 245 participants in two experiments (= the 245 flagged rows), so these three colours are undocumented, kept with arm = colour. p_prompt is None: assignment probabilities are not documented. No person ID in the file: unit = row number. team = team code for team arms.

## What it shows

- **Randomized moves (T6)**: 8 comparisons, 2 with an interval that leaves out 0 (not adjusted for the number of comparisons). 
  - community group vs control, gym visits per week, 3 incentive weeks: +0.482 (0.038 to 0.976)
  - individual incentive vs control, gym visits per week, 3 incentive weeks: +0.267 (-0.187 to 0.712)
  - team of three vs control, gym visits per week, 3 incentive weeks: +0.679 (0.226 to 1.128)
  - team of two vs control, gym visits per week, 3 incentive weeks: +0.312 (-0.112 to 0.764)
  - community group vs control, after: weeks 4-6: +0.046 (-0.437 to 0.498)
  - individual incentive vs control, after: weeks 4-6: +0.041 (-0.402 to 0.444)
  - team of three vs control, after: weeks 4-6: -0.022 (-0.453 to 0.385)
  - team of two vs control, after: weeks 4-6: +0.08 (-0.343 to 0.505)

Intervals are 95%, by resampling people. Definitions and all datasets side by side: [TASKS.md](../results/TASKS.md), [CARDS.md](CARDS.md), [CROSS.md](../results/CROSS.md), [VALIDITY.md](../results/VALIDITY.md).
