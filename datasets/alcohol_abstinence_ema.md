# alcohol_abstinence_ema

Alcohol-dependent outpatients trying to stay abstinent: 4 weeks of random and temptation-triggered EMA

| | |
|---|---|
| Domain | alcohol reduction |
| Design | observational EMA (3 random prompts a day for 4 weeks, plus event-contingent temptation entries) |
| Size | 43 units (people or conversations), 15,419 events |
| Source | https://data.mendeley.com/datasets/x4dwgtnmny/1 |
| License | CC-BY-4.0 (commercial_ok: `True`) |
| Access | open download (Mendeley Data) |
| In this repo | yes: `data/alcohol_abstinence_ema/events.jsonl` |
| Cite | Waters AJ, Schoenmakers TM, Snelleman M, Szeto EH, Franken IHA, Hendriks VM, van de Mheen D. Affect, motivation, temptation, and drinking among alcohol-dependent outpatients trying to maintain abstinence: An Ecological Momentary Assessment study. Drug and Alcohol Dependence 206, 107626 (2020). Data: Mendeley Data doi:10.17632/x4dwgtnmny.1 |

## In the standard format

| Kind | Events |
|---|---|
| intention | 43 |
| opportunity | 150 |
| report | 3,072 |
| behavior | 41 |
| measure | 12,113 |

Each unit is observed for a median of 28 days. Intentions with a rated strength: 0%. Asks answered: 58%. Asks reconstructed from the protocol, not logged: 100%. Moments the person was available: 100%.

**intention: behavior, horizon, set by**

- `alcohol.abstinent, deadline, coach`: 43

**report: asked by, counted as answered within**

- `app, random PDA assessment (ask inferred: 3 a day)`: 3,072

**measure: construct**

- `temptation`: 2,020
- `craving`: 2,019
- `negative_affect`: 2,019
- `positive_affect`: 2,019
- `perceived_stress`: 2,018
- `abstinence_motivation`: 2,018

**behavior: name, unit, source, window**

- `alcohol.abstinent, abstinent (1/0), self, whole EMA period`: 41

First row of each kind, as stored:

```json
{"dataset": "alcohol_abstinence_ema", "domain": "alcohol reduction", "unit": "alcohol_abstinence_ema:1", "t": 0, "seq": 0, "kind": "intention", "behavior": "alcohol.abstinent", "target": 1, "unit_of_measure": "abstinent (1/0)", "horizon": "deadline", "due_t": 27, "set_by": "coach", "cue": null, "text": "maintain abstinence (treatment goal)"}
{"dataset": "alcohol_abstinence_ema", "domain": "alcohol reduction", "unit": "alcohol_abstinence_ema:1", "t": 0.4166666666666667, "seq": 1003, "kind": "report", "asked_by": "app", "answered": true, "latency": null, "value": null, "within": "random PDA assessment (ask inferred: 3 a day)", "asked_index": 0, "inferred": true}
{"dataset": "alcohol_abstinence_ema", "domain": "alcohol reduction", "unit": "alcohol_abstinence_ema:1", "t": 0.6453, "seq": 1, "kind": "measure", "construct": "craving", "instrument": "EMA (random assessment): craving, 1 item", "value": 1.0, "range": [1, 7], "assessment": "random"}
{"dataset": "alcohol_abstinence_ema", "domain": "alcohol reduction", "unit": "alcohol_abstinence_ema:1", "t": 1.4921, "seq": 3, "kind": "opportunity", "available": true, "planned": false, "trigger": "temptation"}
{"dataset": "alcohol_abstinence_ema", "domain": "alcohol reduction", "unit": "alcohol_abstinence_ema:1", "t": 27, "seq": 99999, "kind": "behavior", "behavior": "alcohol.abstinent", "value": 0, "unit_of_measure": "abstinent (1/0)", "source": "self", "window": "whole EMA period"}
```

## What a reader must know

Dutch outpatients in treatment for alcohol dependence (2013-2014) whose treatment goal was abstinence. The shared file (dad1.sas7bdat) has the assessments only; drinking is a per-person flag: anydrinker 1 = drank at least once during the 4 weeks (lapser, 14), 0 = abstinent throughout (27), missing for 2. Per-day drinking is NOT in the file. So: one intention per person at t = 0, behavior alcohol.abstinent, target 1, horizon deadline, due_t = the person's last study day, set_by coach (abstinence was the treatment goal; the paper calls them patients trying to maintain abstinence), and one behavior row alcohol.abstinent at the last study day, value 1 - anydrinker, window "whole EMA period" (none for the 2 without the flag); enacted = abstinent throughout. t = days since midnight of the first assessment day, with clock time from STARTED_ASS. Random assessments (AssessmentType 1, 1,870) -> inferred report rows: three asks per study day (day 1..the person's last day in the file), answered for as many as were completed that day (capped at 3; 3 person-days had 4-5); ask times are placeholders (10:00, 15:00, 20:00), latency unknown. Temptation assessments (AssessmentType 2, 150, entered by the person when tempted) -> opportunity rows (available True, planned False, trigger "temptation"): moments a lapse could happen. Every assessment gives measures: craving (1-7), temptation (mean of 2 items, 1-7; temptation_3_rev 1-5 on the row), perceived_stress (mean of 2 items, 1-5), abstinence_motivation (1-7), negative_affect and positive_affect (PANAS short forms, 1-5); item wordings are not in the data. assessment = random / temptation on each measure row. Sanity: 14 lapsers and 27 abstainers (paper: 14 and 27); random-assessment answer rate over inferred asks 58%.

## What it shows

Nothing yet: this dataset is in the format but in none of the tasks or tables.

Intervals are 95%, by resampling people. Definitions and all datasets side by side: [TASKS.md](../results/TASKS.md), [CARDS.md](CARDS.md), [CROSS.md](../results/CROSS.md), [VALIDITY.md](../results/VALIDITY.md).
