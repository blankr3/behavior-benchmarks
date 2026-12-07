# heartsteps

HeartSteps V1: micro-randomized walking prompts

| | |
|---|---|
| Domain | physical activity |
| Design | micro-randomized trial (5 decision points a day, 42 days, prompt with probability 0.6 when available) |
| Size | 37 units (people or conversations), 26,186 events |
| Source | https://github.com/klasnja/HeartStepsV1 |
| License | CC-BY-4.0 (commercial_ok: `True`) |
| Access | open download |
| In this repo | yes: `data/heartsteps/events.jsonl` |
| Cite | Klasnja P, Smith S, Seewald NJ, Lee A, Hall K, Luers B, Hekler EB, Murphy SA. Efficacy of contextually tailored suggestions for physical activity: a micro-randomized optimization trial of HeartSteps. Ann Behav Med 53:573 (2019). |

## In the standard format

| Kind | Events |
|---|---|
| opportunity | 8,274 |
| prompt | 6,590 |
| report | 3,915 |
| behavior | 7,233 |
| measure | 174 |

Each unit is observed for a median of 42.8 days. Moments the person was available: 80%. Prompt rows where a prompt was sent: 59%. Asks answered: 52%.

**prompt: probability of prompting**

- `0.6`: 6,590

**report: asked by, counted as answered within**

- `app, until the next prompt`: 3,915

**behavior: name, unit, source, window**

- `physical_activity.walk_after_prompt, steps, sensor, 30 min after the decision point`: 7,233

**measure: construct**

- `self_efficacy`: 72
- `activity_level`: 65
- `conscientiousness`: 37

First row of each kind, as stored:

```json
{"dataset": "heartsteps", "domain": "physical activity", "unit": "heartsteps:1", "t": 0.0, "seq": 0, "kind": "opportunity", "available": true, "planned": false}
{"dataset": "heartsteps", "domain": "physical activity", "unit": "heartsteps:1", "t": 0.0, "seq": 0, "kind": "prompt", "prompted": true, "p_prompt": 0.6, "content": "sedentary"}
{"dataset": "heartsteps", "domain": "physical activity", "unit": "heartsteps:1", "t": 0.0, "seq": 0, "kind": "report", "asked_by": "app", "answered": true, "latency": null, "value": "good", "within": "until the next prompt"}
{"dataset": "heartsteps", "domain": "physical activity", "unit": "heartsteps:1", "t": 0.0, "seq": 0, "kind": "behavior", "behavior": "physical_activity.walk_after_prompt", "value": 1311.0, "before": 0.0, "unit_of_measure": "steps", "source": "sensor", "window": "30 min after the decision point"}
{"dataset": "heartsteps", "domain": "physical activity", "unit": "heartsteps:1", "t": 0, "seq": 0, "kind": "measure", "construct": "self_efficacy", "instrument": "Self-efficacy for physical activity", "value": 19.0, "when": "intake"}
```

## What a reader must know

Walking, not a behavior the person chose to work on. The behavior row is steps in the 30 minutes after the decision point, with the 30 minutes before in `before`. A report row exists only when a prompt was sent (thumbs up or down before the next prompt).

## What it shows

- **Will this person go quiet? (T2)** 37 people, 54% answer under half in weeks 2-4. Week-1 answer rate alone: AUROC 0.737 (0.559 to 0.891).
- **What does a prompt change? (T3)** physical_activity.walk_after_prompt, 30 min after the decision point; 5,599 randomized moments; unprompted level 238.431. Effect +16% (-0% to +35%); weeks 1-3 +40% (+17% to +68%); weeks 4-6 -6% (-22% to +11%).
- **Answering when asked** (app; answered = until the next prompt): 52% (46 to 58%) of 3,915 asks, 37 people. Week 4 is 0.858 of week 1. Week 1 vs weeks 2-4 across people: rho 0.626 (0.34 to 0.827).
- **How reliable each metric is here** (share of between-person differences that is signal; 0.7 to compare groups, 0.9 to act on one person): report rate 0.935 (37 people, first vs second two weeks 0.66); prompt burden 0.594 (37 people, first vs second two weeks 0.233).
- **Do the first two weeks predict the next two?** report rate → report rate: rho 0.668 (0.329 to 0.861), 37 people.
- **Randomized moves (T6)**: 1 comparisons, 0 with an interval that leaves out 0 (not adjusted for the number of comparisons). 
  - prompt vs none, log steps in the 30 minutes after the decision point (0.1 = about 10% more steps): +0.151 (-0.001 to 0.303)

Intervals are 95%, by resampling people. Definitions and all datasets side by side: [TASKS.md](../results/TASKS.md), [CARDS.md](CARDS.md), [CROSS.md](../results/CROSS.md), [VALIDITY.md](../results/VALIDITY.md).
