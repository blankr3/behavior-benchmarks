# stepup_gym

StepUp megastudy: 54 four-week programs to build gym habits

| | |
|---|---|
| Domain | physical activity |
| Design | RCT (megastudy: 54 arms, randomized within cohort) |
| Size | 61,293 units (people or conversations), 1,215,206 events |
| Source | https://osf.io/9av87/?view_only=8bb9282111c24f81a19c2237e7d7eba3 |
| License | none stated (commercial_ok: `unknown`) |
| Access | view-only link (OSF, no login) |
| In this repo | no (license or size): `python3 -I scripts/build.py stepup_gym` fetches and builds it |
| Cite | Milkman KL, Gromet D, Ho H, et al. Megastudies improve the impact of applied behavioural science. Nature 600, 478-483 (2021). |

## In the standard format

| Kind | Events |
|---|---|
| prompt | 61,293 |
| behavior | 1,153,913 |

Each unit is observed for a median of 133 days. Prompt rows where a prompt was sent: 92%.

**behavior: name, unit, source, window**

- `physical_activity.gym_visits, visits, log, week`: 1,153,913

**prompt: probability of prompting**

- `0.2079`: 867
- `0.2012`: 839
- `0.0101`: 804
- `0.0095`: 753
- `0.2031`: 730
- `0.1042`: 721
- `(other)`: 56,579

**prompt: arm**

- `Placebo Control`: 4,992
- `Planning, Reminders & Micro-Incentives to Exercise`: 3,503
- `Higher Incentives b`: 1,910
- `Rigidity Rewarded b`: 1,850
- `Rigidity Rewarded a`: 1,816
- `Higher Incentives a`: 1,750
- `(other)`: 45,472

## What a reader must know

Weekly gym check-ins (visits) of 24 Hour Fitness members who enrolled in StepUp, 2019. Weeks in the file run -52..-1 and 1..14 (no week 0); the 4-week program is weeks 1-4. Only weeks -8..12 are kept (8 before, the program, 8 after) to keep the file manageable; t = days since the person's first kept week (week w starts 7*(w-1) days after the program start, 7*w for w<0), so t of the prompt row is the program start. One prompt row per person: arm = exp_condition (the arm actually delivered; intended_arm is added where the randomized arm differs, 3,808 people), prompted = False for Placebo Control only. p_prompt = share of that arm in the person's cohort (randomization was within cohort and arms were unequal: Placebo Control and "Planning, Reminders & Micro-Incentives" were larger); it equals Ngc / cohort size in the file. Arms that asked people to plan workouts are not turned into intention rows: the data record only the arm, not whether or what a person planned. experience_error = a delivery problem logged for that person (ppt_experience_errors.csv). The paper estimates arm effects vs Placebo Control with person and cohort-by-week fixed effects, weeks -52..4. unit = the first 13 characters of participant_id (unique; shortened to keep the file near 300 MB).

## What it shows

- **Randomized moves (T6)**: 53 comparisons, 24 with an interval that leaves out 0 (not adjusted for the number of comparisons). All in [T6.md](../results/T6.md).

Intervals are 95%, by resampling people. Definitions and all datasets side by side: [TASKS.md](../results/TASKS.md), [CARDS.md](CARDS.md), [CROSS.md](../results/CROSS.md), [VALIDITY.md](../results/VALIDITY.md).
