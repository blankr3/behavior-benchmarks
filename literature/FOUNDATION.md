# Foundation: what is known to help people act on their goals

Dec 6, 2026. For anyone deciding whether, and on what, to build an AI harness for behavior: first for leadership growth inside organizations, later for any personal goal.

Two sources, kept apart throughout. **Our data**: the 49 public datasets in this repo, analyzed here ([SYNTHESIS.md](../results/SYNTHESIS.md), [T6.md](../results/T6.md), [VALIDITY.md](../results/VALIDITY.md)). **Literature**: published meta-analyses and trials. How each literature number was checked, and how far, is at the end and marked on every source.

Effect sizes are mostly given as *d*: the difference between groups in standard deviations. 0.2 is small, 0.5 medium. A *d* of 0.4 moves the average person from the 50th to about the 66th percentile.

## The case in one page

1. **Intentions matter, and leave a large gap.** Changing what people intend does change what they do, but by less: across 47 experiments, a medium-to-large rise in intention (d = 0.66) produced only a small-to-medium rise in behavior (d = 0.36). In our data, 18% and 38% of intentions people rated as strong were not carried out, in the two datasets where this can be measured. In physical activity, 46% of people who intend to act do not (Rhodes & de Bruijn 2013, 10 studies, 3,899 people; checked against the abstract as returned by search).
2. **A small set of techniques closes part of it, reliably.** Tracking progress toward a goal (d = 0.40, 138 studies), setting a specific goal (d = 0.34, 141 papers), and making a concrete plan (d = 0.27 to 0.66 across 642 tests; a few points in field trials). They work better together than alone, and better when someone else sees the progress.
3. **Almost everything stops working when it stops running.** In the largest field test (53 four-week programs against a placebo, 61,293 gym members), 45% of programs raised attendance while they ran, by 0.14 to 0.40 visits a week, and 8% left a measurable change in the four weeks after (2.5% would by chance). Experts and lay forecasters could not tell which would work and were about nine times too optimistic. Incentives leave a small trace at best. The lesson is not "nothing works". It is that behavior needs a system that stays on.
4. **Staying on is the hard part, and it is where people matter.** Popular mental health apps keep 3.3% of users at 30 days. Human support mainly buys persistence: across 22 trials the odds of completing a program were about 1.65 times higher with a guide, 12 points more people finishing. On results, guides without clinical training did about as well as clinicians.
5. **Coaching works, on the outcomes it has been measured on.** Workplace coaching shows effects of 0.36 to 0.74 across meta-analyses, including one restricted to 37 randomized trials. The weakness: outcomes are mostly self-rated, and coaching happens in sessions, with nothing in between.
6. **AI can now run the in-between.** In a 368-person trial (JAMA, 2025), people referred to a fully automated diabetes-prevention app did no worse at 12 months than those referred to a human-led program (31.7% vs 31.9% reaching the goal), and more of them started (93% vs 83%) and finished (64% vs 50%). In two separate trials with business students, a scripted chatbot coach and human coaches each raised self-rated goal attainment over their controls by similar amounts. Neither system was a language model.
7. **The conversation is not the active ingredient.** In the trials so far, a language-model coach has not beaten a well-built app with plans and reminders on measured behavior. What it adds is sharper plans and a feeling of being accountable: in the closest trial (517 adults, one conversation), goal progress two weeks later was 0.33 SD above no support and level with a written questionnaire, and the feeling of accountability had faded.
8. **So the foundation is the loop, not the nudge and not the chat**: a specific goal, a concrete plan, a scheduled ask, visible progress, and someone who notices silence. Each part is supported. What is not yet known, and what a company in this space would be first to measure well, is listed under "What nobody knows yet".

## What works

| Component | Literature | Our data | Confidence |
|---|---|---|---|
| **Tracking progress toward the goal** | d = 0.40 (0.32 to 0.48) on reaching goals, 138 studies, 19,951 people. Stronger when progress is written down or reported to others (Harkin 2016). Programs that combine self-monitoring with another self-regulation technique: 0.42 vs 0.26 (Michie 2009). | A person's follow-through rate is stable enough to track: first two weeks vs next two, rho 0.59 (8 datasets). | High |
| **A specific goal** | Two experiments in one course, 3,971 students, reported separately. Asked to set a *task* goal (how many practice exams to complete): +0.48 practice exams completed (0.07 to 0.87, on a control mean of 8.6) and +0.7 course points (-0.2 to 1.7). Asked to set a *performance* goal (a grade or exam score): -0.2 course points (-1.2 to 0.7). The paper's own conclusion is the same: task goals worked, performance goals did not. | High in the literature; in our data, for task goals only | | High that it helps inside a loop; alone, no |
| **A when-and-where plan** | Lab-heavy estimates: d = 0.65 (94 tests, 2006); d = 0.27 to 0.66 (642 tests, 2024). Field: +4.2 points for a one-time action (flu shot, when the prompt asked for a date and time), a precise null for repeated gym visits (877 members), +15% job applications among 1,100 job seekers. | An evening planning prompt: +1.4 points of next-day study (-0.7 to 3.6), 356 children, on the days it was randomized. (An earlier +3.7 included days whose randomization probability is not in the data.) | High for one-time actions; modest for repeated ones |
| **Being asked (push)** | An 8 pm notification multiplied app opening in the next hour by 3.5 (2.9 to 4.3). Text messages: d = 0.33 across 19 trials; medication adherence odds 2.1 times higher (1.7 after adjusting for selective publication; mostly self-reported). | Same trial in our format: 3.6% open unprompted, 12.6% when notified. | High that it gets a response now. See limits below |
| **Human support** | Completing a program: about 1.65 times the odds with guidance, 12 points more people finishing (22 trials; an older review gives 2.76, not re-checked). Symptoms improve a little more (0.1 to 0.2 SD), a gap that closes by 6 to 12 months. On symptoms, non-clinician guides did about as well as clinicians (3 comparisons); whether they also raise completion is not established (odds 1.58, interval 0.51 to 4.92). Dropout in app trials is lower with human feedback. | The one dataset with a human coach texting is the only one where people came back after going silent: after 3 unanswered messages, 56% answered the next, vs 4% to 44% for apps and bots. 26 people; a hint, not a finding. | High that it keeps people in; moderate that it improves outcomes |
| **Coaching at work** | Effects of 0.43 (coping) to 0.74 (goal-directed self-regulation), 18 studies; 0.36 on organizational outcomes, 17 studies; a significant effect in 37 randomized trials. Internal coaches did better than external; format (in person or remote) made no difference. The 0.36 figure covers professional coaches only (manager and peer coaching left out), and coaching that used feedback from several raters showed smaller effects. | None: no workplace dataset is public. | Moderate: consistent, but mostly self-rated outcomes |

## What does not work, or does not last

| Thing | Evidence |
|---|---|
| **Raising motivation or persuading, on its own** | Intentions do matter causally (0.66 SD of intention gives 0.36 SD of behavior), so this is a gap, not a null. Our data: four persuasion styles in a smoking-cessation coach all showed no effect. On rated intention strength our data are inconclusive: three datasets, one of which (Leichter Leben) uses the rating as its own target. |
| **One-off nudges at scale** | Nudges published in journals average +8.7 points; the same kind of nudge run by government units on 23 million people averages +1.4. About 70% of that difference is selective publication. After correcting a 200-study meta-analysis for it, little or no average effect remains, though some nudges clearly work. |
| **Incentives, after they end** | They work while paid. Afterwards a small trace remains (about 0.1 SD; a few hundred steps a day, with only 4 of 18 studies individually showing a lasting benefit). Our data: a team-of-three gym incentive doubled visits for three weeks (+0.68 a week), then +0.0. |
| **Notifications as a way to keep people** | In the alcohol-app trial, notifications raised opening in the next hour from 3.6% to about 13%, but time to quitting the app did not differ significantly (median 11 days with notifications, 7 without; p = .42; the comparison was underpowered). A tailored push raised next-day engagement by 3.9% in relative terms. Prompts get today's response; they do not buy retention. |
| **Feedback, unconditionally** | Feedback improves performance on average (d = 0.41), but over a third of feedback interventions made it worse. It helps when it is about the task and hurts when it is about the person. |
| **Sensors, as a requirement** | In a weight-loss program, giving people a wearable in place of logging on a website gave *less* weight loss at 24 months (3.5 kg vs 5.9 kg; 471 adults aged 18 to 35). No adequately powered trial shows that sensor-timed prompts beat scheduled ones. |

## The design questions

**Should there be a daily check-in?** Yes, with the caveat that daily-versus-weekly has barely been tested head to head. What exists: one small exploratory trial (77 people) sent notifications daily, occasionally, or at sensor-chosen moments. The daily and sensor-timed groups viewed and acted on more notifications in total, having been sent about twice as many; the share viewed and use of the app did not differ, and sensor timing did no better than daily. Across hundreds of experience-sampling studies, asking more often did not lower answer rates. In our data, people in studies keep answering daily asks for months: 82% in week 1 to 68% in week 12 in a year-long exercise study, 90% to 84% over 12 weeks of study diaries. Outside studies the picture is harsher (the alcohol app: 20% in week 1, 8% in week 5), which is the retention problem, not a frequency problem.

**Push or pull?** Push, with pull available. No trial randomizes one against the other, because pull cannot be assigned. But unprompted use is rare (3.6% in the one place we can measure it), and prompting reliably produces a response. Keep prompts few: in one trial (44 people) walking suggestions raised steps by 107% on day 1, averaged +24% over six weeks, and could no longer be detected by day 29; in another the effect held steady for 30 days. Fatigue is real in some settings and unmeasured in most.

**Is sensing needed?** No. The core techniques were established with self-report. Sensing has not been shown to add to behavior change, and in the one long trial, replacing self-report logging with a wearable did worse. It earns a place where it removes effort (not having to log) or where the behavior leaves a trace anyway. For leadership goals, the traces are calendars and messages, not steps.

**Human or AI?** The evidence says: AI for the routine, a human for staying power, and the human need not be a clinician. Automated programs have done as well as human-led ones in the two comparisons that exist; one tested referral and allowed a 15-point margin, the other compared two separate trials on self-rated outcomes, and neither used a language model. Human contact has its clearest effect on whether people stay. Nobody has tested the hybrid against each alone.

**What is the conversation for?** This is the newest piece and the least tested. The closest study to this product is a preregistered three-arm trial of a language-model career coach (Schimpf, Voigt & Bohné 2026, a preprint): 517 employed adults randomized to one goal-setting conversation with the coach (about 22 minutes), a written questionnaire covering the same topics, or nothing; 323 reported back two weeks later.

- The coach beat no support on self-rated goal progress: d = 0.33 (p = .016).
- The questionnaire came close (d = 0.24 against no support, p = .076), and coach and questionnaire did not differ (d = 0.08, p = .54). Structured reflection does most of the work, whoever delivers it.
- What the conversation added was the feeling of being accountable to someone, and that feeling carried its advantage over the questionnaire (indirect effect 0.15, 95% interval 0.04 to 0.31). Goals set with the coach were also more specific.
- The accountability faded: two weeks after a single conversation, it had dropped significantly and no longer differed from the questionnaire.

Read together with the rest: the active ingredients are the specific plan, the tracking and the sense that someone is watching. A conversation is a good way to make the plan and to create that sense, and one conversation is not enough to keep it. That is the argument for follow-up check-ins, and the untested step is whether they sustain it. Limits: one session, two weeks, self-rated progress, online panel, 37.5% of those randomized not in the analysis.

**How long until it is a habit?** Longer than people think and very variable: 18 to 254 days in the original study, medians around two months and means of three to five in a 2024 review, mostly for simple health behaviors. Missing one day reportedly did not matter (not re-checked in the original paper). A harness should be planned in months.

## Language-model coaches: the trials so far

An arXiv search on Dec 6, 2026 found about twenty human-subject studies of language-model coaches; eight were read in full. The ones that bear on the design:

| Study | Design | What happened |
|---|---|---|
| Schimpf, Voigt, Bohné 2026 | 517 employed adults; one coaching conversation vs written questionnaire vs nothing; 2 weeks; preregistered | Coach beat nothing on self-rated goal progress (0.33 SD) and tied the questionnaire. Its edge was felt accountability, which faded within the two weeks. |
| Schimpf et al. 2026 (CHI) | 543 adults; five versions of a goal-setting chatbot; one session; preregistered | Guidance and feedback made goals and plans much more specific. The most elaborate bot *lowered* intention to act compared with the plain one. |
| Jörke et al. 2025 ("Bloom") | 54 adults; 4 weeks; coach chat plus written plans and notifications vs the same app with forms and template notifications; steps from a watch | Both arms rose (+1,680 steps a day). No difference between them. People named the plan, the progress display and the notifications as what held them accountable, not the chat. Time in the app fell about threefold over four weeks even with the coach. |
| "When workout buddies are virtual" 2026 | 280 students; 6 months; AI peer vs human peer vs alone; steps from the phone | AI peers raised steps while switched on. Nothing remained three months after switching off. 54% lost to the main measure. |
| Kumar et al. 2024 | 54 adults; 3 weeks; mindfulness exercises with or without two chatbots; preregistered | A sociable bot that introduced the exercise: 18% more exercises started. A reflection bot that raised intentions in a one-session test did nothing for behavior over three weeks. |
| Li et al. 2026 | 233 dormitory residents; 5 weekly messages; personalized action suggestions vs plain feedback; metered electricity | 0.25 SD less use than plain feedback, holding through week 5 while messages continued. About $8 per person. |
| Sehgal et al. 2025 (two trials) | 1,297 and 915 adults; short chatbot vs printed materials vs a single AI message | Chatbots raised intentions at once; at 45 days nothing remained and behavior had not changed. A single message did as well as a conversation. |
| "People readily follow personal advice from AI" 2025 | 6,474 UK adults; one 20-minute advice conversation vs chatting about hobbies; 2 to 3 weeks | 75 to 79% said they followed the advice (55% in the comparison). No improvement in well-being. |
| Fang et al. 2025 (MIT, OpenAI) | 981 adults completing 4 weeks of daily ChatGPT use; preregistered | The assigned conditions made no difference. People who chose to use it more reported more loneliness and dependence (a correlation). |

What this adds up to:

- **Behavior moves when the model writes a specific, personal prompt about a tracked behavior** (electricity, exercise starts, phone use). It does not move because a conversation took place.
- **Against a well-built app with plans and reminders, a conversational coach has shown no advantage on behavior.** Its measured contributions are sharper goals and plans, a sense of being accountable, and more time in the app.
- **Effects stop when the system stops**, as everywhere else in this report.
- **One-session results mislead.** Intentions rise at once and are gone in weeks; a bot that looked good in one session did nothing over three weeks.
- **More is not better.** Elaborate guidance lowered intention to act; heavy voluntary chat use went with worse well-being.
- **Not found:** any adequately powered, preregistered trial in which a language-model coach beat a structured non-conversational control on measured behavior beyond five weeks, any trial that randomizes system-initiated against user-initiated contact, or any retention curve from unpaid users.

For the design, this moves weight from the conversation to what surrounds it: the plan it produces, the progress it shows, the follow-up it sends, and who else can see. How to make that surrounding structure something people return to is the subject of [ENGAGEMENT.md](ENGAGEMENT.md).

## If the effects are small, should this be built?

The effects are not all small. Sorting them:

- **Small**: one-off messages to everyone (1.4 points), and anything measured after the intervention ended.
- **Moderate, and replicated across hundreds of studies**: tracking, goal-setting and planning, at 0.3 to 0.4 SD. In medicine and education, effects of this size are routinely acted on.
- **Largest**: sustained support by a person, on whether people stay at all.

What this rules out is a product whose value is clever notifications. What it supports is a product that keeps the moderate techniques running for months at low cost and puts human attention where people are slipping. Three further reasons the averages understate the opportunity:

1. **Averages hide people.** After correcting nudge studies for publication bias, the average effect is near zero but the spread between studies is very large: some combinations of person and intervention work well. Our data show who engages is predictable from week 1 (AUROC 0.91 across 10 datasets). Knowing where to spend effort is half the value.
2. **Persistence compounds.** Every trial above ran for weeks. A system that stays on is a different thing from a four-week program, and it has not been tested at length because, until recently, it needed a paid human.
3. **The market already pays for the weaker version.** Organizations buy coaching, delivered in sessions with nothing in between, on the strength of 0.4 to 0.7 SD in mostly self-rated outcomes. A harness adds the daily layer, and can measure behavior instead of opinion.

The honest risk: no one has yet shown that a language-model coach changes measured behavior over months. That is the claim to test first, in our own users.

## For leadership growth specifically

- The supporting evidence is the workplace coaching literature (three meta-analyses above) plus the general techniques. None of the 49 datasets is from a workplace.
- Internal coaches outperformed external ones, and remote did as well as in person. Both favor a tool that lives inside the organization.
- Goal-directed self-regulation is the outcome coaching moves most (0.74). That is the outcome this harness is built around.
- Group and public goals strengthen goal-setting. A leadership cohort provides both.
- What is missing is behavioral measurement. Coaching trials ask people how they are doing. A harness that records what a leader committed to and did, week by week, would produce evidence the field lacks.

## What nobody knows yet

Each of these is unanswered in the literature and answerable with a few hundred users.

| Question | Why it is open |
|---|---|
| Does an AI coach change measured behavior over 6+ months? | Trials are short, pre-language-model, or self-rated. The one language-model trial is a single session with a two-week self-rated follow-up. |
| Do follow-up check-ins keep the accountability a first conversation creates? | In that trial it faded within two weeks with no follow-up. Nobody has tested the follow-up. |
| Daily or weekly check-ins? | One randomized trial exists (weight tracking), result not located. |
| Does a human who sees the check-ins beat AI alone, and how little human is enough? | Hybrid has never been tested against each alone. |
| Which day will a given person slip? | Our data predict *who* follows through, not *when* ([REVIEW.md](../docs/REVIEW.md), item 2). |
| Do the techniques transfer to work goals? | Nearly all trials are health or study. Job search is the exception: job-search programs raise the odds of employment 2.67 times overall (47 programs), and only those that combine skills with motivation work. |
| When do prompts wear out? | Two trials, opposite answers. |

## How this was checked

**Our data.** Every number is produced by code in this repo from the datasets' own files, with 95% intervals by resampling people. Randomized comparisons were corrected for how many were tested ([SYNTHESIS.md](../results/SYNTHESIS.md)). Limits are in [REVIEW.md](../docs/REVIEW.md); 48 of 49 datasets were rebuilt on the review machine on Dec 6; the first version's pooled numbers were inflated by dropout and are superseded by [REVISION.md](../results/REVISION.md).

**Literature.** Checked on Dec 6, 2026, in three tiers, marked on each source below.

- **[F] Full text read** (27 sources): every number compared with the paper's own text on PubMed Central or arXiv.
- **[A] Abstract read** (13): compared with the abstract on PubMed.
- **[S] Search text only** (the rest): the publisher's site could not be opened from the review machine, so the number was compared with abstract text returned by web search. This covers the planning meta-analyses (0.65; 0.27 to 0.66), the job-application trial (+15%), nudges at scale (8.7 vs 1.4 points; 70%), feedback (0.41; over a third), habit days in the original study, and all workplace-coaching figures. Open the DOI before quoting any of these.

The full-text pass changed eleven statements in this report, mostly by narrowing them: what a trial compared, in whom, and how sure the result is. An earlier version dropped "half of people with an intention fail to act" as untraceable; it is restored above with its source. Sheeran 2002 is cited for a similar figure (47%) across health behaviors; that paper could not be opened from the review machine. Two cautions on figures that circulate: one meta-analysis of just-in-time interventions reports effects of 1.65 SD, which stricter reviews do not reproduce (0.15); and the HeartSteps overall effect of 14% has p = .06.

### Sources

[F] full text read, [A] abstract read, [S] search text only; ‡ preprint, not peer reviewed.

- Abel, Burger, Carranza, Piraino 2019. Plan-making prompts and job search. *AEJ: Applied* 11(2):284. doi:10.1257/app.20170566 [S]
- Baumeister, Reichler, Munzinger, Lin 2014. Guidance in internet-based interventions. *Internet Interventions* 1(4):205. doi:10.1016/j.invent.2014.08.003 [S]
- Baumel, Muench, Edan, Kane 2019. Objective engagement with mental health apps. *JMIR* 21(9):e14567. doi:10.2196/14567 [F]
- Bell, Garnett, Bao, Cheng, Qian, Perski, Potts, Williamson 2023. Notifications and engagement, micro-randomized trial. *JMIR mHealth uHealth* 11:e38342. doi:10.2196/38342 [F]
- Bidargaddi et al. 2018. Push notifications, micro-randomized trial. *JMIR mHealth uHealth* 6(11):e10123 [F]
- Carrera, Royer, Stehr, Sydnor, Taubinsky 2018. Limits of simple implementation intentions. *J Health Economics* 62:95. doi:10.1016/j.jhealeco.2018.09.002 [F]
- de Haan, Nilsson 2023. Coaching effectiveness, RCTs only. *Acad Manag Learn Educ*. doi:10.5465/amle.2022.0107 [S]
- DellaVigna, Linos 2022. RCTs to scale. *Econometrica* 90(1):81. doi:10.3982/ECTA18709 [S]
- Epton, Currie, Armitage 2017. Goal setting. *J Consult Clin Psychol* 85(12):1182. doi:10.1037/ccp0000260 [A]
- Gollwitzer, Sheeran 2006. Implementation intentions. *Adv Exp Soc Psychol* 38:69. doi:10.1016/S0065-2601(06)38002-1 [S]
- Harkin et al. 2016. Monitoring goal progress. *Psychol Bull* 142(2):198. doi:10.1037/bul0000025 [A]
- Head, Noar, Iannarino, Harrington 2013. Text messaging interventions. *Soc Sci Med* 97:41 [A]
- Jakicic et al. 2016. Wearable technology and weight loss (IDEA). *JAMA* 316(11):1161. doi:10.1001/jama.2016.12858 [F]
- Jones, Woods, Guillaume 2016. Workplace coaching. *J Occup Organ Psychol* 89(2):249. doi:10.1111/joop.12119 [S]
- Jones et al. 2019. EMA compliance in substance users. *Addiction* 114(4):609. doi:10.1111/add.14503 [F]
- Karyotaki et al. 2021. Guided vs unguided internet CBT. *JAMA Psychiatry* 78(4):361 [F]
- Klasnja et al. 2019. HeartSteps. *Ann Behav Med* 53(6):573. doi:10.1093/abm/kay067 [F]
- Kluger, DeNisi 1996. Feedback interventions. *Psychol Bull* 119(2):254. doi:10.1037/0033-2909.119.2.254 [S]
- Koelen et al. 2022. Human vs technological guidance. *Clin Psychol Rev* 96 [A]
- Lally, van Jaarsveld, Potts, Wardle 2010. Habit formation. *Eur J Soc Psychol* 40(6):998. doi:10.1002/ejsp.674 [S]
- Leung et al. 2022. Non-clinician guidance. *JMIR* 24(6):e36004 [F]
- Liu, Huang, Wang 2014. Job search interventions. *Psychol Bull* 140(4):1009. doi:10.1037/a0035923 [A]
- Luong et al. 2021. Financial incentives and physical activity. *Am J Health Promot* 35(2):236 [A]
- Maier et al. 2022. No evidence for nudging after adjusting for publication bias. *PNAS* 119(31):e2200300119 [F]
- Mathioudakis et al. 2025. AI-led vs human-led diabetes prevention program. *JAMA* 334:2079 [F]
- Mertens, Herberz, Hahnel, Brosch 2022. Effectiveness of nudging. *PNAS* 119(1):e2107346118 [F]
- Michie, Abraham, Whittington, McAteer, Gupta 2009. Effective techniques, meta-regression. *Health Psychol* 28(6):690. doi:10.1037/a0016136 [A]
- Milkman, Beshears, Choi, Laibson, Madrian 2011. Planning prompts and vaccination. *PNAS* 108(26):10415 [F]
- Milkman et al. 2021. Megastudies. *Nature* 600:478. doi:10.1038/s41586-021-04128-4 [F]
- Mitchell et al. 2020. Financial incentives for physical activity. *Br J Sports Med* 54(21):1259 [A]
- Morrison et al. 2017. Timing and frequency of notifications. *PLoS ONE* 12(1):e0169162 [F]
- Musiat, Johnson, Atkinson, Wilksch, Wade 2022. Guidance and adherence. *Psychol Med* 52:229 [A]
- Rhodes, de Bruijn 2013. How big is the physical activity intention-behaviour gap? *Br J Health Psychol* 18(2):296. doi:10.1111/bjhp.12032 [S]
- Royer, Stehr, Sydnor 2015. Incentives, commitments and habit formation. *AEJ: Applied* 7(3):51 [S]
- Fang et al. 2025. How AI and human behaviors shape psychosocial effects of chatbot use. arXiv:2503.17473 [F] ‡
- Jörke et al. 2025. Bloom: designing for LLM-augmented behavior change interactions. arXiv:2510.05449 [F] ‡
- Kumar et al. 2024. Large language model agents for improving engagement with behavior change interventions: mindfulness. arXiv:2407.13067 [F] ‡
- Li, Liu, Wang, Tong, Peng, Ji 2026. LLM-generated personalized nudges for improving pro-environmental behavior. arXiv:2604.03881 [F] ‡
- People readily follow personal advice from AI but it does not improve their well-being. 2025. arXiv:2511.15352 [F] ‡
- Schimpf, Maier, Wyrowski, Christoforakos, Feuerriegel, Bohné 2026. Supporting effective goal setting with LLM-based chatbots. CHI 2026, arXiv:2602.08636 [F]
- Sehgal et al. 2025. arXiv:2504.20519 and arXiv:2507.08211 [A] ‡
- When workout buddies are virtual: AI agents and human peers in a longitudinal physical activity study. 2026. arXiv:2602.01918 [F] ‡
- Schimpf, Voigt, Bohné 2026. AI-assisted goal setting improves goal progress through social accountability. arXiv:2603.17887 [F] ‡
- Sheeran, Listrom, Gollwitzer 2024. Implementation intentions in 642 tests. *Eur Rev Soc Psychol*. doi:10.1080/10463283.2024.2334563 [S]
- Sheeran 2002. Intention-behavior relations: a conceptual and empirical review. *Eur Rev Soc Psychol* 12(1):1. doi:10.1080/14792772143000003 [not opened: cited for the 47% figure as reported by reviewers]
- Sheeran, Webb 2016. The intention-behavior gap. *Soc Personal Psychol Compass* 10(9):503. doi:10.1111/spc3.12265 [not opened]
- Singh, Murphy, Maher, Smith 2024. Time to form a habit. *Healthcare* 12(23):2488. doi:10.3390/healthcare12232488 [F]
- Szaszi et al. 2022. No reason to expect large and consistent effects of nudges. *PNAS* 119(31):e2200732119 [F]
- Terblanche, Molyn, de Haan, Nilsson 2022. AI and human coaching compared. *PLOS ONE* 17(6):e0270255. doi:10.1371/journal.pone.0270255 [F]
- Thakkar et al. 2016. Text messaging for medication adherence. *JAMA Intern Med* 176(3):340. doi:10.1001/jamainternmed.2015.7667 [A]
- Theeboom, Beersma, van Vianen 2014. Does coaching work? *J Positive Psychol* 9(1):1 [S]
- Torous, Lipschitz, Ng, Firth 2020. Dropout in app trials for depression. *J Affect Disord* 263:413 [A]
- Webb, Sheeran 2006. Does changing intentions change behavior? *Psychol Bull* 132(2):249. doi:10.1037/0033-2909.132.2.249 [A]
- Wrzus, Neubauer 2023. EMA designs and compliance. *Assessment* 30(3):825. doi:10.1177/10731911211067538 [F]
- von Lützow et al. 2025. Just-in-time interventions for mental health. *BMJ Mental Health* [S]
- Wang, Miller 2020. Just-in-the-moment adaptive interventions. *Health Communication* 35(12):1531. doi:10.1080/10410236.2019.1652388 [S]
