# oulad

Open University Learning Analytics Dataset (OULAD)

| | |
|---|---|
| Domain | study |
| Design | observational (learning platform logs) |
| Size | 32,593 units (people or conversations), 1,120,434 events |
| Source | https://archive.ics.uci.edu/dataset/349 |
| License | CC-BY-4.0 (commercial_ok: `True`) |
| Access | open download |
| In this repo | no (license or size): `python3 -I scripts/build.py oulad` fetches and builds it |
| Cite | Kuzilek J, Hlosta M, Zdrahal Z. Open University Learning Analytics dataset. Scientific Data 4, 170171 (2017). doi:10.1038/sdata.2017.171 |

## In the standard format

| Kind | Events |
|---|---|
| intention | 286,898 |
| behavior | 800,943 |
| outcome | 32,593 |

Each unit is observed for a median of 262 days. 1,909 events have no time (the source gives none). Intentions with a rated strength: 0%.

**behavior: name, unit, source, window**

- `study.vle_clicks, clicks, log, week`: 627,031
- `study.submission, submission, log, day`: 173,912

**intention: behavior, horizon, set by**

- `study.submission, deadline, course`: 286,898

**outcome: name**

- `course_passed`: 32,593

## What a reader must know

Exam deadlines are left out (exam sittings are mostly missing from studentAssessment). Intentions are dated at their deadline and linked to their own submission (link = id_assessment); a deadline with no submission counts as not done. 7 Open University modules, 22 presentations (2013-2014). unit = one student in one module presentation (32,593 units, 28,785 students; a student can appear in several). Course day 0 = presentation start; t = course day minus the start of the course week of the unit's first event (so t = 0 is a week start and weekly rows fall on t multiples of 7). VLE clicks are summed per course week (the daily file would be ~370 MB): value = clicks, active_days = days with any click, t = the week's first day. Each assessment deadline is an intention set by the course for every registered student: behavior study.submission, target 1, horizon "deadline", t = course day 0, due_t = the deadline (exams with no date: the presentation's last day, due_estimated true); withdrawn_before_due when the student unregistered before it. Submissions are behavior rows on the day submitted (score, late; banked: true = carried over from an earlier presentation; its t is None because its day is not a submission day in this presentation). Exams have no submission rows for most students in the file. Outcome course_passed = Pass or Distinction (native = final_result).

## What it shows

- **Will an intention be carried out? (T1)** 286,898 intentions of 32,593 people, 41% carried out. AUROC: the person's own past rate 0.839 (0.836 to 0.841); best model here (gradient boosting) 0.934; a model trained only on the other datasets 0.831 (0.828 to 0.834).
- **How reliable each metric is here** (share of between-person differences that is signal; 0.7 to compare groups, 0.9 to act on one person): enactment rate 0.866 (11,738 people); lapse recovery 0.845 (14,022 people).

Intervals are 95%, by resampling people. Definitions and all datasets side by side: [TASKS.md](../results/TASKS.md), [CARDS.md](CARDS.md), [CROSS.md](../results/CROSS.md), [VALIDITY.md](../results/VALIDITY.md).
