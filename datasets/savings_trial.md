# savings_trial

SAVINGS trial: goal-setting vs habit intervention vs control on students' spending, from bank transactions

| | |
|---|---|
| Domain | personal finance |
| Design | RCT, 3 arms (goal-setting, habit, control), 1:1:1 blocked randomization, 12 weeks |
| Size | 224 units (people or conversations), 54,893 events |
| Source | https://data.mendeley.com/datasets/3knnrb8x6d/1 |
| License | CC-BY-4.0 (commercial_ok: `True`) |
| Access | open download (Mendeley Data) |
| In this repo | yes: `data/savings_trial/events.jsonl` |
| Cite | Patel K, Rotaru K, Schmidtke K, Judah G, Melkonyan T, Vlaev I. SAVINGS Trial. Mendeley Data, v1 (2023). doi:10.17632/3knnrb8x6d.1 |

## In the standard format

| Kind | Events |
|---|---|
| prompt | 224 |
| behavior | 54,669 |

Each unit is observed for a median of 84 days. Prompt rows where a prompt was sent: 62%.

**prompt: probability of prompting**

- `0.3795`: 85
- `0.3214`: 72
- `0.2991`: 67

**prompt: arm**

- `control`: 85
- `goal-setting`: 72
- `habit`: 67

**behavior: name, unit, source, window**

- `finance.transactions_out, transactions, log, day`: 18,223
- `finance.spending, AUD, log, day`: 11,595
- `finance.income, AUD, log, day`: 11,595
- `finance.spending, GBP, log, day`: 6,628
- `finance.income, GBP, log, day`: 6,628

First row of each kind, as stored:

```json
{"dataset": "savings_trial", "domain": "personal finance", "unit": "savings_trial:002A5E472544FC242D5261BA084EFECAC3A57F58006298B79B429062BDEF2D16", "t": 0, "seq": 0, "kind": "prompt", "prompted": false, "p_prompt": 0.3795, "arm": "control", "p_arms": {"control": 0.3795, "habit": 0.2991, "goal-setting": 0.3214}, "tool_uses": 0, "site": "Monash", "currency": "AUD", "age": 19, "sex": 1, "degree": 1, "year_of_study": 2, "study_day": 0}
{"dataset": "savings_trial", "domain": "personal finance", "unit": "savings_trial:002A5E472544FC242D5261BA084EFECAC3A57F58006298B79B429062BDEF2D16", "t": 0, "seq": 1, "kind": "behavior", "behavior": "finance.spending", "value": 9.02, "unit_of_measure": "AUD", "source": "log", "window": "day", "study_day": 0}
```

## What a reader must know

University students at Warwick (UK, site 1, GBP; 84 people) and Monash (Australia, site 0, AUD; 140 people) shared anonymized transaction histories for the 12-week trial. Arms (group): 1 control 85, 2 habit 67, 3 goal-setting 72. One prompt row per person at study day 0: arm, prompted = assigned an intervention (habit or goal-setting), p_prompt = the observed share of that arm (allocation was 1:1:1 in blocks, so the shares are the realized ones), p_arms = all three; tool_uses = the dataset's toolusage (how often the person used their intervention tool; 0 for all control people, and 0 for 40 of 72 goal-setting and 4 of 67 habit people). The intervention materials (which goals, which habits) are not in the data, so there are no intention rows. t = days since the person's first row: the study day (days column, 0 = the person's start; 168 transactions in month 1 have negative days, up to -307, i.e. history from before the start; one person's reach back to -307 and are kept only from day -31) is shifted so t starts at 0; study_day keeps the original. Daily behavior rows for every day from the person's first to last transaction (days without transactions = 0): finance.spending = sum of outgoing amounts, finance.transactions_out = number of outgoing transactions, finance.income = sum of incoming amounts, in the site's currency (unit_of_measure says which). Outgoing includes rent, tuition and transfers to other accounts (including any savings account): the data cannot tell spending from saving transfers, and the transaction text (summary: merchant names) is left out of the rows. The amount column is used as is; debit/credit disagree with it on 311 rows (rounding and a few odd credits). The balance column (missing on 6,001 rows) is not converted. File is latin-1 encoded. Age, sex (1/2, coding not documented), degree level and year of study are on the prompt row.

## What it shows

- **Tomorrow's behavior (T5)** 17,327 person-days, 224 people. Error relative to "same as yesterday" (1.0): 7-day mean 0.94, ridge on lags 0.911.
- **Randomized moves (T6)**: 2 comparisons, 0 with an interval that leaves out 0 (not adjusted for the number of comparisons). 
  - goal-setting vs control, daily spending after the start (lower = spent less): -2.416 (-24.417 to 19.521)
  - habit vs control, daily spending after the start (lower = spent less): +11.835 (-16.514 to 39.194)

Intervals are 95%, by resampling people. Definitions and all datasets side by side: [TASKS.md](../results/TASKS.md), [CARDS.md](CARDS.md), [CROSS.md](../results/CROSS.md), [VALIDITY.md](../results/VALIDITY.md).
