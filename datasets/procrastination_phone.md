# procrastination_phone

Caught in the moment: momentary procrastination (ESM, 5 a day for 30 days) and passively logged smartphone use

| | |
|---|---|
| Domain | procrastination |
| Design | observational ESM (5 pseudo-random prompts a day, 30 days) with passive smartphone logging; plus a 30-person ESM pilot |
| Size | 251 units (people or conversations), 321,577 events |
| Source | https://osf.io/r4jtc/ |
| License | none stated (commercial_ok: `unknown`) |
| Access | open download (OSF) |
| In this repo | no (license or size): `python3 -I scripts/build.py procrastination_phone` fetches and builds it |
| Cite | Aalbers G, vanden Abeele MMP, Hendrickson AT, de Marez L, Keijsers L. Caught in the moment: Are there person-specific associations between momentary procrastination and passively measured smartphone use? Mobile Media & Communication 10(1), 115-135 (2022). Data: OSF https://osf.io/r4jtc/ ; pilot: Aalbers G, Keijsers L, Hendrickson AT, vanden Abeele MMP, Experience Sampling Measures of Stress (StrESS-2), Fatigue (tirednESS-3), and Procrastination (GPS-ESM-3): A Validation Study, OSF https://osf.io/qvj8g/. |

## In the standard format

| Kind | Events |
|---|---|
| report | 33,785 |
| behavior | 259,824 |
| measure | 27,968 |

Each unit is observed for a median of 29.4 days. Asks answered: 83%.

**report: asked by, counted as answered within**

- `app, 50 minutes (ESM survey, reminder at 45)`: 32,860
- `app, ESM survey (pilot)`: 925

**behavior: name, unit, source, window**

- `digital.phone_use, minutes per hour, log, since the previous survey`: 32,860
- `digital.social_media, minutes per hour, log, since the previous survey`: 32,860
- `digital.messaging, minutes per hour, log, since the previous survey`: 32,860
- `digital.browsing, minutes per hour, log, since the previous survey`: 32,860
- `digital.games, minutes per hour, log, since the previous survey`: 32,860
- `digital.video_streaming, minutes per hour, log, since the previous survey`: 32,860
- `(other)`: 62,664

**measure: construct**

- `procrastination`: 27,968

## What a reader must know

Main study (units main:<person>, 221 Tilburg University students, 2019): Ethica prompted 5 times a day at pseudo-random times between 8:30 and 22:30 for 30 days (50 minutes to answer, a reminder at 45; one missed survey a day could be made up by self-starting one). The shared data are the authors' Mplus input files (one per usage pattern, rows aligned): person, usage per hour since the previous survey, procrastination, time in hours. Rows are survey slots (149 per person on average, about the 150 scheduled); procrastination 999 on 5,709 of 32,860 rows is read as a missed survey (answered False; 27,151 answered = the paper's 27,151 observations). This reading is ours: the files do not say so. t = time / 24 = days since the person's first survey slot; no calendar dates or clock times. Per slot: a report row, a measure (construct procrastination, GPS-ESM-3: mean of 3 items on 1-7 "since the last survey": I delayed before starting on work I have to do / I wasted time by doing other things than what I had intended to do / I thought: I'll do it later), and 8 behavior rows from the mobileDNA log for the interval since the previous survey, as rates per hour: digital.phone_use (total minutes), digital.social_media, digital.messaging, digital.browsing, digital.games, digital.video_streaming (minutes), digital.notifications (count) and digital.phone_use_fragmentation (the authors' inverted fragmentation metric). The first slot of each person has usage from before the first survey (as in the file). Pilot (units pilot:<user>, 30 people, Nov-Dec 2019, about 30 surveys each): only completed surveys are in the file, so every report row is answered; latency = hours from the scheduled to the response time; the measure is the mean of the three pilot procrastination items (wasted time; said I'll do it tomorrow; delayed before starting), 1-7. Pilot stress, fatigue and mood items, and the cross-sectional survey (survey_responses_4797.csv), are not converted. Sanity: mean of person means of total phone use 12.44 minutes per hour (paper: 12.44); 27,151 answered of 32,860 slots (83%).

## What it shows

- **Will this person go quiet? (T2)** 215 people, 6% answer under half in weeks 2-4. Week-1 answer rate alone: AUROC 0.918 (0.829 to 0.984).
- **Answering when asked** (app; answered = 50 minutes (ESM survey, reminder at 45)): 83% (81 to 85%) of 33,785 asks, 251 people. Week 4 is 0.944 of week 1. Week 1 vs weeks 2-4 across people: rho 0.696 (0.613 to 0.771).
- **How reliable each metric is here** (share of between-person differences that is signal; 0.7 to compare groups, 0.9 to act on one person): report rate 0.938 (251 people, first vs second two weeks 0.733); reply latency 0.819 (30 people).
- **Do the first two weeks predict the next two?** report rate → report rate: rho 0.733 (0.648 to 0.805), 203 people; report rate → still active: rho 0.048 (-0.086 to 0.2), 209 people.

Intervals are 95%, by resampling people. Definitions and all datasets side by side: [TASKS.md](../results/TASKS.md), [CARDS.md](CARDS.md), [CROSS.md](../results/CROSS.md), [VALIDITY.md](../results/VALIDITY.md).
