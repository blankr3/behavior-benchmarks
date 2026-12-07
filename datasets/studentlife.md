# studentlife

StudentLife: 10 weeks of EMA, phone sensing, deadlines and grades of 49 Dartmouth students

| | |
|---|---|
| Domain | study |
| Design | observational cohort (one 10-week term) |
| Size | 49 units (people or conversations), 39,722 events |
| Source | https://studentlife.cs.dartmouth.edu/dataset.html |
| License | none stated (free for research use on the original site) (commercial_ok: `False`) |
| Access | open download (Internet Archive copy) |
| In this repo | no (license or size): `python3 -I scripts/build.py studentlife` fetches and builds it |
| Cite | Wang R, Chen F, Chen Z, Li T, Harari G, Tignor S, Zhou X, Ben-Zeev D, Campbell AT. StudentLife: Assessing Mental Health, Academic Performance and Behavioral Trends of College Students using Smartphones. UbiComp 2014, 3-14. doi:10.1145/2632048.2632054. Data: the original site is offline; fetched from the Internet Archive copy (2022-02-07). |

## In the standard format

| Kind | Events |
|---|---|
| intention | 644 |
| report | 21,371 |
| behavior | 13,485 |
| measure | 4,132 |
| outcome | 90 |

Each unit is observed for a median of 68.9 days. Asks answered: 93%. Intentions with a rated strength: 0%.

**measure: construct**

- `perceived_stress`: 2,250
- `sleep_quality`: 1,390
- `depressive_symptoms`: 84
- `loneliness`: 83
- `positive_affect`: 83
- `negative_affect`: 82
- `(other)`: 160

**report: asked by, counted as answered within**

- `app, until dismissed`: 21,371

**behavior: name, unit, source, window**

- `digital.phone_long_lock_minutes, minutes, sensor, day`: 2,928
- `social.conversation_minutes, minutes, model-read, day`: 2,919
- `physical_activity.moving_share_inferred, share of activity inferences (0-1), model-read, day`: 2,853
- `sleep.phone_dark_night_minutes, minutes, sensor, night ending that day`: 1,556
- `sleep.hours, hours (answer option; 1 = under 3), self, last night`: 1,378
- `study.time, hours (12 = more than 10), self, since the last class`: 1,097
- `(other)`: 754

**intention: behavior, horizon, set by**

- `study.submission, deadline, course`: 644

**outcome: name**

- `gpa_cumulative`: 30
- `gpa_term`: 30
- `cs65_grade`: 30

## What a reader must know

Students of the CS65 smartphone programming class, Dartmouth, spring term 2013 (sensing 2013-03-27 to 2013-06-01); the files hold 49 students (the paper reports 48), 30 with grades. unit = student (u00..u59); t = days since the student's first data day, local clock (America/New_York) with time of day for EMA. Fetched from the Internet Archive copy of the original site (5.3 GB tar.bz2, streamed; the dataset/ tree holds everything used here and comes first, so the stream stops after it (the first ~385 MB; the other ~4.9 GB are raw accelerometer databases) and a run counts only when the stream got past the whole dataset/ tree with every needed folder read to the end; only EMA, education, survey and five sensing folders are extracted). Reports: one per EMA response entry (all EMA types except QR_Code class check-ins); answered = the entry has an answer, answered False = an entry with only "null" (the prompt was opened or dismissed with no answer). Prompts never opened are not logged, so the report rate is an upper bound on compliance; latency is unknown (only the response time is logged). The EMA type is on each row (ema) with the raw answers in value (PAM picture index, mood, social contacts etc. are left there, not converted). Measures: EMA Stress recoded to 1 (feeling great) .. 5 (stressed out) as perceived_stress; EMA sleep rating as sleep_quality; pre/post surveys scored here: PSS-10, PHQ-9, UCLA Loneliness (20 items), BFI conscientiousness, Flourishing, PANAS PA/NA (the file has 9 of the 10 items of each: mean of 9). PSQI and VR-12 are not scored. Behaviors (self): sleep.hours (EMA answer option, 0.5 h steps; 1 = under 3 h -> 2.5), study.time (EMA Class: hours on coursework outside class since the last class; course and due_today on the row), physical_activity.vigorous_exercise_self (wanted_but_schedule = no exercise and "wanted to but couldn't because of my schedule": an intention-behavior gap item). Behaviors (phone sensing, per day, first and last partial days dropped): the app records phone-lock and phone-in-dark periods only when they last 1 hour or more (shortest 60.0 min in the files), so unlock counts and screen time cannot be derived; digital.phone_long_lock_minutes = minutes inside such lock periods that day (0 on days with none; long_locks = periods touching the day); social.conversation_minutes (the on-phone conversation classifier, days between the first and last detected conversation, 0 on days without one); sleep.phone_dark_night_minutes (longest dark period starting 20:00-04:00: a proxy for time in bed, not sleep); physical_activity.moving_share_inferred (share of walking + running among the activity classifier outputs, unknown left out; days with >= 100 inferences). The paper's own sleep and activity-duration estimates are not in the dataset. Intentions: each day with course deadlines (education/deadlines.csv: number of deadlines per student and day) is an intention set_by course, behavior study.submission, target = number of deadlines, horizon deadline, t = due_t = that day. The dataset has no submission or completion records, so no enactment can be derived; they are context for the behavior around deadlines. Outcomes: gpa_cumulative, gpa_term (spring 2013) and cs65_grade from grades.csv (30 students). Piazza activity, class schedule, calendar, call/SMS logs, app usage, GPS, WiFi, Bluetooth and audio are not converted.

## What it shows

- **Tomorrow's behavior (T5)** 2,851 person-days, 49 people. Error relative to "same as yesterday" (1.0): 7-day mean 1.024, ridge on lags 1.127.

Intervals are 95%, by resampling people. Definitions and all datasets side by side: [TASKS.md](../results/TASKS.md), [CARDS.md](CARDS.md), [CROSS.md](../results/CROSS.md), [VALIDITY.md](../results/VALIDITY.md).
