# goodreads_toread

Goodreads book shelves, poetry subset (UCSD Book Graph): shelved-to-read vs read

| | |
|---|---|
| Domain | reading |
| Design | observational (public book-shelf records, crawled late 2017) |
| Size | 113,064 units (people or conversations), 861,538 events |
| Source | https://mengtingwan.github.io/data/goodreads |
| License | academic use only (UCSD Book Graph terms) (commercial_ok: `False`) |
| Access | open download (UCSD McAuley lab) |
| In this repo | no (license or size): `python3 -I scripts/build.py goodreads_toread` fetches and builds it |
| Cite | Wan M, McAuley J. Item recommendation on monotonic behavior chains. RecSys 2018. Wan M, Misra R, Nakashole N, McAuley J. Fine-grained spoiler detection from large-scale review corpora. ACL 2019. |

## In the standard format

| Kind | Events |
|---|---|
| intention | 538,193 |
| behavior | 323,345 |

Each unit is observed for a median of 44.5 days. Intentions with a rated strength: 0%.

**intention: behavior, horizon, set by**

- `reading.book_finished, deadline, self`: 538,193

**behavior: name, unit, source, window**

- `reading.book_finished, book, log, event`: 181,177
- `reading.book_started, book, log, event`: 142,168

## What a reader must know

Public Goodreads shelves crawled in late 2017; this is the poetry genre subset (2.73M user-book interactions of 378k users), so each person's rows cover only their poetry books. Users are hash-sampled (sha1 of user_id, 45%) to keep the file under 300 MB; users with no dated intention or behavior have no rows. unit = user; t = days since the user's first dated event in the subset (fractional, UTC). Intention: a book added to a shelf (date_added) that was not yet read then: either never marked read (is_read false; the release does not name the shelf, so "to-read" also includes "currently-reading" and custom shelves) or first started/read more than 1 day after it was added. Books added already read (read or started on or before the add day) and books marked read without any date are not intentions. behavior reading.book_finished, target 1, set_by self, link = book_id. The intention is open-ended on Goodreads; derive.enactments() does not yet handle horizon "open", so it is written as horizon "deadline" with due_t = t + 365 (enacted = marked read within a year of shelving). Intentions whose year runs past the crawl (added after the last date in the file minus 365 days) are dropped so a missing read means not read, not not-yet-seen. Behaviors: reading.book_finished at read_at (value 1, link = book_id, rating 1-5 or None) and reading.book_started at started_at (no link, book_id field, so a start does not count as enactment). Dates before 2006 or after the crawl are treated as missing. read_at is user-entered and often a guess or back-filled, so the timing of a read is noisy; "read within a year" will understate reading by people who never mark books read.

## What it shows

- **Will an intention be carried out? (T1)** 538,193 intentions of 93,191 people, 6% carried out. AUROC: the person's own past rate 0.748 (0.743 to 0.755); best model here (gradient boosting) 0.8; a model trained only on the other datasets 0.696 (0.687 to 0.703).
- **How reliable each metric is here** (share of between-person differences that is signal; 0.7 to compare groups, 0.9 to act on one person): enactment rate 0.665 (8,721 people, first vs second two weeks 0.429); lapse recovery 0.776 (13,745 people, first vs second two weeks 0.292).
- **Do the first two weeks predict the next two?** enactment rate → enactment rate: rho 0.469 (0.368 to 0.564), 454 people; return after a miss → enactment rate: rho 0.296 (0.146 to 0.44), 390 people.

Intervals are 95%, by resampling people. Definitions and all datasets side by side: [TASKS.md](../results/TASKS.md), [CARDS.md](CARDS.md), [CROSS.md](../results/CROSS.md), [VALIDITY.md](../results/VALIDITY.md).
