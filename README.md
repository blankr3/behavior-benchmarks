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

## First results

| Task | Best so far | Read |
|---|---|---|
| T1 Will today's self-set goal be met? (LifeSnaps, 1,439 goals) | AUROC 0.71 (0.64-0.75), the person's own past rate | Models trained on 9 features do no better: past behavior is the signal |
| T2 From week 1, will this person go quiet? | AUROC 0.89 (LifeSnaps), 0.74 (HeartSteps) from week-1 answering alone; 0.83 and 0.71 when trained only on other datasets | Transfers across domains when an app asks; nothing predicts it when a coach asks (UIC, 26 people) |
| T3 What does a prompt change? (HeartSteps, randomized) | +16% steps in 30 min (+2% to +35%); +40% in weeks 1-3, -6% in weeks 4-6 | The effect wears off |
| T4 What does a helper turn do? (expert-coded counselling) | Bag of words: kappa 0.62 in-domain, 0.38 trained on other domains; LLM panel 0.77; experts with each other 0.81 | The domain gap is large for simple models; LLMs approach the expert ceiling |
| T5 Tomorrow's steps (LifeSnaps) | MASE 0.80 (7-day mean or ridge), vs 1.0 for "same as yesterday" | Behavior is noisy day to day |

| Metric | Reliability (signal share) | Read |
|---|---|---|
| Report rate | 0.94, 0.99, 0.78 in three datasets | A stable trait of the person |
| Enactment rate (1 - intention-behavior gap) | 0.84; weeks 1-2 vs 3-4: 0.60 | Usable for groups |
| Lapse recovery | 0.74, but early vs late -0.27 | Not stable over time; avoid as a person-level outcome |
| Questionnaires (motivation, stage of change, conscientiousness, self-efficacy, affect) predicting enactment or reporting | rho up to 0.31, every 95% interval crosses 0 (33-53 people) | Past behavior predicts; questionnaires don't, at this size. More people needed |

![Answering when asked, by week; what helpers do](cross.png)

## The datasets

| Dataset | What | Size | License | Data in this repo |
|---|---|---|---|---|
| **HeartSteps V1** ([source](https://github.com/klasnja/HeartStepsV1); Klasnja et al. 2019, *Ann Behav Med* 53:573) | Micro-randomized trial: at 5 moments a day, if available, a walking prompt with probability 0.6; steps in the next 30 minutes | 37 adults, 42 days, 8,274 moments | CC BY 4.0 | Yes |
| **LifeSnaps** ([source](https://doi.org/10.5281/zenodo.7229547); Yfantidou et al. 2022, *Sci Data* 9:663) | Fitbit plus short daily surveys and a self-chosen daily step goal, in daily life | 71 adults, about 4 months, 7,410 person-days | CC BY 4.0 | Yes (daily table only) |
| **UIC health-coaching SMS** ([source](https://github.com/uic-nlp-lab/virtualcoachdata); Gupta et al. 2020) | A human coach and a patient text about a weekly walking goal; goal-setting stages marked by hand | 26 people, 8 weeks, 3,665 messages | CC BY-NC 4.0 | No: fetch (research use) |
| **AnnoMI** ([source](https://github.com/uccollab/AnnoMI); Wu et al. 2022, 2023) | Demonstrations of high- and low-quality motivational interviewing, expert-coded turn by turn; 7 coded by 10 experts each | 133 conversations, 9,699 turns | Public domain per the paper; no license file | No: fetch |
| **ESConv** ([source](https://github.com/thu-coai/Emotional-Support-Conversation); Liu et al. 2021, ACL) | Emotional-support chats; the helper marks each turn's strategy; the seeker rates distress before and after | 1,300 conversations, 38,365 turns | CC BY-NC 4.0 | No: fetch (research use) |

## Per-dataset descriptives (Dec 5, 2026)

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
python3 -I scripts/common.py            # -> data/<dataset>/events.jsonl (the one schema)
python3 -I scripts/derive.py            # -> splits.json (by person, hash-based)
uv run --with numpy --with scikit-learn python -I scripts/tasks.py   # -> TASKS.md, tasks.json
python3 -I scripts/cards.py             # -> CARDS.md, cards.json
python3 -I scripts/cross.py             # -> CROSS.md, cross.json, cross.svg (across datasets)
uv run --with playwright python scripts/render_png.py   # -> cross.png, the chart as a picture for phones
python3 -I tests/test_format.py         # every events.jsonl keeps to the format
```

Standard library only, except tasks.py (numpy, scikit-learn) and render_png.py (Playwright). Run Python with `-I` on downloaded data, so files in the data folders can't shadow modules.

## Add a dataset

Add its download to `fetch.sh`, a function to `standardize.py` for its native file, and a function to `common.py` that writes `events.jsonl` in the schema, and map its codes in `taxonomy.py`; tasks, cards and cross-domain analytics then include it with no change. `tests/test_format.py` checks the schema. Record the license in the table; commit the data only when the license allows redistribution.

## Credit

Cite the original papers when you use the data. HeartSteps (Klasnja, Smith, Seewald, Lee, Hall, Luers, Hekler & Murphy) and LifeSnaps (Yfantidou, Karagianni, Efstathiou, Vakali, Palotti, Giakatos, Marchioro, Kazlouski, Ferrari & Girdzijauskas) are redistributed here under CC BY 4.0, reformatted (columns renamed and reduced, LifeSnaps database ids replaced by person numbers; no values changed). The other three are fetched from their sources and keep their own licenses.

This repo's code: MIT.
