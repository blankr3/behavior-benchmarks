# Behavior benchmarks

Behavioral data across domains, in one format: five public datasets from physical activity, health coaching, counselling and emotional support, read the same way, so one analysis runs on all of them. Built for testing a coaching or prompting system's **metrics and AI judges before it has users of its own**. Built for Carter Implement and the [System Design Copilot](https://github.com/blankr3/system-design-copilot).

Each dataset answers a question such a system has to settle before launch:

| Question | Dataset |
|---|---|
| How often can people be prompted, how many prompts get answered, and does a prompt change what they do (and for how long)? | HeartSteps V1 |
| Do people meet the goals they set for themselves each day, and do they keep reporting? | LifeSnaps |
| Do people keep answering a coach by text over weeks? | UIC health-coaching SMS |
| Does an AI judge code helping talk the way experts do? | AnnoMI |
| Which support strategies go with people feeling better? | ESConv |

## One format

Every dataset becomes `data/<dataset>/events.jsonl` (`scripts/common.py`). Every row has the same core: `dataset`, `domain`, `unit` (the person, or the conversation where people are unknown), `day` (days since the unit's first event), `seq`, and `kind`:

| kind | What | Fields | Datasets |
|---|---|---|---|
| `ask` | the person was asked to respond: an app prompt, a coach's text, a daily check-in | `asked_by` (app or person), `answered`, `within`, `exposure_day` (days of being asked, so study pauses don't count as time) | HeartSteps, LifeSnaps, UIC |
| `goal` | a goal the person set for the day | `goal_met`, `goal`, `measured` | LifeSnaps |
| `outcome` | a measured result | `name`, `value`, `before` | all five |
| `turn` | a turn in a helping conversation | `role` (helper or client), `act` (shared code), `act_source` (experts, crowd or model), `native` (the dataset's own code), `text` | AnnoMI, ESConv, UIC |

Helper turns map to five shared acts: question, reflection, advice or information, affirmation, other. The map (`CROSSWALK` in `scripts/common.py`) is the place to argue with.

Each dataset also keeps a richer native file (`decision_points.jsonl`, `days.jsonl`, `turns.jsonl`) for questions only it can answer.

## Cross-domain analytics

`python3 -I scripts/cross.py` reads only `events.jsonl` and writes [CROSS.md](CROSS.md), `cross.json` and the chart below.

![Answering when asked, by week, in three datasets; what helpers do, in four sources](cross.png)

With hover details on a desktop browser: [cross.svg](cross.svg).

| Finding, across domains | Number |
|---|---|
| About half of asks get an answer, whoever asks | 52% app prompts (HeartSteps), 47% daily check-ins (LifeSnaps), 59% a coach's texts (UIC) |
| Answering fades slowly, not off a cliff | Week 4 vs week 1: 0.86, 1.04, 0.79 |
| Answering is a stable trait of the person | Split-half reliability 0.94, 0.99, 0.78 |
| When an app asks, week 1 predicts the next three weeks | rho 0.63 (HeartSteps), 0.71 (LifeSnaps). People under half in week 1 answered 32% and 25% later, against 57% and 84% |
| When a coach asks, it may not | rho 0.10 (−0.31 to 0.58), UIC; only 26 people and one under half in week 1, so a lead to test, not a result |
| Good counselling listens more and advises less | High- vs low-quality MI: reflections 28% vs 7% of turns, advice 11% vs 33% (AnnoMI, expert-coded) |
| But the mix barely moves how people feel after a support chat | Questions and reflections vs drop in distress: rho 0.03 (−0.03 to 0.09), 1,150 chats (ESConv) |

## The datasets

| Dataset | What | Size | License | Data in this repo |
|---|---|---|---|---|
| **HeartSteps V1** ([source](https://github.com/klasnja/HeartStepsV1); Klasnja et al. 2019, *Ann Behav Med* 53:573) | Micro-randomized trial: at 5 moments a day, if available, a walking prompt with probability 0.6; steps in the next 30 minutes | 37 adults, 42 days, 8,274 moments | CC BY 4.0 | Yes |
| **LifeSnaps** ([source](https://doi.org/10.5281/zenodo.7229547); Yfantidou et al. 2022, *Sci Data* 9:663) | Fitbit plus short daily surveys and a self-chosen daily step goal, in daily life | 71 adults, about 4 months, 7,410 person-days | CC BY 4.0 | Yes (daily table only) |
| **UIC health-coaching SMS** ([source](https://github.com/uic-nlp-lab/virtualcoachdata); Gupta et al. 2020) | A human coach and a patient text about a weekly walking goal; goal-setting stages marked by hand | 26 people, 8 weeks, 3,665 messages | CC BY-NC 4.0 | No: fetch (research use) |
| **AnnoMI** ([source](https://github.com/uccollab/AnnoMI); Wu et al. 2022, 2023) | Demonstrations of high- and low-quality motivational interviewing, expert-coded turn by turn; 7 coded by 10 experts each | 133 conversations, 9,699 turns | Public domain per the paper; no license file | No: fetch |
| **ESConv** ([source](https://github.com/thu-coai/Emotional-Support-Conversation); Liu et al. 2021, ACL) | Emotional-support chats; the helper marks each turn's strategy; the seeker rates distress before and after | 1,300 conversations, 38,365 turns | CC BY-NC 4.0 | No: fetch (research use) |

## What the data says (Dec 5, 2026)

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
python3 -I scripts/common.py            # -> data/<dataset>/events.jsonl (the one format)
python3 -I scripts/cross.py             # -> CROSS.md, cross.json, cross.svg (across datasets)
uv run --with playwright python scripts/render_png.py   # -> cross.png, the chart as a picture for phones
python3 -I tests/test_format.py         # every events.jsonl keeps to the format
```

Standard library only. Run Python with `-I` on downloaded data, so files in the data folders can't shadow modules.

## Add a dataset

Add its download to `fetch.sh`, a function to `standardize.py` for its native file, and a function to `common.py` that writes `events.jsonl`; `cross.py` then includes it with no change. Map any helper codes in `CROSSWALK`. Record the license in the table; commit the data only when the license allows redistribution.

## Credit

Cite the original papers when you use the data. HeartSteps (Klasnja, Smith, Seewald, Lee, Hall, Luers, Hekler & Murphy) and LifeSnaps (Yfantidou, Karagianni, Efstathiou, Vakali, Palotti, Giakatos, Marchioro, Kazlouski, Ferrari & Girdzijauskas) are redistributed here under CC BY 4.0, reformatted (columns renamed and reduced, LifeSnaps database ids replaced by person numbers; no values changed). The other three are fetched from their sources and keep their own licenses.

This repo's code: MIT.
