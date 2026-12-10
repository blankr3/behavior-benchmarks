# jody_coach

Jody: goal-setting dialogue for running or walking with a virtual coach, generic vs personalized vicarious experiences

| | |
|---|---|
| Domain | physical activity |
| Design | RCT, 2 arms (generic vs personalized examples), single session, Prolific, March 2022 |
| Size | 39 units (people or conversations), 273 events |
| Source | https://doi.org/10.4121/0460c5c2-0935-4ba3-9f07-4689eed37cd9 |
| License | CC-BY-4.0 (commercial_ok: `True`) |
| Access | open download (4TU.ResearchData) |
| In this repo | no (license or size): `python3 -I scripts/build.py jody_coach` fetches and builds it |
| Cite | Albers N, Hizli B, Scheltinga BL, Meijer E, Brinkman W-P. Setting Physical Activity Goals with a Virtual Coach: Vicarious Experiences, Personalization and Acceptance. Journal of Medical Systems 47, 15 (2023). Data: 4TU.ResearchData doi:10.4121/0460c5c2-0935-4ba3-9f07-4689eed37cd9 and doi:10.4121/20047328.v1 (Hizli thesis data, the chat logs). |

## In the standard format

| Kind | Events |
|---|---|
| intention | 39 |
| prompt | 39 |
| measure | 195 |

Each unit is observed for a median of 0 days. Prompt rows where a prompt was sent: 49%. Intentions with a rated strength: 0%.

**measure: construct**

- `self_efficacy`: 78
- `stage_of_change`: 39
- `conscientiousness`: 39
- `coach_acceptance`: 39

**prompt: probability of prompting**

- `0.5`: 39

**prompt: arm**

- `generic`: 20
- `personalized`: 19

**intention: behavior, horizon, set by**

- `physical_activity.walking, deadline, self`: 24
- `physical_activity.running, deadline, self`: 15

## What a reader must know

unit = participant (ids 301-344); one conversation, rows at t = 0 in order (seq). No later measure of running or walking, so the goals cannot be scored as enacted. prompt: one row per person for the randomized arm (arm generic or personalized; prompted = personalized examples; p_prompt = 0.5, the assigned share), content = what was shown. intention: the final goal the person set, behavior physical_activity.running or physical_activity.walking (the type they chose), text = the goal in their words (first_goal = their first wording before the coach's questions), target and unit_of_measure None (free-text goals), horizon deadline, deadline = the date the person gave, due_t = days from 18 March 2022 (the study date is not per person; most chat logs carry that date, so due_t is approximate: due_estimated True), set_by self; importance / importance_why, mood and takeaway (what they took from the examples) on the row. Measures: self_efficacy = mean of the adapted exercise self-efficacy scale (McAuley) for their activity, 0-100, before and after the dialog (after has before); stage_of_change (exercise stage, 1-5), conscientiousness (TIPI, 1-7); coach_acceptance = mean of 6 acceptance items (-3..3) after. Left out: ratings of each example, need for cognition, exercise identity, demographics, reading times.

## What it shows

Nothing yet: this dataset is in the format but in none of the tasks or tables.

Intervals are 95%, by resampling people. Definitions and all datasets side by side: [TASKS.md](../results/TASKS.md), [CARDS.md](CARDS.md), [CROSS.md](../results/CROSS.md), [VALIDITY.md](../results/VALIDITY.md).
