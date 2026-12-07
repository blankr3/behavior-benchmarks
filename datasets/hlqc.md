# hlqc

HLQC: high- and low-quality MI counselling demonstrations, utterance-level, 10 sessions hand-coded (MISC 2.5)

| | |
|---|---|
| Domain | counselling |
| Design | observational corpus (transcribed demonstration videos, labelled high or low quality) |
| Size | 257 units (people or conversations), 30,867 events |
| Source | https://github.com/cimhasgithub/AutoMISC |
| License | none stated (commercial_ok: `unknown`) |
| Access | open download (GitHub) |
| In this repo | no (license or size): `python3 -I scripts/build.py hlqc` fetches and builds it |
| Cite | Perez-Rosas V, Wu X, Resnicow K, Mihalcea R. What Makes a Good Counselor? Learning to Distinguish between High-quality and Low-quality Counseling Conversations. ACL 2019. Utterance split and hand codes: Ali S et al., AutoMISC (github.com/cimhasgithub/AutoMISC), 2025. |

## In the standard format

| Kind | Events |
|---|---|
| turn | 30,610 |
| outcome | 257 |

Each unit is observed for a median of None days. 30,867 events have no time (the source gives none). 

**turn: role**

- `helper`: 15,898
- `client`: 14,712

**turn: helper act (shared vocabulary)**

- `other`: 348
- `reflection`: 214
- `question`: 208
- `advice_or_information`: 184
- `affirmation`: 32

**turn: act coded by**

- `experts`: 986

**outcome: name**

- `mi_quality_high`: 257

## What a reader must know

257 transcribed MI demonstration sessions from YouTube/Vimeo (154 high, 103 low quality; many are role-plays by actors or trainees). unit = session (conv_id); people unknown; t = None, seq = utterance index in the session. Utterances come from AutoMISC's HLQC_parsed.csv (volleys split into thought units by an LLM parser); volley = the message index. Acts exist only for the 10 sessions AutoMISC hand-coded as ground truth (HLQC_balanced_manual.csv, ~1,040 counsellor utterances, joined on session + utterance index; 1,923 of 1,925 texts match) -- act_source experts = the AutoMISC authors' manual MISC 2.5 coding; who coded and their training are not documented in the repo, so treat it as researcher coding. native = tier-2 code (t2_label_GT), tier-1 in native_tier1. All other utterances have act None, as do 40 counsellor utterances that carry a client code (N, R+, ...) in the hand coding (speaker likely mis-attributed in the source). Crosswalk: SR/CR reflection; OQ/CQ question; GI, advise with/without permission, direct, warn, raise concern advice_or_information; affirm, support affirmation; emphasize control, confront, reframe, facilitate, filler, structure other. Outcome mi_quality_high = 1 for the high-quality set (the label HLQC was built for), as in annomi. AnnoMI was built from similar public demonstration videos, so some sessions may appear in both; do not treat the two as independent test sets.

## What it shows

- **What helpers do** (hlqc; 10 conversations, coded by experts): .

Intervals are 95%, by resampling people. Definitions and all datasets side by side: [TASKS.md](../results/TASKS.md), [CARDS.md](CARDS.md), [CROSS.md](../results/CROSS.md), [VALIDITY.md](../results/VALIDITY.md).
