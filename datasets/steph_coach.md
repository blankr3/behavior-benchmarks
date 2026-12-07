# steph_coach

Steph: collaboratively setting daily step goals with a virtual coach (randomized initial proposals)

| | |
|---|---|
| Domain | physical activity |
| Design | randomized goal proposals within sessions (5 options, p = 0.2 each), up to 5 daily sessions |
| Size | 117 units (people or conversations), 5,152 events |
| Source | https://doi.org/10.4121/53f2d238-77fc-4045-89a9-fb7fa2871f1d.v1 |
| License | CC-BY-4.0 (commercial_ok: `True`) |
| Access | open download (4TU.ResearchData) |
| In this repo | yes: `data/steph_coach/events.jsonl` |
| Cite | Dierikx M, Albers N, Scheltinga BL, Brinkman W-P. Collaboratively Setting Daily Step Goals with a Virtual Coach: Using Reinforcement Learning to Personalize Initial Proposals. Persuasive Technology (2024). Data and code: 4TU.ResearchData, doi:10.4121/53f2d238-77fc-4045-89a9-fb7fa2871f1d.v1 |

## In the standard format

| Kind | Events |
|---|---|
| intention | 498 |
| prompt | 498 |
| report | 421 |
| behavior | 1,509 |
| measure | 2,226 |

Each unit is observed for a median of 13 days. Prompt rows where a prompt was sent: 100%. Intentions with a rated strength: 0%. Asks answered: 90%.

**behavior: name, unit, source, window**

- `physical_activity.steps, steps, self, day`: 1,509

**measure: construct**

- `motivation`: 498
- `self_efficacy`: 498
- `sleep_quality`: 498
- `available_time`: 498
- `stage_of_change`: 117
- `activity_level`: 117

**prompt: probability of prompting**

- `1.0`: 498

**prompt: arm**

- `sdec`: 101
- `sinc`: 100
- `dec`: 100
- `inc`: 99
- `nothing`: 97
- `3500`: 1

**intention: behavior, horizon, set by**

- `physical_activity.steps, day, bot`: 498

**report: asked by, counted as answered within**

- `bot, the next day (session invitation)`: 421

First row of each kind, as stored:

```json
{"dataset": "steph_coach", "domain": "physical activity", "unit": "steph_coach:p1", "t": 0, "seq": 0, "kind": "behavior", "behavior": "physical_activity.steps", "value": 5017, "unit_of_measure": "steps", "source": "self", "window": "day", "before_study": true}
{"dataset": "steph_coach", "domain": "physical activity", "unit": "steph_coach:p1", "t": 9, "seq": 0, "kind": "measure", "construct": "stage_of_change", "instrument": "Exercise: Stages of Change short form (10,000 steps a day)", "value": 2, "range": [1, 5], "when": "prescreening"}
{"dataset": "steph_coach", "domain": "physical activity", "unit": "steph_coach:p1", "t": 9, "seq": 2, "kind": "prompt", "session": 1, "prompted": true, "p_prompt": 1.0, "arm": "sdec", "p_arms": {"dec": 0.2, "sdec": 0.2, "nothing": 0.2, "sinc": 0.2, "inc": 0.2}, "content": "initial goal options from 4900 steps", "shift_steps": -200, "initial_proposal": 4900.0}
{"dataset": "steph_coach", "domain": "physical activity", "unit": "steph_coach:p1", "t": 9, "seq": 3, "kind": "intention", "session": 1, "behavior": "physical_activity.steps", "target": 5000, "unit_of_measure": "steps", "horizon": "day", "set_by": "bot", "cue": null, "initial_proposal": 4900.0, "chosen_vs_initial": 100.0, "rl_action": "sdec", "rejected_proposals": 0, "rejection_reason": null}
{"dataset": "steph_coach", "domain": "physical activity", "unit": "steph_coach:p1", "t": 10, "seq": 0, "kind": "report", "session": 2, "asked_by": "bot", "answered": true, "latency": null, "value": null, "within": "the next day (session invitation)", "asked_index": 0}
```

## What a reader must know

Prolific adults (18-65) who exercised under 150 min/week and intended to reach 10,000 steps a day (stage 2-3), June-July 2023. 117 people had at least 2 sessions (77 all 5). Sessions are taken as daily: t = 9 + session - 1, so t 0..8 are the nine days before session 1 (no dates in the data). Behavior physical_activity.steps is SELF-REPORTED from a step tracker (source self): days before session 1 from session 1's "steps in the past 9 days" (when a person gave only 5-8 days the authors filled the rest with their mean: repeated trailing values are that fill); the day of session s from session s+1's "steps yesterday"; the day of session 5 from the post-questionnaire (75 people). Intention: the goal chosen in each session, behavior physical_activity.steps, target = goal, horizon day, set_by bot (Steph offered three options 100 steps apart, the person picked one or asked for others; initial_proposal = the lowest first option, rejected_proposals, rejection_reason, chosen_vs_initial). Prompt: one per session, prompted true, p_prompt 1, arm = the randomized change to the recommended goal (dec -400, sdec -200, nothing, sinc +200, inc +400; p = 0.2 each), content = the initial proposal. Report: the invitation to each next session (answered = the session happened); invitations beyond a missed session are not known and not written. Measures per session (0-10): motivation (to walk today), self_efficacy (for a goal at one's recent average), sleep_quality, available_time; mood (a word from a circumplex list) is on the motivation row. Next-session ratings of the previous goal (goal achievability 0-10, self-efficacy feedback -5..5) are on the behavior row of that day. Baseline: stage_of_change (2 or 3, Nigg short form for 10,000 steps a day) and activity_level (Godin leisure-time score 9*strenuous + 5*moderate + 3*mild). The dialog transcripts are not in this release (only the coded answers).

## What it shows

- **Will an intention be carried out? (T1)** 456 intentions of 117 people, 67% carried out. AUROC: the person's own past rate 0.577 (0.514 to 0.637); best model here (logistic regression) 0.579; a model trained only on the other datasets 0.574 (0.509 to 0.636).
- **Tomorrow's behavior (T5)** 1,041 person-days, 117 people. Error relative to "same as yesterday" (1.0): 7-day mean 0.805, ridge on lags 0.797.
- **Answering when asked** (bot; answered = the next day (session invitation)): 90% (88 to 93%) of 421 asks, 117 people.
- **Randomized moves (T6)**: 4 comparisons, 0 with an interval that leaves out 0 (not adjusted for the number of comparisons). 
  - dec vs nothing, mean daily steps, the next 7 days: -608.367 (-1418.605 to 201.871)
  - inc vs nothing, mean daily steps, the next 7 days: -612.031 (-1485.503 to 261.44)
  - sdec vs nothing, mean daily steps, the next 7 days: -183.93 (-1038.377 to 670.517)
  - sinc vs nothing, mean daily steps, the next 7 days: -671.782 (-1575.05 to 231.486)

Intervals are 95%, by resampling people. Definitions and all datasets side by side: [TASKS.md](../results/TASKS.md), [CARDS.md](CARDS.md), [CROSS.md](../results/CROSS.md), [VALIDITY.md](../results/VALIDITY.md).
