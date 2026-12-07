# planning_studying

Planning promotes studying: micro-randomized trial of evening if-then planning prompts for vocabulary study (children)

| | |
|---|---|
| Domain | study |
| Design | micro-randomized trial (daily evening planning prompt; p = 0.5 days 1-19, per-child 0.25-0.75 days 21-40) |
| Size | 357 units (people or conversations), 92,488 events |
| Source | https://osf.io/bhmjx/ |
| License | CC-BY-4.0 (preprint; the OSF data project states no license) (commercial_ok: `unknown`) |
| Access | open download (OSF) |
| In this repo | no (license or size): `python3 -I scripts/build.py planning_studying` fetches and builds it |
| Cite | Schaaf M, Brod G, Breitwieser J. Planning promotes studying - the higher the plan quality the better: a micro-randomized trial. PsyArXiv preprint (2025), doi:10.31234/osf.io/jsmq4_v2. Data: OSF https://osf.io/bhmjx/ |

## In the standard format

| Kind | Events |
|---|---|
| intention | 9,911 |
| prompt | 9,911 |
| report | 12,592 |
| behavior | 22,126 |
| measure | 37,948 |

Each unit is observed for a median of 41 days. Prompt rows where a prompt was sent: 49%. Intentions with a rated strength: 96%. Asks answered: 76%.

**behavior: name, unit, source, window**

- `study.vocab_app_day, studied (1/0), log, day`: 13,033
- `study.vocab_words, words, log, day`: 9,093

**prompt: probability of prompting**

- `0.5`: 5,052
- `None`: 4,503
- `1.0`: 356

**prompt: arm**

- `none`: 5,095
- `planning_prompt`: 4,816

**intention: behavior, horizon, set by**

- `study.vocab_app_day, day, self`: 9,911

**report: asked by, counted as answered within**

- `app, the evening (intervention app after 6 pm)`: 12,592

**measure: construct**

- `goal_importance`: 9,487
- `behavioral_expectation`: 9,487
- `self_efficacy`: 9,487
- `goal_commitment`: 9,487

## What a reader must know

German-speaking 5th and 6th graders (mean age 11.6), spring 2023. t = study day (0 = onboarding, when every child made a first plan). The file is the paper's analysis file: days up to the last day a child used the intervention app plus one (12,949 child-days); days 20 and 41 (vocabulary-test eve, no prompts) are not in it, and the follow-up phase (days 43-63) is not shared. Each evening after 6 pm a push notification asked the child to open the intervention app ("PROMPT"); report rows = that ask (answered = app used that day: "plan" or "prompt use"). In the app the child answered four 1-5 items about tomorrow (importance, expectation, self-efficacy, commitment: measure rows) and, if randomized, saw a planning prompt: "When I ___, then I will study with cabuu!". Prompt rows only on days the app was opened (a scheduled prompt was not shown otherwise), prompted = plan seen and made (the file cannot tell a seen prompt with no plan from no prompt). p_prompt = 0.5 on days 1-19 (phase 1); in phase 2 (days 21-40) each child had a probability between 0.25 and 0.75 that is not in the data: p_prompt is None there, and p_prompt_child_share = the child's observed phase-2 share of plan days among app days. Day 0: p_prompt 1. Intentions: one per app-use evening, for the NEXT day (t = study day + 1, set_t = the evening it was made), behavior study.vocab_app_day target 1, horizon day, set_by self; strength = the expectation item ("How likely is it that you will study vocabulary tomorrow?", 1-5: a behavioral expectation, as in stress_r01), has_plan; on plan days cue = the child's if-part (plan_text, German), text = the whole sentence, plan_quality = rubric category (1 high, 2 lower, 3 no usable situational cue, 4 fake plan; rated by the authors). Behavior study.vocab_app_day = studied in the vocabulary app that day (learning_event; the day after a child's last row comes from lead.learning_event); study.vocab_words = words studied that day (number_words, on study days). Paper: next-day study 76.6% after plan days, 73.3% after app days without a plan, 61.9% after no app use; plan vs no plan OR 1.07 [0.92, 1.23].

## What it shows

- **Will an intention be carried out? (T1)** 9,456 intentions of 357 people, 81% carried out. AUROC: the person's own past rate 0.802 (0.777 to 0.823); best model here (gradient boosting) 0.817; a model trained only on the other datasets 0.784 (0.757 to 0.807); rated intention strength alone 0.592.
- **Will this person go quiet? (T2)** 345 people, 15% answer under half in weeks 2-4. Week-1 answer rate alone: AUROC 0.879 (0.817 to 0.93).
- **Tomorrow's behavior (T5)** 11,278 person-days, 352 people. Error relative to "same as yesterday" (1.0): 7-day mean 1.041, ridge on lags 0.914.
- **Answering when asked** (app; answered = the evening (intervention app after 6 pm)): 76% (74 to 78%) of 12,592 asks, 357 people. Week 4 is 0.925 of week 1. Week 1 vs weeks 2-4 across people: rho 0.534 (0.448 to 0.617).
- **How reliable each metric is here** (share of between-person differences that is signal; 0.7 to compare groups, 0.9 to act on one person): report rate 0.909 (345 people, first vs second two weeks 0.578); enactment rate 0.877 (320 people, first vs second two weeks 0.566); lapse recovery 0.869 (117 people, first vs second two weeks 0.463); prompt burden 0.575 (332 people, first vs second two weeks 0.157).
- **Rated intention vs doing it**: across people rho 0.328 (0.225 to 0.425); within a person 0.008; 18% of 8,643 strong intentions were not carried out.
- **Do the first two weeks predict the next two?** report rate → report rate: rho 0.588 (0.502 to 0.657), 332 people; report rate → enactment rate: rho 0.365 (0.26 to 0.479), 300 people; enactment rate → enactment rate: rho 0.558 (0.445 to 0.639), 299 people; return after a miss → enactment rate: rho 0.369 (0.195 to 0.541), 114 people; intention strength → enactment rate: rho 0.152 (0.033 to 0.266), 298 people; report rate → still active: rho 0.172 (0.091 to 0.252), 339 people; enactment rate → still active: rho 0.09 (0.042 to 0.148), 328 people; return after a miss → still active: rho 0.078 (-0.017 to 0.186), 137 people.
- **Randomized moves (T6)**: 1 comparisons, 0 with an interval that leaves out 0 (not adjusted for the number of comparisons). 
  - planning_prompt vs none, used the vocabulary app the next day (0/1): +0.014 (-0.007 to 0.036)

Intervals are 95%, by resampling people. Definitions and all datasets side by side: [TASKS.md](../results/TASKS.md), [CARDS.md](CARDS.md), [CROSS.md](../results/CROSS.md), [VALIDITY.md](../results/VALIDITY.md).
