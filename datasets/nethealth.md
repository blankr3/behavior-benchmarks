# nethealth

NetHealth: Fitbit activity and sleep of Notre Dame undergraduates, 2015-2019

| | |
|---|---|
| Domain | physical activity |
| Design | observational cohort (Fitbit + surveys each semester) |
| Size | 665 units (people or conversations), 1,246,965 events |
| Source | https://doi.org/10.5281/zenodo.21904040 |
| License | CC-BY-4.0 (commercial_ok: `True`) |
| Access | open download |
| In this repo | no (license or size): `python3 -I scripts/build.py nethealth` fetches and builds it |
| Cite | Purta R, Mattingly S, Song L, et al. Experiences measuring sleep and physical activity patterns across a large college cohort with fitbits. ISWC 2016. Data: NetHealth Project Data, Zenodo 10.5281/zenodo.21904040. |

## In the standard format

| Kind | Events |
|---|---|
| behavior | 1,235,161 |
| measure | 6,768 |
| edge | 5,036 |

Each unit is observed for a median of 806 days. 1,156 events have no time (the source gives none). 

**measure: construct**

- `depressive_symptoms`: 1,942
- `motivation_autonomy`: 1,801
- `conscientiousness`: 1,587
- `self_efficacy`: 1,438

**edge: relation**

- `friend`: 3,915
- `roommate`: 796
- `other`: 169
- `romantic_partner`: 122
- `family`: 34

**behavior: name, unit, source, window**

- `physical_activity.steps, steps, sensor, day`: 320,550
- `physical_activity.mvpa_minutes, minutes, sensor, day`: 319,895
- `sleep.minutes_asleep, minutes, sensor, night`: 297,358
- `sleep.bedtime, hours from midnight, sensor, night`: 297,358

## What a reader must know

Students entering Notre Dame in 2015, followed up to 4 years. Daily Fitbit rows: steps (wear_percent = Fitbit compliance that day: share of minutes with heart rate), MVPA minutes = fairly + very active minutes, minutes asleep = sum over all sleep episodes with that sleep date (naps included), bedtime = time to bed of the longest episode, in hours from midnight (23:30 = -0.5, 01:30 = 1.5); window night = the Fitbit sleep date. The sleep date is Fitbit's (in the Fitbit API the date the sleep ends); the file does not say. 2,163 duplicate person-days in the activity file: the row with the highest wear is kept. Activity days with wear under 50% (about 12 hours; 34k of 357k days) are left out to keep the file under ~300 MB and because their steps are not comparable. Survey scales (wave 1-8, about one per semester) are dated by that wave's survey start; t is None when the wave has a score but no start date. Schema v2 adds explicit `edge` rows from NetWorkSurvey(2-28-20).csv for every nominated alter who is also a dated study participant (carrying relation type, closeness, roommate flag, and wave, dated by that wave's survey start). CommEvents (6 GB) is left out. Calendar.csv (semester weeks, breaks) is fetched for reference.

## What it shows

- **Tomorrow's behavior (T5)** 282,830 person-days, 615 people. Error relative to "same as yesterday" (1.0): 7-day mean 0.979, ridge on lags 0.952.

Intervals are 95%, by resampling people. Definitions and all datasets side by side: [TASKS.md](../results/TASKS.md), [CARDS.md](CARDS.md), [CROSS.md](../results/CROSS.md), [VALIDITY.md](../results/VALIDITY.md).
