# kddcup15_mooc

KDD Cup 2015: MOOC dropout prediction (XuetangX)

| | |
|---|---|
| Domain | study |
| Design | observational (online-course click logs) |
| Size | 200,904 units (people or conversations), 736,952 events |
| Source | http://moocdata.cn/challenges/kdd-cup-2015 |
| License | none stated (research use via MOOCdata) (commercial_ok: `False`) |
| Access | open download (MOOCdata.cn) |
| In this repo | no (license or size): `python3 -I scripts/build.py kddcup15_mooc` fetches and builds it |
| Cite | KDD Cup 2015 (XuetangX, organised with Tsinghua University). Data via MOOCdata.cn: Feng W, Tang J, Liu TX. Understanding Dropouts in MOOCs. AAAI 2019. |

## In the standard format

| Kind | Events |
|---|---|
| behavior | 536,048 |
| outcome | 200,904 |

Each unit is observed for a median of 32 days. 

**behavior: name, unit, source, window**

- `study.mooc_events, events, log, day`: 536,048

**outcome: name**

- `dropout`: 200,904

## What a reader must know

39 XuetangX courses; each course's log covers its first 30 days (date.csv from-to). unit = enrollment (one user in one course; 200,904 enrollments of 112,448 users, train + test; split on every row). t = calendar days since the enrollment's first logged event (0 = first active day); course_day = days since the course's first log day. One behavior row per enrollment per active day: study.mooc_events, value = logged events that day, by_type = counts per event type (access, problem, page_close, navigate, video, discussion, wiki), browser_events = events from the browser rather than the server. Days without a row had no logged events (the log is complete within the 30-day window, so they are zeros; nothing is logged outside it). Outcome dropout (1/0, the competition label: no activity in the course in the 10 days after the 30-day window) at t = window end + 10 days; 79% of train enrollments are dropouts. Test labels are the released truth_test.csv. Object/module ids and course structure (object.csv) are left out.

## What it shows

- **Tomorrow's behavior (T5)** 42,083 person-days, 12,549 people. Error relative to "same as yesterday" (1.0): 7-day mean 0.898, ridge on lags 0.835.

Intervals are 95%, by resampling people. Definitions and all datasets side by side: [TASKS.md](../results/TASKS.md), [CARDS.md](CARDS.md), [CROSS.md](../results/CROSS.md), [VALIDITY.md](../results/VALIDITY.md).
