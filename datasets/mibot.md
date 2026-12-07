# mibot

MIBot: a fully generative motivational-interviewing chatbot for smokers (v6.3A), transcripts and readiness to quit

| | |
|---|---|
| Domain | smoking cessation |
| Design | single-arm pre/post study: one chatbot conversation, surveys before, right after and one week later |
| Size | 106 units (people or conversations), 10,039 events |
| Source | https://github.com/cimhasgithub/MIBOT_ACL2025 |
| License | CC-BY-SA-4.0 (commercial_ok: `True`) |
| Access | open download (GitHub) |
| In this repo | yes: `data/mibot/events.jsonl` |
| Cite | Mahmood Z, Ali S, Zhu J, et al., Rose J. A Fully Generative Motivational Interviewing Counsellor Chatbot for Moving Smokers Towards the Decision to Quit. Findings of ACL 2025, 25008-25043. doi:10.18653/v1/2025.findings-acl.1283 |

## In the standard format

| Kind | Events |
|---|---|
| behavior | 106 |
| measure | 1,166 |
| turn | 8,555 |
| outcome | 212 |

Each unit is observed for a median of 7 days. 212 events have no time (the source gives none). 

**measure: construct**

- `change_importance`: 318
- `self_efficacy`: 318
- `readiness_to_change`: 318
- `nicotine_dependence`: 106
- `perceived_empathy`: 106

**turn: role**

- `helper`: 6,135
- `client`: 2,420

**turn: helper act (shared vocabulary)**

- `other`: 2,219
- `reflection`: 2,104
- `question`: 1,684
- `advice_or_information`: 128

**turn: act coded by**

- `model`: 6,135

**behavior: name, unit, source, window**

- `smoking.quit_attempt, quit attempts, self, week`: 106

**outcome: name**

- `liked_bot`: 106
- `found_helpful`: 106

First row of each kind, as stored:

```json
{"dataset": "mibot", "domain": "smoking cessation", "unit": "mibot:0110514810081a14", "t": 0, "seq": 0, "kind": "measure", "construct": "nicotine_dependence", "instrument": "Heaviness of Smoking Index", "value": 3.0, "range": [0, 6], "when": "intake", "cigarettes_per_day": 15.0}
{"dataset": "mibot", "domain": "smoking cessation", "unit": "mibot:0110514810081a14", "t": 0, "seq": 0, "kind": "turn", "role": "helper", "act": "other", "act_source": "model", "native": "Other", "text": "Hello!", "volley": 3272}
{"dataset": "mibot", "domain": "smoking cessation", "unit": "mibot:0110514810081a14", "t": 0, "seq": 1000001, "kind": "behavior", "behavior": "smoking.quit_attempt", "value": 0.0, "before": 1.0, "unit_of_measure": "quit attempts", "source": "self", "window": "week", "any_attempt": false, "any_before": true}
{"dataset": "mibot", "domain": "smoking cessation", "unit": "mibot:0110514810081a14", "t": null, "seq": 1000000, "kind": "outcome", "name": "liked_bot", "value": 1}
```

## What a reader must know

Prolific smokers (not necessarily wanting to quit). unit = participant (one conversation each). t = 0 is the conversation; turn times are unknown, so every turn has t = 0 and seq = the utterance index in the conversation. Turns are utterances (the paper's thought units), not whole messages; volley = the message they belong to. The helper is the bot, so helper text is LLM-written; client text is real. Acts are AutoMISC labels (GPT-4o reading MISC 2.5 tiers; act_source model), native = R, Q, MICO, MIIN, Other for the bot and C (change talk), S (sustain talk), N (neutral) for the client (client act None, native kept). Crosswalk: MICO (MI-consistent: affirm, support, emphasize autonomy, seek collaboration, advise with permission) cannot be split, so it maps to other, and affirmation cannot be coded; MIIN (mostly advice without permission, some direct/confront) maps to advice_or_information; giving information sits inside Other, so advice_or_information here means advice without permission only. Measures (0-10 readiness rulers): change_importance, self_efficacy (confidence to succeed at stopping), readiness_to_change; rows at t = 0 (before; seq 0), t = 0 (right after; seq 10**6, before = pre) and t = 7 (week later, before = pre). perceived_empathy = CARE sum (10 items, 1-5 each, 10-50) right after; nicotine_dependence = Heaviness of Smoking Index (0-6) at intake, with cigarettes_per_day. Behavior smoking.quit_attempt: one row per person, t = 0, window "week" = the week after the conversation (asked at day 7), value = number of quit attempts (24h+ not smoking), before = the count for the week before the conversation; any_attempt / any_before = the yes/no answers. Outcomes liked_bot and found_helpful were coded by the authors from the free-text feedback. Free-text feedback answers and per-person AutoMISC summary counts are left out (the counts are recomputable from the turns).

## What it shows

- **What does a helper turn do? (T4)** 1,182 test turns, coded by model. Bag of words trained here: kappa 0.725; trained on the other corpora: 0.55.
- **What helpers do** (mibot; 106 conversations, coded by model): .

Intervals are 95%, by resampling people. Definitions and all datasets side by side: [TASKS.md](../results/TASKS.md), [CARDS.md](CARDS.md), [CROSS.md](../results/CROSS.md), [VALIDITY.md](../results/VALIDITY.md).
