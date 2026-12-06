# Closing the gap between intention and action: a review of the evidence, and a pooled analysis of 49 public datasets

> **⚠ Under revision (Dec 6, 2026).** Two independent reviews found serious problems in the claims and methods here. Read [GAPS.md](GAPS.md) before citing or acting on any result.

**Ron Blank and Erez Abutbul**, Carter

Dec 6, 2026. Working paper, not peer reviewed.

*The literature search, data analysis and drafting were done with an AI assistant. The authors are responsible for the content.*

## Summary

**Question.** What reliably helps people act on goals they already hold, and what does that imply for an AI coaching system?

**What we did.** Two things, kept apart. (1) A review of published meta-analyses and randomized trials on goal pursuit, digital programs, coaching, language-model coaches and high-retention consumer products: about 90 sources, each marked by how far it was checked. (2) A pooled analysis of 49 public behavioral datasets (about 687,000 people, 9.7 million events) put into one event format in this repository.

**What we found.**

1. Wanting is not enough. Raising intention by 0.66 standard deviations (SD) raises behavior by 0.36.
2. A small set of techniques works at 0.3 to 0.4 SD across hundreds of studies: a specific goal, a concrete plan, tracked progress, a prompt to act, and another person who sees.
3. Nearly every effect shrinks or disappears when the mechanism is switched off.
4. Who engages is stable and visible in the first week; what people say about how strongly they intend does not predict what they do.
5. In the trials so far, a language-model coach has not beaten a well-built app with plans and reminders on measured behavior. Its measured contribution is sharper plans and a short-lived feeling of accountability.
6. The mechanics of high-retention products change real behavior only when they are attached to the real-world action, and several should be left out.

**Conclusion.** The evidence supports a loop that keeps running, more than any single nudge or conversation (Figure 1). The claim nobody has yet tested is that a language-model coach changes measured behavior over months.

![The loop: five parts, each with evidence](paper/fig1_loop.png)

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

The tier of each source is marked in the reference lists of [FOUNDATION.md](FOUNDATION.md) and [ENGAGEMENT.md](ENGAGEMENT.md). The full-text pass changed eleven statements, mostly by narrowing them. One widely repeated figure ("half of people with an intention fail to act") could not be traced and was dropped.

### 2.2 The datasets

Forty-nine public datasets from 17 domains (exercise, study, sleep, substance use, mental health, reading, coaching conversations and others) were converted to one format: one row per event, of eight kinds (intention, opportunity, prompt, report, behavior, measure, turn, outcome). Sixteen datasets have both intentions and behavior, 15 have prompts, 23 have self-reports. Details: [README.md](README.md) and one page per dataset in [datasets/](datasets/README.md).

For each question a dataset could answer, we computed one estimate per dataset with a 95% interval by resampling people. Estimates were pooled with a random-effects model (DerSimonian-Laird with the Knapp-Hartung adjustment; correlations on the Fisher z scale, AUROC on the logit scale). We report the pooled estimate, how much datasets disagree (I²), and the 95% prediction interval: where a new dataset would be expected to land. Results were graded:

- **A**: 5 or more datasets from 3 or more domains, and both intervals leave out "no effect".
- **B**: 3 or more datasets and the pooled interval leaves it out, but a new dataset could show nothing.
- **C**: too few datasets, or the pooled interval includes "no effect".

Eighty-one randomized arm-versus-control comparisons from 11 trials in the collection were corrected for multiple testing (Benjamini-Hochberg, false discoveries held to 5%). Code: `scripts/synthesis.py`; full tables: [SYNTHESIS.md](SYNTHESIS.md).

### 2.3 What this paper is not

It is a structured narrative review, not a systematic review: there was no registered protocol, one reviewer screened, and risk of bias was not scored study by study. We did not pool the published literature ourselves; the literature effect sizes are those reported by the cited meta-analyses. The only pooling we did is on the 49 datasets.

## 3. Results

### 3.1 What moves behavior

![How much each approach moves behavior](paper/fig2_effects.png)

*Figure 2. Effects reported by published meta-analyses and trials, in standard deviations. Rows measure different outcomes in different populations, so compare sizes roughly, not exactly. A dot without a line means the source interval was not retrieved.*

| Component | Evidence | Confidence |
|---|---|---|
| Tracking progress | 0.40 SD on reaching goals (138 studies, 19,951 people). Stronger when progress is recorded or seen by others. | High |
| A specific goal | 0.34 SD (141 papers). Stronger when difficult, public or shared by a group. Alone it does little: in our data, asking 3,971 students to set a goal changed grades by +0.02 points. | High inside a loop |
| A when-and-where plan | 0.27 to 0.66 SD across 642 tests, mostly laboratory. In the field: +4.2 points on a one-time action, nothing for repeated gym visits. In our data: +3.7 points of next-day study from an evening planning prompt. | High for one-time actions, modest for repeated |
| Being asked | A notification multiplied app opening in the next hour by 3.5. Text-message programs: 0.33 SD across 19 trials. | High for today's response |
| A person who sees | Odds of completing a program about 1.65 times higher with a guide (22 trials). Guides without clinical training did about as well as clinicians on results. | High for staying, moderate for outcomes |
| Coaching at work | 0.36 to 0.74 SD across three meta-analyses, one restricted to 37 randomized trials. Mostly self-rated outcomes. | Moderate |

What does not hold up: raising motivation alone (0.66 SD of intention buys 0.36 of behavior); one-off nudges at scale (8.7 points in journals, 1.4 points when government units ran them on 23 million people; near zero on average after correcting for selective publication); sensors as a requirement (in a 24-month weight-loss trial the wearable arm lost less weight than the website-logging arm, 3.5 kg against 5.9 kg).

### 3.2 Effects fade when the mechanism stops

![What is left after it stops](paper/fig3_fade.png)

*Figure 3. For eight programs or groups of programs, the effect after the program ended as a share of the effect while it ran. The "53 gym programs" row is a share of programs, not of effect size: 45% beat placebo during, 8% after. The walking game row is observational.*

This is the most consistent finding in the review. It holds for incentives, games, competitions, AI companions and reminders. In the largest field test (53 four-week programs, 61,293 gym members), experts could not predict which programs would work and were about nine times too optimistic.

The reading we take from it: behavior needs a system that stays on. A program that ends is a different thing from a practice that continues, and nearly all trials test the first.

### 3.3 What the 49 datasets add

![What our 49 datasets say, pooled](paper/fig5_pooled.png)

*Figure 4. Pooled correlations across people. Blue: the pooled estimate and its 95% interval. Orange: the 95% prediction interval for a new dataset. Where the orange line crosses zero, the next dataset could show nothing.*

| Grade | Finding | Pooled | Datasets (domains) |
|---|---|---|---|
| A | People who answer in the first two weeks answer in the next two | rho 0.71 (0.64 to 0.77) | 14 (7) |
| A | The week-1 answer rate tells who will go quiet in weeks 2 to 4 | AUROC 0.91 (0.87 to 0.94) | 10 (6) |
| A | Follow-through in the first two weeks goes with follow-through in the next two | rho 0.59 (0.43 to 0.71) | 8 (3) |
| B | A person's past follow-through rate tells which intention they will carry out | AUROC 0.72 (0.66 to 0.78) | 13 (4) |
| B | People who answer early follow through more later | rho 0.24 (0.07 to 0.39) | 7 (2) |
| C | Rated intention strength tells which intention will be carried out | AUROC 0.53 (0.24 to 0.80) | 3 (2) |

Three points for a builder:

- **The first week is informative.** Who will stay is visible early and the result holds across domains. Part of it is mechanical (someone who has already stopped is already quiet), but it is enough to know where to direct attention.
- **The data say who, not when.** Follow-through is stable between people. None of the datasets lets us predict which day a given person will slip.
- **Stated intention strength carries little.** Three datasets, which disagree even in direction. Ask what people will do and when, not how much they want it.

Of the 81 randomized comparisons, 32 had an interval that left out zero and 23 survived correction; 19 of those are arms of the same gym megastudy. The others: a notification (app opened in the next hour, +9 to 10 points), a team incentive (+0.68 gym visits a week while paid), a planning prompt (+3.7 points next-day study).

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

![The retention gap](paper/fig4_retention.png)

*Figure 5. Share of users active on a given day. The first two are company figures (daily over monthly users); the last two are from a usage panel of 93 mental-health apps. The measures differ, so read orders of magnitude only.*

In a language app, a game or a feed, the behavior the company wants happens inside the app, so returning is the goal. In coaching the behavior happens in the person's life, and opening the app is only a means. We found no study showing that in-app retention mechanics alone produce lasting change outside the app.

Some mechanics do have trial evidence on real behavior, when they count the real-world action:

| Mechanism | Evidence on real behavior | Verdict |
|---|---|---|
| Streak with allowed misses | A 7-day goal with two skips: up to 20% more steps than a strict goal. Showing a broken streak lowers engagement unless it can be repaired. | Use, with slack and repair |
| Prompt to come back after a miss | The best of 53 gym programs: +27% visits | Use |
| Small-group competition | +920 steps a day over 24 weeks; the only arm still ahead after the game ended | Use, opt-in |
| A person who sees your progress | Completion odds about 1.65 times higher | Use |
| Points and badges | 0.42 SD while running, 0.15 fourteen weeks after | Keep thin |
| Lottery and surprise rewards | Never beat a fixed reward of equal value in health trials | Avoid |
| Endless feed, autoplay | No benefit; users report loss of control | Avoid |
| Maximizing time with the AI | Heavier voluntary use went with more loneliness | Avoid as a goal |

"Hooked" has two forms. People paid to leave a social network for a month were happier and used it less afterwards: that is use they do not endorse. The target is use people are glad of when asked, and a product can check it on itself: ask whether users would want it gone, count actions in their lives instead of minutes in the app, and see whether they return by choice after a pause.

## 4. Discussion

### 4.1 If the effects are moderate, is it worth building?

The effects fall into three groups. Small: one-off messages to everyone, and anything measured after it ended. Moderate and replicated across hundreds of studies: tracking, goals and plans, at 0.3 to 0.4 SD, a size routinely acted on in medicine and education. Largest: a person's sustained attention, on whether people stay at all.

That rules out a product whose value is clever notifications or a pleasant chat. It supports a product that keeps the moderate techniques running for months at low cost and puts human attention where people are slipping. Until recently the "keeps running" part needed a paid person for every user. That is what has changed.

### 4.2 Design principles

1. **Build the loop first**: a specific goal, a when-and-where plan, a scheduled ask, visible progress, someone who notices silence.
2. **Ask on a schedule; keep asks few.** Unprompted use is rare (3.6% where we can measure it). Prompts get today's answer, not loyalty.
3. **Do not depend on sensors.** Use them where they remove effort.
4. **Use the conversation to make the plan specific and to make the person feel seen.** Do not count on it as the active ingredient, and follow it up: felt accountability from one conversation fades within two weeks.
5. **Put a person in view of the answers.** They need not be a clinician. Inside an organization, internal coaches did better than external ones.
6. **Count the real-world action.** Streaks, cohorts and the steering metric should all be about what people did, never about app opens.
7. **Forgive misses and invite people back.** The message after a miss matters most.
8. **Leave out** lotteries, surprise rewards, feeds, and time-with-the-AI as a target.
9. **Use week 1.** It shows who is at risk; direct human attention there.
10. **Plan in months.** Habit formation takes a median of about two months and often much longer.

### 4.3 The first case: leadership growth in organizations

Workplace coaching has the most direct support (0.36 to 0.74 SD), with two weaknesses a system like this addresses: coaching happens in sessions with nothing in between, and outcomes are self-rated. A leadership cohort also supplies, almost for free, the two ingredients that are hardest to manufacture elsewhere: peers who can see each other's progress, and a person inside the organization who notices.

The limit is plain: none of the 49 datasets is from a workplace, and nearly all trials of the core techniques are in health or study.

### 4.4 Limitations

- **Not a systematic review** (section 2.3). A different search could change details.
- **Verification is uneven.** Thirteen foundation sources and most engagement sources were checked only against search text. This includes the planning meta-analyses, nudges at scale, feedback, the original habit study and all workplace-coaching figures. Open the source before quoting them.
- **Company figures** (retention ratios, streak experiments) are unaudited and were not seen at their original source.
- **Several language-model trials are preprints**, with short follow-up and self-rated outcomes.
- **The datasets**: 22 of 49 could not be rebuilt on the review machine, so their numbers are as computed the day before. "Intention" covers three different things across datasets (self-set daily goals, deadlines, items saved for later). Levels of follow-through are not comparable between datasets. More in [REVIEW.md](REVIEW.md).
- **Figures 2 and 3 put different outcomes on one axis.** They show the pattern, not a ranking.

### 4.5 Open questions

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

A century of behavioral research and a few years of AI trials agree on more than their reputation suggests. A handful of techniques work, moderately and repeatedly. They stop working when they stop running. People stay when another person is watching. A conversation helps make the plan and does not replace the rest. An AI system's opening is to keep the whole loop running for months, cheaply, and to measure what people did. Whether that changes behavior over months is the experiment the field has not run.

## References and materials

- Full source lists with verification tier per source: [FOUNDATION.md](FOUNDATION.md#sources) (53 sources) and [ENGAGEMENT.md](ENGAGEMENT.md#sources) (37 entries).
- Pooled results, grades and the 81 randomized comparisons: [SYNTHESIS.md](SYNTHESIS.md), `synthesis.json`.
- Dataset pages, sources and licenses: [datasets/](datasets/README.md).
- Known problems with the data and the plan to fix them: [REVIEW.md](REVIEW.md).
- Figures are generated by `scripts/figures.py` (vector files in `paper/`).
