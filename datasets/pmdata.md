# pmdata

PMData: a sports logging dataset (daily wellness reports, training sessions, Fitbit steps and sleep)

| | |
|---|---|
| Domain | physical activity |
| Design | observational self-tracking cohort (5 months) |
| Size | 16 units (people or conversations), 21,847 events |
| Source | https://datasets.simula.no/pmdata/ |
| License | CC-BY-4.0 (commercial_ok: `True`) |
| Access | open download |
| In this repo | yes: `data/pmdata/events.jsonl` |
| Cite | Thambawita V, Hicks SA, Borgli H, Stensland HK, Jha D, Svensen MK, Pettersen SA, Johansen D, Johansen HD, Pettersen SD, Nordvang S, Pedersen S, Gjerdrum A, Grønli TM, Fredriksen PM, Eg R, Hansen K, Fagernes S, Claudi C, Biørn-Hansen A, Nguyen DTD, Kupka T, Hammer HL, Jain R, Riegler MA, Halvorsen P. PMData: a sports logging dataset. Proceedings of the 11th ACM Multimedia Systems Conference (MMSys 2020), 231-236. doi:10.1145/3339825.3394926 |

## In the standard format

| Kind | Events |
|---|---|
| report | 2,299 |
| behavior | 9,204 |
| measure | 10,344 |

Each unit is observed for a median of 141 days. Asks answered: 75%.

**behavior: name, unit, source, window**

- `physical_activity.steps, steps, sensor, day`: 2,104
- `physical_activity.mvpa_minutes, minutes (Fitbit very + fairly active), sensor, day`: 2,104
- `sleep.minutes_asleep, minutes, sensor, night ending that day`: 1,834
- `sleep.hours, hours, self, last night`: 1,724
- `physical_activity.training_minutes_self, minutes, self, day`: 719
- `physical_activity.training_load_srpe, RPE x minutes (AU), self, day`: 719

**report: asked by, counted as answered within**

- `app, the day`: 2,299

**measure: construct**

- `mood`: 1,724
- `sleep_quality`: 1,724
- `wellness_fatigue`: 1,724
- `wellness_stress`: 1,724
- `wellness_soreness`: 1,724
- `training_readiness`: 1,724

First row of each kind, as stored:

```json
{"dataset": "pmdata", "domain": "physical activity", "unit": "pmdata:p01", "t": 0, "seq": 4, "kind": "behavior", "behavior": "physical_activity.steps", "value": 17873, "unit_of_measure": "steps", "source": "sensor", "window": "day"}
{"dataset": "pmdata", "domain": "physical activity", "unit": "pmdata:p01", "t": 0.397, "seq": 0, "kind": "report", "asked_by": "app", "answered": true, "latency": null, "within": "the day", "asked_index": 0, "exposure_day": 0, "value": {"mood": 3.0, "sleep_quality": 3.0, "fatigue": 2.0, "stress": 3.0, "soreness": 2.0, "readiness": 5.0}}
{"dataset": "pmdata", "domain": "physical activity", "unit": "pmdata:p01", "t": 0.397, "seq": 1, "kind": "measure", "construct": "mood", "instrument": "PMSys wellness mood, 1-5 (3 normal, higher better)", "value": 3.0, "range": [1, 5], "when": "daily wellness form"}
```

## What a reader must know

16 adults in Norway (demographics in participant-overview.xlsx, not converted) used the PMSys app and a Fitbit Versa 2 from 2019-11-01 to 2020-03-31. unit = participant (p01..p16); t = days since the participant's first wellness report (their onboarding; joining dates run to mid-November), fractional with the Norwegian clock time (UTC+1) for app reports. Reports: one ask per calendar day from the first wellness report to 2020-03-31 (the study end), answered = a wellness form that day (a few days have two forms: the first counts, the second is left out). There is no record of reminders, so the daily ask is the study's request to report every day, not a logged prompt; latency is unknown. exposure_day = days since the first report. Measures from each wellness form (PMSys 1-5 scales where the dataset page says 3 = normal, 1-2 below normal, 4-5 above normal; in PMSys the higher score is the better state, e.g. stress 5 = very relaxed, fatigue 5 = very fresh, soreness 5 = feeling great, so they get their own constructs instead of perceived_stress / fatigue, whose direction is the opposite): mood, sleep_quality, wellness_fatigue, wellness_stress, wellness_soreness, training_readiness (0-10). Self-reported sleep_duration_h -> behavior sleep.hours (self). Training sessions (srpe.csv: end time, activity, perceived exertion 0-10, minutes) are summed per day: physical_activity.training_minutes_self and physical_activity.training_load_srpe (RPE x minutes, arbitrary units), source self, activities and sessions on the row; days without a session have no row (a missing log and a rest day look the same). Fitbit: minute steps summed per local day (physical_activity.steps; days with 0 steps are left out as not worn), very + moderately active minutes (physical_activity.mvpa_minutes), and minutes asleep per night from the sleep logs summed by dateOfSleep (sleep.minutes_asleep; naps included, main_sleep_minutes on the row). Not converted: heart rate, calories, distance, sleep score, injuries, the Google Forms log (meals, weight, glasses of fluid, alcohol yes/no; 15 people) and the food photos.

## What it shows

- **Tomorrow's behavior (T5)** 2,003 person-days, 16 people. Error relative to "same as yesterday" (1.0): 7-day mean 0.776, ridge on lags 0.781.
- **Answering when asked** (app; answered = the day): 75% (68 to 82%) of 2,299 asks, 16 people. Week 4 is 0.888 of week 1. Week 1 vs weeks 2-4 across people: rho 0.594 (0.255 to 0.834).
- **How reliable each metric is here** (share of between-person differences that is signal; 0.7 to compare groups, 0.9 to act on one person): report rate 0.963 (16 people, first vs second two weeks 0.529).
- **Do the first two weeks predict the next two?** report rate → report rate: rho 0.529 (0.103 to 0.811), 16 people.

Intervals are 95%, by resampling people. Definitions and all datasets side by side: [TASKS.md](../results/TASKS.md), [CARDS.md](CARDS.md), [CROSS.md](../results/CROSS.md), [VALIDITY.md](../results/VALIDITY.md).
