# badas_ema

BADAS-EMA: twice-daily smartphone EMA of mood symptoms, sleep, medication adherence and GPS in bipolar disorder

| | |
|---|---|
| Domain | mental health |
| Design | observational EMA (twice-daily random prompts within self-chosen windows, plus voluntary entries), 2-435 days |
| Size | 49 units (people or conversations), 52,532 events |
| Source | https://doi.org/10.7910/DVN/BBJJPC |
| License | CC0-1.0 (commercial_ok: `True`) |
| Access | open download (Harvard Dataverse) |
| In this repo | yes: `data/badas_ema/events.jsonl` |
| Cite | O'Rourke N. BADAS - EMA. Harvard Dataverse (2025), doi:10.7910/DVN/BBJJPC. Methods: O'Rourke N, Sixsmith A, BADAS Study Team. Ecological momentary assessment of mood and movement with bipolar disorder over time: participant recruitment and efficacy of study methods. International Journal of Methods in Psychiatric Research 30(4), e1895 (2021). |

## In the standard format

| Kind | Events |
|---|---|
| report | 14,584 |
| behavior | 14,059 |
| measure | 23,889 |

Each unit is observed for a median of 120.4 days. Asks answered: 60%. Asks reconstructed from the protocol, not logged: 100%.

**behavior: name, unit, source, window**

- `mobility.gps_distance_km, km, sensor, moment of the questionnaire`: 9,534
- `medication.taken, took as prescribed (1/0), self, since the last morning report (morning item)`: 4,525

**measure: construct**

- `depressive_symptoms`: 9,676
- `manic_symptoms`: 9,676
- `sleep_quality`: 4,537

**report: asked by, counted as answered within**

- `app, am questionnaire that day (ask inferred)`: 7,292
- `app, pm questionnaire that day (ask inferred)`: 7,292

First row of each kind, as stored:

```json
{"dataset": "badas_ema", "domain": "mental health", "unit": "badas_ema:1286", "t": 0.3125, "seq": 0, "kind": "behavior", "behavior": "medication.taken", "value": 1, "unit_of_measure": "took as prescribed (1/0)", "source": "self", "window": "since the last morning report (morning item)", "adhere_native": 0}
{"dataset": "badas_ema", "domain": "mental health", "unit": "badas_ema:1286", "t": 0.3125, "seq": 0, "kind": "measure", "construct": "depressive_symptoms", "instrument": "BDSx depression (10 items 0-2; cognitive 4, somatic 5)", "value": 9.0, "range": [0, 20], "clinical_depression": 0.0, "mixed": 0.0, "questionnaire": "am", "prompted": false, "sex": 2}
{"dataset": "badas_ema", "domain": "mental health", "unit": "badas_ema:1286", "t": 0.375, "seq": 10000, "kind": "report", "asked_by": "app", "answered": true, "latency": null, "value": null, "within": "am questionnaire that day (ask inferred)", "asked_index": 0, "answered_prompted": true, "questionnaire": "am", "inferred": true, "study_compliance": 0.7252511181996767}
```

## What a reader must know

Adults with bipolar disorder (Israel/Canada, 2017-2019) in the BADAS study; the file has 49 people (RESPID) and 9,676 completed questionnaires. Only completed questionnaires are in the data (sent prompts are not logged): each person was prompted once in an a.m. and once in a p.m. window they had named as available, up to 3 times within 30 minutes, and could also answer unprompted (PROMPTED 1 = prompted, 2 = voluntary: read from the counts, 70% / 30%, not documented). t = days since midnight of the person's first questionnaire day, with clock time. Report rows are INFERRED: two asks per day (a.m., p.m.) for every day from the person's first to last questionnaire; answered = a questionnaire of that type that day (type from content: a.m. ones carry SLEEP/ADHERE, p.m. ones carry EVENT; 297 questionnaires with neither are not used for asks), answered_prompted = at least one of them was a prompted one; inferred asks sit at 9:00 (a.m.) and 18:00 (p.m.) as placeholders. Answer rate 59% a.m., 61% p.m. (44% / 46% counting prompted answers only). Schedule pauses and changes are not in the data, so inferred non-answers include days the person was not being asked. The study's own compliance (COMPLY) = questionnaires per day of participation (TALLY / DURATION), kept on each person's first report row. Behavior medication.taken = 1 when ADHERE = 0, else 0 (morning item; the coding 0/1/2 is NOT documented: 0 is the answer on 88% of mornings and goes with the lowest symptom and best sleep scores, so 0 is read as "took as prescribed"; native value kept in adhere_native; 1 person answers 1 on every morning). mobility.gps_distance_km = KILOMETE, read as km from the person's estimated home at the questionnaire (undocumented; up to 7,700 km on travel, TRAVEL flag kept); -99 (142 rows) left out; DISTANCE (= KILOMETE / SPAN) is not converted. Measures (BDSx, 20 adjectives rated 0-2): depressive_symptoms (DEPRESS, 0-20 = cognitive + somatic), manic_symptoms (MANIA, 0-20 = affrontive + elation), subscales in instrument text, CLINDEP / CLINMAN / MIXED flags on the row; sleep_quality (SLEEP, 0-4, morning; direction undocumented). The p.m. event items (EVENT type, SIGNIFIC, IMPACT, CONTROL: non-integer values, apparently rescaled) and partner fields (COUPLE) are not converted. Sex (1/2) is on measure rows. Sanity: 9,676 questionnaires / 49 people = 197 each (paper: 196, range 3-543); mean questionnaires per day of participation 1.4 (paper: 1.4).

## What it shows

Nothing yet: this dataset is in the format but in none of the tasks or tables.

Intervals are 95%, by resampling people. Definitions and all datasets side by side: [TASKS.md](../results/TASKS.md), [CARDS.md](CARDS.md), [CROSS.md](../results/CROSS.md), [VALIDITY.md](../results/VALIDITY.md).
