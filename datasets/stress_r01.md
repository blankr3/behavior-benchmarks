# stress_r01

Ecological Link of Psychosocial Stress to Exercise (Stress R01): a year of daily exercise intentions, Fitbit and stress EMA

| | |
|---|---|
| Domain | physical activity |
| Design | observational EMA cohort (12 months) with a randomized feedback arm from month 6 |
| Size | 79 units (people or conversations), 304,794 events |
| Source | https://osf.io/kmszn |
| License | none stated (commercial_ok: `unknown`) |
| Access | open download |
| In this repo | no (license or size): `python3 -I scripts/build.py stress_r01` fetches and builds it |
| Cite | Burg MM, Schwartz JE, Kronish IM, Diaz KM, Alcantara C, Duer-Hefele J, Davidson KW (2017). Does stress result in you exercising less? Or does exercising result in you being less stressed? Or is it both? Testing the bi-directional stress-exercise association at the group and person (N of 1) level. Annals of Behavioral Medicine 51(6):799-809. Data: OSF https://osf.io/kmszn (node ym9sr). NHLBI R01 HL115941. |

## In the standard format

| Kind | Events |
|---|---|
| intention | 15,954 |
| report | 127,810 |
| behavior | 53,033 |
| measure | 107,997 |

Each unit is observed for a median of 363 days. Intentions with a rated strength: 100%. Asks answered: 66%.

**measure: construct**

- `perceived_stress`: 70,876
- `anticipated_stress`: 33,190
- `anxiety`: 927
- `social_support`: 927
- `activity_level`: 926
- `life_events`: 838
- `(other)`: 313

**intention: behavior, horizon, set by**

- `physical_activity.exercise_30min, day, self`: 15,954

**report: asked by, counted as answered within**

- `app, about 70 minutes (random text prompt)`: 76,692
- `app, the morning (on rising)`: 25,564
- `app, the evening`: 25,554

**behavior: name, unit, source, window**

- `physical_activity.exercise_30min, day with a 30-min MVPA bout (1/0), sensor, day`: 18,043
- `physical_activity.mvpa_bout_minutes, minutes, sensor, day`: 18,043
- `physical_activity.exercise_30min_self, day with 30+ min MVPA (1/0), self, day`: 16,947

## What a reader must know

Intermittently exercising, otherwise healthy adults recruited around Columbia University, 2014-2015, followed ~1 year (median 363 days). t = days since the baseline visit (date_bl). Intention: the morning EMA item "How likely are you to exercise today for 30 minutes or more at moderate or vigorous level?" (EMA_AM_ExpExercise, 0-10) is the strength; strictly it is a behavioral expectation (self-prediction), the closest item to intention strength in the study. Target 1 on physical_activity.exercise_30min, the same day. Enactment: Exercise_any from the Fitbit = any bout of >=30 min of moderate/vigorous activity that day (identical to the derived modvig_act). Bouts seem to tolerate interrupted minutes: on bout days the MVPA minutes inside bouts (Exercise_minutes, emitted as physical_activity.mvpa_bout_minutes) go down to 20, so the bout rule is probably >=20 of 30 minutes; a stricter >=24-of-30 variant (Exercise_Any_24of30) exists in the file and is not used. Fitbit behavior rows exist only on valid wear days (fitbit_valid_day: >=6 hours with activity counts >=10); 7,618 non-valid days are left out, including 746 on which a bout was nevertheless recorded, so non-wear is not read as no exercise. physical_activity.exercise_30min_self = the evening EMA "Did you exercise today for 30 minutes or more at a moderate or vigorous level?" (0/1); it agrees only moderately with the Fitbit. Reports: 5 prompts a day (morning on rising, 3 random text-message links that expired ~70 min after sending, evening); Completed_* = -1 marks a prompt not sent (703 days without EMA) and those are left out; send times are not in the data, so latency is unknown. Participants had to keep 65% compliance to stay enrolled. Measures: momentary stress (midday "just before the prompt, how stressed did you feel?" 0-10), the day's stress (evening), anticipated stress (morning for today, evening for tomorrow), and the study's own scale scores from the questionnaire file at baseline and monthly (PSS-14, STAI state, ENRICHD social support, Paffenbarger kcal/week, Holmes-Rahe life change units) and baseline only (Rosenberg self-esteem, Pearlin mastery, LOT optimism, anxiety sensitivity). Stressor checklists, sedentary-bout and weather variables are not converted. Design events not in rows: at month 6 people were randomized (group 1 = 37 people, documented to receive their personalized "stress fingerprint" model; group 2 = 39 without; -1 = 3 people not randomized). A later, undocumented incentive phase ran (Motiv_Consent, Winner, Prize_Eligible); its weeks are flagged incentive_week on intention rows. The OSF project also has a "Data Request Form" node, but the files download without one.

## What it shows

- **Will an intention be carried out? (T1)** 12,184 intentions of 79 people, 52% carried out. AUROC: the person's own past rate 0.7 (0.662 to 0.734); best model here (logistic regression) 0.721; a model trained only on the other datasets 0.708 (0.672 to 0.738); rated intention strength alone 0.612.
- **Will this person go quiet? (T2)** 77 people, 4% answer under half in weeks 2-4. Week-1 answer rate alone: AUROC 0.827 (0.651 to 1.0). Only 3 people in the smaller class: read the interval, not the number.
- **Tomorrow's behavior (T5)** 19,649 person-days, 79 people. Error relative to "same as yesterday" (1.0): 7-day mean 0.887, ridge on lags 0.907.
- **Answering when asked** (app; answered = the morning (on rising)): 66% (62 to 70%) of 127,810 asks, 79 people. Week 4 is 0.905 of week 1. Week 1 vs weeks 2-4 across people: rho 0.566 (0.402 to 0.684).
- **How reliable each metric is here** (share of between-person differences that is signal; 0.7 to compare groups, 0.9 to act on one person): report rate 0.993 (79 people, first vs second two weeks 0.607); enactment rate 0.951 (79 people, first vs second two weeks 0.528); lapse recovery 0.94 (76 people, first vs second two weeks 0.364).
- **Rated intention vs doing it**: across people rho 0.284 (0.066 to 0.489); within a person 0.18; 38% of 5,844 strong intentions were not carried out.
- **Do the first two weeks predict the next two?** report rate → report rate: rho 0.6 (0.399 to 0.744), 79 people; report rate → enactment rate: rho -0.019 (-0.228 to 0.201), 71 people; enactment rate → enactment rate: rho 0.535 (0.323 to 0.703), 67 people; return after a miss → enactment rate: rho 0.376 (0.162 to 0.579), 61 people; intention strength → enactment rate: rho 0.153 (-0.098 to 0.384), 67 people.

Intervals are 95%, by resampling people. Definitions and all datasets side by side: [TASKS.md](../results/TASKS.md), [CARDS.md](CARDS.md), [CROSS.md](../results/CROSS.md), [VALIDITY.md](../results/VALIDITY.md).
