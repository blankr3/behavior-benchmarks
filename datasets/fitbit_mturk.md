# fitbit_mturk

FitBit Fitness Tracker Data (Amazon Mechanical Turk respondents, Mar-May 2016)

| | |
|---|---|
| Domain | physical activity |
| Design | observational (consumer wearable exports from an online survey) |
| Size | 35 units (people or conversations), 4,951 events |
| Source | https://zenodo.org/records/53894 |
| License | CC-BY-4.0 (commercial_ok: `True`) |
| Access | open download |
| In this repo | yes: `data/fitbit_mturk/events.jsonl` |
| Cite | Furberg R, Brinton J, Keating M, Ortiz A. Crowd-sourced Fitbit datasets 03.12.2016-05.12.2016. Zenodo (2016). doi:10.5281/zenodo.53894 |

## In the standard format

| Kind | Events |
|---|---|
| behavior | 4,951 |

Each unit is observed for a median of 48 days. 

**behavior: name, unit, source, window**

- `physical_activity.steps, steps, sensor, day`: 1,373
- `physical_activity.mvpa_minutes, minutes, sensor, day`: 1,373
- `physical_activity.calories_burned, kcal, sensor, day`: 1,373
- `sleep.minutes_asleep, minutes, sensor, day`: 832

First row of each kind, as stored:

```json
{"dataset": "fitbit_mturk", "domain": "physical activity", "unit": "fitbit_mturk:1503960366", "t": 0, "seq": 3, "kind": "behavior", "behavior": "sleep.minutes_asleep", "value": 411, "unit_of_measure": "minutes", "source": "sensor", "window": "day", "date": "2016-03-13", "time_in_bed": 426, "sleep_records": 1}
```

## What a reader must know

Fitbit users recruited on Amazon Mechanical Turk who consented to share their Fitbit data via Fitabase; two exports (3.12.16-4.11.16 and 4.12.16-5.12.16). Daily rows come from dailyActivity_merged.csv in both exports; where both have the same person-day the later export wins (the first export also holds partial days at its edges). unit = Fitbit Id; t = days since the person's first day in the data. Behaviors per day: physical_activity.steps (TotalSteps); physical_activity.mvpa_minutes = VeryActiveMinutes + FairlyActiveMinutes (Fitbit's own intensity cut points, very/fairly/lightly/sedentary minutes are fields); physical_activity.calories_burned (Calories, Fitbit estimate including BMR, so never 0); sleep.minutes_asleep summed over the sleep records that end on that calendar day, from minuteSleep (value 1 = asleep; matches sleepDay TotalMinutesAsleep of the second export on 395 of 410 person-days), with time_in_bed. A day with 0 steps and 1440 sedentary minutes is almost always a day the tracker was not worn: those days keep their rows with not_worn true (steps value 0) so a reader can drop them. Sleep rows exist only for nights with a sleep record (no row = not tracked, not "did not sleep"). Self-selected, small sample (35 Ids across the two exports); heart rate, minute and hourly files and weight logs are left out.

## What it shows

- **Tomorrow's behavior (T5)** 1,434 person-days, 35 people. Error relative to "same as yesterday" (1.0): 7-day mean 0.945, ridge on lags 0.99.

Intervals are 95%, by resampling people. Definitions and all datasets side by side: [TASKS.md](../results/TASKS.md), [CARDS.md](CARDS.md), [CROSS.md](../results/CROSS.md), [VALIDITY.md](../results/VALIDITY.md).
