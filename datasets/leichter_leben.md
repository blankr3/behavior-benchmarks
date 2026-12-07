# leichter_leben

Leichter Leben: daily intentions, self-efficacy and self-rated activity and eating in a health promotion course

| | |
|---|---|
| Domain | physical activity |
| Design | observational EMA (one evening prompt a day) during a group health promotion course |
| Size | 28 units (people or conversations), 13,690 events |
| Source | https://osf.io/ubvn5/ |
| License | none stated (commercial_ok: `unknown`) |
| Access | open download |
| In this repo | no (license or size): `python3 -I scripts/build.py leichter_leben` fetches and builds it |
| Cite | Aulbach MB, Blechert J (2024). Positive associations between day-level physical activity and healthy eating in participants of a health promotion course: an exploratory study. Preprint; data and materials: OSF https://osf.io/ubvn5/. |

## In the standard format

| Kind | Events |
|---|---|
| intention | 2,172 |
| report | 1,572 |
| behavior | 3,258 |
| measure | 6,688 |

Each unit is observed for a median of 56 days. Asks answered: 69%. Intentions with a rated strength: 100%.

**report: asked by, counted as answered within**

- `app, the evening (21:00 push, reminder if unanswered)`: 1,572

**behavior: name, unit, source, window**

- `physical_activity.health_activity_rating, 0-100 rating, self, day`: 1,086
- `diet.healthy_eating_rating, 0-100 rating, self, day`: 1,086
- `sleep.hours, hours, self, night before`: 1,086

**measure: construct**

- `perceived_stress`: 2,172
- `self_efficacy`: 2,163
- `mood`: 1,086
- `fatigue`: 1,086
- `transfer_cognitions`: 42
- `compensatory_health_beliefs`: 40
- `(other)`: 99

**intention: behavior, horizon, set by**

- `physical_activity.health_activity_rating, day, self`: 1,086
- `diet.healthy_eating_rating, day, self`: 1,086

## What a reader must know

Austrian adults (mostly women, mean age ~56) with high BMI, blood sugar or lipids in a 6-session diabetes-prevention course (Pre-dias, health insurer run), April-June 2023; German items, m-path app, one push prompt a day at 21:00 for 56-57 days. All 28 people in the file are kept; the paper analysed 25 (excluded people with fewer than 10 pairs of consecutive days). Each evening: "How physically active were you today for your health?" and "How healthily did you eat today?" (0-100 sliders; PA instructions: 0 = none, 100 = the most the person could do in their condition, work activity excluded), then intentions for tomorrow ("How much are you intending to be physically active for your health / eat healthily tomorrow?" 0-100) and self-efficacy for those intentions (0-100). An intention row sits on the day it is FOR (answer day + 1). Strength = the intention rating; target = the same rating, so enacted = the next evening's behavior rating >= the intention, i.e. the paper's intention-behavior gap (IBG = intention - behavior) <= 0. Because target and strength are the same number, stronger intentions are harder to "enact" here; use the behavior value for graded analyses. Behavior and intention are self-rated perceptions, not measured amounts. Reports: one per prompt (sentBeepId). When a prompt was answered after a reminder, the file holds only the reminder row, pointing to the original beep; latency is measured from the original send. A few prompts were answered twice or a day late: answers are dated to the day of the answer (shifted 6 h so a just-after-midnight answer counts for the evening before) and only the first answer per person-day is used. Timestamps are local time stored as epoch seconds. Measures: daily self-efficacy, mood, tiredness, stress (time pressure, burden), sleep hours as a behavior; baseline WHO-5 (as given, 0-100), IPAQ MET-min/week (not truncated: one value is 61,560), implicit theory of willpower, transfer cognitions (TRACS) and compensatory health beliefs per behavior, AUDIT. Course session attendance items (participation_today_yesno) are not converted.

## What it shows

- **Will an intention be carried out? (T1)** 1,849 intentions of 28 people, 37% carried out. AUROC: the person's own past rate 0.628 (0.565 to 0.688); best model here (logistic regression) 0.64; a model trained only on the other datasets 0.575 (0.49 to 0.653); rated intention strength alone 0.383.
- **Will this person go quiet? (T2)** 28 people, 25% answer under half in weeks 2-4. Week-1 answer rate alone: AUROC 0.612 (0.365 to 0.84). Only 7 people in the smaller class: read the interval, not the number.
- **Tomorrow's behavior (T5)** 830 person-days, 28 people. Error relative to "same as yesterday" (1.0): 7-day mean 0.86, ridge on lags 0.867.
- **Answering when asked** (app; answered = the evening (21:00 push, reminder if unanswered)): 69% (60 to 78%) of 1,572 asks, 28 people. Week 4 is 1.025 of week 1. Week 1 vs weeks 2-4 across people: rho 0.376 (-0.022 to 0.714).
- **How reliable each metric is here** (share of between-person differences that is signal; 0.7 to compare groups, 0.9 to act on one person): report rate 0.968 (28 people, first vs second two weeks 0.649); reply latency 0.819 (27 people, first vs second two weeks 0.331); enactment rate 0.755 (28 people, first vs second two weeks 0.521); lapse recovery 0.781 (28 people, first vs second two weeks 0.664).
- **Rated intention vs doing it**: across people rho -0.465 (-0.662 to -0.119); within a person -0.149; 67% of 1,546 strong intentions were not carried out.
- **Do the first two weeks predict the next two?** report rate → report rate: rho 0.649 (0.33 to 0.83), 28 people; report rate → enactment rate: rho -0.009 (-0.394 to 0.385), 26 people; enactment rate → enactment rate: rho 0.521 (0.132 to 0.749), 26 people; return after a miss → enactment rate: rho 0.553 (0.171 to 0.819), 26 people; intention strength → enactment rate: rho -0.479 (-0.75 to -0.116), 26 people.

Intervals are 95%, by resampling people. Definitions and all datasets side by side: [TASKS.md](../results/TASKS.md), [CARDS.md](CARDS.md), [CROSS.md](../results/CROSS.md), [VALIDITY.md](../results/VALIDITY.md).
