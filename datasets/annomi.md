# annomi

AnnoMI: expert-coded motivational interviewing

| | |
|---|---|
| Domain | counselling |
| Design | observational corpus (staged demonstrations of high- and low-quality MI, transcribed from video) |
| Size | 133 units (people or conversations), 9,832 events |
| Source | https://github.com/uccollab/AnnoMI |
| License | public domain per the paper; no license file (commercial_ok: `unknown`) |
| Access | open download |
| In this repo | no (license or size): `python3 -I scripts/build.py annomi` fetches and builds it |
| Cite | Wu Z, Balloccu S, Kumar V, Helaoui R, Reiter E, Reforgiato Recupero D, Riboni D. Anno-MI: a dataset of expert-annotated counselling dialogues. ICASSP 2022; Future Internet 15:110 (2023). |

## In the standard format

| Kind | Events |
|---|---|
| turn | 9,699 |
| outcome | 133 |

Each unit is observed for a median of None days. 9,832 events have no time (the source gives none). 

**turn: role**

- `helper`: 4,882
- `client`: 4,817

**turn: helper act (shared vocabulary)**

- `other`: 1,586
- `question`: 1,386
- `reflection`: 1,296
- `advice_or_information`: 614

**turn: act coded by**

- `experts`: 4,882

**outcome: name**

- `mi_quality_high`: 133

## What a reader must know

Demonstrations chosen to contrast good and poor practice, not real sessions. No affirmation code: affirmations sit in "other". Seven conversations were coded by 10 experts each.

## What it shows

- **What does a helper turn do? (T4)** 1,124 test turns, coded by experts. Bag of words trained here: kappa 0.62; trained on the other corpora: 0.494.
- **What helpers do** (annomi, high-quality MI; 110 conversations, coded by experts): .
- **What helpers do** (annomi, low-quality MI; 23 conversations, coded by experts): .
- **Listening and outcome** (high-quality MI (1) vs low (0)): share of questions and reflections vs outcome, rho 0.491 (0.346 to 0.61).

Intervals are 95%, by resampling people. Definitions and all datasets side by side: [TASKS.md](../results/TASKS.md), [CARDS.md](CARDS.md), [CROSS.md](../results/CROSS.md), [VALIDITY.md](../results/VALIDITY.md).
