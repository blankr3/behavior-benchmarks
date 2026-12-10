# habit_automaticity_daily

From Intention to Automaticity: Daily Habit Formation, Cue Consistency & Barriers

| | |
|---|---|
| Domain | habit formation |
| Design | multi-semester daily habit-formation diary (~70 survey days per student) tracking self-selected everyday habits with daily intention, behavior, SRBAI automaticity, location & time cue consistency, motivation, enjoyment, and barriers |
| Size | 175 units (people or conversations), 49,691 events |
| Source | https://osf.io/zty5s/ |
| License | none stated on OSF (commercial_ok: `unknown`) |
| Access | open download (OSF) |
| In this repo | no (license or size): `python3 -I scripts/build.py habit_automaticity_daily` fetches and builds it |
| Cite | From Intention to Automaticity: Daily Evidence of Habit Formation in Students' Everyday Lives (OSF Research Package, Second-Revision Release, osf.io/zty5s). |

## In the standard format

| Kind | Events |
|---|---|
| intention | 7,712 |
| report | 9,416 |
| behavior | 9,416 |
| measure | 22,972 |
| person | 175 |

Each unit is observed for a median of 69.0 days. Asks answered: 100%. Intentions with a rated strength: 0%.

**report: asked by, counted as answered within**

- `study, day`: 9,416

**intention: behavior, horizon, set by**

- `habit.target_behavior, day, self`: 7,712

**behavior: name, unit, source, window**

- `habit.target_behavior, habit enacted (0/1), self_report, day`: 9,416

**measure: construct**

- `habit_automaticity`: 9,416
- `enjoyment`: 5,172
- `location_consistency`: 3,197
- `time_consistency`: 3,197
- `motivation`: 1,990

## What a reader must know

175 participants across multiple semesters chose a personal everyday habit (e.g., stretching/yoga, studying, exercise, sleep, hydration) and logged daily intention (0/1), behavior enactment (0/1), daily SRBAI automaticity (1-7), location_consistency (1-3), time_consistency (1-3), motivation (1-7), enjoyment (1-7), time_of_day_standard, and barrier_reason_standard when missed. Only completed survey days are present in the public release (`asks_logged: False`), so `report` rows are excluded from compliance denominators. Self-set daily intentions (`intention == 1`) emit Schema v2 `intention` rows (`set_by: "self"`, `op: ">="`, `target: 1`) paired with daily `behavior` rows.

## What it shows

Nothing yet: this dataset is in the format but in none of the tasks or tables.

Intervals are 95%, by resampling people. Definitions and all datasets side by side: [TASKS.md](../results/TASKS.md), [CARDS.md](CARDS.md), [CROSS.md](../results/CROSS.md), [VALIDITY.md](../results/VALIDITY.md).
