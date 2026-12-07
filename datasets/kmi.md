# kmi

KMI: synthetic Korean motivational-interviewing dialogues with MI labels (English translations included)

| | |
|---|---|
| Domain | counselling |
| Design | synthetic corpus (LLM-generated sessions guided by expert-informed MI behavior prediction) |
| Size | 1,000 units (people or conversations), 18,116 events |
| Source | https://github.com/hjkim811/KMI |
| License | CC-BY-4.0 (commercial_ok: `True`) |
| Access | open download (GitHub) |
| In this repo | yes: `data/kmi/events.jsonl` |
| Cite | Kim H, Lee S, Cho Y, Ryu E, Jo Y, Seong S, Cho S. KMI: A Dataset of Korean Motivational Interviewing Dialogues for Psychotherapy. NAACL 2025, 10803-10828. |

## In the standard format

| Kind | Events |
|---|---|
| turn | 18,116 |

Each unit is observed for a median of None days. 18,116 events have no time (the source gives none). 

**turn: role**

- `helper`: 9,558
- `client`: 8,558

**turn: helper act (shared vocabulary)**

- `reflection`: 4,324
- `question`: 3,414
- `affirmation`: 914
- `other`: 776
- `advice_or_information`: 130

**turn: act coded by**

- `synthetic`: 9,558

First row of each kind, as stored:

```json
{"dataset": "kmi", "domain": "counselling", "unit": "kmi:1", "t": null, "seq": 0, "kind": "turn", "role": "helper", "act": "question", "act_source": "synthetic", "native": "Open Question", "text": "Hi, what thoughts or feelings have you been having recently that keep coming up for you?", "text_ko": "안녕하세요, 최근에 어떤 생각이나 감정이 반복되었나요?", "category": "Mental Health"}
```

## What a reader must know

Entirely synthetic: both the therapist and the client are LLM-generated, and the therapist label is the MI behavior the generator was told to produce (act_source synthetic), not a coding of real speech. Useful as extra training data or a stress test, never as a measure of real helpers. unit = dialogue (id), t = None, seq = utterance index. text = the English translation shipped with the data (so bag-of-words models can be shared across datasets); text_ko = the Korean original, which is the primary language. category = one of 7 topics (mental health, relationships, career, ...). Crosswalk: simple/complex reflection; open/closed question; affirm -> affirmation; give information, advise -> advice_or_information; General (greetings, structuring, everything else) -> other.

## What it shows

- **What does a helper turn do? (T4)** 1,984 test turns, coded by synthetic. Bag of words trained here: kappa 0.767; trained on the other corpora: 0.528.
- **What helpers do** (kmi; 1,000 conversations, coded by synthetic): .

Intervals are 95%, by resampling people. Definitions and all datasets side by side: [TASKS.md](../results/TASKS.md), [CARDS.md](CARDS.md), [CROSS.md](../results/CROSS.md), [VALIDITY.md](../results/VALIDITY.md).
