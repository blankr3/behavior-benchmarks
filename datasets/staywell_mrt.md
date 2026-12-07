# staywell_mrt

StayWell at Home: daily CBT text messages, randomized or reinforcement-learned, with a daily mood question

| | |
|---|---|
| Domain | mental health |
| Design | micro-randomized trial (daily message category and time window) in a uniform-random arm, next to a reinforcement-learning arm; two phases |
| Size | 949 units (people or conversations), 125,379 events |
| Source | https://osf.io/ztbfh/ |
| License | none stated (commercial_ok: `unknown`) |
| Access | open download (OSF) |
| In this repo | no (license or size): `python3 -I scripts/build.py staywell_mrt` fetches and builds it |
| Cite | Arévalo Avalos MR, Xu J, Figueroa CA, Haro-Ramos AY, Chakraborty B, Aguilera A. The effect of cognitive behavioral therapy text messages on mood: A micro-randomized trial. PLOS Digital Health 3(2), e0000449 (2024). Protocol: Figueroa CA et al., JMIR Research Protocols 10(1), e23592 (2021). Data: OSF https://osf.io/ztbfh/. |

## In the standard format

| Kind | Events |
|---|---|
| prompt | 48,617 |
| report | 48,617 |
| measure | 28,145 |

Each unit is observed for a median of 60.3 days. Prompt rows where a prompt was sent: 83%. Asks answered: 58%.

**prompt: probability of prompting**

- `None`: 24,841
- `0.75`: 15,499
- `1.0`: 8,277

**prompt: arm**

- `skills`: 16,342
- `ba`: 16,185
- `ss`: 7,983
- `none`: 7,980

**report: asked by, counted as answered within**

- `bot, mood question 3 hours after the message (text reply)`: 48,617

**measure: construct**

- `mood`: 28,145

## What a reader must know

US adults (English or Spanish) in two phases of a 60-day text-message program: Phase I (Apr-Dec 2020, 395 people in the file) and Phase II (Dec 2020-Jun 2021, 561 ids, 554 with dated rows); 949 units. Each phase has a uniform-random arm (the MRT; the paper analyses 303 and 266 people; the file's random arms hold 197 and 266, so Phase I here is not the paper's full sample) and a reinforcement-learning arm (arm_policy "random" / "rl"). Units are phase:participant (2 ids appear in both phases and are kept as separate units). t = days since the unit's first message day, plus the clock time of the message. One prompt row per message day: arm = message category from the message code (ba = behavioral activation, skills = other coping skills, ss = social support, none = "(No message sent.)" in Phase II), content = the text, code = the native code (e.g. en-ht-skills-r-73: language, topic, category, r/nr = reflective or not, number), window_of_day = 9-12 / 12-15 / 15-18 from the send time. prompted = a message was sent (always true in Phase I). p_prompt: random arm Phase I 1.0 (category 0.5/0.5), Phase II 0.75 (four options 0.25 each, so P(any message) = 0.75); p_window 1/3; p_prompt None in the RL arm (its daily choice probabilities are not in the data). One report row per day: the mood question sent 3 hours after the message; answered = any reply; value = the first number in the reply (1-9 scale; a few replies say 10 or 7.5, kept as written; text-only replies give value None); latency = hours from the mood question (message time + 3 h) to the reply, Phase II only: in Phase I the reply time lost its hour in the spreadsheet (only minutes:seconds survive), so latency is None there and latency_mod_hour = the latency modulo whole hours (reply minutes:seconds minus the send minutes:seconds; 46% fall within 10 minutes, so most replies come in the first hour). A measure row (construct mood) carries each numeric reply. Phase I dates: Excel read day/month dates with day <= 12 as month/day; they are swapped back (checked against the day-by-day sequence). Phase II has gaps of missing days, kept as gaps. 7 Phase II ids whose only row has no date are dropped; 127 days with no message logged (empty or NA) get prompted None; participant ids with stray spaces are normalized. Sanity: answer rate Phase II random arm 60.1% (paper 59.6%); Phase I random arm 54.6% (paper 60.4% on 303 people). Phase II random arm mean mood by category: none 6.56, ba 6.61, skills 6.64, ss 6.62 (paper: no significant differences).

## What it shows

- **Will this person go quiet? (T2)** 822 people, 34% answer under half in weeks 2-4. Week-1 answer rate alone: AUROC 0.907 (0.884 to 0.929).
- **Answering when asked** (bot; answered = mood question 3 hours after the message (text reply)): 58% (56 to 60%) of 48,617 asks, 949 people. Week 4 is 0.823 of week 1. Week 1 vs weeks 2-4 across people: rho 0.717 (0.678 to 0.757).
- **How reliable each metric is here** (share of between-person differences that is signal; 0.7 to compare groups, 0.9 to act on one person): report rate 0.957 (824 people, first vs second two weeks 0.725); reply latency 0.836 (434 people, first vs second two weeks 0.525); prompt burden 0.733 (824 people, first vs second two weeks 0.58).
- **Do the first two weeks predict the next two?** report rate → report rate: rho 0.725 (0.68 to 0.759), 810 people; report rate → still active: rho 0.652 (0.614 to 0.689), 813 people.
- **Randomized moves (T6)**: 3 comparisons, 0 with an interval that leaves out 0 (not adjusted for the number of comparisons). 
  - ba vs none, answered the next mood question (0/1): -0.002 (-0.028 to 0.023)
  - skills vs none, answered the next mood question (0/1): -0.007 (-0.032 to 0.019)
  - ss vs none, answered the next mood question (0/1): +0.007 (-0.017 to 0.031)

Intervals are 95%, by resampling people. Definitions and all datasets side by side: [TASKS.md](../results/TASKS.md), [CARDS.md](CARDS.md), [CROSS.md](../results/CROSS.md), [VALIDITY.md](../results/VALIDITY.md).
