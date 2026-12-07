# drink_less_mrt

Drink Less: micro-randomized trial of daily 8 pm notifications in an alcohol reduction app

| | |
|---|---|
| Domain | alcohol reduction |
| Design | micro-randomized trial (daily, 3 options) with two parallel arms (fixed standard notification; none) |
| Size | 566 units (people or conversations), 65,684 events |
| Source | https://osf.io/w3szp/ |
| License | none stated (commercial_ok: `unknown`) |
| Access | open download (OSF) |
| In this repo | no (license or size): `python3 -I scripts/build.py drink_less_mrt` fetches and builds it |
| Cite | Bell L, Garnett C, Bao Y, Cheng Z, Qian T, Perski O, Potts HWW, Williamson E. How Notifications Affect Engagement With a Behavior Change App: Results From a Micro-Randomized Trial. JMIR mHealth and uHealth 11, e38342 (2023). |

## In the standard format

| Kind | Events |
|---|---|
| opportunity | 10,470 |
| prompt | 10,470 |
| report | 6,258 |
| behavior | 37,920 |
| measure | 566 |

Each unit is observed for a median of 30.8 days. Moments the person was available: 100%. Prompt rows where a prompt was sent: 60%. Asks answered: 13%.

**measure: construct**

- `alcohol_use_risk`: 566

**behavior: name, unit, source, window**

- `app_engagement.sessions, sessions, log, day`: 16,980
- `app_engagement.open, opened (0/1), log, app opened 8-9pm`: 10,470
- `app_engagement.open, opened (0/1), log, app opened 8pm to 8pm next day`: 10,470

**prompt: probability of prompting**

- `0.6`: 10,470

**prompt: arm**

- `none`: 4,212
- `new`: 3,146
- `standard`: 3,112

**report: asked by, counted as answered within**

- `app, 1 hour (app opened 8-9pm)`: 6,258

## What a reader must know

UK adults with AUDIT >= 8 who downloaded Drink Less in Jan-Mar 2020. Units: 566 people (Dataset D): 349 MRT, 120 standard arm (the standard message "Please complete your mood and drinks diary" at 11 am daily), 97 no-notification arm; the arm is on every row (arm_policy). t = days since onboarding (day 0); decision points are day 1..30 at 8 pm (t = d + 20/24). MRT rows come from Dataset A, the analysis file of the paper: opportunity (all available) + prompt + report + two behaviors per decision point. prompt: prompted = a notification was sent (Treatment), arm = standard / new / none (Subversion Y / X / Z; the dictionary maps Y to standard, X to new), content = the message text, p_prompt = P(any notification) = 0.6 (so prompted - p_prompt is the centered treatment for "any prompt"), p_assigned = probability of the option actually given (Prob B: 0.3 / 0.3 / 0.4), p_arms = all three. behavior app_engagement.open: window "app opened 8-9pm" = Primary Outcome, before = Already Engaged (opened 8-9pm the day before; the same window a day earlier); and window "app opened 8pm to 8pm next day" = Outcome 24 hour (before None). Opportunity rows carry the paper's time-varying covariates: used_before_8pm, used_after_9pm_day_before, habituation (a notification the day before). report: one per notification sent, answered = opened the app 8-9pm (the dictionary has no diary-completion data, so this is engagement, not a completed diary), latency = hours from 8 pm to the first session start. Daily behavior rows (window "day", all 566 people, days 1..30) count session starts per day from Dataset C (Europe/London clock); Dataset C's own day index reproduces the Primary Outcome exactly (10,470 of 10,470). Dataset B is not used: its localScheduledDate is often a day off from Dataset A for the same day index. measure: baseline AUDIT total (alcohol_use_risk). Gender and employment were imputed for 60 people by the authors; age, gender, employment are on the measure row. The .rds files are converted to csv in fetch() with the rdata package (uv run), strings forced to UTF-8 (the files mark UTF-8 text as native).

## What it shows

- **Will this person go quiet? (T2)** 279 people, 95% answer under half in weeks 2-4. Week-1 answer rate alone: AUROC 0.904 (0.856 to 0.949).
- **What does a prompt change? (T3)** app_engagement.open, app opened 8-9pm; 10,470 randomized moments; unprompted level 0.036. Effect +9.0 points (+7.4 points to +10.6 points); weeks 1-3 +10.4 points (+8.7 points to +12.1 points); weeks 4-6 +5.9 points (+4.2 points to +7.8 points).
- **Tomorrow's behavior (T5)** 14,716 person-days, 566 people. Error relative to "same as yesterday" (1.0): 7-day mean 0.967, ridge on lags 0.939.
- **Answering when asked** (app; answered = 1 hour (app opened 8-9pm)): 13% (11 to 15%) of 6,258 asks, 349 people. Week 4 is 0.429 of week 1. Week 1 vs weeks 2-4 across people: rho 0.479 (0.39 to 0.586).
- **How reliable each metric is here** (share of between-person differences that is signal; 0.7 to compare groups, 0.9 to act on one person): report rate 0.792 (340 people, first vs second two weeks 0.614); reply latency 0.446 (12 people, first vs second two weeks 0.273); prompt burden 0.0 (349 people, first vs second two weeks -0.019).
- **Do the first two weeks predict the next two?** report rate → report rate: rho 0.627 (0.557 to 0.691), 342 people; report rate → still active: rho 0.603 (0.522 to 0.677), 348 people.
- **Randomized moves (T6)**: 2 comparisons, 2 with an interval that leaves out 0 (not adjusted for the number of comparisons). 
  - new vs none, app opened in the hour after 8pm (0/1): +0.086 (0.067 to 0.104)
  - standard vs none, app opened in the hour after 8pm (0/1): +0.094 (0.076 to 0.113)

Intervals are 95%, by resampling people. Definitions and all datasets side by side: [TASKS.md](../results/TASKS.md), [CARDS.md](CARDS.md), [CROSS.md](../results/CROSS.md), [VALIDITY.md](../results/VALIDITY.md).
