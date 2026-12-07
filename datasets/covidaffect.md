# covidaffect

CoVidAffect: app-prompted valence and arousal ratings in Spain after the COVID-19 outbreak (Mar-Jun 2020)

| | |
|---|---|
| Domain | mental health |
| Design | observational citizen-science EMA (app notifications several times a day, plus self-initiated web ratings) |
| Size | 999 units (people or conversations), 62,669 events |
| Source | https://doi.org/10.5281/zenodo.4024141 |
| License | CC-BY-4.0 (commercial_ok: `True`) |
| Access | open download (Zenodo) |
| In this repo | yes: `data/covidaffect/events.jsonl` |
| Cite | Bailon C, Goicoechea C, Baños O, Damas M, Pomares H, Correa A, Sanabria D, Perakakis P. CoVidAffect, real-time monitoring of mood variations following the COVID-19 outbreak in Spain. Scientific Data 7, 365 (2020). Data: Zenodo doi:10.5281/zenodo.4024141 (version date_11.10.2020). |

## In the standard format

| Kind | Events |
|---|---|
| report | 26,995 |
| behavior | 387 |
| measure | 35,287 |

Each unit is observed for a median of 0.0 days. Asks answered: 56%. Asks reconstructed from the protocol, not logged: 100%.

**report: asked by, counted as answered within**

- `app, app notification (ask inferred: 5 a day)`: 26,995

**measure: construct**

- `mood`: 17,452
- `arousal`: 17,444
- `perceived_health`: 391

**behavior: name, unit, source, window**

- `physical_activity.exercise_hours_self, hours (band midpoint), self, context questionnaire (period not stated)`: 387

First row of each kind, as stored:

```json
{"dataset": "covidaffect", "domain": "mental health", "unit": "covidaffect:10", "t": 0.4166666666666667, "seq": 100000, "kind": "report", "asked_by": "app", "answered": true, "latency": 0.005, "value": null, "within": "app notification (ask inferred: 5 a day)", "asked_index": 0, "inferred": true}
{"dataset": "covidaffect", "domain": "mental health", "unit": "covidaffect:10", "t": 0.8545, "seq": 0, "kind": "measure", "construct": "mood", "instrument": "valence slider -50..+50 (App)", "value": -22.0, "range": [-50, 50], "slider_start": -22.0, "input": "App", "sex": "fem", "age": 53.0, "valence_before_crisis": 20.0, "household": "5", "income": "1000-1500"}
{"dataset": "covidaffect", "domain": "mental health", "unit": "covidaffect:10", "t": 34.0, "seq": 200001, "kind": "behavior", "behavior": "physical_activity.exercise_hours_self", "value": 3.0, "unit_of_measure": "hours (band midpoint)", "source": "self", "window": "context questionnaire (period not stated)", "native": "2-4"}
```

## What a reader must know

Adults in Spain who signed up at covidaffect.info, 28 Mar - 21 Jun 2020 (the release named 11.10.2020 holds data to 21 Jun, not 7 months). 999 participants, 17,452 ratings (15,887 from the app, 1,565 on the web). Each rating gives measures mood (valence, -50..+50) and arousal (0-100); the slider start positions are on the row. App ratings answer a notification: timestamp = when the notification was launched, answer_timestamp = when the rating was given, so latency = the difference in hours (median 7 minutes; 1 negative value set to None). Unanswered notifications are NOT in the file, so answer rates cannot be read directly. Report rows are therefore inferred: for app users, 5 asks a day (the main notification hours were 10, 13, 16, 19, 22; a 7:00 one also appears) on every day from the person's first to last app rating, answered for as many app ratings as were given that day (capped at 5: 631 of 15,887 app ratings fall beyond the cap and keep only their measure rows); answered asks carry the observed latency. People who stopped answering are indistinguishable from people who uninstalled the app. Web ratings are self-initiated: measures only. t = days since midnight of the person's first rating day, Spanish local clock. Context questionnaire (context.csv, 395 answers from 99 people, occasional): physical exercise hours band (0-2, 2-4, 4-6, 6-8, 8+ hours, period not stated; the participants file says before the crisis) -> behavior physical_activity.exercise_hours_self at the band midpoint (8+ -> 9) with the band in native; perceived health (1-5) -> measure perceived_health; sleep and social contact compared with before, work change: not converted. Baseline (from participants.csv, on the first measure row): sex, age, pre-crisis valence, household size, income band. Postcodes are left out. Sanity: inferred app answer rate 56.5% (no published compliance figure to compare).

## What it shows

Nothing yet: this dataset is in the format but in none of the tasks or tables.

Intervals are 95%, by resampling people. Definitions and all datasets side by side: [TASKS.md](../results/TASKS.md), [CARDS.md](CARDS.md), [CROSS.md](../results/CROSS.md), [VALIDITY.md](../results/VALIDITY.md).
