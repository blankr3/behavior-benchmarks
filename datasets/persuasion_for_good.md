# persuasion_for_good

PersuasionForGood: persuasion dialogues with intended and actual charitable donations

| | |
|---|---|
| Domain | charitable giving |
| Design | observational (crowdsourced persuasion chats; no randomized arm) |
| Size | 1,017 units (people or conversations), 38,083 events |
| Source | https://gitlab.com/ucdavisnlp/persuasionforgood |
| License | Apache-2.0 (commercial_ok: `True`) |
| Access | open download (GitLab) |
| In this repo | no (license or size): `python3 -I scripts/build.py persuasion_for_good` fetches and builds it |
| Cite | Wang X, Shi W, Kim R, Oh Y, Yang S, Zhang J, Yu Z. Persuasion for Good: Towards a Personalized Persuasive Dialogue System for Social Good. ACL 2019. arXiv:1906.06725 |

## In the standard format

| Kind | Events |
|---|---|
| intention | 257 |
| behavior | 2,034 |
| measure | 10,135 |
| turn | 25,657 |

Each unit is observed for a median of 0 days. Intentions with a rated strength: 0%.

**turn: role**

- `helper`: 13,506
- `client`: 12,151

**behavior: name, unit, source, window**

- `giving.donation_usd_persuader, USD, log, right after the chat`: 1,017
- `giving.donation_usd, USD, log, right after the chat`: 1,017

**measure: construct**

- `extraversion`: 2,027
- `agreeableness`: 2,027
- `conscientiousness`: 2,027
- `emotional_stability`: 2,027
- `openness`: 2,027

**turn: helper act (shared vocabulary)**

- `other`: 2,555
- `advice_or_information`: 2,227
- `question`: 1,023
- `affirmation`: 212

**turn: act coded by**

- `experts`: 6,017

**intention: behavior, horizon, set by**

- `giving.donation_usd, deadline, self`: 217
- `giving.donation_usd_persuader, deadline, self`: 40

## What a reader must know

Amazon Mechanical Turk workers, 2018. unit = one conversation (1,017; workers appear in several: 1,285 people, user ids on rows as person); each chat has a persuader (role helper) and a persuadee (role client), who could each donate any part of their $2 task payment to Save the Children after the chat. No timestamps: t = 0 for every row, turn order in seq (turn * 100, persuadee + 50, + sentence). Turns: in the 717 unannotated chats one row per utterance (full_dialog); in the 300 annotated chats one row per sentence (300_dialog, the labeled unit). There, persuader sentences carry the expert label (er_label_1; native) crosswalked to the shared acts: inquiries and donation asks -> question; credibility, logical and donation-information appeals and answers to inquiries -> advice_or_information; praise-user, comment-partner -> affirmation; emotion-appeal, personal-story, self-modeling, foot-in-the-door, greeting, thank, closing, off-task, acknowledgement, other -> other (the scheme has no reflection code; acknowledgement is not a reflection). native_2 = second label. Persuadee sentences keep their label in native with act None. Sentiment (neg/neu/pos) is on annotated rows. Unannotated chats have act None. Intention: the donation amount the persuadee stated in the chat (B5, annotated by people, 300 chats; 217 persuadees stated one), behavior giving.donation_usd, target = that amount, horizon deadline (due_t = 0: the donation right after the chat), set_by self, strength None. Persuaders' stated amounts (40) are intentions on giving.donation_usd_persuader. Target 0 rows are kept (an intention not to give); derived enactment uses targets > 0 only. link is not set: one behavior per person per chat, and a link would make enactment ignore the amount. Behavior: actual donation (B6, dollars, from the payment) for both roles, all 1,017 chats. Some amounts exceed the $2 payment (stated up to 10,000, actual up to 700): kept as recorded, flag over_pay true. Measures: Big Five (1-5; emotional_stability = 6 - neuroticism) for both people, on rows with role and person; the other trait scales (moral foundations, Schwartz values, decision style) and demographics are not converted.

## What it shows

- **Will an intention be carried out? (T1)** 237 intentions of 200 people, 43% carried out. AUROC: the person's own past rate 0.5 (0.5 to 0.5); best model here (logistic regression) 0.679; a model trained only on the other datasets 0.299 (0.234 to 0.372).
- **What does a helper turn do? (T4)** 1,233 test turns, coded by experts. Bag of words trained here: kappa 0.628; trained on the other corpora: 0.427.
- **What helpers do** (persuasion_for_good; 300 conversations, coded by experts): .

Intervals are 95%, by resampling people. Definitions and all datasets side by side: [TASKS.md](../results/TASKS.md), [CARDS.md](CARDS.md), [CROSS.md](../results/CROSS.md), [VALIDITY.md](../results/VALIDITY.md).
