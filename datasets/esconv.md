# esconv

ESConv: emotional-support chats with strategies

| | |
|---|---|
| Domain | emotional support |
| Design | observational corpus (crowd workers as helper and seeker; the helper marks each turn's strategy) |
| Size | 1,300 units (people or conversations), 39,515 events |
| Source | https://github.com/thu-coai/Emotional-Support-Conversation |
| License | CC-BY-NC-4.0 (commercial_ok: `False`) |
| Access | open download |
| In this repo | no (license or size): `python3 -I scripts/build.py esconv` fetches and builds it |
| Cite | Liu S, Zheng C, Demasi O, Sabour S, Li Y, Yu Z, Jiang Y, Huang M. Towards emotional support dialog systems. ACL 2021. |

## In the standard format

| Kind | Events |
|---|---|
| measure | 1,150 |
| turn | 38,365 |

Each unit is observed for a median of None days. 39,515 events have no time (the source gives none). 

**turn: role**

- `client`: 19,989
- `helper`: 18,376

**turn: helper act (shared vocabulary)**

- `other`: 5,054
- `advice_or_information`: 4,169
- `question`: 3,801
- `affirmation`: 2,827
- `reflection`: 2,525

**turn: act coded by**

- `crowd`: 18,376

**measure: construct**

- `distress`: 1,150

## What a reader must know

Strategy labels are the helper's own. Distress is rated by the seeker before and right after the chat. Observational: helpers choose strategies in response to the seeker.

## What it shows

- **What does a helper turn do? (T4)** 3,608 test turns, coded by crowd. Bag of words trained here: kappa 0.481; trained on the other corpora: 0.358.
- **What helpers do** (esconv; 1,300 conversations, coded by crowd): .
- **Listening and outcome** (drop in distress, 1-5 scale): share of questions and reflections vs outcome, rho 0.03 (-0.031 to 0.094).

Intervals are 95%, by resampling people. Definitions and all datasets side by side: [TASKS.md](../results/TASKS.md), [CARDS.md](CARDS.md), [CROSS.md](../results/CROSS.md), [VALIDITY.md](../results/VALIDITY.md).
