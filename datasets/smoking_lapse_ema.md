# smoking_lapse_ema

EMASENS: 16 hourly EMAs a day for 10 days during a quit attempt (lapses, craving, motivation, context)

| | |
|---|---|
| Domain | smoking cessation |
| Design | observational EMA (16 hourly prompts a day for 10 days, plus a lapse button) during a quit attempt |
| Size | 38 units (people or conversations), 67,705 events |
| Source | https://doi.org/10.5281/zenodo.12532026 |
| License | CC-BY-4.0 (commercial_ok: `True`) |
| Access | open download (Zenodo) |
| In this repo | yes: `data/smoking_lapse_ema/events.jsonl` |
| Cite | Perski O, Li K, Pontikos N, Simons D, Goldstein SP, Naughton F, Brown J. Supervised machine learning to predict smoking lapses from Ecological Momentary Assessments and sensor data: Implications for just-in-time adaptive intervention development. PLOS Digital Health 3(8), e0000594 (2024). Data and code: Zenodo doi:10.5281/zenodo.12532026 |

## In the standard format

| Kind | Events |
|---|---|
| intention | 384 |
| report | 6,080 |
| behavior | 5,105 |
| measure | 56,136 |

Each unit is observed for a median of 10.0 days. Intentions with a rated strength: 0%. Asks answered: 77%.

**intention: behavior, horizon, set by**

- `smoking.abstinent, day, self`: 384

**report: asked by, counted as answered within**

- `app, hourly EMA (next prompt an hour later)`: 6,080

**behavior: name, unit, source, window**

- `smoking.lapse, lapse (1/0), self, since the previous prompt`: 4,678
- `smoking.abstinent, abstinent (1/0), self, day`: 383
- `smoking.lapse, lapse (1/0), self, lapse button entry`: 44

**measure: construct**

- `mood_item`: 37,424
- `craving`: 4,678
- `abstinence_motivation`: 4,678
- `self_efficacy`: 4,678
- `perceived_stress`: 4,678

First row of each kind, as stored:

```json
{"dataset": "smoking_lapse_ema", "domain": "smoking cessation", "unit": "smoking_lapse_ema:p1", "t": 0, "seq": -1, "kind": "intention", "behavior": "smoking.abstinent", "target": 1, "unit_of_measure": "abstinent (1/0)", "horizon": "day", "set_by": "self", "cue": null, "text": "quit attempt: no smoking", "cigarettes_per_day_baseline": 7.0, "sex": "Male", "age": 37.0, "motivation_to_stop": "I want to stop smoking but haven't though about when"}
{"dataset": "smoking_lapse_ema", "domain": "smoking cessation", "unit": "smoking_lapse_ema:p1", "t": 0.2917, "seq": 0, "kind": "report", "asked_by": "app", "answered": true, "latency": 0.003, "value": null, "within": "hourly EMA (next prompt an hour later)", "asked_index": 0, "study_day": 1}
{"dataset": "smoking_lapse_ema", "domain": "smoking cessation", "unit": "smoking_lapse_ema:p1", "t": 0.2918, "seq": 0, "kind": "behavior", "behavior": "smoking.lapse", "value": 0, "unit_of_measure": "lapse (1/0)", "source": "self", "window": "since the previous prompt"}
{"dataset": "smoking_lapse_ema", "domain": "smoking cessation", "unit": "smoking_lapse_ema:p1", "t": 0.2918, "seq": 0, "kind": "measure", "construct": "craving", "instrument": "hourly EMA: craving, 0-10", "value": 7.0, "range": [0, 10]}
```

## What a reader must know

UK adult smokers attempting to stop (2022-2023), 38 in the shared analytic sample (people with >= 60% of EMAs answered). Source file: data/analytic_sample_1.rds (6,124 rows; converted to csv in fetch()). Its EMA items carry the suffix _imp: missed EMAs (EMA_date_time missing, 1,402 rows) were filled by the authors with a Kalman filter. Here only ANSWERED EMAs give behavior and measure rows; imputed values are not used (note: the paper's "6,124 EMAs, 6.9% lapses" counts imputed rows; the authors' script also fills calm_imp from the excited item, so calm is left out). Rows with no EMA_number are entries from the lapse button (self-started; treated as answered, not an ask). t = days since midnight of the person's first prompt day, on the file's clock (EMA_date, EMA_hour and EMA_date_time all read as UTC, as the authors' code joins them; UK summer time would put prompts an hour later on the wall clock); prompts at the scheduled hour (EMA_date + EMA_hour; most people 7:00-22:00, a few set half hours), answers at their own time. Report rows: one per scheduled hourly prompt (160 per person; a few people have extra rows), answered = an answer was logged; latency = hours from the scheduled hour to the answer (from EMA_date_time; can be slightly negative for people whose prompts came at half hours). Intention: one per prompted person-day, behavior smoking.abstinent, target 1, horizon day, set_by self (they were attempting to stop; their own stage varied: motivation_to_stop is on the row). Behavior smoking.abstinent per study day = 0 if any answered EMA or button entry that day reported a lapse, 1 if at least one EMA was answered and none did, no row if nothing was answered. smoking.lapse per answered EMA (1 = smoked since the last prompt, window "since the previous prompt"). Measures per answered EMA (0-10 items): craving, abstinence_motivation, self_efficacy (confidence to stay abstinent), perceived_stress (stressed), and mood items happy, sad, anxious, irritable, bored, excited, enthusiastic, contented as construct mood_item with the item name in instrument. Context (location, activity, social context, alcohol, caffeine, nicotine use, pain) is not converted. Heart rate and steps: the raw Fitbit data are not shared (ethics); analytic_sample_2.rds only holds window features (slopes, SDs, min/max of heart rate and steps over 1-3 hours), not converted. Baseline cigarettes per day, sex, age are on the intention rows.

## What it shows

- **Will an intention be carried out? (T1)** 383 intentions of 38 people, 70% carried out. AUROC: the person's own past rate 0.854 (0.772 to 0.909); best model here (logistic regression) 0.86; a model trained only on the other datasets 0.872 (0.802 to 0.924).
- **Will this person go quiet? (T2)** 38 people, 8% answer under half in weeks 2-4. Week-1 answer rate alone: AUROC 0.681 (0.351 to 0.919). Only 3 people in the smaller class: read the interval, not the number.
- **Tomorrow's behavior (T5)** 231 person-days, 38 people. Error relative to "same as yesterday" (1.0): 7-day mean 1.443, ridge on lags 1.615.
- **Answering when asked** (app; answered = hourly EMA (next prompt an hour later)): 77% (74 to 80%) of 6,080 asks, 38 people. Week 1 vs weeks 2-4 across people: rho 0.429 (0.101 to 0.684).
- **How reliable each metric is here** (share of between-person differences that is signal; 0.7 to compare groups, 0.9 to act on one person): report rate 0.83 (38 people); reply latency 0.936 (38 people); enactment rate 0.893 (38 people); lapse recovery 0.996 (11 people).

Intervals are 95%, by resampling people. Definitions and all datasets side by side: [TASKS.md](../results/TASKS.md), [CARDS.md](CARDS.md), [CROSS.md](../results/CROSS.md), [VALIDITY.md](../results/VALIDITY.md).
