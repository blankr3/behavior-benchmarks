# mi_welivita

MI dataset from peer support forums (Welivita & Pu 2022): listener sentences coded with MITI-based labels

| | |
|---|---|
| Domain | counselling |
| Design | observational corpus (online forum dialogues), sentence-level annotation |
| Size | 2,000 units (people or conversations), 20,462 events |
| Source | https://github.com/anuradha1992/Motivational-Interviewing-Dataset |
| License | CC-BY-NC-SA-3.0 (commercial_ok: `False`) |
| Access | open download (GitHub) |
| In this repo | no (license or size): `python3 -I scripts/build.py mi_welivita` fetches and builds it |
| Cite | Welivita A, Pu P. Curating a Large-Scale Motivational Interviewing Dataset Using Peer Support Forums. COLING 2022, 3315-3330. |

## In the standard format

| Kind | Events |
|---|---|
| turn | 20,462 |

Each unit is observed for a median of None days. 20,462 events have no time (the source gives none). 

**turn: role**

- `helper`: 17,261
- `client`: 3,201

**turn: helper act (shared vocabulary)**

- `advice_or_information`: 8,636
- `other`: 2,766
- `affirmation`: 2,178
- `reflection`: 1,850
- `question`: 1,381

**turn: act coded by**

- `experts`: 16,811

## What a reader must know

2,000 dialogues: 1,000 from CounselChat (a client question and a licensed therapist's answer; the same source as the counsel_chat dataset here, so the two overlap) and 1,000 from Reddit mental-health subreddits (peer listeners, 2-6 turns). unit = dialogue; people unknown; t = None; seq = sentence index in the dialogue, turn = the dialogue turn the sentence belongs to, forum = counsel_chat or reddit (with the subreddit). Listener (helper) turns are split into sentences, each coded with one of 15 MITI-derived labels; seeker (client) turns are whole and uncoded. Coders: trained counsellors recruited on UpWork (act_source experts), two per sentence (ann1, ann2 kept), disagreements sent to one judge and then a second; native = the final agreed label. Fleiss kappa 0.34 after the first stage, 0.53 after the judges (paper). 450 sentences never reached agreement: act None, native None. Crosswalk: open/closed question; simple/complex reflection; give information, advise with/without permission, direct, warn -> advice_or_information; affirm, support -> affirmation; emphasize autonomy, confront, self-disclose, other -> other. Peer listeners on Reddit are not trained helpers, so act shares differ by forum.

## What it shows

- **What does a helper turn do? (T4)** 3,315 test turns, coded by experts. Bag of words trained here: kappa 0.526; trained on the other corpora: 0.268.
- **What helpers do** (mi_welivita; 2,000 conversations, coded by experts): .

Intervals are 95%, by resampling people. Definitions and all datasets side by side: [TASKS.md](../results/TASKS.md), [CARDS.md](CARDS.md), [CROSS.md](../results/CROSS.md), [VALIDITY.md](../results/VALIDITY.md).
