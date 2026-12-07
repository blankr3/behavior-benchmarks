# lifesnaps

LifeSnaps: Fitbit, daily surveys, self-set step goals

| | |
|---|---|
| Domain | physical activity |
| Design | observational (wearable plus daily surveys, about 4 months) |
| Size | 71 units (people or conversations), 12,460 events |
| Source | https://doi.org/10.5281/zenodo.7229547 |
| License | CC-BY-4.0 (commercial_ok: `True`) |
| Access | open download |
| In this repo | yes: `data/lifesnaps/events.jsonl` |
| Cite | Yfantidou S, Karagianni C, Efstathiou S, Vakali A, Palotti J, Giakatos DP, Marchioro T, Kazlouski A, Ferrari E, Girdzijauskas S. LifeSnaps, a 4-month multi-modal dataset capturing unobtrusive snapshots of our lives in the wild. Sci Data 9:663 (2022). |

## In the standard format

| Kind | Events |
|---|---|
| intention | 1,668 |
| report | 4,964 |
| behavior | 4,777 |
| measure | 1,051 |

Each unit is observed for a median of 71 days. Asks answered: 47%. Intentions with a rated strength: 0%.

**report: asked by, counted as answered within**

- `app, the same day`: 4,964

**behavior: name, unit, source, window**

- `physical_activity.steps, steps, sensor, day`: 4,777

**intention: behavior, horizon, set by**

- `physical_activity.steps, day, self`: 1,668

**measure: construct**

- `anxiety`: 279
- `positive_affect`: 268
- `negative_affect`: 268
- `stage_of_change`: 94
- `motivation_autonomy`: 92
- `conscientiousness`: 50

First row of each kind, as stored:

```json
{"dataset": "lifesnaps", "domain": "physical activity", "unit": "lifesnaps:1", "t": 0, "seq": 0, "kind": "report", "asked_by": "app", "answered": false, "latency": null, "value": null, "within": "the same day", "asked_index": 0, "exposure_day": 0}
{"dataset": "lifesnaps", "domain": "physical activity", "unit": "lifesnaps:1", "t": 0, "seq": 2, "kind": "behavior", "behavior": "physical_activity.steps", "value": 8833.0, "unit_of_measure": "steps", "source": "sensor", "window": "day"}
{"dataset": "lifesnaps", "domain": "physical activity", "unit": "lifesnaps:1", "t": 1, "seq": 1, "kind": "intention", "behavior": "physical_activity.steps", "target": 10000.0, "target_range": [10000.0, 15000.0], "unit_of_measure": "steps", "horizon": "day", "cue": null, "set_by": "self"}
{"dataset": "lifesnaps", "domain": "physical activity", "unit": "lifesnaps:1", "t": 7, "seq": 3, "kind": "measure", "construct": "motivation_autonomy", "instrument": "BREQ-2 relative autonomy", "value": 13.75}
```

## What a reader must know

Daily surveys ran in two rounds with a pause of about three months: a day counts as an ask only when the survey was running. The step goal is the one the person chose that day (a range; the lower end is the target).

## What it shows

- **Will an intention be carried out? (T1)** 1,439 intentions of 53 people, 77% carried out. AUROC: the person's own past rate 0.706 (0.64 to 0.752); best model here (logistic regression) 0.683; a model trained only on the other datasets 0.673 (0.601 to 0.726).
- **Will this person go quiet? (T2)** 71 people, 41% answer under half in weeks 2-4. Week-1 answer rate alone: AUROC 0.892 (0.811 to 0.965).
- **Tomorrow's behavior (T5)** 4,250 person-days, 70 people. Error relative to "same as yesterday" (1.0): 7-day mean 0.806, ridge on lags 0.8.
- **Answering when asked** (app; answered = the same day): 47% (39 to 55%) of 4,964 asks, 71 people. Week 4 is 1.041 of week 1. Week 1 vs weeks 2-4 across people: rho 0.707 (0.518 to 0.835).
- **How reliable each metric is here** (share of between-person differences that is signal; 0.7 to compare groups, 0.9 to act on one person): report rate 0.99 (71 people, first vs second two weeks 0.805); enactment rate 0.842 (40 people, first vs second two weeks 0.597); lapse recovery 0.742 (24 people, first vs second two weeks -0.269).
- **Do the first two weeks predict the next two?** report rate → report rate: rho 0.805 (0.69 to 0.889), 71 people; report rate → enactment rate: rho 0.19 (-0.186 to 0.538), 31 people; enactment rate → enactment rate: rho 0.597 (0.182 to 0.85), 23 people; return after a miss → enactment rate: rho 0.065 (-0.482 to 0.705), 15 people; report rate → still active: rho 0.691 (0.564 to 0.791), 71 people.

Intervals are 95%, by resampling people. Definitions and all datasets side by side: [TASKS.md](../results/TASKS.md), [CARDS.md](CARDS.md), [CROSS.md](../results/CROSS.md), [VALIDITY.md](../results/VALIDITY.md).
