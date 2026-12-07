# jamie_coach

Jamie: dyadic walking-plan dialogue with a virtual coach using persuasive strategies (TU Delft)

| | |
|---|---|
| Domain | physical activity |
| Design | observational single-session study (data collection for a reinforcement-learning policy), Prolific, June-July 2023 |
| Size | 114 units (people or conversations), 2,874 events |
| Source | https://doi.org/10.4121/2796f502-0610-4a7d-a8ee-ebc36639e0b1 |
| License | CC-BY-4.0 (commercial_ok: `True`) |
| Access | open download (4TU.ResearchData) |
| In this repo | yes: `data/jamie_coach/events.jsonl` |
| Cite | Stefan A, Albers N, Brinkman W-P. Data and analysis code for the Masters thesis "Dyadic Physical Activity Planning with a Virtual Coach: Using Reinforcement Learning to Select Persuasive Strategies". 4TU.ResearchData (2023). doi:10.4121/2796f502-0610-4a7d-a8ee-ebc36639e0b1 |

## In the standard format

| Kind | Events |
|---|---|
| intention | 228 |
| prompt | 519 |
| measure | 2,013 |
| outcome | 114 |

Each unit is observed for a median of 0 days. 114 events have no time (the source gives none). Prompt rows where a prompt was sent: 100%. Intentions with a rated strength: 100%.

**measure: construct**

- `self_efficacy`: 633
- `planning_usefulness`: 633
- `planning_attitude`: 633
- `stage_of_change`: 114

**prompt: probability of prompting**

- `None`: 519

**intention: behavior, horizon, set by**

- `physical_activity.steps, deadline, self`: 114
- `physical_activity.walking_minutes, week, coach`: 114

**outcome: name**

- `dialog_satisfaction`: 114

First row of each kind, as stored:

```json
{"dataset": "jamie_coach", "domain": "physical activity", "unit": "jamie_coach:participant_1", "t": 0, "seq": -1, "kind": "measure", "construct": "stage_of_change", "instrument": "exercise stage of change (prescreening)", "value": 3, "when": "prescreening"}
{"dataset": "jamie_coach", "domain": "physical activity", "unit": "jamie_coach:participant_1", "t": 0, "seq": 1, "kind": "prompt", "prompted": true, "p_prompt": null, "content": "show_testimonials", "response": "planning makes it easier to walk everyday | Making a challenge for myself might help", "step": 1}
{"dataset": "jamie_coach", "domain": "physical activity", "unit": "jamie_coach:participant_1", "t": 0, "seq": 1000000, "kind": "intention", "behavior": "physical_activity.steps", "target": 10000.0, "unit_of_measure": "steps per day", "horizon": "deadline", "due_t": 182, "set_by": "self", "strength": 1.0, "strength_range": [0, 10], "text": "take 10000 steps per day in six months"}
{"dataset": "jamie_coach", "domain": "physical activity", "unit": "jamie_coach:participant_1", "t": null, "seq": 1000000, "kind": "outcome", "name": "dialog_satisfaction", "value": 1.0, "range": [-10, 10]}
```

## What a reader must know

Prolific adults who exercise under 60 min a week, in the contemplation or preparation stage. unit = participant; one conversation, all rows t = 0 in conversation order (seq). There is no later measure of walking, so the intentions cannot be scored as enacted: they are here for intention strength, plan text and plan content, not for T1. Intentions: (1) the step goal the person chose (10,000 / 11,000 / 12,000 steps a day, physical_activity.steps, horizon deadline, due_t = 182, six months), strength = confidence in reaching it (0-10); (2) the final walking plan (the last of up to three versions, text = full plan), physical_activity.walking_minutes, horizon week = week 1 of the plan, target = minutes per slot x number of slots in week 1 (120 for everyone: 30 minutes x 4 slots; only the slots differ), cue = the week-1 time slots, set_by coach (the coach drafts the plan and the person edits it), strength = commitment to the first two weeks (-10..10), commitment_full = commitment to the whole plan. Prompts: each persuasive action the coach took (changes_to_plan, explain_planning, identify_barriers, deal_with_barriers, show_testimonials), prompted True; p_prompt None because the data do not say how actions were chosen; response = what the person typed for that action (testimonial takeaways, barrier and strategies, why planning helps, the plan version after a change). Measures: self_efficacy (confidence to follow walking plans, 0-10), planning_usefulness (-10..10) and planning_attitude (-10..10) at the start (prescreening values re-asked in the dialogue, seq 0) and after every action (before = the value before it); stage_of_change from prescreening (2 contemplation, 3 preparation). Outcome dialog_satisfaction (-10..10). Left out: the ASA agent-acceptance questionnaire, motivating/demotivating free text and its thematic codes, Godin activity score, and the testimonial texts (only their numbers are in the data).

## What it shows

Nothing yet: this dataset is in the format but in none of the tasks or tables.

Intervals are 95%, by resampling people. Definitions and all datasets side by side: [TASKS.md](../results/TASKS.md), [CARDS.md](CARDS.md), [CROSS.md](../results/CROSS.md), [VALIDITY.md](../results/VALIDITY.md).
