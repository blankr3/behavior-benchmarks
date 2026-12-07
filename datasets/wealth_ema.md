# wealth_ema

WEALTH: compliance with time- and event-based EMA prompts for physical behavior

| | |
|---|---|
| Domain | physical activity |
| Design | observational EMA (time-based random prompts 7/day + event-based prompts triggered by Fitbit-detected sitting or walking) |
| Size | 626 units (people or conversations), 50,552 events |
| Source | https://osf.io/u89v4 |
| License | none stated (commercial_ok: `unknown`) |
| Access | open download (OSF registration) |
| In this repo | no (license or size): `python3 -I scripts/build.py wealth_ema` fetches and builds it |
| Cite | Bouchan J, Oppert J-M, Vetrovsky T, Hebestreit A, Donnelly A, Cardon G, Compernolle S, et al. Patterns of compliance with ecological momentary assessment for physical behavior in adults: the WEALTH project. OSF registration u89v4 (2026). |

## In the standard format

| Kind | Events |
|---|---|
| report | 50,552 |

Each unit is observed for a median of None days. 50,552 events have no time (the source gives none). Asks answered: 64%.

**report: asked by, counted as answered within**

- `app, the survey window (length not given)`: 50,552

## What a reader must know

One report row per survey prompt, in the order given by QUESTIONNAIRE COUNT (seq, and asked_index = count - 1). answered = COMPLIANCE == "Completed", which the authors define as >= 2 items answered (a partly answered survey counts). The file has no dates or clock times: only DAY PERIOD (Morning, Afternoon, Evening, Night), WEEK PERIOD (weekday/weekend), SURVEY TYPE (Time-based = random, Event-based = triggered by 20 min uninterrupted sitting, max 4/day, or 5 min walking/running, max 3/day each; which trigger is not recorded) and SMARTPHONE MODEL (ios/android), all kept on the row. So t = None. day_inferred is a reconstruction, not data: a new day starts when the day period goes back (e.g. Evening -> Morning, Night counted as the end of a day) or the week period changes; days with no prompts in a later period than the day before merge, so it finds ~7 days for most people against a 9-day protocol. Prompt counts differ by person (49-98); prompts a person never received are not in the file, and self-initiated surveys are not included. The survey answers (activity, affect, place, company) are not in this file, so value is None.

## What it shows

- **Will this person go quiet? (T2)** 143 people, 20% answer under half in weeks 2-4. Week-1 answer rate alone: AUROC 0.859 (0.787 to 0.918).
- **Answering when asked** (app; answered = the survey window (length not given)): 64% (62 to 65%) of 50,552 asks, 626 people. Week 1 vs weeks 2-4 across people: rho 0.606 (0.484 to 0.704).
- **How reliable each metric is here** (share of between-person differences that is signal; 0.7 to compare groups, 0.9 to act on one person): report rate 0.905 (626 people).

Intervals are 95%, by resampling people. Definitions and all datasets side by side: [TASKS.md](../results/TASKS.md), [CARDS.md](CARDS.md), [CROSS.md](../results/CROSS.md), [VALIDITY.md](../results/VALIDITY.md).
