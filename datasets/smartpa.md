# smartpa

SmartPA: EMA of physical activity intentions, plans, stress and mood (4 prompts a day, 21 days)

| | |
|---|---|
| Domain | physical activity |
| Design | observational EMA (4 prompts a day for 21 days), several cohorts 2020-2023 |
| Size | 52 units (people or conversations), 32,613 events |
| Source | https://zenodo.org/records/10960402 |
| License | CC-BY-4.0 (commercial_ok: `True`) |
| Access | open download (Zenodo) |
| In this repo | yes: `data/smartpa/events.jsonl` |
| Cite | Haag D, Blechert J. Data for "The Role of Mood and Stress in Physical Activity Engagement: Insights from Ecological Momentary Assessment". Zenodo (2024), doi:10.5281/zenodo.10960402. SmartPA study, University of Salzburg and Ludwig Boltzmann Institute for Digital Health and Prevention. |

## In the standard format

| Kind | Events |
|---|---|
| intention | 999 |
| report | 4,368 |
| behavior | 5,845 |
| measure | 21,401 |

Each unit is observed for a median of 20.5 days. Asks answered: 68%. Intentions with a rated strength: 0%.

**report: asked by, counted as answered within**

- `app, until the next prompt`: 4,368

**measure: construct**

- `intention_strength`: 3,683
- `perceived_stress`: 2,953
- `positive_affect`: 2,953
- `negative_affect`: 2,953
- `fatigue`: 2,953
- `motivation`: 2,953
- `(other)`: 2,953

**intention: behavior, horizon, set by**

- `physical_activity.active_since_last_prompt, deadline, self`: 565
- `physical_activity.mvpa_minutes_self, day, self`: 434

**behavior: name, unit, source, window**

- `physical_activity.active_since_last_prompt, active (1/0), self, since the last prompt`: 2,952
- `physical_activity.mvpa_minutes_self, minutes, self, since the last prompt`: 2,893

First row of each kind, as stored:

```json
{"dataset": "smartpa", "domain": "physical activity", "unit": "smartpa:2gkq", "t": 0.3771, "seq": 0, "kind": "report", "signal": 1, "asked_by": "app", "answered": true, "latency": 0.055, "value": null, "within": "until the next prompt", "asked_index": 0}
{"dataset": "smartpa", "domain": "physical activity", "unit": "smartpa:2gkq", "t": 0.3771, "seq": 1, "kind": "measure", "signal": 1, "construct": "perceived_stress", "instrument": "EMA perceived stress, mean of 2 PSS items (0-100 sliders)", "value": 39.0, "range": [0, 100]}
{"dataset": "smartpa", "domain": "physical activity", "unit": "smartpa:2gkq", "t": 0.3771, "seq": 2, "kind": "intention", "signal": 1, "behavior": "physical_activity.active_since_last_prompt", "target": 1, "unit_of_measure": "active (1/0)", "horizon": "deadline", "due_t": 0.5424, "link": "2022-05-07#1", "set_by": "self", "cue": null, "action_planning": 94.0, "plan_self_efficacy": 90.0}
{"dataset": "smartpa", "domain": "physical activity", "unit": "smartpa:2gkq", "t": 0.5424, "seq": 3, "kind": "behavior", "signal": 2, "behavior": "physical_activity.active_since_last_prompt", "value": 0, "unit_of_measure": "active (1/0)", "source": "self", "window": "since the last prompt", "link": null, "plan_failed": false, "plan_barrier": null, "other_activity": null, "cycling": null, "running": null, "workout": null, "walking": null, "hiking": null}
```

## What a reader must know

German-speaking adults (Austria), cohorts from June 2020 to May 2023; the file is a full grid of 52 people x 21 days x 4 signals (about 9:00, 13:00, 17:00, 21:00). No codebook is published: item meanings below are read from the item names and their skip patterns. t = days since the person's first EMA date + the local clock time the prompt was started (timestamps carry a Z but are local clock times), or the signal's nominal hour when not started. report: one per signal, answered = started (date.started). latency (hours from the nominal hour) is given only where date.sent sits exactly on the hour (the 2022-23 cohorts, where it is the scheduled time); in the 2020 cohorts date.sent is the submit time, so latency is None. Intentions: (1) every answered signal asks "Intention" (yes/no; read as intending to be active before the next prompt). A yes becomes an intention row, behavior physical_activity.active_since_last_prompt, target 1, horizon deadline, due_t = the next signal's time, link = this signal; strength None; action_planning = ActPlan (0-100, how concretely planned; asked only after a yes) and plan_self_efficacy = ActPlanSE are on the row. Only intentions whose next signal was answered are written (otherwise enactment is unknown; next_answered false rows are left out). Every answer, yes or no, is also a measure intention_strength 1/0. (2) the evening signal asks "Plan_Tomorrow" (yes/no) and, after a yes, planned intense and moderate minutes for tomorrow (IntenseMin_Plan, ModerateMin_Plan): an intention for the next day on physical_activity.mvpa_minutes_self, target = planned intense + moderate minutes (None when no minutes were given), horizon day; ExPlan_Tomorrow (0-100, meaning unknown) is kept as explan_tomorrow. Behavior: at each answered signal, physical_activity.active_since_last_prompt (PA_retro_merged: any activity since the last prompt, yes/no; the authors' merge of retrospective and already-reported activity) and physical_activity.mvpa_minutes_self = IntenseMin_merged + ModerateMin_merged (0 when no activity), window "since the last prompt"; summed per day these give the daily minutes the day intention is matched to (unanswered signals undercount a day; the 9:00 signal covers the previous evening). Activity types, enjoyment, company and FailPlan (a planned activity did not happen; PlanBarr = why, free text) are on the behavior row. Measures per answered signal: perceived_stress (mean of PSS1-2, 0-100), positive_affect (mean of happy, relaxed, active, energetic, 0-100), negative_affect (mean of irritated, concerned, depressed, nervous, stressed out), fatigue (tired), motivation (MotPA) and perceived_barriers (BarrPA), all 0-100 sliders. The baseline questionnaire (smartpa_pre) has unlabeled items (stage, self-efficacy, BREQ, SSPAS...) and links to only 29 of the 52 people by number: not converted. Free text in the daily file lost its umlauts in the source (bytes replaced); read as latin-1 and kept as is.

## What it shows

- **Will an intention be carried out? (T1)** 846 intentions of 48 people, 61% carried out. AUROC: the person's own past rate 0.648 (0.583 to 0.702); best model here (logistic regression) 0.651; a model trained only on the other datasets 0.586 (0.516 to 0.646).
- **Will this person go quiet? (T2)** 52 people, 23% answer under half in weeks 2-4. Week-1 answer rate alone: AUROC 0.97 (0.922 to 0.999).
- **Answering when asked** (app; answered = until the next prompt): 68% (59 to 75%) of 4,368 asks, 52 people. Week 1 vs weeks 2-4 across people: rho 0.821 (0.703 to 0.916).
- **How reliable each metric is here** (share of between-person differences that is signal; 0.7 to compare groups, 0.9 to act on one person): report rate 0.941 (52 people, first vs second two weeks 0.887); reply latency 0.751 (16 people, first vs second two weeks 0.405); enactment rate 0.561 (37 people, first vs second two weeks 0.545); lapse recovery 0.455 (26 people, first vs second two weeks 0.488).
- **Do the first two weeks predict the next two?** report rate → report rate: rho 0.887 (0.784 to 0.939), 52 people; report rate → enactment rate: rho 0.464 (0.088 to 0.74), 27 people; enactment rate → enactment rate: rho 0.545 (0.227 to 0.788), 27 people; return after a miss → enactment rate: rho 0.305 (-0.161 to 0.662), 26 people; report rate → still active: rho 0.588 (0.334 to 0.709), 52 people; enactment rate → still active: rho 0.214 (0.174 to 0.428), 41 people; return after a miss → still active: rho -0.06 (-0.196 to 0.015), 38 people.

Intervals are 95%, by resampling people. Definitions and all datasets side by side: [TASKS.md](../results/TASKS.md), [CARDS.md](CARDS.md), [CROSS.md](../results/CROSS.md), [VALIDITY.md](../results/VALIDITY.md).
