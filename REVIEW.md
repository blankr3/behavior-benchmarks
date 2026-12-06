# Review: where this repo stands, and what it takes to make it research-grade

Dec 6, 2026. Reviewed: every doc, the build and analysis code, the 27 datasets that could be built on the review machine (the other 22 sources were blocked by its network; their committed result files were used). New in this pass: a loader (`scripts/load.py`), a page per dataset (`datasets/`), a pooled cross-dataset analysis (`SYNTHESIS.md`), and a README rewritten around them.

## Verdict

The collection is the strong part: 49 public datasets, 17 domains, about 687,000 people or conversations, each read by its own adapter into one event format, with careful notes on what each field really means. That is rare and worth publishing.

The analysis layer is a good first draft, not yet a benchmark. It reports a range per task ("AUROC 0.58-0.93") instead of an estimate with its uncertainty, mixes strong and weak datasets in the same sentence, and several headline claims are stronger than the numbers under them. The repo also grew in three waves (5, then 15, then 49 datasets) and the docs still told the story of the first wave.

## What we can say today

From `SYNTHESIS.md`, which pools each question across datasets and says where a new dataset would land.

**Holds across domains (grade A).**
- Answering early predicts answering later. Report rate in the first two weeks vs the next two: rho 0.71 across people (14 datasets, 7 domains); a new dataset would be expected between 0.43 and 0.86.
- A person's week-1 answer rate, with no model at all, tells who will mostly stop answering in weeks 2-4: AUROC 0.91 (10 datasets, 6 domains; a new dataset 0.77 to 0.97).
- How often someone carries out intentions is fairly stable too: first two weeks vs next two, rho 0.59 (8 datasets, 3 domains; a new dataset 0.14 to 0.83).

**True on average, but a new dataset could show nothing (grade B).**
- A person's own past rate tells which intention gets carried out next: AUROC 0.72 (13 datasets). The datasets disagree a lot (0.58 to 0.85) and a new one could land at chance.
- A model trained only on other datasets reaches 0.67. This shows the past-rate feature travels, not that a richer model does.
- People who answer more also carry out more: rho 0.24 (7 datasets, 2 domains).

**Not supported yet (grade C).**
- Rated intention strength predicting action: 3 datasets, and they disagree in sign (one is 0.38, below chance). No claim.
- "Return after a miss" as its own metric: it adds nothing beyond the plain enactment rate (partial rho 0.08, interval includes 0).
- "Prompts work, and wear off": 3 micro-randomized trials. One is clear (Drink Less: +9 points of app opens, fading to +6). HeartSteps' overall interval touches 0 and the weeks 1-3 vs 4-6 split was read after the fact. Oralytics has 9 people. This is one solid trial and two hints.
- Randomized moves: 81 comparisons, 32 with an interval that leaves out 0. After correcting for the number of comparisons, 23 remain, and 19 of those are arms of one gym megastudy. Outside it: Drink Less notifications (2), the team-of-three gym incentive, and evening planning prompts for study.

## What is wrong, in order of importance

### 1. The word "intention" covers three different things
A step goal a person set this morning (LifeSnaps), a course deadline set by the university (OULAD, 287,000 of them), and a book put on a to-read shelf (Goodreads, 538,000). T1 puts all three in one table and one cross-domain model. Share carried out runs from 5.5% to 91%, which is a difference in definition, not in people. Fix: mark every intention with who set it and how concrete it is, and report T1 for self-set, dated intentions separately. Those are the ones Cardinal is about, and there are about 10 such datasets, half of them with under 100 people.

### 2. Most predictive signal is "who", not "when"
T1 and T2 score across all people at once, so a model that only knows which people are reliable scores well. For an application the question is the other one: on which day will this person slip? Fix: report the within-person score next to the pooled one for every task. Expect it to be much lower; that number is the real benchmark.

### 3. "Answering is a trait" is partly dropout
Report-rate reliability of 0.78-0.99 compares odd and even days. Someone who quit in week 2 has zero on both, so quitting alone produces high agreement. Fix: compute it only over days before a person's last answer, and report dropout separately.

### 4. The splits exist but are not used
`splits.json` fixes train, validation and test people. T1, T2 and T5 ignore it and run 5-fold cross-validation with a different hash; only T4 uses it. No task has a validation step, and no dataset is held back. Fix: one evaluation rule for all tasks, and 5-8 datasets locked away as a test set nobody looks at until a method is final. Without this, every number here has been seen while the methods were being chosen.

### 5. Cross-domain training mixes units
The T1 model gets `log target` and `day` as inputs. A target of 10,000 steps and a target of 4.0 grade points are on the same axis. Fix: express targets relative to the person's own history, or drop them from the shared model.

### 6. The format is standard only at the core
The 8 kinds and their required fields hold everywhere (checked on every row). Beyond that, adapters add what they like: 137 extra field names in the 27 datasets built here, 123 of them used by one dataset. Time windows are free text (20 spellings), "answered within" is free text (11), 82 behavior names are spread over 44 adapter files, and one behavior can carry two units (spending in AUD and GBP). Demographics sit on whatever row was convenient. Fix: a `person` kind for age, sex and baseline facts; fixed lists for window and answer window; one unit per behavior; extra fields under one `native` key.

### 7. Two build paths
The first five datasets go through `standardize.py` and `common.py`; the other 44 through adapters. The catalog counts the first five only if they happen to be built on that machine, so `DATASETS.md` changes with the machine. The UIC fetch is broken today (the pinned archive no longer unpacks to the folder the code expects). Fix: move the five into adapters and delete the old path.

### 8. Labels of different quality are treated alike
T4 scores against expert codes (AnnoMI), the helper's own tags (ESConv), a model's guesses (UIC, MIBot) and machine-written dialogues (KMI) in one table. The LLM-judge number is typed in from another repo and cannot be rerun here. Fix: experts-only as the main table; the rest as extra training data.

### 9. Checks against the source papers are prose
Many adapters note a sanity check ("14 lapsers and 27 abstainers, as in the paper"). Good practice, but nothing runs it. Fix: one test per adapter that asserts a published number.

### 10. Licenses
13 sources state no license and several more are unclear or non-commercial. None of their data is committed, which is right. But Cardinal is a product: results derived from non-commercial data need a decision before they shape it, and the catalog should say per dataset whether commercial use is allowed.

### Smaller points
- 8 datasets are in the format but in no result (alcohol abstinence, BADAS, CounselChat, CoVidAffect, 4HAIE, Jamie, Jody, one sec).
- T5 says "day-to-day behavior is mostly noise". The data say a 7-day average beats yesterday by about 9%: the stable level matters more than the last day. Different claim.
- One reply-latency card has a mean of 753 with SD 18,188: mixed units inside openESM.
- `DESIGN.md` promised machine-readable cards in `cards/`; they did not exist. The pages in `datasets/` and `catalog.json` now fill that role.
- All intervals resample people within a dataset. None so far accounted for testing many things; `SYNTHESIS.md` now does for the randomized moves.

## Path to a research-grade benchmark

1. **Decide the one question.** The pitch: "how well can the gap between what a person meant to do and did be predicted and closed, across domains". Then the core set is the roughly 14 datasets with intentions and measured behavior; the rest support it (engagement, helper language, trials).
2. **Fix the construct** (item 1) and **add the within-person score** (item 2). These two change the headline numbers.
3. **Lock a test set and one evaluation rule** (item 4). Register the tasks and metrics in a file before running anything new.
4. **Tighten the format** (items 6, 7): person kind, fixed lists, one build path, a published-number test per adapter.
5. **Pool, do not list**: every table gets the pooled estimate, the disagreement and the prediction interval (started in `SYNTHESIS.md`).
6. **Stronger baselines**, only after 1-5: a sequence model per person, and a language model reading the events as text. With the test set locked, their numbers will mean something.
7. **Release**: a version tag, a data card per dataset in a standard form (Croissant), a short paper. The 20 redistributable datasets can ship as one download; the rest stay fetch-and-build.

Steps 2-5 are about two weeks of work and need the full data on one machine.
