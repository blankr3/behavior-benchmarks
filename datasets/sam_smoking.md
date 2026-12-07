# sam_smoking

Sam: a virtual coach persuading smokers to do preparatory activities (persuasion type randomized in sessions 1-2)

| | |
|---|---|
| Domain | smoking cessation |
| Design | randomized persuasion type per session (sessions 1-2 uniform over 5 types; sessions 3-5 a policy per study group), up to 5 sessions |
| Size | 717 units (people or conversations), 26,109 events |
| Source | https://doi.org/10.4121/21905271.v1 |
| License | CC-BY-4.0 (commercial_ok: `True`) |
| Access | open download (4TU.ResearchData) |
| In this repo | yes: `data/sam_smoking/events.jsonl` |
| Cite | Albers N, Neerincx MA, Brinkman W-P. Persuading to Prepare for Quitting Smoking with a Virtual Coach: Using States and User Characteristics to Predict Behavior. AAMAS 2023. Data: 4TU.ResearchData doi:10.4121/22153898.v2 and "Preparing for Quitting Smoking and Becoming More Physically Active with a Virtual Coach: Reflections for Persuasive Messages and Action Plans", doi:10.4121/21905271.v1 |

## In the standard format

| Kind | Events |
|---|---|
| intention | 3,079 |
| prompt | 3,079 |
| report | 2,559 |
| behavior | 2,369 |
| measure | 11,894 |
| turn | 2,629 |
| outcome | 500 |

Each unit is observed for a median of 5.0 days. Prompt rows where a prompt was sent: 85%. Asks answered: 92%. Intentions with a rated strength: 0%.

**measure: construct**

- `self_efficacy`: 3,796
- `motivation`: 3,079
- `quitter_identity`: 717
- `extraversion`: 717
- `agreeableness`: 717
- `conscientiousness`: 717
- `(other)`: 2,151

**prompt: probability of prompting**

- `None`: 1,694
- `0.8`: 1,385

**prompt: arm**

- `commitment`: 1,033
- `consensus`: 791
- `action_planning`: 498
- `none`: 448
- `authority`: 309

**turn: role**

- `client`: 2,629

**report: asked by, counted as answered within**

- `bot, 2-5 days (session invitation)`: 2,559

**intention: behavior, horizon, set by**

- `smoking_cessation.prep_activity_effort, day, bot`: 3,079

**behavior: name, unit, source, window**

- `smoking_cessation.prep_activity_effort, effort 0-10, self, since the previous session`: 2,369

**outcome: name**

- `activity_involvement`: 500

First row of each kind, as stored:

```json
{"dataset": "sam_smoking", "domain": "smoking cessation", "unit": "sam_smoking:10A21F18594NK", "t": 0.0, "seq": -1, "kind": "measure", "construct": "quitter_identity", "instrument": "Quitter self-identity, 3 items, mean (Meijer et al. 2016), 1-5", "value": 4.667, "range": [1, 5], "when": "pre-questionnaire"}
{"dataset": "sam_smoking", "domain": "smoking cessation", "unit": "sam_smoking:10A21F18594NK", "t": 0.0, "seq": 2, "kind": "prompt", "session": 1, "prompted": true, "p_prompt": 0.8, "arm": "commitment", "p_arms": {"commitment": 0.2, "consensus": 0.2, "authority": 0.2, "action_planning": 0.2, "none": 0.2}, "content": "commitment", "message_index": 2, "activity_index": 18, "group": "1"}
{"dataset": "sam_smoking", "domain": "smoking cessation", "unit": "sam_smoking:10A21F18594NK", "t": 0.0, "seq": 4, "kind": "turn", "session": 1, "role": "client", "act": null, "act_source": null, "native": "reflection", "text": "This activity sounds like it could be effective in helping me quit smoking.", "persuasion": "commitment"}
{"dataset": "sam_smoking", "domain": "smoking cessation", "unit": "sam_smoking:10A21F18594NK", "t": 1.0, "seq": 0, "kind": "report", "session": 2, "asked_by": "bot", "answered": true, "latency": null, "value": null, "within": "2-5 days (session invitation)", "asked_index": 0}
{"dataset": "sam_smoking", "domain": "smoking cessation", "unit": "sam_smoking:10A21F18594NK", "t": 1.0, "seq": 5, "kind": "intention", "session": 1, "behavior": "smoking_cessation.prep_activity_effort", "target": 1, "unit_of_measure": "effort 0-10", "horizon": "day", "set_by": "bot", "set_t": 0.0, "cue": null, "text": null, "activity_index": 18, "persuasion": "commitment"}
{"dataset": "sam_smoking", "domain": "smoking cessation", "unit": "sam_smoking:10A21F18594NK", "t": 1.0, "seq": 6, "kind": "behavior", "session": 1, "behavior": "smoking_cessation.prep_activity_effort", "value": 10.0, "unit_of_measure": "effort 0-10", "source": "self", "window": "since the previous session", "activity_index": 18, "persuasion": "commitment"}
{"dataset": "sam_smoking", "domain": "smoking cessation", "unit": "sam_smoking:10H17D31773AA", "t": 5.0, "seq": 0, "kind": "outcome", "name": "activity_involvement", "value": -3.667, "range": [-5, 5]}
```

## What a reader must know

Prolific smokers contemplating or preparing to quit, May-June 2021. Sessions were 2-5 days apart but their dates are not in the data: t = session index - 1 (0..4), NOT days; the effort for session s's activity is reported in session s+1. Each session Sam assigned a preparatory activity (24 activities, half about quitting smoking, half about becoming more physically active; activity_index refers to Albers et al. 2022 PLOS ONE). Prompt: one per session, arm = the persuasion type (commitment, consensus, authority, action_planning, none), prompted = any persuasion, message_index = the message (repo PerfectFit-project/virtual_coach_rl_persuasion_algorithm all_messages.csv). p_prompt = 0.8 (p = 0.2 per type) in sessions 1-2; in sessions 3-5 the type came from a deterministic policy that depended on the study group (group on the row; 1 = always commitment, 2-4 state-based) so p_prompt is None. Intention: the assigned activity, behavior smoking_cessation.prep_activity_effort, target 1 (any effort above "nothing"; the scale is 0-10, so use a higher threshold if wanted), horizon day, placed at t = the next session (set_t = the session it was assigned), set_by bot; on action-planning sessions text = the person's typed action plan (if-then). Behavior: the effort rating (0 "nothing" to 10 "extremely strong", Hutchinson and Tenenbaum) at the next session, source self. Report: one per session invitation from session 2, answered = the session is in the data; people who stopped are not invited again, so the run ends at the first miss. Turns: the person's typed reflections (after commitment, consensus, authority messages; native reflection) and action plans (native action_plan) as client turns with act None; Sam's messages are not in this release. Measures per session from the state questions (0-4): self_efficacy ("thinking that they can do the activity"), motivation ("feeling like wanting to do the activity"), plus mood word and all 10 state features on the row; baseline (pre-questionnaire): quitter_identity (3 items, Meijer), self_efficacy for quitting (4 items, Schnoll), TIPI Big Five, stage_of_change for physical activity (recoded so 5 = maintenance). Outcome activity_involvement = mean of 3 post-questionnaire items (-5..5). 717 people have session data (671 with at least one effort rating). The 3.4 GB full release is not needed.

## What it shows

- **Will an intention be carried out? (T1)** 2,369 intentions of 672 people, 91% carried out. AUROC: the person's own past rate 0.616 (0.57 to 0.658); best model here (gradient boosting) 0.652; a model trained only on the other datasets 0.579 (0.53 to 0.624).
- **Answering when asked** (bot; answered = 2-5 days (session invitation)): 92% (91 to 93%) of 2,559 asks, 717 people.
- **Randomized moves (T6)**: 4 comparisons, 0 with an interval that leaves out 0 (not adjusted for the number of comparisons). 
  - action_planning vs none, effort on the preparation activity, next session: -0.222 (-0.677 to 0.232)
  - authority vs none, effort on the preparation activity, next session: -0.43 (-0.879 to 0.018)
  - commitment vs none, effort on the preparation activity, next session: +0.129 (-0.352 to 0.609)
  - consensus vs none, effort on the preparation activity, next session: -0.088 (-0.563 to 0.387)

Intervals are 95%, by resampling people. Definitions and all datasets side by side: [TASKS.md](../results/TASKS.md), [CARDS.md](CARDS.md), [CROSS.md](../results/CROSS.md), [VALIDITY.md](../results/VALIDITY.md).
