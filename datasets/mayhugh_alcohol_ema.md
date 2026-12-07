# mayhugh_alcohol_ema

Mayhugh Alcohol EMA: stress, craving, drinking routine, and imposed abstinence

| | |
|---|---|
| Domain | alcohol reduction |
| Design | within-person crossover EMA (typical drinking days vs imposed 3-day abstinence period; wakeup, random iPhone, and bedtime prompts) |
| Size | 32 units (people or conversations), 4,402 events |
| Source | https://doi.org/10.5281/zenodo.5012035 |
| License | CC0-1.0 (commercial_ok: `True`) |
| Access | open download (Zenodo) |
| In this repo | no (license or size): `python3 -I scripts/build.py mayhugh_alcohol_ema` fetches and builds it |
| Cite | Mayhugh RE, Rejeski WJ, Petrie MR, Laurienti PJ. Differing patterns of stress and craving across the day in moderate-heavy alcohol consumers during their typical drinking routine and an imposed period of alcohol abstinence. PLOS ONE 13(4):e0195063 (2018). Data: Zenodo 10.5281/zenodo.5012035. |

## In the standard format

| Kind | Events |
|---|---|
| intention | 96 |
| report | 1,365 |
| behavior | 179 |
| measure | 2,730 |
| person | 32 |

Each unit is observed for a median of 5.9 days. Asks answered: 100%. Intentions with a rated strength: 0%.

**behavior: name, unit, source, window**

- `alcohol.drinking_day, drinking day (0/1), self_report, day`: 179

**report: asked by, counted as answered within**

- `app, momentary`: 1,365

**measure: construct**

- `stress`: 1,365
- `craving`: 1,365

**intention: behavior, horizon, set by**

- `alcohol.drinking_day, day, protocol`: 96

## What a reader must know

32 moderate-heavy alcohol consumers completed smartphone EMA ratings of momentary Stress (0-10) and Craving (0-10) across typical drinking days (d_abstained = 0) and an imposed abstinence condition (d_abstained = 1). Only answered EMA rows are present in the public release (`asks_logged: False`), so `report` rows are excluded from compliance calculations. Clock time is given relative to 3:00 PM (`c_3PM_time`, in hours); consecutive study days are reconstructed whenever `c_3PM_time` wraps backwards or `d_wakeup == 1` starts a new day, giving exact fractional `t = day_idx + (15 + c_3PM_time) / 24`. Each abstinence-condition day emits a Schema v2 directional abstinence intention (`behavior: alcohol.drinking_day`, `target: 0`, `op: "<="`, `set_by: "protocol"`), joined against daily `alcohol.drinking_day` (1 if any `d_PostD == 1` drinking report occurred that day, else 0).

## What it shows

Nothing yet: this dataset is in the format but in none of the tasks or tables.

Intervals are 95%, by resampling people. Definitions and all datasets side by side: [TASKS.md](../results/TASKS.md), [CARDS.md](CARDS.md), [CROSS.md](../results/CROSS.md), [VALIDITY.md](../results/VALIDITY.md).
