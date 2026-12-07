# habitwalk

HabitWalk: micro-randomized trial of commitment and prompts for forming a daily brisk-walk habit

| | |
|---|---|
| Domain | physical activity |
| Design | micro-randomized trial (daily, two BCTs each with p = 0.5, 2x2) over 105 days after a 7-day preparatory phase |
| Size | 40 units (people or conversations), 28,287 events |
| Source | https://osf.io/58pbr/ |
| License | none stated (commercial_ok: `unknown`) |
| Access | open download (OSF) |
| In this repo | no (license or size): `python3 -I scripts/build.py habitwalk` fetches and builds it |
| Cite | Baretta D, Gillmann N, Edgren R, Inauen J. HabitWalk: A micro-randomized trial to understand and promote habit formation in physical activity. Applied Psychology: Health and Well-Being 17(1), e12607 (2025). doi:10.1111/aphw.12607. Data: OSF https://osf.io/58pbr/ |

## In the standard format

| Kind | Events |
|---|---|
| intention | 4,200 |
| prompt | 8,400 |
| report | 6,198 |
| behavior | 7,256 |
| measure | 2,233 |

Each unit is observed for a median of 111.0 days. Intentions with a rated strength: 0%. Prompt rows where a prompt was sent: 48%. Asks answered: 45%.

**measure: construct**

- `habit_automaticity`: 2,195
- `activity_level`: 38

**intention: behavior, horizon, set by**

- `physical_activity.brisk_walk_minutes, day, self`: 4,200

**prompt: probability of prompting**

- `0.5`: 8,400

**prompt: arm**

- `commitment`: 4,200
- `prompts_and_cues`: 4,200

**behavior: name, unit, source, window**

- `physical_activity.brisk_walk_minutes, minutes, sensor, day`: 2,615
- `physical_activity.steps, steps, sensor, day`: 2,445
- `physical_activity.cue_walk_self, walked after the cue (1/0), self, day`: 2,196

**report: asked by, counted as answered within**

- `app, the evening (daily diary)`: 4,200
- `app, the day (commitment task)`: 1,998

## What a reader must know

Swiss German-speaking adults (University of Bern, May-Oct 2023). 40 people have daily data (45 in the baseline file, 5 never started); the paper analyses 24 after excluding people with >20% missing diaries. t = days since the start of the preparatory phase (start_baseline); the experimental days int_day 1..105 begin ~6 days later. Intention: every experimental day, the person's own if-then plan from the preparatory phase (text = plan_fin, cue = chosen_cue, German), behavior physical_activity.brisk_walk_minutes, target 15 (the plan is a 15-minute brisk walk), horizon day, set_by self. The paper's main cue-behavior repetition (CBR.1) is any recorded walk >= 1 minute; use target 1 on the same rows for that reading. Behavior physical_activity.brisk_walk_minutes = duration of the walk the person recorded on the Garmin that day; when several were recorded, the one closest to the cue time is kept (as the paper), others are counted in walks_recorded. A 0 row is written only on worn days (Garmin daily steps >= 500, the paper's wear rule), so non-wear is not read as no walk; steps_per_min and local start time are on the row. physical_activity.steps = Garmin daily steps on worn days (raw: the paper also winsorizes at each person's 5th/95th percentile; not done here). physical_activity.cue_walk_self = evening diary: the cue happened and the walk followed (ema.cbr.1 != 0 and ema.cbr.2 == 1, the paper's rule). Prompts: two rows per day, arm "commitment" (a morning commitment task: write why it matters and rate it) and arm "prompts_and_cues" (a push notification near the cue time); each p = 0.5 independently (paper), prompted = delivered (bct_* = 1), t = the delivery time, or the person's set time when not delivered. Reports: the daily evening diary (answered = SRBAI or cue items filled, t = the set diary time) and the commitment task when delivered (answered = done, latency = hours from delivery to completion, value = the statement and the two 1-5 ratings, items not labeled in the README). Measures: SRBAI total (mean of 4 items, 1-5) daily as habit_automaticity; IPAQ-SF total MET-minutes/week at baseline as activity_level. Garmin timestamps are UTC, converted to Europe/Zurich. The source file repeats each day once per recorded walk (and some rows exactly); rows are de-duplicated.

## What it shows

- **Will an intention be carried out? (T1)** 2,615 intentions of 39 people, 60% carried out. AUROC: the person's own past rate 0.765 (0.713 to 0.799); best model here (logistic regression) 0.77; a model trained only on the other datasets 0.756 (0.701 to 0.792).
- **Tomorrow's behavior (T5)** 2,517 person-days, 37 people. Error relative to "same as yesterday" (1.0): 7-day mean 0.837, ridge on lags 0.841.
- **Answering when asked** (app; answered = the evening (daily diary)): 45% (36 to 55%) of 6,198 asks, 40 people. Week 4 is 0.616 of week 1.
- **How reliable each metric is here** (share of between-person differences that is signal; 0.7 to compare groups, 0.9 to act on one person): report rate 0.992 (40 people, first vs second two weeks 0.667); reply latency 0.869 (16 people); enactment rate 0.955 (37 people, first vs second two weeks 0.492); lapse recovery 0.967 (36 people, first vs second two weeks 0.768); prompt burden 0.0 (38 people, first vs second two weeks -0.228).
- **Do the first two weeks predict the next two?** report rate → report rate: rho 0.743 (0.517 to 0.876), 40 people; report rate → enactment rate: rho 0.187 (-0.212 to 0.515), 33 people; enactment rate → enactment rate: rho 0.605 (0.317 to 0.804), 33 people; return after a miss → enactment rate: rho 0.755 (0.546 to 0.907), 23 people; report rate → still active: rho 0.495 (0.271 to 0.67), 40 people; enactment rate → still active: rho 0.269 (0.237 to 0.481), 36 people; return after a miss → still active: rho 0.198 (0.071 to 0.485), 26 people.
- **Randomized moves (T6)**: 2 comparisons, 0 with an interval that leaves out 0 (not adjusted for the number of comparisons). 
  - commitment: yes vs commitment: no, brisk walking minutes that day: -2.097 (-7.676 to 3.482)
  - prompts_and_cues: yes vs prompts_and_cues: no, brisk walking minutes that day: +0.115 (-4.125 to 4.355)

Intervals are 95%, by resampling people. Definitions and all datasets side by side: [TASKS.md](../results/TASKS.md), [CARDS.md](CARDS.md), [CROSS.md](../results/CROSS.md), [VALIDITY.md](../results/VALIDITY.md).
