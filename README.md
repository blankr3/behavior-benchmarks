# Behavior benchmarks

> **⚠ Under revision (Dec 6, 2026).** Two independent reviews found serious problems in the claims and methods here. Read [GAPS.md](GAPS.md) before citing or acting on any result.

[![60-second summary of the work so far (click for the version with sound)](media/research-summary-60s.gif)](https://github.com/blankr3/behavior-benchmarks/raw/main/media/research-summary-60s.mp4)

*60-second summary, silent loop. Click it for the MP4 with narration.*

Public data on what people meant to do, what they were asked, and what they then did, from 49 studies in 17 domains, in one format with one loader.

It exists to answer one question with evidence instead of opinion: **how well can the gap between intention and behavior be predicted, and what closes it?** It is the data side of Cardinal, a harness for narrowing that gap.

| | |
|---|---|
| Datasets | 49 (20 stored here; 29 fetched and built from their source because of license or size) |
| Domains | 17: physical activity (17 datasets), study (7), counselling (6), mental health (3), smoking (3), alcohol (2), and one each of finance, reading, oral health, giving, digital use, digital wellbeing, procrastination, social contact, coaching, emotional support, mixed experience sampling |
| Size | about 687,000 people or conversations, 9.7 million events |
| With intentions and measured behavior | 16 datasets |
| With prompts or programs delivered (most randomized) | 15 |
| With requests for self-report | 23 |
| With helping conversations | 11 |

Start here:

- **[PAPER.md](PAPER.md)**: the whole case in one paper with five figures: what works, what fades, what the datasets add, what AI coaches have shown so far. PDF: [paper/paper.pdf](paper/paper.pdf).
- **[FOUNDATION.md](FOUNDATION.md)**: what is known to help people act on their goals, from the published literature and from this data, and what that means for building an AI coach.
- **[ENGAGEMENT.md](ENGAGEMENT.md)**: what Duolingo, games and social media do to keep people, which of it has been shown to change real behavior, and how to use it in coaching.
- **[datasets/](datasets/README.md)**: one page per dataset. Source, license, how it fills the format, what it shows.
- **[REVISION.md](REVISION.md)** and **[PROTOCOL.md](PROTOCOL.md)**: the analyses redone after review, and the questions and rules fixed in advance for the next full run.
- **[SYNTHESIS.md](SYNTHESIS.md)**: what holds across datasets, with how far each result can be trusted.
- **[REVIEW.md](REVIEW.md)**: an honest review of this repo. What is solid, what is not, what comes next.

## One format

Every source arrives different: a Fitbit export, a bank statement, a counselling transcript, a university's click log. Each is turned into a list of events of eight kinds:

| Kind | What it is | Main fields |
|---|---|---|
| `intention` | a goal or plan the person holds | behavior, target, horizon (day, week, deadline), who set it, rated strength |
| `opportunity` | a moment the behavior or a prompt could happen | available, planned |
| `prompt` | something delivered to the person, randomized or not | prompted, probability of prompting, content, arm |
| `report` | a request for self-report, and whether an answer came | asked by, answered, latency, value |
| `behavior` | what was done, measured or reported | behavior, value, unit, source (sensor, log, self), window |
| `measure` | a scored scale | construct (self-efficacy, craving, mood...), instrument, value |
| `turn` | a turn in a helping conversation | role, act (question, reflection, advice or information, affirmation, other), text |
| `outcome` | a result for the whole person or conversation | name, value |

Every event also has `dataset`, `domain`, `unit` (the person, or the conversation), `t` (days since that unit's first event) and `seq`.

The same kind of event from three domains, as stored:

```json
{"dataset": "lifesnaps", "domain": "physical activity", "unit": "lifesnaps:1", "t": 1, "kind": "intention", "behavior": "physical_activity.steps", "target": 10000.0, "unit_of_measure": "steps", "horizon": "day", "set_by": "self"}
{"dataset": "college_goals", "domain": "study", "unit": "college_goals:1", "t": 1, "kind": "intention", "behavior": "study.course_grade_points", "target": 4.0, "unit_of_measure": "grade points (4 = A)", "horizon": "deadline", "due_t": 106, "set_by": "self"}
{"dataset": "smoking_lapse_ema", "domain": "smoking cessation", "unit": "smoking_lapse_ema:p1", "t": 1, "kind": "intention", "behavior": "smoking.abstinent", "target": 1, "unit_of_measure": "abstinent (1/0)", "horizon": "day", "set_by": "self"}
```

(Shortened: fields a single dataset adds are left out.)

Because the format is shared, one piece of code works on all of them:

```python
import sys; sys.path.insert(0, 'scripts')
import load

load.names()                              # datasets built on this machine
load.card('lifesnaps')                    # source, citation, license, design, caveats
for e in load.events('lifesnaps', 'intention'): ...
done = load.enactments('lifesnaps')       # each intention joined to the behavior over its horizon
sum(d['enacted'] for d in done) / len(done)   # 0.77: step goals met
```

Change `'lifesnaps'` to `'smoking_lapse_ema'` or `'college_goals'` and nothing else changes. Three things are derived from events and never stored by hand: **enactment** (an intention met by the behavior within its horizon), **lapse** (one not met), **disengagement** (answers stop).

The format is strict at this core and loose beyond it; [REVIEW.md](REVIEW.md) item 6 lists what still varies between datasets.

## What each dataset shows

[datasets/README.md](datasets/README.md) lists all 49 with their design, size, kinds of event and the tasks they take part in. Each page gives the numbers for that dataset: how often intentions are carried out, how often people answer, how reliable each metric is, what a prompt changed.

Side-by-side tables over all datasets:

| Table | Question |
|---|---|
| [TASKS.md](TASKS.md) | T1 will this intention be carried out? T2 will this person go quiet? T3 what does a prompt change? T4 what does a helper's turn do? T5 tomorrow's behavior |
| [T6.md](T6.md) | What works: 81 randomized comparisons in 11 trials |
| [CARDS.md](CARDS.md) | How much of each metric is signal and how much is day-to-day noise |
| [VALIDITY.md](VALIDITY.md) | Do early metrics predict later behavior? What follows a run of misses? |
| [CROSS.md](CROSS.md) | Answering by week, and what helpers do, dataset by dataset |

## What holds across datasets

Each question is answered once per dataset, then pooled. Two numbers matter: the pooled estimate, and where a **new** dataset would be expected to land. Full table and method: [SYNTHESIS.md](SYNTHESIS.md).

| Finding | Pooled (95%) | Datasets (domains) | A new dataset would land |
|---|---|---|---|
| **Holds across domains** | | | |
| How often a person carries out intentions is stable from one fortnight to the next | rho 0.59 (0.43 to 0.71) | 8 (3) | 0.14 to 0.83 |
| **True on average, but the measure has a known flaw** | | | |
| People who answer in the first two weeks keep answering in the next two † | rho 0.71 (0.64 to 0.77) | 14 (7) | 0.43 to 0.86 |
| The week-1 answer rate alone tells who will mostly stop answering in weeks 2-4 † | AUROC 0.91 (0.87 to 0.94) | 10 (6) | 0.77 to 0.97 |
| A person's own past rate tells which intention gets carried out next ‡ | AUROC 0.72 (0.66 to 0.78) | 13 (4) | 0.46 to 0.89 |
| A model trained only on other datasets does nearly as well ‡ | AUROC 0.67 (0.58 to 0.75) | 14 (5) | 0.34 to 0.89 |
| People who answer more also carry out more † | rho 0.24 (0.07 to 0.39) | 7 (2) | -0.12 to 0.55 |
| **Not supported yet** | | | |
| Rated intention strength tells which intention gets carried out | AUROC 0.60 (0.43 to 0.74) | 2 (2) | too few to say |
| Return after a miss adds something beyond the plain enactment rate | partial rho 0.08 (-0.01 to 0.18) | 8 (3) | -0.02 to 0.18 |

† People who dropped out count as answering nothing later, which inflates these. ‡ "Intention" here mixes self-set goals, deadlines set by others and books shelved to read. Corrected versions, on the 27 datasets that could be rebuilt: [REVISION.md](REVISION.md). With dropouts removed, the early-to-later answer-rate link falls from 0.81 to 0.64 in the one dataset with real dropout, and holds in two without.

On what changes behavior: of 84 randomized comparisons in 12 trials, 23 survive a correction for how many were tested, and 19 of those are arms of one gym megastudy that share a control group. Without that trial, 4 of 31 survive: evening notifications in an alcohol app (two versions; app opened in the next hour), a team-of-three gym incentive (while paid; gone afterwards), and an evening planning prompt in a vocabulary app. All moves on one chart: [paper/fig6_moves.png](paper/fig6_moves.png). Detail: [T6.md](T6.md).

In plain words: **follow-through differs stably between people; engagement does too, by less than first reported once dropout is removed. Which day a given person will slip, and whether stated intention strength predicts action, this data cannot yet say.**

## What this cannot say yet

- "Intention" currently covers self-set daily goals, course deadlines and books shelved to read. Results for self-set goals alone are not yet separated.
- Scores are across people. Scores within a person, which an application needs, are not yet reported.
- No dataset is held back as an untouched test set.
- 29 datasets must be fetched to rebuild; some sources state no license. Check [the dataset's page](datasets/README.md) before using it for anything but research.

More in [REVIEW.md](REVIEW.md), with the plan.

## Rebuild

```bash
python3 -I scripts/build.py --all       # fetch + build every adapter -> data/<name>/events.jsonl, datasets.json
./scripts/fetch.sh && python3 -I scripts/standardize.py && python3 -I scripts/common.py   # the five oldest datasets (see REVIEW.md, item 7)
python3 -I scripts/derive.py            # -> splits.json
uv run --with numpy --with scikit-learn python -I scripts/tasks.py   # -> TASKS.md, tasks.json
python3 -I scripts/cards.py             # -> CARDS.md, cards.json
uv run --with numpy python -I scripts/t6.py   # -> T6.md, t6.json
python3 -I scripts/validity.py          # -> VALIDITY.md, validity.json
python3 -I scripts/cross.py             # -> CROSS.md, cross.json, cross.svg
python3 -I scripts/profiles.py          # -> catalog.json, datasets/*.md
python3 -I scripts/revision.py          # -> REVISION.md, revision.json (dropout and intention analyses, corrected)
python3 -I scripts/synthesis.py         # -> SYNTHESIS.md, synthesis.json
python3 -I scripts/figures.py && node scripts/figures_png.js   # -> paper/fig*.svg, .png (PNG step needs Playwright)
node scripts/paper_pdf.js               # -> paper/paper.pdf (needs pandoc and Playwright)
python3 -I -m unittest discover tests   # format of every row; pooling; a page per dataset
```

Standard library only, except `tasks.py` and `t6.py` (numpy, scikit-learn). Run Python with `-I` on downloaded data, so files in the data folders cannot shadow modules. One dataset: `python3 -I scripts/build.py <name>`.

## Add a dataset

One file, `scripts/adapters/<name>.py`: the card (source, citation, license, design, caveats), any new vocabulary, `fetch()` and `build()`. Contract: [scripts/adapters/README.md](scripts/adapters/README.md). The build checks every row against the format; the tables, the dataset page and the synthesis pick it up when rerun.

## Credit and licenses

Cite the original papers: each [dataset page](datasets/README.md) has the citation and the license. Data is stored here only where the source license allows redistribution, reformatted and with no values changed; everything else is fetched from its source and keeps its own terms. This repo's code: MIT. Why it is built this way: [DESIGN.md](DESIGN.md).
