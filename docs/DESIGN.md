# Design: behavioral data the way ML and computer vision do it

Behavioral science runs on small, separate studies, each with its own variables, its own analysis and no common test. Machine learning moved fast once it had a few shared things: one data format, labels reconciled across sources, fixed splits, defined tasks with standard metrics, baselines, and a measure of how noisy the labels are. This repo applies that recipe to **intention-behavior data**: what people meant to do, the moments to do it, the prompts they got, what they reported, and what they actually did.

## What we copy, and from where

| ML / CV practice | Example | Here |
|---|---|---|
| One schema for every source | COCO; LOTSA (27B time-series points from many sources, one format, for pretraining) | `events` schema below, one table per dataset |
| Reconcile labels, don't stack them | MSeg: 7 segmentation datasets merged into one 194-class taxonomy; a naive merge did worse | `taxonomy.py`: one vocabulary for behaviors, outcomes, helper acts; every native code mapped |
| Machine-readable dataset cards | Croissant (MLCommons; Hugging Face, Kaggle, OpenML); Datasheets for Datasets | `catalog.json` and a page per dataset in `datasets/`: source, license, design, what each field holds, caveats (Croissant export: planned) |
| Subject-wise splits | Wearable activity recognition: random splits inflate accuracy (89% vs 76% when people are held out) | `splits.json`: train/val/test by person, a fixed function of the person id. Today only T4 uses it; T1, T2 and T5 use 5-fold cross-validation by person ([REVIEW.md](REVIEW.md), item 4) |
| Test on unseen domains | WILDS; GLOBEM (behavior models generalize poorly across datasets) | Leave-one-dataset-out next to in-domain, on every task that has 2+ datasets |
| Tasks + metrics + baselines | GLUE, MTEB, GIFT-Eval | Tasks T1-T5 below and T6 (randomized moves, [T6.md](../results/T6.md)), each with metric, baselines, and a 95% interval by person; pooled across datasets in [SYNTHESIS.md](../results/SYNTHESIS.md) |
| Label noise is measured | Inter-annotator agreement; confident learning | Metric cards: how reliable each behavioral metric is (its signal-to-noise), per dataset |

## The schema: `events`

One row per event. Core on every row: `dataset`, `domain`, `unit` (person, or conversation where people are unknown), `t` (days since the unit's first event, fractional where time of day is known), `seq`, `kind`.

| kind | Meaning (literature term) | Fields |
|---|---|---|
| `intention` | a goal or plan the person holds (goal intention; implementation intention when it names a cue) | `behavior` (taxonomy), `target`, `unit_of_measure`, `horizon` (day, week, deadline + `due_t`), `strength` + `strength_range` (rated intention), `cue`, `set_by` (self, coach, course, study) |
| `opportunity` | a decision point: a moment the behavior or a prompt could happen (JITAI) | `available`, `planned` |
| `prompt` | an intervention delivered at an opportunity | `prompted`, `p_prompt` (known if randomized: micro-randomized trial), `content` |
| `report` | a request for self-report, and whether and what came back (EMA) | `asked_by` (app, person), `answered`, `latency`, `value` |
| `behavior` | the behavior as measured or reported | `behavior` (taxonomy), `value`, `unit_of_measure`, `source` (sensor, log, self, model-read), `window` |
| `measure` | a scored scale | `construct` (intention strength, self-efficacy, habit automaticity, motivation, stage of change, distress...), `instrument`, `value`, `range` |
| `turn` | a turn in a helping conversation | `role`, `act` (taxonomy), `act_source` (experts, crowd, model), `native`, `text` |
| `outcome` | a unit-level result | `name`, `value`, `before` |

Derived, never stored by hand: **enactment** (an intention met by the behavior in its horizon), **lapse** (an opportunity or intention not enacted), **disengagement** (reports stop).

## Tasks

| Task | Question | Unit of prediction | Metric | Baselines |
|---|---|---|---|---|
| T1 Enactment | Will this intention be carried out? | intention (person-day / person-week) | AUROC, AUPRC, Brier | base rate; the person's own past rate; logistic regression |
| T2 Disengagement | From week 1, will this person go quiet in weeks 2-4? | person | AUROC | week-1 answer rate; logistic regression |
| T3 Prompt effect | What does a prompt change in the next window? (micro-randomized data only) | prompt | effect with 95% interval (centered least squares) | none: estimation, not prediction |
| T4 Helper acts | What does this helper turn do? | turn | macro-F1, kappa vs experts; ceiling = expert-expert agreement | majority; bag-of-words; LLM judge |
| T5 Behavior forecast | Tomorrow's behavior, from history | person-day | MASE vs persistence | yesterday's value; 7-day mean |

Every task reports in-domain (test people from datasets seen in training) and, where possible, cross-domain (a dataset never seen in training). The gap between the two is the headline, as in WILDS.

## Metric cards (signal-to-noise)

For each behavioral metric (report rate, enactment rate, lapse recovery, retention, prompt burden) on each dataset: coverage, spread (floor and ceiling), reliability within a person (split-half, Spearman-Brown: the share of variance that is signal), stability under missing data, and whether it predicts later behavior. A metric that is unreliable in most datasets should not be anyone's outcome.

## Adding a dataset

One file in `scripts/adapters/` (contract in its README): metadata card, any new vocabulary, `fetch()` and `build()`. `scripts/build.py` checks every row against the schema and vocabulary before writing. Tasks and metric cards pick the dataset up with no change.

## Datasets

Admitted when the license allows research use and the data can be fetched without an agreement. Committed only when the license allows redistribution; otherwise fetched and converted locally. Each gets a page in [datasets/](../datasets/README.md).
