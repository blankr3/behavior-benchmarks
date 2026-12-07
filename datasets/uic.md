# uic

UIC health-coaching SMS

| | |
|---|---|
| Domain | health coaching |
| Design | observational corpus (a human coach and a patient text for 8 weeks about a weekly walking goal) |
| Size | 26 units (people or conversations), 5,796 events |
| Source | https://github.com/uic-nlp-lab/virtualcoachdata |
| License | CC-BY-NC-4.0 (commercial_ok: `False`) |
| Access | open download |
| In this repo | no (license or size): `python3 -I scripts/build.py uic` fetches and builds it |
| Cite | Gupta I, Di Eugenio B, Ziebart B, Baiju A, Liu B, Gerber B, Sharp L, Nabulsi N, Smart M. Human-human health coaching via text messages: corpus, annotation, and analysis. SIGDIAL 2020. |

## In the standard format

| Kind | Events |
|---|---|
| report | 2,131 |
| turn | 3,665 |

Each unit is observed for a median of 55.9 days. Asks answered: 59%.

**report: asked by, counted as answered within**

- `person, 24 hours`: 2,131

**turn: role**

- `helper`: 2,131
- `client`: 1,534

**turn: helper act (shared vocabulary)**

- `advice_or_information`: 1,108
- `question`: 687
- `other`: 190
- `affirmation`: 146

**turn: act coded by**

- `model`: 2,131

## What a reader must know

Helper acts are a model's labels, not hand-coded, and the scheme has no reflection label. A report row is a coach text; answered = the patient replied within 24 hours.

## What it shows

- **Will this person go quiet? (T2)** 26 people, 31% answer under half in weeks 2-4. Week-1 answer rate alone: AUROC 0.486 (0.224 to 0.771). Only 8 people in the smaller class: read the interval, not the number.
- **What does a helper turn do? (T4)** 476 test turns, coded by model. Bag of words trained here: kappa 0.637; trained on the other corpora: 0.236.
- **Answering when asked** (person; answered = 24 hours): 59% (54 to 64%) of 2,131 asks, 26 people. Week 4 is 0.792 of week 1. Week 1 vs weeks 2-4 across people: rho 0.097 (-0.378 to 0.508).
- **What helpers do** (uic; 26 conversations, coded by model): .
- **How reliable each metric is here** (share of between-person differences that is signal; 0.7 to compare groups, 0.9 to act on one person): report rate 0.78 (26 people, first vs second two weeks 0.631); reply latency 0.615 (26 people, first vs second two weeks 0.341); prompt burden 0.707 (26 people, first vs second two weeks 0.542).
- **Do the first two weeks predict the next two?** report rate → report rate: rho 0.631 (0.31 to 0.866), 25 people.

Intervals are 95%, by resampling people. Definitions and all datasets side by side: [TASKS.md](../results/TASKS.md), [CARDS.md](CARDS.md), [CROSS.md](../results/CROSS.md), [VALIDITY.md](../results/VALIDITY.md).
