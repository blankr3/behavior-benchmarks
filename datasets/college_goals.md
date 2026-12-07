# college_goals

Using goals to motivate college students: field experiments with performance and task goals

| | |
|---|---|
| Domain | study |
| Design | RCT (individual randomization, about 50/50, per semester): asked to set goals vs not |
| Size | 3,971 units (people or conversations), 42,475 events |
| Source | https://doi.org/10.7910/DVN/IO8NQU |
| License | CC0-1.0 (commercial_ok: `True`) |
| Access | open download (Harvard Dataverse) |
| In this repo | yes: `data/college_goals/events.jsonl` |
| Cite | Clark D, Gill D, Prowse V, Rush M. Using Goals to Motivate College Students: Theory and Evidence from Field Experiments. Review of Economics and Statistics 102(4):648-663 (2020). Replication data: Harvard Dataverse doi:10.7910/DVN/IO8NQU |

## In the standard format

| Kind | Events |
|---|---|
| intention | 4,162 |
| prompt | 3,971 |
| report | 8,475 |
| behavior | 21,896 |
| outcome | 3,971 |

Each unit is observed for a median of 106 days. Prompt rows where a prompt was sent: 50%. Intentions with a rated strength: 0%. Asks answered: 88%.

**prompt: probability of prompting**

- `0.507`: 1,290
- `0.4991`: 1,146
- `0.5152`: 821
- `0.4622`: 714

**prompt: arm**

- `control`: 1,992
- `asked to set goals`: 1,979

**intention: behavior, horizon, set by**

- `study.practice_exams, deadline, self`: 2,485
- `study.exam_points, deadline, self`: 1,106
- `study.course_grade_points, deadline, self`: 571

**behavior: name, unit, source, window**

- `study.exam_points, points (of 30), log, the exam`: 7,942
- `study.practice_exams, practice exams (of 5), log, before the exam`: 6,012
- `study.exam_points, points (of 34), log, the exam`: 3,971
- `study.course_grade_points, grade points (4 = A), log, course`: 3,971

**outcome: name**

- `course_credit`: 3,971

**report: asked by, counted as answered within**

- `course, the survey window before the exam`: 8,475

First row of each kind, as stored:

```json
{"dataset": "college_goals", "domain": "study", "unit": "college_goals:1", "t": 0, "seq": 0, "kind": "prompt", "experiment": "PBG fall", "prompted": true, "p_prompt": 0.4991, "arm": "asked to set goals", "p_arms": {"asked to set goals": 0.4991, "control": 0.5009}, "content": "course grade goal", "sat": 0.385148943335708, "hs_gpa": -1.3495297, "age_std": 0.02834682697833866, "male": 0.0}
{"dataset": "college_goals", "domain": "study", "unit": "college_goals:1", "t": 1, "seq": 4, "kind": "intention", "experiment": "PBG fall", "behavior": "study.course_grade_points", "target": 4.0, "unit_of_measure": "grade points (4 = A)", "horizon": "deadline", "due_t": 106, "set_by": "self", "cue": null, "native_goal": 1.0}
{"dataset": "college_goals", "domain": "study", "unit": "college_goals:1", "t": 35, "seq": 21, "kind": "behavior", "experiment": "PBG fall", "behavior": "study.exam_points", "value": 0.0, "unit_of_measure": "points (of 30)", "source": "log", "window": "the exam", "exam": "midterm1"}
{"dataset": "college_goals", "domain": "study", "unit": "college_goals:1", "t": 106, "seq": 31, "kind": "outcome", "experiment": "PBG fall", "name": "course_credit", "value": 34.0, "range": [0, 100]}
{"dataset": "college_goals", "domain": "study", "unit": "college_goals:1455", "t": 1, "seq": 1, "kind": "report", "experiment": "PBG spring", "asked_by": "course", "answered": false, "latency": null, "value": null, "within": "the survey window before the exam", "asked_index": 0}
```

## What a reader must know

Undergraduates in an introductory economics course at a US public university, four semesters 2013-2015. Experiment PBG (sample 1, fall 2013 and spring 2014): treated students set a performance goal: a course letter grade (fall; goal_gpa) or a score for each midterm and the final (spring; points out of 30/30/34). Experiment TBG (sample 2, fall 2014 and spring 2015): treated students set, before each exam, how many of the 5 online practice exams they would complete; m1-m3_complete = practice exams completed for each exam (logged for everyone). Goals were asked in the course's mid-course surveys. NO DATES are in the data: t is a nominal course calendar (exam 1 at day 35, exam 2 at day 70, final at day 105; goals and practice exams fall in the window before each exam). One prompt row per student at t = 0: arm "asked to set goals" (prompted true) or "control", p_prompt = the treated share of that experiment-semester. Intentions only where a treated student stated a goal (goal > 0; -1 or blank = no goal, about 14-20% of treated students per exam): TBG study.practice_exams target = the goal, horizon deadline from the previous exam to this one; PBG spring study.exam_points target = goal points per exam; PBG fall study.course_grade_points target = goal_gpa (4 = A, 3.67 = A-, ...; the course grade from total credit with the paper's cut-offs), horizon deadline at the end of the course. set_by self (the study asked). Behavior rows for everyone: practice exams completed per exam (TBG only), exam points per exam (0 often means the exam was not taken; midterm_credit, the better midterm, is on the row of midterm 2), course grade points. Reports: the three mid-course surveys (where present: TBG and PBG spring), answered = survey credit > 0. Outcome course_credit = total points (0-100). Covariates (standardized SAT, HS GPA, age; male) are on the prompt row. Paper: TBG raised practice exams completed and performance; PBG goals had no detectable effect.

## What it shows

- **Will an intention be carried out? (T1)** 4,162 intentions of 1,953 people, 42% carried out. AUROC: the person's own past rate 0.619 (0.603 to 0.635); best model here (gradient boosting) 0.706; a model trained only on the other datasets 0.562 (0.542 to 0.579).
- **Answering when asked** (course; answered = the survey window before the exam): 88% (87 to 88%) of 8,475 asks, 2,825 people.
- **Randomized moves (T6)**: 3 comparisons, 1 with an interval that leaves out 0 (not adjusted for the number of comparisons). 
  - asked to set goals (task goals) vs control, course grade points: +0.063 (-0.027 to 0.151)
  - asked to set goals (task goals) vs control, practice exams completed (of 15; task-goal experiment only): +0.47 (0.119 to 0.872)
  - asked to set goals (performance goals) vs control, course grade points: -0.023 (-0.114 to 0.061)

Intervals are 95%, by resampling people. Definitions and all datasets side by side: [TASKS.md](../results/TASKS.md), [CARDS.md](CARDS.md), [CROSS.md](../results/CROSS.md), [VALIDITY.md](../results/VALIDITY.md).
