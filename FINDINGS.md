# Findings

![The findings board](visuals/findings/board.png)

Every finding of this project in one place: 42 so far. The picture above is the same list as a board; the [live board](https://blankr3.github.io/behavior-benchmarks/visuals/findings/) can be filtered. See also: [Physics visual essay](https://blankr3.github.io/behavior-benchmarks/visuals/physics/) · [Interactive streaks model](https://blankr3.github.io/behavior-benchmarks/visuals/streaks/).

## High-level takeaways (the 5 patterns that hold)

- **Who, not which day:** Engagement (rho 0.61) and self-set follow-through (AUROC 0.76) are stable differences between people even after removing dropouts—yet day-to-day persistence is tiny (14 of 15 studies < 0.25) and within-person day prediction sits at chance (0.42).
- **Programs fade when switched off:** Incentives (d 0.46 → −0.09), gym programs (45% → 8%), and one-off nudges mostly vanish once stopped; lasting change requires an ongoing structure.
- **Dropout risk peaks early:** Hazard of going silent falls with tenure (Weibull k < 1 in 4 of 5 studies) with no critical slowing-down warning before silence.
- **Action beats reflection alone:** In clinical trials, behavioral activation by junior workers matched full CBT (8.4 vs 8.4), and activity scheduling drove iCBT gains (−1.8 pts) while thought restructuring did not (+0.3).
- **Human presence keeps people in; AI behavior change is still untested:** Human guidance lifts adherence (76% vs 54%); no randomized trial yet shows an AI coach improving objectively measured action completion.

This page is written by `scripts/findings.py` from `findings.json`. To add a finding, add one record there, run `python3 -I scripts/findings.py`, and refresh `visuals/findings/board.png`.

| Status | Count | Meaning |
|---|---|---|
| holds | 18 | repeated across datasets or studies |
| one study | 8 | seen once; needs a repeat |
| mixed | 4 | differs between datasets or studies |
| not detected | 10 | looked for and not seen; the detail says what is ruled out |
| open | 2 | nobody has tested it |

| Basis | Meaning |
|---|---|
| our data | computed here from the rebuilt datasets, by the fixed protocol |
| exploratory | computed here, outside the protocol (the physics line) |
| literature | published by others |

## The gap

| Finding | Number | Status | Basis | Detail |
|---|---|---|---|---|
| Raising what people intend raises what they do, by about half as much. | **0.66 → 0.36** | holds | [literature](literature/FOUNDATION.md) | 47 experiments: a rise of d = 0.66 in intention gave d = 0.36 in behavior. |
| Nearly half of people who intend to be active are not. | **46%** | holds | [literature](literature/FOUNDATION.md) | Rhodes & de Bruijn 2013: 10 studies, 3,899 people. |
| Whether a strongly rated intention is more likely to be carried out. | **too few** | not detected | [our data](results/SYNTHESIS.md) | AUROC 0.60 (0.43 to 0.74), 2 datasets. |

## Who, not which day

| Finding | Number | Status | Basis | Detail |
|---|---|---|---|---|
| People who answer a lot early keep answering a lot, also once dropouts are removed. | **rho 0.61** | holds | [our data](results/REVISION.md) | 0.55 to 0.67; 13 datasets, 7 domains. |
| Week one tells who will answer under half the time in weeks two to four. | **AUROC 0.86** | holds | [our data](results/REVISION.md) | 0.81 to 0.90; 5 datasets, among people who stayed. |
| A person's past follow-through tells whether their next self-set intention is carried out. | **AUROC 0.76** | holds | [our data](results/REVISION.md) | 0.66 to 0.83; 8 datasets. |
| Within one person, the record does not tell which day they will follow through. | **AUROC 0.42** | not detected | [our data](results/REVISION.md) | 0.35 to 0.49; 6 datasets. Under 0.5 is expected by construction: read as no day-level signal. |
| Neither yesterday's check-in nor yesterday's goal enactment reliably carries into today. Stability lives in the person's baseline. | **14/15 & 6/6** | holds | [exploratory](exploratory/PHYSICS.md) | 14 of 15 check-in studies (median λ = 0.11) and all 6 self-set daily/weekly goal studies (median λ = 0.09, all ≤ 0.125; LifeSnaps drops from 0.40 on check-ins to 0.00 on step goals) sit in the weak-memory regime. |
| A person's level wanders slowly over many asks. | **6 of 6** | holds | [exploratory](exploratory/PREDICTIONS.md) | Low-frequency spectrum slopes -0.17 to -0.68; shuffled sequences give 0. Daily rhythm and disengagement not separated. |
| Whether persistence grows as weeks pass, as a forming habit would show. | **3 up, 3 down** | mixed | [exploratory](exploratory/PREDICTIONS.md) | In the one habit study: -0.03 (-0.08 to +0.03), 27 people. |

## Losing people

| Finding | Number | Status | Basis | Detail |
|---|---|---|---|---|
| The risk of going silent is highest early and falls the longer someone stays. | **4 of 5** | holds | [exploratory](exploratory/PHYSICS.md) | Weibull shape 0.65 to 0.80. A constant risk fits worst in four of five datasets. |
| After three misses in a row, whether people come back depends on the study. | **0–2% or 41–77%** | mixed | [our data](results/REVISION.md) | Never answer again: 0 to 2% in six studies, 41 to 77% in seven. |
| The week-one answer rate tells who is gone by day 28. | **AUROC 0.85** | mixed | [our data](results/REVISION.md) | 0.72 to 0.92; 4 datasets. A new dataset could show much less. |
| A change in rhythm just before people go silent. | **+0.02** | not detected | [exploratory](exploratory/PHYSICS.md) | -0.12 to +0.14; 52 people, one dataset. Their level was already low 28 asks earlier (0.36 against 0.80). |
| Popular mental health apps keep few users for a month. | **3.3%** | holds | [literature](literature/FOUNDATION.md) | Share still using at 30 days. |

## Prompts and programs

| Finding | Number | Status | Basis | Detail |
|---|---|---|---|---|
| Few randomized moves survive a correction for how many were tried. | **18 of 84** | holds | [our data](results/SYNTHESIS.md) | 12 trials. 15 of the 18 are arms of one gym megastudy (the authors' own numbers). |
| A working reminder multiplies the odds of acting by about four for everyone, so it adds least for people who rarely act. | **×4 odds** | one study | [exploratory](exploratory/SUSCEPTIBILITY.md) | +7 points at a usual rate of 6 to 9%, +15 at 22% (p < 0.0001 vs flat). One trial; everyone under 35%. |
| Whether gym-program lifts follow a 4p(1-p) arch across 0% to 100% baseline. | **p = .34** | not detected | [exploratory](exploratory/susceptibility_stepup.json) | 52-week ANCOVA on StepUp Gym (46,334 people, all 53 arms): average lift (+2.0 pp) is too small to separate an arch from a flat line (z = 0.96). |
| An evening planning prompt and next-day study. | **+1.4 pts** | not detected | [our data](results/T6.md) | -0.7 to +3.6; 356 children. |
| A prompt changing how variable behavior is, apart from its average. | **under 3%** | not detected | [exploratory](exploratory/PREDICTIONS.md) | HeartSteps: -3% to +2% in SD. Two other trials: wider intervals. |
| Most programs stop working when they stop running. | **45% → 8%** | holds | [literature](literature/FOUNDATION.md) | 53 four-week gym programs, 61,293 members: 45% worked while running, 8% left a trace after. |
| Incentives work while they are paid. | **0.46 → −0.09** | holds | [literature](literature/THERAPIES.md) | Prize incentives: d = 0.46 at the end, -0.09 at six months (18 studies). |
| Tracking progress toward a goal helps, more so when it is recorded and reported to someone. | **d 0.40** | holds | [literature](literature/FOUNDATION.md) | 0.32 to 0.48; 138 studies. Source seen in search results, not opened in the last pass. |
| A two-year workplace wellness program showed no detectable lift in objective gym visits, sick leave, or productivity. | **+0.52 visits/yr** | not detected | [our data](datasets/illinois_wellness.md) | Illinois Workplace Wellness RCT (4,834 university employees, QJE 2019, CC0-1.0): Year-1 gym DiD +0.52 (-0.38 to +1.41), sick leave +0.14d (-0.36 to +0.63), productivity -0.09 SD (-0.23 to +0.04). |

## People together

| Finding | Number | Status | Basis | Detail |
|---|---|---|---|---|
| Gym partners' visits moved together under a pair incentive, and still did after it ended. | **r 0.34** | one study | [exploratory](exploratory/PREDICTIONS.md) | From about 0 before; 0.33 after. 24 pairs, chance p = 0.047. Teams of three: not shown. |
| A team-of-three incentive doubled gym visits while it ran, with no trace after. | **+0.68 / wk** | one study | [our data](results/T6.md) | 0.23 to 1.13 during; -0.02 (-0.45 to 0.39) in the three weeks after. |
| A human guide keeps more people in a program. | **76% vs 54%** | holds | [literature](literature/THERAPIES.md) | Adherence in guided against unguided internet CBT; 39 trials, 9,751 people. |
| Unguided online skills training offered to people at risk raised self-harm. | **HR 1.29** | one study | [literature](literature/THERAPIES.md) | 1.02 to 1.64; 18,882 people (Simon et al. 2022, JAMA). |

## What therapy shows

| Finding | Number | Status | Basis | Detail |
|---|---|---|---|---|
| Scheduling activities, delivered by junior workers, was not worse than full CBT from therapists. | **8.4 vs 8.4** | holds | [literature](literature/THERAPIES.md) | Depression score at 12 months; 440 people (COBRA, Lancet 2016). |
| In internet CBT, activity scheduling is the one content part with a clear benefit. | **−1.8 pts** | holds | [literature](literature/THERAPIES.md) | -2.9 to -0.8; thought restructuring +0.3 (-0.9 to 1.4). 76 trials. |
| CBT's headline effect shrinks once weak trials and waitlist comparisons are set aside. | **0.79 → 0.47** | holds | [literature](literature/THERAPIES.md) | Depression, 409 trials; 0.98 against waitlist, 0.55 against pill placebo. |
| An ACT app helped people quit smoking. | **28% vs 21%** | one study | [literature](literature/THERAPIES.md) | Abstinent at 12 months, 2,415 people, self-reported. Pooled against active controls: OR 1.13 (0.86 to 1.48). |
| ACT beating plain feedback or CBT at starting effortful action. | **p = .76** | not detected | [literature](literature/THERAPIES.md) | Accelerometer trial, 138 people. Procrastination: ACT 0.05 against CBT 0.55. |
| Values affirmation raising school grades at scale. | **d −0.07** | not detected | [literature](literature/THERAPIES.md) | 11 schools; benefits above 0.10 ruled out. |
| In DBT, practising skills is the best-supported ingredient. | **3× skills** | mixed | [literature](literature/THERAPIES.md) | Skills use carried the effect in one trial of 108; a trial of 44 did not repeat it. |
| What between-session coaching adds in DBT. | **untested** | open | [literature](literature/THERAPIES.md) | No controlled test found. |

## AI coaches

| Finding | Number | Status | Basis | Detail |
|---|---|---|---|---|
| A generative therapy chatbot beat a waitlist on symptoms. | **d 0.85–0.90** | one study | [literature](literature/THERAPIES.md) | Depression; 210 people, 4 weeks (Therabot). No behavior outcome. |
| Against an active control, an AI CBT app got more use and the same outcomes. | **2.4× use** | one study | [literature](literature/THERAPIES.md) | 540 people, 6 weeks, against a digital workbook. |
| A structured therapy bot doing better than plain ChatGPT. | **d 0.03** | not detected | [literature](literature/THERAPIES.md) | p = .87; 147 people, 3 weeks. |
| A fully automated program did no worse than a human-led one at 12 months, and more people started and finished. | **31.7% vs 31.9%** | one study | [literature](literature/FOUNDATION.md) | 368 people, diabetes prevention (JAMA 2025). Not a language model. |
| An AI getting people to complete assigned actions, measured objectively, in a randomized trial. | **untested** | open | [literature](literature/THERAPIES.md) | None found in the 2023 to 2026 literature. |

## People and coaching

| Finding | Number | Status | Basis | Detail |
|---|---|---|---|---|
| Natural social ties couple daily walking cleanly with intimacy and degree—yet stay too small to lock streaks. | **+0.026 → +0.116** | holds | [exploratory](exploratory/NETWORK_COUPLING.md) | NetHealth (589 students, 475k+ double-centered Fitbit pair-days; campus null = 0.000): casual friend +0.026, roommate +0.053, romantic partner +0.116; 8+ friends next-day pull +0.047 vs solo +0.294. |
