# Behavior benchmarks

Public behavior-change data in one format, for testing the metrics and the AI judges of a coaching or prompting system **before it has users of its own**. Built for Carter Implement and the [System Design Copilot](https://github.com/blankr3/system-design-copilot).

Two shapes cover most of what such a system needs to check:

| File | One row per | Use it to test |
|---|---|---|
| `decision_points.jsonl` | decision point in a prompt trial: was the person available, was a prompt sent (at random), did they answer, what happened next | report rates, how fast they fade, the causal effect of a prompt and whether it wears off, the power of a planned micro-randomized trial |
| `turns.jsonl` | turn of a helping conversation, with expert codes (one per coder) and the conversation's quality | whether an AI judge codes turns the way experts do, and how far experts agree with each other (the ceiling) |
| `people.jsonl` | person, with intake and exit measures | person-level outcomes |

## Datasets

| Dataset | What | Size | License | In this repo |
|---|---|---|---|---|
| **HeartSteps V1** (Klasnja et al. 2019, *Ann Behav Med* 53(6):573-582) | Micro-randomized trial: at each of 5 daily decision points, if available, a walking prompt was sent with probability 0.6; steps in the 30 minutes after | 37 adults, 42 days, 8,274 points | CC BY 4.0 | Yes, `data/heartsteps/` |
| **AnnoMI** (Wu et al. 2022, ICASSP; 2023, *Future Internet*) | Transcribed demonstrations of high- and low-quality motivational interviewing; experts coded every turn; 7 conversations coded by 10 experts each | 133 conversations, 9,699 turns | Public domain per the paper; no license file in the source repo | No: run `scripts/fetch.sh` then `python3 -I scripts/standardize.py` |

Planned: UIC health-coaching SMS (CC BY-NC 4.0, fetch only), StudentLife (EMA fading), HBCP behavior change technique annotations.

## What we measured on them (Dec 5, 2026)

| Question | Answer | Data |
|---|---|---|
| How often is a person available for a prompt? | 80% of decision points (95% 76-82%) | HeartSteps |
| How many prompts get an answer, and does it fade? | 52% (46-58%), flat from week 1 (55%) to week 6 (51%) | HeartSteps |
| Does a prompt change behavior right after it? | +16% steps in the next 30 minutes (95% +2% to +34%) | HeartSteps |
| Does that wear off? | +40% in weeks 1-3; none in weeks 4-6 (-7%, 95% -22% to +10%) | HeartSteps |
| Power of a 30-day trial, 1.5 points a day, half of points reported | 20 people: 78% for a 30% rise in the behavior; 30 people: 92% (simulated) | HeartSteps availability and answer rate |
| Do two LLM judges code helping turns like experts? | Kappa 0.77 (0.73-0.82) vs the expert label; experts vs each other 0.81 (0.64-0.86) | AnnoMI, 416 turns |
| Can they tell good from poor motivational interviewing? | AUC 0.96 (0.91-1.00) on 46 conversations | AnnoMI |

The code that produced these is in the copilot repo: `bench/behavior/heartsteps.py`, `bench/behavior/annomi.py`.

## Rebuild

```bash
./scripts/fetch.sh                      # raw files into raw/<dataset>/
python3 -I scripts/standardize.py       # -> data/<dataset>/*.jsonl
```

## Add a dataset

Add its download to `fetch.sh` and a function to `standardize.py` that writes the same fields. Keep the license in the table above; commit the data only when the license allows redistribution.

## Credit

Please cite the original papers when you use the data. HeartSteps data: Klasnja, Smith, Seewald, Lee, Hall, Luers, Hekler & Murphy, github.com/klasnja/HeartStepsV1, CC BY 4.0; reformatted here (columns renamed and reduced; no values changed). AnnoMI: Wu, Balloccu, Kumar, Helaoui, Reiter, Reforgiato Recupero & Riboni, github.com/uccollab/AnnoMI.
