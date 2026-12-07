# openesm

openESM: 63 harmonized experience-sampling studies (prompts, answers, affect, some behaviors)

| | |
|---|---|
| Domain | experience sampling (mixed) |
| Design | observational experience sampling (63 studies; a few with experimental arms, not converted) |
| Size | 18,265 units (people or conversations), 1,078,451 events |
| Source | https://openesmdata.org |
| License | per study: CC-BY-4.0, CC0, MIT, GPL-3.0, CC-BY-NC-4.0, CC-BY-NC-SA-4.0 (see licenses) (commercial_ok: `False`) |
| Access | open download (Zenodo, one record per study) |
| In this repo | no (license or size): `python3 -I scripts/build.py openesm` fetches and builds it |
| Cite | Siepe BS, Kloft M, Fried EI, Heck DW et al. openESM: an open database of harmonized experience sampling datasets (openesmdata.org, 2025-2026); metadata: Zenodo 10.5281/zenodo.24711879. Cite the original study of each dataset (reference in the openESM metadata; study id on every row). |

## In the standard format

| Kind | Events |
|---|---|
| report | 880,677 |
| behavior | 109,024 |
| measure | 88,750 |

Each unit is observed for a median of 13 days. 76,701 events have no time (the source gives none). Asks answered: 90%.

**measure: construct**

- `negative_affect`: 60,097
- `positive_affect`: 28,653

**report: asked by, counted as answered within**

- `app, prompt window`: 880,677

**behavior: name, unit, source, window**

- `gaming.played_24h, played (0/1), self, last 24 hours`: 16,075
- `study.studied_self, studied (0/1), self, since the last prompt`: 11,491
- `procrastination.occurred, occurred (0/1), self, the last hours (hour block)`: 8,665
- `study.studied_self, occurred (0/1), self, the last hours (hour block)`: 8,665
- `digital.phone_minutes, minutes, sensor, 60 min before the prompt`: 7,874
- `digital.phone_minutes, minutes, sensor, 60 min after the prompt`: 7,874
- `(other)`: 48,380

## What a reader must know

63 of the 64 openESM studies (0074 Schmitz has no Zenodo record in the index, so it is not fetched). unit = "<study id>_<person id>"; the study id is the unit prefix (kept off the rows to stay under the size budget); per-study license, people, sampling scheme and what was converted are in META studies, the licenses in META licenses. Licenses mix CC-BY, CC0, MIT, GPL and non-commercial (CC BY-NC, BY-NC-SA), so redistribute is False; license = the Zenodo record's (the bundled metadata still says CC BY-NC for 0003, corrected to MIT in metadata 2.0.1). Reports: one per row of each study's ts file. answered = the study's own completion flag where it has one (0001 response time, 0008 finished, 0013 ended, 0024/0025 compliance, 0051 survey_taken, 0052 completion time, 0053 responded_fixed, 0059 miss_status 2, 0061 has_data, 0063 missing_beep, 0070 form not Missing), otherwise any questionnaire item has a value. asks_known (per study, in META): whether the file keeps missed prompts. Many studies (openESM implicit_missingness yes, or no unanswered rows at all) keep only answered prompts; for those only answered reports are written, so their report rate is not a compliance rate: filter by META studies[*].asks_known before computing compliance. Rows of 0004, 0005, 0017, 0040 are sensing/diary days, not prompts (asks_known False). t = days since the person's first day in the study (from the day column, else the date of the issue time) + time of day of the issue time as recorded (mostly UTC "Z" stamps, so time of day can be off by the local offset); studies with neither day nor time (0011, 0026, 0041, 0046) have t None (0010: the second study period is put at day 11+, its real gap is not in the file) and day_inferred = row order // beeps per day where the schedule is fixed. exposure_day = days with a report so far (pauses left out). latency (hours) = response - issue only where both are in the file (META studies[*].latency says which response time: answer, survey start or completion); elsewhere None. report value = {pa, na}: mean of the study's positive / negative affect items (openESM construct tags; reverse-worded items like "rarely_excited", items of 0002/0046 (person-centered) and 0072 (parents rating their child) left out), each item rescaled 0-1 by its answer range. measure rows: the same per person-week (t = week start, days 0-6, 7-13 ...; construct positive_affect / negative_affect, range 0-1; not PANAS, the items differ by study: listed in instrument). Behaviors converted (per answered prompt): 0001 procrastinated (1-5) and 0033 procrastination (0-100) -> procrastination.rating; 0060 procrastinating / studying (0/1, last hours); 0062 studied since the last prompt (0/1; supposed_to_study_but_did_not when the person had not studied and said they were supposed to: an intention-behavior gap item), time studied (answer band midpoint, hours) and the daily diary hours; 0072 a parent's report of the child's school-work hours (home schooling); 0035 drinks since the last prompt; 0037 cigarettes since the last prompt; 0026 phone and social media minutes in the hour before and after each prompt (logged); 0051 phone and social media minutes in the 30 min before the prompt (logged); 0075 played video games in the last 24 h (the gaming telemetry is not in the openESM file). 0040 (College Experience Study) in openESM holds EMA only, no phone sensing. Self-predictions (0035 drinks_today_estimate, 0037 cig_predict) and all other items are not converted. Experimental arms (0024/0025 sampling frequency and questionnaire length) are not converted.

## What it shows

- **Will this person go quiet? (T2)** 2,659 people, 18% answer under half in weeks 2-4. Week-1 answer rate alone: AUROC 0.941 (0.928 to 0.951).
- **Tomorrow's behavior (T5)** 1,444 person-days, 340 people. Error relative to "same as yesterday" (1.0): 7-day mean 1.073, ridge on lags 0.976.
- **Answering when asked** (app; answered = prompt window): 75% (74 to 76%) of 336,330 asks, 5,037 people. Week 4 is 0.972 of week 1. Week 1 vs weeks 2-4 across people: rho 0.745 (0.724 to 0.764).
- **How reliable each metric is here** (share of between-person differences that is signal; 0.7 to compare groups, 0.9 to act on one person): report rate 0.86 (4,802 people, first vs second two weeks 0.821); reply latency 0.96 (581 people, first vs second two weeks 0.734).
- **Do the first two weeks predict the next two?** report rate → report rate: rho 0.821 (0.79 to 0.849), 734 people; report rate → still active: rho 0.159 (0.088 to 0.216), 740 people.

Intervals are 95%, by resampling people. Definitions and all datasets side by side: [TASKS.md](../results/TASKS.md), [CARDS.md](CARDS.md), [CROSS.md](../results/CROSS.md), [VALIDITY.md](../results/VALIDITY.md).
