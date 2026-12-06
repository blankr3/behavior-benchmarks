# Foundation: what is known to help people act on their goals

Dec 6, 2026. For anyone deciding whether, and on what, to build an AI harness for behavior: first for leadership growth inside organizations, later for any personal goal.

Two sources, kept apart throughout. **Our data**: the 49 public datasets in this repo, analyzed here ([SYNTHESIS.md](SYNTHESIS.md), [T6.md](T6.md), [VALIDITY.md](VALIDITY.md)). **Literature**: published meta-analyses and trials. How each literature number was checked is at the end; anything not checked against the source's abstract is marked or left out.

Effect sizes are mostly given as *d*: the difference between groups in standard deviations. 0.2 is small, 0.5 medium. A *d* of 0.4 moves the average person from the 50th to about the 66th percentile.

## The case in one page

1. **The gap is real and large.** Getting people to want something more is not enough: across 47 experiments, a medium-to-large rise in intention (d = 0.66) produced only a small-to-medium rise in behavior (d = 0.36). In our data, 18% to 67% of intentions people rated as strong were not carried out.
2. **A small set of techniques closes part of it, reliably.** Tracking progress toward a goal (d = 0.40, 138 studies), setting a specific goal (d = 0.34, 141 papers), and making a concrete plan (d = 0.27 to 0.66 across 642 tests; a few points in field trials). They work better together than alone, and better when someone else sees the progress.
3. **Almost everything stops working when it stops running.** In the largest field test (54 programs, 61,293 gym members), 45% of programs raised attendance while they ran and 8% left any measurable change afterwards. Incentives leave a small trace at best. The lesson is not "nothing works". It is that behavior needs a system that stays on.
4. **Staying on is the hard part, and it is where people matter.** Popular self-help apps keep 3.3% of users at 30 days. Human support mainly buys persistence: the odds of completing a program are 1.7 to 2.8 times higher when someone guides them. The guide need not be a clinician.
5. **Coaching works, on the outcomes it has been measured on.** Workplace coaching shows effects of 0.36 to 0.74 across meta-analyses, including one restricted to 37 randomized trials. The weakness: outcomes are mostly self-rated, and coaching happens in sessions, with nothing in between.
6. **AI can now run the in-between.** In a 368-person trial (JAMA, 2025), a fully automated program matched a human-coach program on the 12-month outcome, with more people starting and finishing it. An AI coach matched human coaches on goal attainment across two parallel trials.
7. **The conversation is not the active ingredient.** In the trials so far, a language-model coach has not beaten a well-built app with plans and reminders on measured behavior. What it adds is sharper plans and a feeling of being accountable: in the closest trial (517 adults, one conversation), goal progress two weeks later was 0.33 SD above no support and level with a written questionnaire, and the feeling of accountability had faded.
8. **So the foundation is the loop, not the nudge and not the chat**: a specific goal, a concrete plan, a scheduled ask, visible progress, and someone who notices silence. Each part is supported. What is not yet known, and what a company in this space would be first to measure well, is listed under "What nobody knows yet".

## What works

| Component | Literature | Our data | Confidence |
|---|---|---|---|
| **Tracking progress toward the goal** | d = 0.40 (0.32 to 0.48) on reaching goals, 138 studies, 19,951 people. Stronger when progress is written down or reported to others (Harkin 2016). Programs that combine self-monitoring with another self-regulation technique: 0.42 vs 0.26 (Michie 2009). | A person's follow-through rate is stable enough to track: first two weeks vs next two, rho 0.59 (8 datasets). | High |
| **A specific goal** | d = 0.34 (0.28 to 0.41), 141 papers. Stronger when the goal is difficult, public, or shared by a group (Epton 2017). | Being asked to set a goal, with nothing else, did nothing for grades: +0.02 grade points (-0.04 to 0.07), 3,971 students. A goal alone is not the mechanism. | High that it helps inside a loop; alone, no |
| **A when-and-where plan** | Lab-heavy estimates: d = 0.65 (94 tests, 2006); d = 0.27 to 0.66 (642 tests, 2024). Field: +4.2 points for a one-time action (flu shot), a precise null for repeated gym visits (877 members), +15% job applications among 1,100 job seekers. | An evening planning prompt: +3.7 points of next-day study (1.3 to 6.3), 353 people. | High for one-time actions; modest for repeated ones |
| **Being asked (push)** | An 8 pm notification multiplied app opening in the next hour by 3.5 (2.9 to 4.3). Text messages: d = 0.33 across 19 trials; medication adherence odds 2.1 times higher. | Same trial in our format: 3.6% open unprompted, 12.6% when notified. | High that it gets a response now. See limits below |
| **Human support** | Completing a program: 1.65 to 2.76 times the odds with guidance; symptoms improve a little more (0.1 to 0.3 SD), a gap that closes by 6 to 12 months. Non-clinician guides did about as well as clinicians. Dropout in app trials is lower with human feedback. | The one dataset with a human coach texting is the only one where people came back after going silent: after 3 unanswered messages, 56% answered the next, vs 4% to 44% for apps and bots. 26 people; a hint, not a finding. | High that it keeps people in; moderate that it improves outcomes |
| **Coaching at work** | Effects of 0.43 (coping) to 0.74 (goal-directed self-regulation), 18 studies; 0.36 on organizational outcomes, 17 studies; a significant effect in 37 randomized trials. Internal coaches did better than external; format (in person or remote) made no difference. | None: no workplace dataset is public. | Moderate: consistent, but mostly self-rated outcomes |

## What does not work, or does not last

| Thing | Evidence |
|---|---|
| **Raising motivation or persuading** | The intention-to-behavior result above. Our data: four persuasion styles in a smoking-cessation coach all showed no effect; rated intention strength did not predict follow-through in 3 datasets, which disagree even in direction. |
| **One-off nudges at scale** | Nudges published in journals average +8.7 points; the same kind of nudge run by government units on 23 million people averages +1.4. About 70% of that difference is selective publication. After correcting a 200-study meta-analysis for it, little or no average effect remains, though some nudges clearly work. |
| **Incentives, after they end** | They work while paid. Afterwards a small trace remains (about 0.1 SD; a few hundred steps a day). Our data: a team-of-three gym incentive doubled visits for three weeks (+0.68 a week), then +0.0. |
| **Notifications as a way to keep people** | In the alcohol-app trial, notifications raised opening that evening but users with and without them left at the same rate. A tailored push raised next-day engagement by 3.9% in relative terms. Prompts get today's response; they do not buy retention. |
| **Feedback, unconditionally** | Feedback improves performance on average (d = 0.41), but over a third of feedback interventions made it worse. It helps when it is about the task and hurts when it is about the person. |
| **Sensors, as a requirement** | Adding a wearable to a weight-loss program that already had self-report logging gave *less* weight loss at 24 months (3.5 kg vs 5.9 kg, 471 people). No adequately powered trial shows that sensor-timed prompts beat scheduled ones. |

## The design questions

**Should there be a daily check-in?** Yes, with the caveat that daily-versus-weekly has barely been tested head to head. What exists: in one small trial (77 people), daily notifications beat occasional ones on engagement, and sensor-timed ones did no better than daily. Across hundreds of experience-sampling studies, asking more often did not lower answer rates. In our data, people in studies keep answering daily asks for months: 82% in week 1 to 68% in week 12 in a year-long exercise study, 90% to 84% over 12 weeks of study diaries. Outside studies the picture is harsher (the alcohol app: 20% in week 1, 8% in week 5), which is the retention problem, not a frequency problem.

**Push or pull?** Push, with pull available. No trial randomizes one against the other, because pull cannot be assigned. But unprompted use is rare (3.6% in the one place we can measure it), and prompting reliably produces a response. Keep prompts few: the effect of walking suggestions fell from +107% to an average +24% within six weeks in one trial, and held steady for 30 days in another. Fatigue is real in some settings and unmeasured in most.

**Is sensing needed?** No. The core techniques were established with self-report. Sensing has not been shown to add to behavior change, and in the one long trial it subtracted. It earns a place where it removes effort (not having to log) or where the behavior leaves a trace anyway. For leadership goals, the traces are calendars and messages, not steps.

**Human or AI?** The evidence says: AI for the routine, a human for staying power, and the human need not be an expert. Automated programs have matched human-led ones on outcomes in the two comparisons that exist. Human contact has its clearest effect on whether people stay. Nobody has tested the hybrid against each alone.

**What is the conversation for?** This is the newest piece and the least tested. The closest study to this product is a preregistered three-arm trial of a language-model career coach (Schimpf, Voigt & Bohné 2026, a preprint): 517 employed adults randomized to one goal-setting conversation with the coach (about 22 minutes), a written questionnaire covering the same topics, or nothing; 323 reported back two weeks later.

- The coach beat no support on self-rated goal progress: d = 0.33 (p = .016).
- The questionnaire came close (d = 0.24 against no support, p = .076), and coach and questionnaire did not differ (d = 0.08, p = .54). Structured reflection does most of the work, whoever delivers it.
- What the conversation added was the feeling of being accountable to someone, and that feeling carried its advantage over the questionnaire (indirect effect 0.15, 95% interval 0.04 to 0.31). Goals set with the coach were also more specific.
- The accountability faded: two weeks after a single conversation, it had dropped significantly and no longer differed from the questionnaire.

Read together with the rest: the active ingredients are the specific plan, the tracking and the sense that someone is watching. A conversation is a good way to make the plan and to create that sense, and one conversation is not enough to keep it. That is the argument for follow-up check-ins, and the untested step is whether they sustain it. Limits: one session, two weeks, self-rated progress, online panel, 37.5% of those randomized not in the analysis.

**How long until it is a habit?** Longer than people think and very variable: 18 to 254 days in the original study, medians around two months and means of three to five in a 2024 review, mostly for simple health behaviors. Missing one day did not matter. A harness should be planned in months.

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
| Which day will a given person slip? | Our data predict *who* follows through, not *when* ([REVIEW.md](REVIEW.md), item 2). |
| Do the techniques transfer to work goals? | Nearly all trials are health or study. Job search is the exception: programs that teach skills and build motivation raise the odds of employment 2.67 times. |
| When do prompts wear out? | Two trials, opposite answers. |

## How this was checked

**Our data.** Every number is produced by code in this repo from the datasets' own files, with 95% intervals by resampling people. Randomized comparisons were corrected for how many were tested ([SYNTHESIS.md](SYNTHESIS.md)). Limits are in [REVIEW.md](REVIEW.md); the main one here is that 22 of 49 datasets could not be rebuilt on the review machine, so their numbers are as computed on Dec 5.

**Literature.** Each claim was looked up on Dec 6, 2026 and compared with the abstract text of the source as returned by web search. The pages themselves could not be opened from the review machine (publisher and PubMed hosts were blocked), so this is an abstract-level check, not a full-text one. Numbers that could not be matched to an abstract were dropped or are marked below. Before quoting a figure externally, open the DOI.

Corrections this check made to commonly repeated figures: "half of people with an intention fail to act" could not be traced to a source and is not used; the 66-day habit figure is a median from a subset and comes from secondary sources; the just-in-time-intervention meta-analysis reports implausibly large effects (1.65) that stricter reviews do not reproduce (0.15); the HeartSteps overall effect of 14% has p = .06.

### Sources

Checked against the abstract unless marked †(secondary source only) or ‡(preprint, not peer reviewed).

- Abel, Burger, Carranza, Piraino 2019. Plan-making prompts and job search. *AEJ: Applied* 11(2):284. doi:10.1257/app.20170566
- Baumeister, Reichler, Munzinger, Lin 2014. Guidance in internet-based interventions. *Internet Interventions* 1(4):205. doi:10.1016/j.invent.2014.08.003
- Baumel, Muench, Edan, Kane 2019. Objective engagement with mental health apps. *JMIR* 21(9):e14567. doi:10.2196/14567
- Bell, Garnett, Bao, Cheng, Qian, Perski, Potts, Williamson 2023. Notifications and engagement, micro-randomized trial. *JMIR mHealth uHealth* 11:e38342. doi:10.2196/38342
- Bidargaddi et al. 2018. Push notifications, micro-randomized trial. *JMIR mHealth uHealth* 6(11):e10123
- Carrera, Royer, Stehr, Sydnor, Taubinsky 2018. Limits of simple implementation intentions. *J Health Economics* 62:95. doi:10.1016/j.jhealeco.2018.09.002
- de Haan, Nilsson 2023. Coaching effectiveness, RCTs only. *Acad Manag Learn Educ*. doi:10.5465/amle.2022.0107 (pooled effect size not retrieved)
- DellaVigna, Linos 2022. RCTs to scale. *Econometrica* 90(1):81. doi:10.3982/ECTA18709
- Epton, Currie, Armitage 2017. Goal setting. *J Consult Clin Psychol* 85(12):1182. doi:10.1037/ccp0000260
- Gollwitzer, Sheeran 2006. Implementation intentions. *Adv Exp Soc Psychol* 38:69. doi:10.1016/S0065-2601(06)38002-1
- Harkin et al. 2016. Monitoring goal progress. *Psychol Bull* 142(2):198. doi:10.1037/bul0000025
- Head, Noar, Iannarino, Harrington 2013. Text messaging interventions. *Soc Sci Med* 97:41
- Jakicic et al. 2016. Wearable technology and weight loss (IDEA). *JAMA* 316(11):1161. doi:10.1001/jama.2016.12858
- Jones, Woods, Guillaume 2016. Workplace coaching. *J Occup Organ Psychol* 89(2):249. doi:10.1111/joop.12119
- Jones et al. 2019. EMA compliance in substance users. *Addiction* 114(4):609. doi:10.1111/add.14503
- Karyotaki et al. 2021. Guided vs unguided internet CBT. *JAMA Psychiatry* 78(4):361
- Klasnja et al. 2019. HeartSteps. *Ann Behav Med* 53(6):573. doi:10.1093/abm/kay067
- Kluger, DeNisi 1996. Feedback interventions. *Psychol Bull* 119(2):254. doi:10.1037/0033-2909.119.2.254
- Koelen et al. 2022. Human vs technological guidance. *Clin Psychol Rev* 96
- Lally, van Jaarsveld, Potts, Wardle 2010. Habit formation. *Eur J Soc Psychol* 40(6):998. doi:10.1002/ejsp.674 (range from abstract; median †)
- Leung et al. 2022. Non-clinician guidance. *JMIR* 24(6):e36004
- Liu, Huang, Wang 2014. Job search interventions. *Psychol Bull* 140(4):1009. doi:10.1037/a0035923
- Luong et al. 2021. Financial incentives and physical activity. *Am J Health Promot* 35(2):236
- Maier et al. 2022. No evidence for nudging after adjusting for publication bias. *PNAS* 119(31):e2200300119
- Mathioudakis et al. 2025. AI-led vs human-led diabetes prevention program. *JAMA* 334:2079
- Mertens, Herberz, Hahnel, Brosch 2022. Effectiveness of nudging. *PNAS* 119(1):e2107346118
- Michie, Abraham, Whittington, McAteer, Gupta 2009. Effective techniques, meta-regression. *Health Psychol* 28(6):690. doi:10.1037/a0016136
- Milkman, Beshears, Choi, Laibson, Madrian 2011. Planning prompts and vaccination. *PNAS* 108(26):10415
- Milkman et al. 2021. Megastudies. *Nature* 600:478. doi:10.1038/s41586-021-04128-4
- Mitchell et al. 2020. Financial incentives for physical activity. *Br J Sports Med* 54(21):1259
- Morrison et al. 2017. Timing and frequency of notifications. *PLoS ONE* 12(1):e0169162
- Musiat, Johnson, Atkinson, Wilksch, Wade 2022. Guidance and adherence. *Psychol Med* 52:229
- Royer, Stehr, Sydnor 2015. Incentives, commitments and habit formation. *AEJ: Applied* 7(3):51
- Fang et al. 2025. How AI and human behaviors shape psychosocial effects of chatbot use. arXiv:2503.17473 ‡ (full text read)
- Jörke et al. 2025. Bloom: designing for LLM-augmented behavior change interactions. arXiv:2510.05449 ‡ (full text read)
- Kumar et al. 2024. Large language model agents for improving engagement with behavior change interventions: mindfulness. arXiv:2407.13067 ‡ (full text read)
- Li, Liu, Wang, Tong, Peng, Ji 2026. LLM-generated personalized nudges for improving pro-environmental behavior. arXiv:2604.03881 ‡ (full text read)
- People readily follow personal advice from AI but it does not improve their well-being. 2025. arXiv:2511.15352 ‡ (full text read)
- Schimpf, Maier, Wyrowski, Christoforakos, Feuerriegel, Bohné 2026. Supporting effective goal setting with LLM-based chatbots. CHI 2026, arXiv:2602.08636 (full text read)
- Sehgal et al. 2025. arXiv:2504.20519 and arXiv:2507.08211 ‡ (abstracts)
- When workout buddies are virtual: AI agents and human peers in a longitudinal physical activity study. 2026. arXiv:2602.01918 ‡ (full text read)
- Schimpf, Voigt, Bohné 2026. AI-assisted goal setting improves goal progress through social accountability. arXiv:2603.17887 ‡ (full text read)
- Sheeran, Listrom, Gollwitzer 2024. Implementation intentions in 642 tests. *Eur Rev Soc Psychol*. doi:10.1080/10463283.2024.2334563
- Singh, Murphy, Maher, Smith 2024. Time to form a habit. *Healthcare* 12(23):2488. doi:10.3390/healthcare12232488
- Szaszi et al. 2022. No reason to expect large and consistent effects of nudges. *PNAS* 119(31):e2200732119
- Terblanche, Molyn, de Haan, Nilsson 2022. AI and human coaching compared. *PLOS ONE* 17(6):e0270255. doi:10.1371/journal.pone.0270255
- Thakkar et al. 2016. Text messaging for medication adherence. *JAMA Intern Med* 176(3):340. doi:10.1001/jamainternmed.2015.7667
- Theeboom, Beersma, van Vianen 2014. Does coaching work? *J Positive Psychol* 9(1):1
- Torous, Lipschitz, Ng, Firth 2020. Dropout in app trials for depression. *J Affect Disord* 263:413
- Webb, Sheeran 2006. Does changing intentions change behavior? *Psychol Bull* 132(2):249. doi:10.1037/0033-2909.132.2.249
- Wrzus, Neubauer 2023. EMA designs and compliance. *Assessment* 30(3):825. doi:10.1177/10731911211067538
