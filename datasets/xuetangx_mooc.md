# xuetangx_mooc

XuetangX MOOC dropout prediction (MOOCCube user-activity data)

| | |
|---|---|
| Domain | study |
| Design | observational (online-course click logs) |
| Size | 225,642 units (people or conversations), 898,802 events |
| Source | http://moocdata.cn/data/user-activity |
| License | none stated (research use via MOOCdata) (commercial_ok: `False`) |
| Access | open download (MOOCdata.cn) |
| In this repo | no (license or size): `python3 -I scripts/build.py xuetangx_mooc` fetches and builds it |
| Cite | Feng W, Tang J, Liu TX. Understanding Dropouts in MOOCs. Proceedings of the AAAI Conference on Artificial Intelligence 33, 517-524 (2019). |

## In the standard format

| Kind | Events |
|---|---|
| behavior | 673,160 |
| outcome | 225,642 |

Each unit is observed for a median of 27 days. 

**behavior: name, unit, source, window**

- `study.mooc_events, events, log, day`: 673,160

**outcome: name**

- `dropout`: 225,642

## What a reader must know

XuetangX (Tsinghua) courses 2015-2016, the dropout-prediction release of Feng et al. 2019 (prediction_log: train + test). unit = enrollment (enroll_id: one user in one course; split and username on the outcome row). The log of each course covers about 35 days. t = calendar days since the enrollment's first logged event; course_day = days since the course's first log day in the release. One behavior row per enrollment per active day: study.mooc_events, value = logged actions that day (22 native actions), by_type = counts in 5 groups (video: play/pause/stop/load/seek; courseware: click/close; problem: get/check/correct/incorrect/save/reset; forum: click/close/create/delete comment or thread; info: click_info/about/progress), sessions = distinct session_id. Days without a row had no logged actions. Outcome dropout = the released truth (1 = dropped out), dated the day after the course's last log day: per the paper, whether the learner stays inactive in the period after the observed log; the release itself does not restate the rule. Object ids are left out. Same platform as kddcup15_mooc but a different period and courses (users are not linked across the two).

## What it shows

- **Tomorrow's behavior (T5)** 48,622 person-days, 14,747 people. Error relative to "same as yesterday" (1.0): 7-day mean 0.917, ridge on lags 0.861.

Intervals are 95%, by resampling people. Definitions and all datasets side by side: [TASKS.md](../results/TASKS.md), [CARDS.md](CARDS.md), [CROSS.md](../results/CROSS.md), [VALIDITY.md](../results/VALIDITY.md).
