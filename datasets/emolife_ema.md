# emolife_ema

EmoLife EMA: Momentary Self-Control, Anger Rumination & Emotion Dynamics

| | |
|---|---|
| Domain | emotion regulation |
| Design | 9-day smartphone EMA (4 prompts/day = 36 scheduled prompts per participant; answered and missed prompts logged) tracking momentary self-control, anger rumination, positive/negative affect, and situational/social context |
| Size | 58 units (people or conversations), 9,195 events |
| Source | https://doi.org/10.5281/zenodo.17341614 |
| License | CC-BY-4.0 (commercial_ok: `True`) |
| Access | open download (Zenodo) |
| In this repo | no (license or size): `python3 -I scripts/build.py emolife_ema` fetches and builds it |
| Cite | Cauzo U, Constanty L, Glaus J, Giovannini J, Abi Kheir M, Miano G, Lepage C, Plessen KJ, Urben S. Dataset "Examining Specific Emotion Dynamics in Daily Life in Male Adolescents: An Experience Sampling Method Study". Zenodo (2025). https://doi.org/10.5281/zenodo.17341614 |

## In the standard format

| Kind | Events |
|---|---|
| report | 2,088 |
| measure | 7,049 |
| person | 58 |

Each unit is observed for a median of 8.8 days. Asks answered: 85%.

**report: asked by, counted as answered within**

- `app, momentary`: 2,088

**measure: construct**

- `negative_affect`: 1,766
- `positive_affect`: 1,765
- `self_control`: 1,761
- `anger_rumination`: 1,757

## What a reader must know

58 male adolescents (aged 12-17) scheduled for 36 EMA prompts (4/day across 9 days; `t = (time - 1) / 4.0`). Every scheduled slot is present in the release (2,088 rows, 1,766 answered = 84.6% compliance; `asks_logged: True`). Emits Schema v2 `person` traits (age, BSCS Brief Self-Control Scale, adaptive/maladaptive emotion regulation, verbal IQ), `report` compliance rows, and momentary `measure` rows for self_control (0-100), anger_rumination (0-100), positive_affect (0-100), and negative_affect (0-100) with situational (`contexte`) and social (`social_context`) tags.

## What it shows

Nothing yet: this dataset is in the format but in none of the tasks or tables.

Intervals are 95%, by resampling people. Definitions and all datasets side by side: [TASKS.md](../results/TASKS.md), [CARDS.md](CARDS.md), [CROSS.md](../results/CROSS.md), [VALIDITY.md](../results/VALIDITY.md).
