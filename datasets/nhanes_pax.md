# nhanes_pax

NHANES 2011-2014 physical activity monitor, day summaries (PAXDAY_G, PAXDAY_H)

| | |
|---|---|
| Domain | physical activity |
| Design | observational (national survey, wrist accelerometer worn 24 h for ~7 days) |
| Size | 14,693 units (people or conversations), 130,186 events |
| Source | https://wwwn.cdc.gov/Nchs/Nhanes/2011-2012/PAXDAY_G.htm |
| License | public domain (US government work) (commercial_ok: `True`) |
| Access | open download |
| In this repo | no (license or size): `python3 -I scripts/build.py nhanes_pax` fetches and builds it |
| Cite | National Center for Health Statistics. National Health and Nutrition Examination Survey Data, 2011-2012 and 2013-2014: Physical Activity Monitor - Day (PAXDAY_G, PAXDAY_H). Hyattsville, MD: CDC, 2020. Device and MIMS: John D, Tang Q, Albinali F, Intille S. An open-source monitor-independent movement summary for accelerometer data processing. J Meas Phys Behav 2, 268-281 (2019). |

## In the standard format

| Kind | Events |
|---|---|
| behavior | 130,186 |

Each unit is observed for a median of 8 days. 

**behavior: name, unit, source, window**

- `physical_activity.mims_daily, MIMS units, sensor, day`: 130,186

## What a reader must know

US national sample aged 6+ (2011-12: PAXDAY_G; 2013-14: PAXDAY_H), wrist ActiGraph GT3X+ worn day and night for 9 calendar days. unit = SEQN (respondent; unique across the two cycles; cycle on every row). One behavior row per recorded day: physical_activity.mims_daily, value = PAXMTSD (sum of MIMS units over the day), window "day", t = PAXDAYD - 1 (day 1 = the day the device was put on, from mid-day; t is the calendar-day index, time of day not used). Day 1 and the last day are partial (minutes_recorded < 1440, partial_day true); the paper-style analysis uses only full days with >= 1368 valid minutes (95%). Fields: minutes_recorded (PAXTMD), valid_minutes (PAXVMD), wake_wear_minutes (PAXWWMD), sleep_wear_minutes (PAXSWMD), nonwear_minutes (PAXNWMD), unknown_minutes (PAXUMD), flagged_minutes (PAXQFD, data-quality flags), weekday (1 = Sunday .. 7 = Saturday). MIMS totals are not comparable to steps or counts; non-wear minutes lower the total, so filter on valid/wear minutes before use. The SAS transport files are converted to csv in fetch() with pandas (uv run); SAS zero (5.4e-79) is written as 0. No intentions or prompts: this is a population baseline for activity forecasting (T5) and metric reliability.

## What it shows

- **Tomorrow's behavior (T5)** 71,644 person-days, 14,489 people. Error relative to "same as yesterday" (1.0): 7-day mean 1.072, ridge on lags 0.915.

Intervals are 95%, by resampling people. Definitions and all datasets side by side: [TASKS.md](../results/TASKS.md), [CARDS.md](CARDS.md), [CROSS.md](../results/CROSS.md), [VALIDITY.md](../results/VALIDITY.md).
