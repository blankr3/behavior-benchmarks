# Analysis protocol for the next full run

Written Dec 6, 2026, after two reviews ([GAPS.md](GAPS.md), item 8) pointed out that the pooled questions and the grading rule were chosen after seeing the data. This file cannot undo that for the results already published here. It fixes the questions, measures and rules **before** the next run on all 49 datasets, so that run can be read as a test and not as a search. Any change after this date is to be listed at the bottom with its reason.

## Units and windows

- One unit is one person. Days count from the person's first ask or first intention.
- Early = days 0 to 13. Later = days 14 to 27. Week 1 = days 0 to 6.
- A person is "still active" if they have an answered ask or an intention on day 28 or later.
- An intention counts only if the person set it, for a day or a week. Deadlines set by others, books shelved to read, and goals set by a coach or a bot are left out.
- A person's past rate at an intention uses only earlier intentions whose window had closed.
- Datasets where the rated strength is also the target (Leichter Leben) are left out of every strength question.

## Primary questions (confirmatory)

| # | Question | Measure | Who |
|---|---|---|---|
| P1 | Is the answer rate stable from early to later? | Spearman rho across people | still active |
| P2 | Is the follow-through rate stable from early to later? | Spearman rho across people | still active |
| P3 | Does the week-1 answer rate tell who answers under half in weeks 2 to 4? | AUROC | still active, 10+ people in each class |
| P4 | Does the past rate tell whether the next self-set intention is carried out? | AUROC across everyone | 3+ resolved earlier intentions |
| P5 | Does the same hold within a person (which day)? | mean per-person AUROC | 10+ intentions, both outcomes |
| P6 | Do people who rate their intentions stronger carry out more of them? | Spearman rho across people | datasets with a strength rating |

Dropout is reported on its own and not folded into P1 to P3: the share with no answer from day 28 on among people still being asked, and time to last answer as a survival curve, censored at the last ask.

## Secondary (exploratory, labelled as such)

Everything else in SYNTHESIS.md, including the transfer model, return after a miss, and runs of misses (always conditioned on 14+ more asks over 14+ more days).

## Pooling and grading

- A dataset enters a question with 15+ eligible people. One estimate per dataset, 95% interval by resampling people.
- Random-effects pooling (DerSimonian-Laird, Knapp-Hartung interval), rho on Fisher z, AUROC on the logit scale. Report I² and the 95% prediction interval.
- Grade A: 5+ datasets from 3+ domains, pooled and prediction intervals both leave out "no effect", and this holds with any one dataset and any one domain left out. Grade B: 3+ datasets and the pooled interval leaves it out. Grade C: otherwise.
- Person-wise splits (`splits.json`): anything fitted (the transfer model) is fitted on train and reported on test only.

## Randomized trials

- Between people: difference in means within randomization strata, interval by resampling people.
- Within people (micro-randomized): weighted, centered least squares (Boruvka et al. 2018), decision points where the person was available and the move was randomized, standard errors clustered by person.
- A trial with a published primary analysis is first reproduced with the authors' own specification; our simpler estimate is reported beside it, not instead of it. For the gym megastudy this means person fixed effects and the 52-week baseline.
- Multiple testing: Benjamini-Hochberg at 5% across all comparisons, reported with and without any single trial that contributes more than a third of them.

## Not covered

This is not a registration with a third party. Before a paper is submitted, the same content goes to OSF, dated.

## Changes after Dec 6, 2026

None yet.
