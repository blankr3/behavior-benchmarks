# Closing the gap between intention and action: a review of the evidence, and a pooled analysis of 49 public datasets

> **Status (v0.2, Dec 2026):** Revised after two independent audits ([GAPS.md](../docs/GAPS.md)); confirmatory rules for the next full run are fixed in [PROTOCOL.md](../docs/PROTOCOL.md). The literature review remains an unregistered narrative review; the corrected empirical analyses are in [REVISION.md](../results/REVISION.md).

**Ron Blank and Erez Abutbul**, Carter

Dec 6, 2026. Working paper, not peer reviewed.

*The literature search, data analysis and drafting were done with an AI assistant. The authors are responsible for the content.*

## Summary

**Question.** What reliably helps people act on goals they already hold, and what does that imply for an AI coaching system?

**What we did.** Two things, kept apart. (1) A review of published meta-analyses and randomized trials on goal pursuit, digital programs, coaching, language-model coaches and high-retention consumer products: about 90 sources, each marked by how far it was checked. (2) A pooled analysis of 49 public behavioral datasets (about 687,000 people, 9.7 million events) put into one event format in this repository.

**What we found.**

1. Intentions matter, and leave a gap. Raising intention by 0.66 standard deviations (SD) raises behavior by 0.36, and in physical activity 46% of people who intend to act do not.
2. A small set of techniques works at 0.3 to 0.4 SD across hundreds of studies: a specific goal, a concrete plan, tracked progress, a prompt to act, and another person who sees.
3. Nearly every effect shrinks or disappears when the mechanism is switched off.
4. In our datasets, engagement and follow-through are stable differences between people, also with dropouts removed (rho 0.61 across 13 datasets). The data tell who follows through, not which day. Whether rated intention strength predicts action is inconclusive.
5. In the trials so far, a language-model coach has not beaten a well-built app with plans and reminders on measured behavior. Its measured contribution is sharper plans and a short-lived feeling of accountability.
6. The mechanics of high-retention products change real behavior only when they are attached to the real-world action, and several should be left out.

**Conclusion.** The evidence supports a loop that keeps running, more than any single nudge or conversation (Figure 1). The claim nobody has yet tested is that a language-model coach changes measured behavior over months.

![The loop: five parts, each with evidence](fig1_loop.png)

*Figure 1. The five supported parts. Each number is from a published meta-analysis or trial, cited in section 3.1. The parts were mostly tested separately; the full loop, run for months, has not been.*

## 1. Why this review

People mostly know what they should do and do not do it. A coaching product is a bet that this gap can be narrowed at scale. Before building, it is worth knowing which parts of that bet rest on evidence and which do not.

The question here is deliberately basic: not which person needs which message at which moment, but which components belong in the system at all. Should it ask daily? Should it push or wait? Does it need sensors? Does it need a person? What is a conversation for?

## 2. Methods

### 2.1 The literature

We searched the web, PubMed and arXiv on Dec 6, 2026 for meta-analyses and randomized trials in six areas: goal setting, planning and monitoring; prompts and notifications; human support in digital programs; workplace coaching; language-model coaches; and engagement mechanics in consumer products. Where a meta-analysis existed we used it in preference to single trials, and where a large field trial contradicted laboratory results we report both.

Every number was compared with its source, as far as the source could be opened:

| Tier | Meaning | Foundation sources | Engagement sources |
|---|---|---|---|
| Full text | Number compared with the paper's own text | 27 | 3 |
| Abstract | Compared with the abstract | 13 | 8 |
| Search text | Publisher site could not be opened; compared with abstract text returned by search | 13 | the rest |

The tier of each source is marked in the reference lists of [FOUNDATION.md](../literature/FOUNDATION.md) and [ENGAGEMENT.md](../literature/ENGAGEMENT.md). The full-text pass changed eleven statements, mostly by narrowing them. An earlier version dropped "about half of people with an intention fail to act" as untraceable. It is traceable: In physical activity, 46% of people who intend to act do not (Rhodes & de Bruijn 2013, 10 studies, 3,899 people; checked against the abstract as returned by search). Sheeran 2002 is cited for a similar figure (47%) across health behaviors; that paper could not be opened from the review machine.

### 2.2 The datasets

Forty-nine public datasets from 17 domains (exercise, study, sleep, substance use, mental health, reading, coaching conversations and others) were converted to one format: one row per event, of eight kinds (intention, opportunity, prompt, report, behavior, measure, turn, outcome). Sixteen datasets have both intentions and behavior, 15 have prompts, 23 have self-reports. Details: [README.md](../README.md) and one page per dataset in [datasets/](../datasets/README.md).

For each question a dataset could answer, we computed one estimate per dataset with a 95% interval by resampling people. Estimates were pooled with a random-effects model (DerSimonian-Laird with the Knapp-Hartung adjustment; correlations on the Fisher z scale, AUROC on the logit scale). We report the pooled estimate, how much datasets disagree (I²), and the 95% prediction interval: where a new dataset would be expected to land. Results were graded:

- **A**: 5 or more datasets from 3 or more domains, and both intervals leave out "no effect".
- **B**: 3 or more datasets and the pooled interval leaves it out, but a new dataset could show nothing.
- **C**: too few datasets, or the pooled interval includes "no effect".

Eighty-four randomized arm-versus-control comparisons from 12 trials in the collection were corrected for multiple testing (Benjamini-Hochberg, false discoveries held to 5%, reported with and without the gym megastudy). Code: `scripts/synthesis.py`; full tables: [SYNTHESIS.md](../results/SYNTHESIS.md).

### 2.3 What this paper is not

It is a structured narrative review, not a systematic review: there was no registered protocol, one reviewer screened, and risk of bias was not scored study by study. We did not pool the published literature ourselves; the literature effect sizes are those reported by the cited meta-analyses. The only pooling we did is on the 49 datasets.

## 3. Results

### 3.1 What moves behavior

![How much each approach moves behavior](fig2_effects.png)

*Figure 2. Effects reported by published meta-analyses and trials, in standard deviations. Rows measure different outcomes in different populations, so compare sizes roughly, not exactly. A dot without a line means the source interval was not retrieved.*

| Component | Evidence | Confidence |
|---|---|---|
| Tracking progress | 0.40 SD on reaching goals (138 studies, 19,951 people). Stronger when progress is recorded or seen by others. | High |
| A specific goal | 0.34 SD (141 papers). Stronger when difficult, public or shared by a group. In our data: Two experiments in one course, 3,971 students, reported separately. Asked to set a *task* goal (how many practice exams to complete): +0.48 practice exams completed (0.07 to 0.87, on a control mean of 8.6) and +0.7 course points (-0.2 to 1.7). Asked to set a *performance* goal (a grade or exam score): -0.2 course points (-1.2 to 0.7). | High in the literature; in our data only the task goal moved the work done |
| A when-and-where plan | 0.27 to 0.66 SD across 642 tests, mostly laboratory. In the field: +4.2 points on a one-time action, nothing for repeated gym visits. In our data: +1.4 points of next-day study from an evening planning prompt (-0.7 to 3.6), on the days it was randomized. | High for one-time actions, modest for repeated |
| Being asked | A notification multiplied app opening in the next hour by 3.5. Text-message programs: 0.33 SD across 19 trials. | High for today's response |
| A person who sees | Odds of completing a program about 1.65 times higher with a guide (22 trials). Guides without clinical training did about as well as clinicians on results. | High for staying, moderate for outcomes |
| Coaching at work | 0.36 to 0.74 SD across three meta-analyses, one restricted to 37 randomized trials. Mostly self-rated outcomes. The 0.36 figure covers professional coaches only (manager and peer coaching were left out), and coaching that used feedback from several raters showed smaller effects. | Moderate |

Intentions do cause behavior, with a gap left over: 0.66 SD of intention change gives 0.36 SD of behavior change (47 experiments), and in physical activity 46% of intenders do not act. What does not hold up: one-off nudges at scale (8.7 points in journals, 1.4 points when government units ran them on 23 million people; near zero on average after correcting for selective publication); sensors as a requirement (in a 24-month weight-loss trial the wearable arm lost less weight than the website-logging arm, 3.5 kg against 5.9 kg).

### 3.2 Effects fade when the mechanism stops

![What is left after it stops](fig3_fade.png)

*Figure 3. For eight programs or groups of programs, the effect after the program ended as a share of the effect while it ran. The "53 gym programs" row is a share of programs, not of effect size: 45% beat placebo during, 8% after. The walking game row is observational.*

This is the most consistent finding in the review. It holds for incentives, games, competitions, AI companions and reminders. In the largest field test (53 four-week programs, 61,293 gym members), experts could not predict which programs would work and were about nine times too optimistic.

The reading we take from it: behavior needs a system that stays on. A program that ends is a different thing from a practice that continues, and nearly all trials test the first.

### 3.3 What the datasets add

![What the datasets say, pooled](fig4_pooled.png)

*Figure 4. Pooled correlations across people. Blue: the pooled estimate and its 95% interval. Orange: the 95% prediction interval for a new dataset. The row marked † counts people who dropped out as answering nothing later, which inflates it.*

The first version of this analysis had two flaws ([GAPS.md](../docs/GAPS.md), items 6 and 7). People who dropped out were counted as silent later, so "early engagement predicts later engagement" was partly a statement that people who leave stay gone. And "intention" pooled self-set goals with deadlines set by others and books shelved to read. Both analyses were redone on the 48 datasets that could be rebuilt (of 49), with dropouts removed and only self-set intentions. Full tables: [REVISION.md](../results/REVISION.md) and [SYNTHESIS.md](../results/SYNTHESIS.md).

| Grade | Finding (corrected) | Pooled | Datasets (domains) | A new dataset would land |
|---|---|---|---|---|
| A | Among people who stayed, those who answer more in the first two weeks answer more in the next two | rho 0.61 (0.55 to 0.67) | 13 (7) | 0.45 to 0.74 |
| A | Among people who stayed, the week-1 answer rate tells who answers under half in weeks 2 to 4 | AUROC 0.86 (0.81 to 0.90) | 5 (4) | 0.80 to 0.91 |
| A | A person's past rate on self-set intentions tells whether the next one is carried out | AUROC 0.76 (0.66 to 0.83) | 8 (3) | 0.52 to 0.90 |
| A | Among people who stayed, follow-through in the first two weeks goes with follow-through in the next two | rho 0.59 (0.41 to 0.73) | 7 (3) | 0.07 to 0.86 |
| B | The week-1 answer rate tells who is gone by day 28 | AUROC 0.85 (0.72 to 0.92) | 4 (4) | 0.49 to 0.97 |
| C | Within one person, the past rate tells which day they follow through | AUROC 0.42 (0.35 to 0.49) | 6 (2) | no signal |
| C | Rated intention strength tells which intention will be carried out | AUROC 0.60 (0.43 to 0.74) | 2 (2) | too few |

The three A results keep clear of "no effect" when any one dataset or any one domain is left out. For comparison, the uncorrected answer-rate correlation was 0.71: dropout inflated it, by about 0.1.

What this says:

- **Engagement is a stable difference between people, and not only because some leave.** With dropouts removed the correlation is 0.61 across 13 datasets in 7 domains.
- **The data say who, not when.** Across people, the past rate predicts follow-through. Within one person it carries no day-level signal (the value below 0.5 is a by-product of the measure, not a reversed effect).
- **Silence means different things in different studies.** After three unanswered asks in a row, with at least two more weeks of asks to come, the share who never answer again is 0 to 2% in six studies and 41 to 77% in the other seven. There is no general "three misses" rule; it depends on the setting.
- **Intention strength: inconclusive.** With Leichter Leben removed (its strength rating is also its target), two datasets remain. In each, people who rate their intentions stronger carry out more of them (rho 0.33 and 0.28), the direction the published literature reports; pooled over two datasets the interval is too wide to conclude anything.

**Randomized moves.** There are 84 arm-against-control comparisons in 12 trials. Within-person trials are estimated with the weighted, centered least-squares method standard for such designs, using only decision points that were actually randomized; on HeartSteps this gives +0.15 log steps (-0.00 to 0.30), close to the published 0.13. For the gym megastudy we report the original authors' own coefficients, because our re-analysis did not reproduce them (correlation 0.52; [T6.md](../results/T6.md)). After correction for multiple testing 18 comparisons survive: 15 arms of the megastudy, which share one control group, and 3 others. The 3 are two notification wordings in an alcohol app (app opened in the next hour) and a team-of-three gym incentive while it was paid. The evening planning prompt, which cleared the bar in the first version, does not once only its randomized days are used.

![Every move, ranked by effect](fig6_moves.png)

*Figure 6. Every randomized move, as a standardized effect with its 95% interval; bigger dots mean more people. Three panels because the sources cannot be put in one ranking: published summaries, our estimates from each trial's public data, and the 53 arms of the gym megastudy as estimated by its authors. Most intervals in panel B include zero.*

### 3.4 Language-model coaches

An arXiv search found about twenty human-subject studies; eight were read in full.

| Study | People, length | Result |
|---|---|---|
| Career-goal coach vs questionnaire vs nothing (Schimpf, Voigt, Bohné 2026) | 517, one session, 2 weeks | Coach beat nothing by 0.33 SD on self-rated progress and tied the questionnaire (0.08 SD apart). Its edge was felt accountability, which had faded by week 2. |
| Five versions of a goal-setting chatbot (Schimpf et al. 2026) | 543, one session | Guidance made goals more specific. The most elaborate version lowered intention to act. |
| Exercise coach chat vs the same app with forms (Jörke et al. 2025) | 54, 4 weeks | Both arms +1,680 steps a day. No difference. Users credited the plan, the progress display and the notifications. |
| AI peer vs human peer vs alone | 280, 6 months | Steps rose while the AI peer was on. Nothing remained three months after. |
| Personalized energy-saving messages (Li et al. 2026) | 233, 5 weeks | 0.25 SD less electricity than plain feedback while messages continued. |
| Chatbot vs printed material vs one AI message (Sehgal et al. 2025) | 1,297 and 915, 45 days | Intentions rose at once. At 45 days nothing remained. |
| One advice conversation | 6,474, 2 to 3 weeks | Most said they followed the advice. No gain in well-being. |
| Four weeks of daily chatbot use (Fang et al. 2025) | 981, 4 weeks | Assigned conditions made no difference. Heavier voluntary use went with more loneliness (correlation). |

Two older trials used automated coaches that were not language models: a fully automated diabetes-prevention app did no worse than a human-led program at 12 months (31.7% against 31.9% reaching the goal, 368 people), and a scripted chatbot raised self-rated goal attainment about as much as human coaches did in a separate trial.

Read together: behavior moves when the model writes a specific, personal prompt about a tracked behavior. It does not move because a conversation took place. We found no adequately powered trial in which a language-model coach beat a structured non-conversational control on measured behavior beyond five weeks.

### 3.5 Retention: what consumer products know

![The retention gap](fig5_retention.png)

*Figure 5. Share of users active on a given day. The first two are company figures (daily over monthly users); the last two are from a usage panel of 93 mental-health apps. The measures differ, so read orders of magnitude only.*

In a language app, a game or a feed, the behavior the company wants happens inside the app, so returning is the goal. In coaching the behavior happens in the person's life, and opening the app is only a means. We found no study showing that in-app retention mechanics alone produce lasting change outside the app.

Some mechanics do have trial evidence on real behavior, when they count the real-world action:

| Mechanism | Evidence on real behavior | Verdict |
|---|---|---|
| Streak with allowed misses | A 7-day goal with two skips: up to 20% more steps than a strict goal. Showing a broken streak lowers engagement unless it can be repaired. | Use, with slack and repair |
| Small cash bonus for returning after a missed workout | One arm of 53 in the gym megastudy, and the top one in the original authors' analysis: +0.40 visits a week (+27%). It was an incentive, not a prompt, and the authors warn that top arms in a megastudy are overestimated. Our own re-analysis did not reproduce their coefficients, so we report theirs. | One estimate, likely too high |
| Small-group competition | +920 steps a day over 24 weeks; the only arm still ahead after the game ended | Use, opt-in |
| A person who sees your progress | Completion odds about 1.65 times higher | Use |
| Points and badges | 0.42 SD while running, 0.15 fourteen weeks after | Keep thin |
| Lottery and surprise rewards | Never beat a fixed reward of equal value in health trials | Avoid |
| Endless feed, autoplay | No benefit; users report loss of control | Avoid |
| Maximizing time with the AI | Heavier voluntary use went with more loneliness | Avoid as a goal |

"Hooked" has two forms. People paid to leave a social network for a month were happier and used it less afterwards: that is use they do not endorse. The target is use people are glad of when asked, and a product can check it on itself: ask whether users would want it gone, count actions in their lives instead of minutes in the app, and see whether they return by choice after a pause.

## 4. Discussion

### 4.1 How large are the effects?

They fall into three groups. Small: one-off messages to everyone, and anything measured after it ended. Moderate and replicated across hundreds of studies: tracking, goals and plans, at 0.3 to 0.4 SD in the published literature. Largest: a person's sustained attention, on whether people stay in a program at all. In our own trial data the pattern is similar and weaker: outside one megastudy, three moves clear correction, and two of them are measured within the hour.

### 4.2 What this does not cover

Product design principles and the leadership-growth case were removed from this paper: they go past the populations and designs tested here. None of the 49 datasets is from a workplace, and no trial shows a language-model coach beating a structured app on measured behavior. The reasoning is kept, as product notes and not as findings, in [FOUNDATION.md](../literature/FOUNDATION.md) and [ENGAGEMENT.md](../literature/ENGAGEMENT.md).

### 4.3 Limitations

- **Not a systematic review** (section 2.3). A different search could change details.
- **Not pre-specified.** The pooled questions and the grading rule were chosen after seeing the data. [PROTOCOL.md](../docs/PROTOCOL.md) fixes them for the next run.
- **We could not reproduce the megastudy's coefficients.** With person-level change from a 52-week baseline and cohort fixed effects, ours correlate 0.52 with the authors'. We report theirs; the difference is unexplained.
- **Verification is uneven.** Thirteen foundation sources and most engagement sources were checked only against search text. This includes the planning meta-analyses, nudges at scale, feedback, the original habit study and all workplace-coaching figures. Open the source before quoting them.
- **Company figures** (retention ratios, streak experiments) are unaudited and were not seen at their original source.
- **Several language-model trials are preprints**, with short follow-up and self-rated outcomes.
- **The datasets**: 1 of 49 (StudentLife) could not be rebuilt on the review machine. The uncorrected rows in SYNTHESIS.md (marked there) are as computed on Dec 5. "Intention" covers three different things across datasets (self-set daily goals, deadlines, items saved for later). Levels of follow-through are not comparable between datasets. More in [REVIEW.md](../docs/REVIEW.md).
- **Figures 2 and 3 put different outcomes on one axis.** They show the pattern, not a ranking.

### 4.4 Open questions

Each is unanswered in the literature and answerable with a few hundred users.

| Question | State of the evidence |
|---|---|
| Does an AI coach change measured behavior over six months or more? | No trial. |
| Do follow-up check-ins keep the accountability a first conversation creates? | It faded within two weeks without them. The follow-up is untested. |
| Daily or weekly? | Barely tested head to head. |
| Does a person who sees the check-ins beat AI alone, and how little human time is enough? | The hybrid has never been tested against each alone. |
| Does a streak on a real-world growth behavior improve it over months? | Every streak result is from inside an app or from paid tasks. |
| Can a product hold high retention and real-world change together? | No causal evidence for any product. |
| Do the techniques transfer to work goals? | Job search is the one tested case outside health and study. |

## 5. Conclusion

Within the populations and designs tested (mostly health and study, mostly weeks), a handful of techniques work moderately and repeatedly, and their effects shrink when they stop. People stay in programs more often when another person is involved. A conversation with a language model has helped people make sharper plans and has not, so far, beaten a structured app on measured behavior. Whether any system changes measured behavior over months, and whether any of this transfers to work goals, has not been tested.

## References and materials

- Full source lists with verification tier per source: [FOUNDATION.md](../literature/FOUNDATION.md#sources) (53 sources) and [ENGAGEMENT.md](../literature/ENGAGEMENT.md#sources) (37 entries).
- Pooled results, grades and the 81 randomized comparisons: [SYNTHESIS.md](../results/SYNTHESIS.md), `synthesis.json`.
- Dataset pages, sources and licenses: [datasets/](../datasets/README.md).
- Known problems with the data and the plan to fix them: [REVIEW.md](../docs/REVIEW.md).
- Figures are generated by `scripts/figures.py` (vector files in `paper/`).
