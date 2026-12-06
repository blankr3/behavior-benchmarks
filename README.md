# Behavior benchmarks

Intention-behavior data across domains, treated the way machine learning treats images and text: **one schema, one vocabulary, fixed person-wise splits, defined tasks with baselines, and a measured signal-to-noise for every metric.** Five public datasets so far: physical activity, health coaching, counselling, emotional support. How and why: [DESIGN.md](DESIGN.md).

## What is here

| Layer | ML counterpart | File |
|---|---|---|
| One schema: intention, opportunity, prompt, report, behavior, measure, turn, outcome | COCO, LOTSA | `data/<dataset>/events.jsonl`, built by `scripts/common.py` |
| One vocabulary for behaviors, scales and helper acts | MSeg taxonomy | `scripts/taxonomy.py` |
| Fixed splits by person (hash-based) | subject-wise splits | `splits.json` |
| Tasks with baselines, in-domain and cross-domain | GLUE, WILDS, GLOBEM | [TASKS.md](TASKS.md) |
| Signal-to-noise of each metric, and what predicts behavior | label-noise checks | [CARDS.md](CARDS.md) |
| Cross-domain descriptives | | [CROSS.md](CROSS.md) |
| The catalog: 49 datasets, 17 domains, about 687k people or conversations, 9.7M events | ImageNet / LOTSA card | [DATASETS.md](DATASETS.md) |

## First results (49 datasets, Dec 5, 2026)

| Task | What we see | Read |
|---|---|---|
| T1 Will this intention be carried out? (13 datasets with intentions and measured behavior) | AUROC 0.58-0.93; the person's own past rate alone gets most of it (Columbia stress 0.70, study planning 0.80, procrastination diaries 0.77, OULAD 0.84). Trained only on other datasets: within 0.05 of the best in-domain model in 7 of 13 | Past behavior is the signal, and it transfers. Rated intention strength alone: 0.59-0.61 |
| T2 From week 1, will this person go quiet? (14 datasets) | Week-1 answer rate alone: AUROC 0.86-0.97 in 9 of 14 (openESM, 2,659 people: 0.94). Trained on other datasets only: about the same | Transfers across domains whenever an app asks. Fails for a human coach's texts (UIC, 0.49) |
| T3 What does a prompt change? (3 micro-randomized trials) | Drink Less: +9.0 points app opens (base 3.6%), +10.4 then +5.9. HeartSteps: +40% steps in weeks 1-3, -6% in 4-6 | Prompts work, and wear off |
| T4 What does a helper turn do? (8 coded corpora) | Bag of words in-domain kappa 0.36-0.77; trained on other corpora 0.24-0.55; LLM panel 0.77; experts 0.81 | Big domain gap for simple models |
| T5 Tomorrow's behavior (21 datasets) | Best MASE 0.78-0.98 in 19 of 21 vs "same as yesterday" (1.0); nothing beats it in 2 | Day-to-day behavior is mostly noise |
| T6 What works: randomized moves (11 trials) | Prompts near the moment: Drink Less +9 pts. Planning prompts: +4 pts next-day study app use; StepUp planning arms +0.10 to +0.16 gym visits a week. Team of three (with incentive): +100% while it ran, 0 after. Goal-setting, self-regulation prompts, persuasion messages, savings goals: no effect. Suggesting a slightly higher step goal: -7% steps | Small, reliable effects from prompting and planning; effects stop when the program stops. [T6.md](T6.md) |
| Validity: do early metrics predict later ones? | Report rate days 0-13 predicts days 14-27: rho 0.53-0.89 (14 datasets). Enactment rate: 0.47-0.75. Return after a miss adds about nothing beyond enactment rate (partial rho about 0.0-0.14, 6 of 8 intervals cross 0). After 3+ unanswered asks in a row, 34-84% never answer again in 8 of 14 datasets (3-10% in the rest) | [VALIDITY.md](VALIDITY.md) |

| Metric | Reliability (signal share) | Read |
|---|---|---|
| Report rate (EMA compliance) | 0.78-0.99 in 16 datasets | A stable trait of the person |
| Enactment rate (1 - intention-behavior gap) | 0.56-0.96 in 10 datasets; first vs second two weeks 0.43-0.75 | Usable for groups; drifts over time |
| Rated intention vs doing it | Across people rho 0.28-0.33 (Columbia, study planning); within a person about 0 to 0.18 | Weaker than the textbook 0.5; strong intentions still fail 18-38% of the time |

Across datasets ([CROSS.md](CROSS.md)): answering when asked is a trait of the person (split-half 0.78-0.99 in 16 datasets) and barely fades (week 4 ÷ week 1 is 0.79-1.04 in most). People who answer under half in week 1 answer 3-44% later; the rest mostly 57-92%. Expert-rated good motivational interviewing is 56% questions and reflections and 11% advice; poor is 39% and 33%. In 1,150 emotional-support chats, the mix of strategies has no link to the drop in distress.

Full tables: [TASKS.md](TASKS.md), [T6.md](T6.md), [VALIDITY.md](VALIDITY.md), [CARDS.md](CARDS.md), [CROSS.md](CROSS.md). All datasets: [DATASETS.md](DATASETS.md).

![Answering when asked, by week; what helpers do](cross.png)

## The first five datasets

The other 44 come in through adapters (`scripts/adapters/`, one file each, contract in its README); see [DATASETS.md](DATASETS.md).

| Dataset | What | Size | License | Data in this repo |
|---|---|---|---|---|
| **HeartSteps V1** ([source](https://github.com/klasnja/HeartStepsV1); Klasnja et al. 2019, *Ann Behav Med* 53:573) | Micro-randomized trial: at 5 moments a day, if available, a walking prompt with probability 0.6; steps in the next 30 minutes | 37 adults, 42 days, 8,274 moments | CC BY 4.0 | Yes |
| **LifeSnaps** ([source](https://doi.org/10.5281/zenodo.7229547); Yfantidou et al. 2022, *Sci Data* 9:663) | Fitbit plus short daily surveys and a self-chosen daily step goal, in daily life | 71 adults, about 4 months, 7,410 person-days | CC BY 4.0 | Yes (daily table only) |
| **UIC health-coaching SMS** ([source](https://github.com/uic-nlp-lab/virtualcoachdata); Gupta et al. 2020) | A human coach and a patient text about a weekly walking goal; goal-setting stages marked by hand | 26 people, 8 weeks, 3,665 messages | CC BY-NC 4.0 | No: fetch (research use) |
| **AnnoMI** ([source](https://github.com/uccollab/AnnoMI); Wu et al. 2022, 2023) | Demonstrations of high- and low-quality motivational interviewing, expert-coded turn by turn; 7 coded by 10 experts each | 133 conversations, 9,699 turns | Public domain per the paper; no license file | No: fetch |
| **ESConv** ([source](https://github.com/thu-coai/Emotional-Support-Conversation); Liu et al. 2021, ACL) | Emotional-support chats; the helper marks each turn's strategy; the seeker rates distress before and after | 1,300 conversations, 38,365 turns | CC BY-NC 4.0 | No: fetch (research use) |

## Per-dataset descriptives, first five datasets (Dec 5, 2026)

95% intervals by resampling people or conversations. `python3 -I scripts/measures.py` writes these to `results.json`.

| Finding | Number | Data |
|---|---|---|
| People can be prompted at most moments | 80% of moments available (76-82%) | HeartSteps |
| About half of prompts get an answer, and that does not fade | 52% (46-58%); week 1: 55%, week 6: 51% | HeartSteps |
| A prompt changes behavior right after it, but only at first | +16% steps in 30 min (+2% to +34%); +40% in weeks 1-3, none in weeks 4-6 | HeartSteps |
| A 30-day trial needs about 30 people to see a 30% rise | 20 people: 78% power; 30 people: 92% (half of moments reported) | HeartSteps, simulated |
| People mostly meet the step goal they set that day | 77% of days with a goal (71-83%) | LifeSnaps |
| Daily check-ins fade slowly | 54% of days answered in the first 30 days of being asked, then 42%, 43%, 37% (survey days only) | LifeSnaps |
| Replies to a coach hold up over two months | 59% of coach texts answered within 24 hours (54-64%); weeks 1-2: 64%, weeks 7-8: 58% | UIC |
| Two LLM judges code helping turns nearly as experts do | Kappa 0.77 (0.73-0.82) vs the expert label; experts with each other 0.81 | AnnoMI |
| They tell good from poor motivational interviewing | AUC 0.96 (0.91-1.00), 46 conversations | AnnoMI |
| Support chats lower distress, whatever the mix of strategies | Drop of 2.0 points on 1-5 (1.9-2.0); share of advice vs drop: rho -0.03 (-0.08 to 0.03); share of questions and reflections: 0.03 (-0.03 to 0.09) | ESConv |

Read with care: HeartSteps and LifeSnaps are walking, not chosen work behaviors; LifeSnaps ran its surveys in two rounds with a three-month pause, so only survey days count; AnnoMI conversations are staged demonstrations; ESConv is observational (helpers choose strategies in response to the seeker) and its distress ratings are the seeker's own, right after the chat; both AnnoMI judges are Claude models. The causal effect, trial power and judge runs are in the copilot repo: `bench/behavior/heartsteps.py`, `bench/behavior/annomi.py`.

## Rebuild

```bash
./scripts/fetch.sh                      # raw files into raw/<dataset>/ (LifeSnaps is 615 MB zipped)
python3 -I scripts/standardize.py       # -> data/<dataset>/*.jsonl
python3 -I scripts/measures.py          # -> results.json (per dataset)
python3 -I scripts/build.py --all        # adapters: fetch + build data/<dataset>/events.jsonl, datasets.json
python3 -I scripts/common.py            # -> data/<dataset>/events.jsonl for the first five
python3 -I scripts/catalog.py           # -> DATASETS.md
python3 -I scripts/derive.py            # -> splits.json (by person, hash-based)
uv run --with numpy --with scikit-learn python -I scripts/tasks.py   # -> TASKS.md, tasks.json
python3 -I scripts/cards.py             # -> CARDS.md, cards.json
uv run --with numpy python -I scripts/t6.py   # -> T6.md, t6.json (randomized moves)
python3 -I scripts/validity.py          # -> VALIDITY.md, validity.json
python3 -I scripts/cross.py             # -> CROSS.md, cross.json, cross.svg (across datasets)
uv run --with playwright python scripts/render_png.py   # -> cross.png, the chart as a picture for phones
python3 -I tests/test_format.py         # every events.jsonl keeps to the format
```

Standard library only, except tasks.py (numpy, scikit-learn) and render_png.py (Playwright). Run Python with `-I` on downloaded data, so files in the data folders can't shadow modules.

## Add a dataset

Write one file, `scripts/adapters/<name>.py`: META (source, citation, license, design), TAXONOMY (new behaviors, scales, act crosswalk), `fetch(raw)` and `build(raw)`. Contract: [scripts/adapters/README.md](scripts/adapters/README.md). Then `python3 -I scripts/build.py <name>`: it checks every row against the schema and vocabulary, and tasks, cards and cross-domain analytics include the dataset with no other change.

## Credit

Cite the original papers when you use the data. HeartSteps (Klasnja, Smith, Seewald, Lee, Hall, Luers, Hekler & Murphy) and LifeSnaps (Yfantidou, Karagianni, Efstathiou, Vakali, Palotti, Giakatos, Marchioro, Kazlouski, Ferrari & Girdzijauskas) are redistributed here under CC BY 4.0, reformatted (columns renamed and reduced, LifeSnaps database ids replaced by person numbers; no values changed). The other three are fetched from their sources and keep their own licenses.

This repo's code: MIT.
