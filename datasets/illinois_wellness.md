# illinois_wellness

Illinois Workplace Wellness Study: 2-year randomized workplace wellness RCT (firm administrative outcomes)

| | |
|---|---|
| Domain | workplace |
| Design | randomized controlled trial (4,834 university employees: 3,300 wellness program vs 1,534 control, 2-year follow-up) |
| Size | 4,834 units (people or conversations), 63,445 events |
| Source | https://doi.org/10.5281/zenodo.4064860 |
| License | CC0-1.0 (commercial_ok: `True`) |
| Access | open download (Zenodo) |
| In this repo | yes: `data/illinois_wellness/events.jsonl` |
| Cite | Jones D, Molitor D, Reif J. What do Workplace Wellness Programs do? Evidence from the Illinois Workplace Wellness Study. Quarterly Journal of Economics 134(4):1747-1791 (2019). Data: Zenodo 10.5281/zenodo.4064860. |

## In the standard format

| Kind | Events |
|---|---|
| prompt | 4,834 |
| behavior | 29,004 |
| measure | 10,959 |
| outcome | 13,814 |
| person | 4,834 |

Each unit is observed for a median of 1280 days. Prompt rows where a prompt was sent: 68%.

**behavior: name, unit, source, window**

- `physical_activity.gym_visits, visits/year, log, year_pre`: 4,834
- `work.sick_leave_days, days/year, log, year_pre`: 4,834
- `physical_activity.gym_visits, visits/year, log, year_1`: 4,834
- `work.sick_leave_days, days/year, log, year_1`: 4,834
- `physical_activity.gym_visits, visits/year, log, years_1_2`: 4,834
- `work.sick_leave_days, days/year, log, years_1_2`: 4,834

**measure: construct**

- `work_productivity`: 10,959

**prompt: probability of prompting**

- `0.6827`: 4,834

**prompt: arm**

- `wellness_program`: 3,300
- `control`: 1,534

**outcome: name**

- `terminated_yr1`: 4,834
- `terminated_yr2`: 4,834
- `promotion_yr1`: 4,146

First row of each kind, as stored:

```json
{"dataset": "illinois_wellness", "domain": "workplace", "unit": "illinois_wellness:1", "t": -365, "seq": 0, "kind": "person", "traits": {"male": 0.0, "age50": 0.0, "age37_49": 0.0, "white": 1.0, "salary_0616": null}, "arm": "wellness_program"}
{"dataset": "illinois_wellness", "domain": "workplace", "unit": "illinois_wellness:1", "t": -365, "seq": 1, "kind": "behavior", "behavior": "physical_activity.gym_visits", "value": 0.0, "unit_of_measure": "visits/year", "source": "log", "window": "year_pre"}
{"dataset": "illinois_wellness", "domain": "workplace", "unit": "illinois_wellness:1", "t": -365, "seq": 3, "kind": "measure", "construct": "work_productivity", "instrument": "administrative productivity z-index", "value": -0.1699, "when": "baseline"}
{"dataset": "illinois_wellness", "domain": "workplace", "unit": "illinois_wellness:1", "t": 0, "seq": 0, "kind": "prompt", "prompted": true, "p_prompt": 0.6827, "arm": "wellness_program", "hra_completed_yr1": 0.0}
{"dataset": "illinois_wellness", "domain": "workplace", "unit": "illinois_wellness:1", "t": 365, "seq": 10, "kind": "outcome", "name": "promotion_yr1", "value": 0.0}
```

## What a reader must know

First workplace randomized controlled trial in the benchmark. Uses `firm_admin.csv` from the public-use QJE replication archive (the five CSVs in the public release are independently row-shuffled for de-identification and cannot be linked across files). Each unit is one employee (row index 1..4834). t = -365 is the pre-intervention baseline year (Aug 2015–Jul 2016), t = 0 is Year 1 (Aug 2016–Jul 2017; prompt delivered at randomization with p_prompt = 3300/4834 = 0.6827), and t = 365 is the cumulative 2.5-year post-randomization window (Aug 2016–Jan 2019; annualized rates in source). Includes Schema v2 `person` rows (gender, age band, race, baseline salary), objective campus gym visits, sick leave days, administrative productivity index (yr0/yr1/yr2), and employment outcomes (promotion, salary raise, termination).

## What it shows

Nothing yet: this dataset is in the format but in none of the tasks or tables.

Intervals are 95%, by resampling people. Definitions and all datasets side by side: [TASKS.md](../results/TASKS.md), [CARDS.md](CARDS.md), [CROSS.md](../results/CROSS.md), [VALIDITY.md](../results/VALIDITY.md).
