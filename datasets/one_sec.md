# one_sec

one sec: six weeks of logged attempts to open target apps behind a friction self-nudge, opened or dismissed

| | |
|---|---|
| Domain | digital wellbeing |
| Design | observational app log (6 weeks after installing a friction intervention) |
| Size | 280 units (people or conversations), 430,268 events |
| Source | https://osf.io/p4wy6/ |
| License | none stated (commercial_ok: `unknown`) |
| Access | open download (OSF) |
| In this repo | no (license or size): `python3 -I scripts/build.py one_sec` fetches and builds it |
| Cite | Grüning DJ, Riedel F, Lorenz-Spreen P. Directing smartphone use through the self-nudge app one sec. Proceedings of the National Academy of Sciences 120(8), e2213114120 (2023). Data: OSF https://osf.io/p4wy6/. |

## In the standard format

| Kind | Events |
|---|---|
| opportunity | 215,134 |
| behavior | 215,134 |

Each unit is observed for a median of 41.7 days. Moments the person was available: 100%.

**behavior: name, unit, source, window**

- `digital.app_open, attempt, log, attempt`: 138,762
- `digital.app_open_dismissed, attempt, log, attempt`: 76,372

## What a reader must know

Users of the iOS app one sec who chose target apps (mostly social media) to cut down on; one sec puts a short breathing pause in front of every opening, then asks whether to continue to the app. Units: 280 people with log data (main_dataset_beh.csv, participantUuid). t = days since one sec was set up (secondsSinceOneSecSetup / 86400; the first logged attempt is a few minutes after setup, so t does not start at exactly 0); logging covers days 0-42. Each logged attempt to open a target app is an opportunity row (available True: the friction appeared every time) followed by one behavior row: digital.app_open (value 1, the person went on to open the app) or digital.app_open_dismissed (value 1, they closed it instead: acting on the intention to use the app less). Daily sums of the two names give opened and dismissed attempts per day. The intervention is the same at every attempt (not randomized), so there are no prompt rows. There are no intention rows: the person's goal (less use) is the premise of installing the app, not a logged per-day plan. Which target app an attempt was for, and the time of day as a clock time, are not in the data. Two seconds values are written in scientific notation by R (1E+05) and are read as numbers. Not converted: dataset_survey.csv (857 in-app survey answers on problems, goals and self-rated consumption before/after; it has no participant id, so it cannot be linked to the log) and dataset_exp.csv (a separate controlled experiment, 500 people, no behavior log). Sanity: 35.5% of 215,134 attempts were dismissed (paper: 36%); attempts per week fell from 46,458 in week 1 to 29,316 in week 6 (-37%, as in the paper).

## What it shows

Nothing yet: this dataset is in the format but in none of the tasks or tables.

Intervals are 95%, by resampling people. Definitions and all datasets side by side: [TASKS.md](../results/TASKS.md), [CARDS.md](CARDS.md), [CROSS.md](../results/CROSS.md), [VALIDITY.md](../results/VALIDITY.md).
