# haie_4

4HAIE: physical activity and life satisfaction in four 14-day bursts over a year

| | |
|---|---|
| Domain | physical activity |
| Design | observational: repeated measurement bursts (Fitbit + daily survey) |
| Size | 1,264 units (people or conversations), 68,462 events |
| Source | https://doi.org/10.5281/zenodo.20829133 |
| License | CC-BY-4.0 (commercial_ok: `True`) |
| Access | open download |
| In this repo | no (license or size): `python3 -I scripts/build.py haie_4` fetches and builds it |
| Cite | Physical Activity and Life Satisfaction Data from the 4HAIE Study for Modelling Nonlinear Dynamics. Zenodo, 10.5281/zenodo.20829133. |

## In the standard format

| Kind | Events |
|---|---|
| behavior | 34,231 |
| measure | 34,231 |

Each unit is observed for a median of 346 days. 

**behavior: name, unit, source, window**

- `physical_activity.steps, steps, sensor, waking hours of the day`: 34,231

**measure: construct**

- `life_satisfaction`: 34,231

## What a reader must know

Adults 18-66 in two Czech regions (runners and inactive people), 2019-2022; four 14-day bursts about 4 months apart, so a person's t has gaps of months. Steps are counted in waking hours only; wear_minutes on each row is that day's Fitbit wear time. The file holds complete cases only (a day appears only when both steps and the 2-item life-satisfaction slider exist), so survey answer rates cannot be studied here and no report rows are emitted. burst = measurement burst 1-4. The companion EMA-affect record (Zenodo 23670852) was not merged: its participant IDs are new pseudonyms with no mapping to these IDs and it has no dates.

## What it shows

Nothing yet: this dataset is in the format but in none of the tasks or tables.

Intervals are 95%, by resampling people. Definitions and all datasets side by side: [TASKS.md](../results/TASKS.md), [CARDS.md](CARDS.md), [CROSS.md](../results/CROSS.md), [VALIDITY.md](../results/VALIDITY.md).
