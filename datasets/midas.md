# midas

MIDAS: Spanish motivational-interviewing sessions with question and reflection annotations

| | |
|---|---|
| Domain | counselling |
| Design | observational corpus (transcribed counselling videos), span-level annotation |
| Size | 74 units (people or conversations), 2,974 events |
| Source | https://github.com/MichiganNLP/MIDAS |
| License | none stated (commercial_ok: `unknown`) |
| Access | open download (GitHub) |
| In this repo | no (license or size): `python3 -I scripts/build.py midas` fetches and builds it |
| Cite | Gunal A, Yi B, Piette J, Mihalcea R, Perez-Rosas V. Examining Spanish Counseling with MIDAS: a Motivational Interviewing Dataset in Spanish. NAACL 2025 (arXiv:2502.08458). |

## In the standard format

| Kind | Events |
|---|---|
| turn | 2,974 |

Each unit is observed for a median of None days. 2,974 events have no time (the source gives none). 

**turn: role**

- `helper`: 1,506
- `client`: 1,468

**turn: helper act (shared vocabulary)**

- `question`: 722
- `other`: 448
- `reflection`: 336

**turn: act coded by**

- `experts`: 1,506

## What a reader must know

74 sessions transcribed from Spanish-language educational counselling videos on YouTube (unit = video id; some videos are no longer public). t = None; seq = turn_number. Only two MITI codes were annotated, as character spans inside a turn: question and reflection ("expert annotations" per the paper; act_source experts). Turns are whole speaker turns, so a counsellor turn gets act = the code covering most characters of its spans (native = the codes present joined with +, e.g. question+reflection for 145 turns; spans kept in spans), and counsellor turns with no span get native none -> other. Because only Q and R were coded, advice_or_information and affirmation cannot be coded: they sit in other. text = the English Google-Translate translation shipped with the data (spans index the Spanish text_es, not the translation). 44 turns with speaker "unclear" are left out; 2 patient turns with a question span keep act None (client).

## What it shows

- **What does a helper turn do? (T4)** 269 test turns, coded by experts. Bag of words trained here: kappa 0.361; trained on the other corpora: 0.301.
- **What helpers do** (midas; 74 conversations, coded by experts): .

Intervals are 95%, by resampling people. Definitions and all datasets side by side: [TASKS.md](../results/TASKS.md), [CARDS.md](CARDS.md), [CROSS.md](../results/CROSS.md), [VALIDITY.md](../results/VALIDITY.md).
