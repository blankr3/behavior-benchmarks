# Behavior benchmarks

Five public behavior-change datasets in one format, for testing a coaching or prompting system's **metrics and AI judges before it has users of its own**. Built for Carter Implement and the [System Design Copilot](https://github.com/blankr3/system-design-copilot).

Each dataset answers a question such a system has to settle before launch:

| Question | Dataset |
|---|---|
| How often can people be prompted, how many prompts get answered, and does a prompt change what they do (and for how long)? | HeartSteps V1 |
| Do people meet the goals they set for themselves each day, and do they keep reporting? | LifeSnaps |
| Do people keep answering a coach by text over weeks? | UIC health-coaching SMS |
| Does an AI judge code helping talk the way experts do? | AnnoMI |
| Which support strategies go with people feeling better? | ESConv |

## Three shapes

| File | One row per | Datasets |
|---|---|---|
| `decision_points.jsonl` | moment in a prompt trial: available, prompt sent (at random), answered, outcome before and after | HeartSteps |
| `days.jsonl` | person-day: self-report, mood and place, the day's self-set goal, measured steps, goal met | LifeSnaps |
| `turns.jsonl` | turn of a helping conversation: speaker (`helper` or `client`), text, codes (one per coder or source) | AnnoMI, ESConv, UIC |
| `conversations.jsonl`, `people.jsonl` | conversation or person, with outcomes and intake measures | ESConv, HeartSteps |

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
| Daily self-reports fall off over months | Days with a report: 46% in month 1, 44% in month 2, 17% in month 3, 7% in month 4 | LifeSnaps |
| Replies to a coach hold up over two months | 59% of coach texts answered within 24 hours (54-64%); weeks 1-2: 64%, weeks 7-8: 58% | UIC |
| Two LLM judges code helping turns nearly as experts do | Kappa 0.77 (0.73-0.82) vs the expert label; experts with each other 0.81 | AnnoMI |
| They tell good from poor motivational interviewing | AUC 0.96 (0.91-1.00), 46 conversations | AnnoMI |
| Support chats lower distress, whatever the mix of strategies | Drop of 2.0 points on 1-5 (1.9-2.0); share of advice vs drop: rho -0.03 (-0.08 to 0.03); share of questions and reflections: 0.03 (-0.03 to 0.09) | ESConv |

Read with care: HeartSteps and LifeSnaps are walking, not chosen work behaviors; LifeSnaps' report drop in months 3-4 may partly reflect the study's own survey schedule; AnnoMI conversations are staged demonstrations; ESConv is observational (helpers choose strategies in response to the seeker) and its distress ratings are the seeker's own, right after the chat; both AnnoMI judges are Claude models. The causal effect, trial power and judge runs are in the copilot repo: `bench/behavior/heartsteps.py`, `bench/behavior/annomi.py`.

## Rebuild

```bash
./scripts/fetch.sh                      # raw files into raw/<dataset>/ (LifeSnaps is 615 MB zipped)
python3 -I scripts/standardize.py       # -> data/<dataset>/*.jsonl
python3 -I scripts/measures.py          # -> results.json
```

Standard library only. Run Python with `-I` on downloaded data, so files in the data folders can't shadow modules.

## Add a dataset

Add its download to `fetch.sh`, a function to `standardize.py` that writes one of the shapes above, and its measures to `measures.py`. Record the license in the table; commit the data only when the license allows redistribution.

## Credit

Cite the original papers when you use the data. HeartSteps (Klasnja, Smith, Seewald, Lee, Hall, Luers, Hekler & Murphy) and LifeSnaps (Yfantidou, Karagianni, Efstathiou, Vakali, Palotti, Giakatos, Marchioro, Kazlouski, Ferrari & Girdzijauskas) are redistributed here under CC BY 4.0, reformatted (columns renamed and reduced, LifeSnaps database ids replaced by person numbers; no values changed). The other three are fetched from their sources and keep their own licenses.

This repo's code: MIT.
