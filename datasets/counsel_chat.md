# counsel_chat

CounselChat: therapist answers to posted questions, with upvotes

| | |
|---|---|
| Domain | counselling |
| Design | observational corpus (scraped Q&A forum) |
| Size | 940 units (people or conversations), 6,490 events |
| Source | https://huggingface.co/datasets/nbertagnolli/counsel-chat |
| License | MIT (scraper's; text owned by site users) (commercial_ok: `unknown`) |
| Access | open download (Hugging Face, no login) |
| In this repo | no (license or size): `python3 -I scripts/build.py counsel_chat` fetches and builds it |
| Cite | Bertagnolli N. Counsel Chat: Bootstrapping High-Quality Therapy Data. Towards Data Science (2020); github.com/nbertagnolli/counsel-chat. |

## In the standard format

| Kind | Events |
|---|---|
| turn | 3,715 |
| outcome | 2,775 |

Each unit is observed for a median of None days. 6,490 events have no time (the source gives none). 

**turn: role**

- `helper`: 2,775
- `client`: 940

**outcome: name**

- `upvotes`: 2,775

## What a reader must know

2,775 answers to 940 questions by 437 therapists (scrape of counselchat.com dated 2022-04-01). unit = question (so every answer to one question lands in the same split); t = None. seq 0 = the client turn (question title + text); seq 1..k = each therapist answer as a helper turn, in file order, with topic, therapist (profile URL slug), upvotes and views on the row. No act labels: act, act_source and native are None (the scheme codes nothing; mi_welivita has MITI labels for sentences of 1,000 of these answers, matchable by text). Outcome rows: name upvotes, value = upvotes of answer seq (answer), with views; most answers have 0 upvotes (1,939 of 2,775) and views accumulate with age, so upvotes are a weak, exposure-dependent quality signal. The MIT license is the scraper's; the text was written by counselchat.com users and therapists, so redistribute is False here: the build fetches it.

## What it shows

Nothing yet: this dataset is in the format but in none of the tasks or tables.

Intervals are 95%, by resampling people. Definitions and all datasets side by side: [TASKS.md](../results/TASKS.md), [CARDS.md](CARDS.md), [CROSS.md](../results/CROSS.md), [VALIDITY.md](../results/VALIDITY.md).
