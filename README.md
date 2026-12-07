# Behavior benchmarks

> **Status (v2.0, Dec 2026 — Track A):** Schema v2 (11 event kinds, abstinence targets, exact timestamps, `commercial_ok` license flags), installable Python package & `bb` CLI (`pyproject.toml`), all 49 datasets unified under `scripts/adapters/`, and Track A protocol + locked v2.1 prospective holdout manifest ([PROTOCOL.md](docs/PROTOCOL.md), [benchmark_protocol.json](benchmark_protocol.json), [CANDIDATE_DATASETS.md](docs/CANDIDATE_DATASETS.md)). Literature notes in `literature/` are parked as WIP. Live interactive visuals on GitHub Pages: **[Why streaks break](https://blankr3.github.io/behavior-benchmarks/visuals/streaks/)** · **[Behavioral persistence map](https://blankr3.github.io/behavior-benchmarks/visuals/physics/)** · **[Findings board](https://blankr3.github.io/behavior-benchmarks/visuals/findings/)**.

[![60-second summary of the work so far (click for the version with sound)](visuals/video/research-summary-60s.gif)](https://github.com/blankr3/behavior-benchmarks/raw/main/visuals/video/research-summary-60s.mp4)

*60-second summary, silent loop. Click it for the MP4 with narration.*

Public data on what people meant to do, what they were asked, and what they then did, from 51 studies in 18 domains, in one format with one loader.

It exists to answer one question with evidence instead of opinion: **how well can the gap between intention and behavior be predicted, and what closes it?**

| | |
|---|---|
| Datasets | 51 (all built via `scripts/adapters/`; `bb list --commercial-only` filters to unambiguous commercial-use licenses) |
| Domains | 18: physical activity (17 datasets), study (7), counselling (6), mental health (3), smoking (3), alcohol (3), workplace (1 — Illinois Workplace Wellness QJE RCT), and one each of finance, reading, oral health, giving, digital use, digital wellbeing, procrastination, social contact, coaching, emotional support, mixed experience sampling |
| Size | about 687,000 people or conversations, 9.7 million events |
| With intentions and measured behavior | 16 datasets |
| With prompts or programs delivered (most randomized) | 15 |
| With requests for self-report | 23 |
| With helping conversations | 11 |

**Start here: [FINDINGS.md](FINDINGS.md)**, every finding on one page (our data, the physics line, and the CBT, ACT, DBT and AI literature), each marked by how far it can be trusted. It is built from [`findings.json`](findings.json); add a record there to add a finding.

[![The findings board](visuals/findings/board.png)](https://blankr3.github.io/behavior-benchmarks/visuals/findings/)

**Live pages:** [findings board](https://blankr3.github.io/behavior-benchmarks/visuals/findings/) · [why streaks break, an interactive model](https://blankr3.github.io/behavior-benchmarks/visuals/streaks/) · [behavioral phase diagram &amp; susceptibility](https://blankr3.github.io/behavior-benchmarks/visuals/physics/) · [all visuals](https://blankr3.github.io/behavior-benchmarks/visuals/)

## Where things are

| Folder | What is in it | Start with |
|---|---|---|
| [`datasets/`](datasets/README.md) | One page per dataset: source, license, how it fills the format, what it shows | [datasets/README.md](datasets/README.md) |
| [`results/`](results/README.md) | What the datasets say, pooled across studies, with how far each result can be trusted | [SYNTHESIS.md](results/SYNTHESIS.md), [REVISION.md](results/REVISION.md) |
| [`visuals/`](visuals/README.md) | Live on GitHub Pages: findings board, interactive streaks model, behavioral phase diagram &amp; susceptibility, 60-second video | [visuals/README.md](visuals/README.md) |
| [`literature/`](literature/README.md) | **WIP (living evidence companion):** working notes on behavior-change techniques, retention, therapy traditions, AI delivery | [literature/README.md](literature/README.md) |
| [`paper/`](paper/PAPER.md) | The working paper (Track A benchmark + empirical dynamics) | [PAPER.md](paper/PAPER.md), [paper.pdf](paper/paper.pdf) |
| [`exploratory/`](exploratory/README.md) | Analyses that were not planned in advance and are not graded | [PHYSICS.md](exploratory/PHYSICS.md) |
| [`docs/`](docs/README.md) | Format design, Track A protocol, candidate dataset roadmap, reviews and known gaps | [GAPS.md](docs/GAPS.md), [PROTOCOL.md](docs/PROTOCOL.md), [CANDIDATE_DATASETS.md](docs/CANDIDATE_DATASETS.md) |
| `behavior_benchmarks/`, `scripts/`, `tests/` | Installable zero-dependency Schema v2 package + `bb` CLI, all 49 dataset adapters, analyses, unit tests | [scripts/adapters/README.md](scripts/adapters/README.md) |
| `data/`, `raw/` | Built events and downloaded sources. Mostly not stored here: see Rebuild | |

At the top level: `catalog.json` (every dataset's card), `datasets.json` (what is built on this machine), `splits.json` (train, validation and test people).

## One format (Schema v2)

Every source arrives different: a Fitbit export, a bank statement, a counselling transcript, a university's click log. Each is turned into a list of events across 11 kinds (8 core v1 kinds used across all 49 studies, plus 3 Schema v2 kinds for baseline traits, explicit social graphs, and censoring/wear intervals):

| Kind | What it is | Main fields |
|---|---|---|
| `intention` | a goal or plan the person holds | behavior, target, optional `op` (`>=`, `<=`, `==` for abstinence), horizon, who set it, rated strength |
| `opportunity` | a moment the behavior or a prompt could happen | available, planned |
| `prompt` | something delivered to the person, randomized or not | prompted, probability of prompting (`[0, 1]`), content, arm |
| `report` | a request for self-report, and whether an answer came | asked by, answered, latency, value |
| `behavior` | what was done, measured or reported | behavior, value, unit, source (sensor, log, self), window |
| `measure` | a scored scale | construct (self-efficacy, craving, mood...), instrument, value |
| `turn` | a turn in a helping conversation | role, act (question, reflection, advice or information, affirmation, other), text |
| `outcome` | a result for the whole person or conversation | name, value |
| `person` *(v2)* | static baseline demographics / traits | traits (dict), optional cohort / arm |
| `edge` *(v2)* | explicit peer, buddy, or group tie | target_unit or group_id, relation, optional weight |
| `observation` *(v2)* | explicit active, wear, pause, or censoring window | status (`active`, `censored`, `paused`, `wear`), optional start_t / end_t |

Every event also has `dataset`, `domain`, `unit` (the person, or the conversation), `t` (days since that unit's first event) and `seq`.

The same kind of event from three domains, as stored:

```json
{"dataset": "lifesnaps", "domain": "physical activity", "unit": "lifesnaps:1", "t": 1, "kind": "intention", "behavior": "physical_activity.steps", "target": 10000.0, "unit_of_measure": "steps", "horizon": "day", "set_by": "self"}
{"dataset": "college_goals", "domain": "study", "unit": "college_goals:1", "t": 1, "kind": "intention", "behavior": "study.course_grade_points", "target": 4.0, "unit_of_measure": "grade points (4 = A)", "horizon": "deadline", "due_t": 106, "set_by": "self"}
{"dataset": "smoking_lapse_ema", "domain": "smoking cessation", "unit": "smoking_lapse_ema:p1", "t": 1, "kind": "intention", "behavior": "smoking.abstinent", "target": 1, "unit_of_measure": "abstinent (1/0)", "horizon": "day", "set_by": "self"}
```

(Shortened: fields a single dataset adds are left out.)

Because the format is shared, one piece of code works on all of them:

```bash
pip install -e .                          # stdlib-only core + `bb` CLI (no heavy deps required)
bb list --commercial-only                 # filter to unambiguous commercial-use licenses
bb validate lifesnaps --strict            # validate every row against Schema v2
bb fingerprint path/to/my_study.jsonl     # plug in any external study in 60 seconds
```

```python
import behavior_benchmarks as bb

bb.names(commercial_only=True)            # built datasets cleared for commercial use
bb.card('lifesnaps')                      # source, citation, license, commercial_ok, design
for e in bb.events('lifesnaps', 'intention'): ...
done = bb.enactments(list(bb.events('lifesnaps', ('intention', 'behavior'))))
sum(d['enacted'] for d in done) / len(done)   # 0.77: step goals met
```

*(Backward-compatible `scripts/load.py` and `python3 -I scripts/...` continue to work without installing.)*

Change `'lifesnaps'` to `'smoking_lapse_ema'` or `'college_goals'` and nothing else changes. Three things are derived from events and never stored by hand: **enactment** (an intention met by the behavior within its horizon), **lapse** (one not met), **disengagement** (answers stop).

The format is strict at this core and loose beyond it; [REVIEW.md](docs/REVIEW.md) item 6 lists what still varies between datasets.

## What each dataset shows

[datasets/README.md](datasets/README.md) lists all 49 with their design, size, kinds of event and the tasks they take part in. Each page gives the numbers for that dataset: how often intentions are carried out, how often people answer, how reliable each metric is, what a prompt changed.

Side-by-side tables over all datasets:

| Table | Question |
|---|---|
| [TASKS.md](results/TASKS.md) | T1 will this intention be carried out? T2 will this person go quiet? T3 what does a prompt change? T4 what does a helper's turn do? T5 tomorrow's behavior |
| [T6.md](results/T6.md) | What works: 81 randomized comparisons in 11 trials |
| [CARDS.md](datasets/CARDS.md) | How much of each metric is signal and how much is day-to-day noise |
| [VALIDITY.md](results/VALIDITY.md) | Do early metrics predict later behavior? What follows a run of misses? |
| [CROSS.md](results/CROSS.md) | Answering by week, and what helpers do, dataset by dataset |

## What holds across datasets

Each question is answered once per dataset, then pooled. Two numbers matter: the pooled estimate, and where a **new** dataset would be expected to land. Full table and method: [SYNTHESIS.md](results/SYNTHESIS.md).

| Finding | Pooled (95%) | Datasets (domains) | A new dataset would land |
|---|---|---|---|
| **Holds across domains (corrected measures)** | | | |
| Among people who stayed, those who answer more early answer more later | rho 0.61 (0.55 to 0.67) | 13 (7) | 0.45 to 0.74 |
| Among people who stayed, the week-1 answer rate tells who answers under half in weeks 2-4 | AUROC 0.86 (0.81 to 0.90) | 5 (4) | 0.80 to 0.91 |
| A person's past rate on self-set intentions tells whether the next one is carried out | AUROC 0.76 (0.66 to 0.83) | 8 (3) | 0.52 to 0.90 |
| **True on average; a new dataset could show nothing** | | | |
| Among people who stayed, follow-through early goes with follow-through later | rho 0.59 (0.41 to 0.73) | 7 (3) | 0.07 to 0.86 |
| The week-1 answer rate tells who is gone by day 28 | AUROC 0.85 (0.72 to 0.92) | 4 (4) | 0.49 to 0.97 |
| **Not supported** | | | |
| Within one person, the past rate tells which day they follow through | AUROC 0.42 (0.35 to 0.49) | 6 (2) | no signal |
| Rated intention strength tells which intention gets carried out | AUROC 0.60 (0.43 to 0.74) | 2 (2) | too few to say |
| Return after a miss adds something beyond the plain enactment rate | partial rho 0.08 (-0.01 to 0.18) | 8 (3) | -0.02 to 0.18 |

These use the corrected measures (dropouts removed; self-set intentions only) on the 48 of 49 datasets that could be rebuilt: [REVISION.md](results/REVISION.md). The first version's numbers, which counted dropouts as silent and mixed kinds of intention, are kept and marked in [SYNTHESIS.md](results/SYNTHESIS.md); dropout had inflated the answer-rate correlation from 0.62 to 0.71.

On what changes behavior: of 84 randomized comparisons in 12 trials, 18 survive a correction for how many were tested. 15 are arms of one gym megastudy that share a control group (the original authors' coefficients; our re-analysis did not reproduce them). The other 3: evening notifications in an alcohol app (two wordings; app opened in the next hour) and a team-of-three gym incentive (while paid; gone afterwards). All moves on one chart: [paper/fig6_moves.png](paper/fig6_moves.png). Detail: [T6.md](results/T6.md).

In plain words: **engagement and follow-through are stable differences between people, also once dropout is removed. Which day a given person will slip, and whether stated intention strength predicts action, this data cannot say.**

## Plug in your own study (60 seconds)

Because the normalization layer uses one 8-kind JSONL event format (`scripts/schema.py`), any external EMA, coaching, or habit dataset can be validated and fingerprinted against the public reference pool with zero extra dependencies:

```bash
python3 -I scripts/fingerprint.py lifesnaps                 # run on any built dataset
python3 -I scripts/fingerprint.py path/to/my_study.jsonl    # run on your own study
python3 -I examples/plug_in_study.py                        # 30-line example: convert & fingerprint
```

It validates every row, computes active-window stability (dropouts removed), self-set intention enactment (between-person *who* vs. within-person *which day*), spin-chain coupling (`J`, `λ`, correlation length `ξ`, between-person field share), and Weibull survival shape `k`, then reports where your study sits relative to the public benchmarks.

## What this cannot say yet

- Confirmatory pooling across all 49 datasets under the fixed rules in [PROTOCOL.md](docs/PROTOCOL.md) is still pending (48 of 49 are rebuilt in [REVISION.md](results/REVISION.md); `StudentLife` was unreachable on the review machine).
- No dataset is held back yet as an untouched test set, and `tasks.py` has not yet been migrated onto `splits.json` uniformly across all tasks.
- The statistical-physics analyses ([PHYSICS.md](exploratory/PHYSICS.md), [SUSCEPTIBILITY.md](exploratory/SUSCEPTIBILITY.md), [PREDICTIONS.md](exploratory/PREDICTIONS.md)) are exploratory and not preregistered.
- 29 datasets must be fetched to rebuild; some sources carry non-commercial or unstated licenses. Check [the dataset's page](datasets/README.md) before any non-research use.

More in [REVIEW.md](docs/REVIEW.md), with the plan.

## Rebuild

```bash
python3 -I scripts/build.py --all       # fetch + build every adapter -> data/<name>/events.jsonl, datasets.json
./scripts/fetch.sh && python3 -I scripts/standardize.py && python3 -I scripts/common.py   # the five oldest datasets (see REVIEW.md, item 7)
python3 -I scripts/derive.py            # -> splits.json
uv run --with numpy --with scikit-learn python -I scripts/tasks.py   # -> results/TASKS.md
python3 -I scripts/cards.py             # -> datasets/CARDS.md
uv run --with numpy python -I scripts/t6.py   # -> results/T6.md
python3 -I scripts/validity.py          # -> results/VALIDITY.md
python3 -I scripts/cross.py             # -> results/CROSS.md
python3 -I scripts/profiles.py          # -> catalog.json, datasets/*.md
uv run --with numpy python -I scripts/stepup_replication.py   # -> results/stepup_replication.json (authors' megastudy coefficients and ours), before t6.py
python3 -I scripts/revision.py          # -> results/REVISION.md (dropout and intention analyses, corrected)
python3 -I scripts/physics.py           # -> exploratory/PHYSICS.md (exploratory: answer sequences as spin chains)
uv run --with numpy python -I scripts/susceptibility.py   # -> exploratory/SUSCEPTIBILITY.md (exploratory: prompt effect by usual rate)
uv run --with numpy python -I scripts/predictions.py      # -> exploratory/PREDICTIONS.md (exploratory: five follow-up tests)
python3 -I scripts/phase_diagram.py     # -> visuals/physics/phase_diagram.svg, susceptibility.svg
python3 -I scripts/fingerprint.py lifesnaps   # validate + fingerprint any dataset or external JSONL
python3 -I scripts/synthesis.py         # -> results/SYNTHESIS.md
python3 -I scripts/figures.py && node scripts/figures_png.js   # -> paper/fig*.svg, .png (PNG step needs Playwright)
node scripts/paper_pdf.js               # -> paper/paper.pdf (needs pandoc and Playwright)
python3 -I -m unittest discover tests   # format of every row; pooling; a page per dataset
```

Standard library only, except `tasks.py` and `t6.py` (numpy, scikit-learn). Run Python with `-I` on downloaded data, so files in the data folders cannot shadow modules. One dataset: `python3 -I scripts/build.py <name>`.

## Add a dataset

One file, `scripts/adapters/<name>.py`: the card (source, citation, license, design, caveats), any new vocabulary, `fetch()` and `build()`. Contract: [scripts/adapters/README.md](scripts/adapters/README.md). The build checks every row against the format; the tables, the dataset page and the synthesis pick it up when rerun.

## Credit and licenses

Cite the original papers: each [dataset page](datasets/README.md) has the citation and the license. Data is stored here only where the source license allows redistribution, reformatted and with no values changed; everything else is fetched from its source and keeps its own terms. This repo's code: MIT. Why it is built this way: [DESIGN.md](docs/DESIGN.md).
