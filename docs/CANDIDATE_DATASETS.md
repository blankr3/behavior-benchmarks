# Candidate Datasets & Literature Expansion Roadmap

> Curated shortlist of open longitudinal behavioral datasets and reference papers targeting the four structural blind spots identified in our two postdoc advisor reviews (Behavioral Science & Theoretical Physics). None of these are yet included in the 49-study v1 corpus unless explicitly noted as an *edge-layer expansion* of an existing dataset.

## Why these four gaps?

The 49-dataset v1 corpus is strong on EMA/check-in prompts, student/health self-reports, and coaching dialogues, but leaves four critical scientific questions either untested or under-powered:

1. **Social / peer-coupled longitudinal behavior with an explicit network or group graph** — needed to test peer coupling $K(z)$ and tie dilution ($1/z$ vs. additive) beyond the single 3-week gym-incentive trial (`gym_team`).
2. **High-baseline ($p > 0.50$) micro-randomized trials (MRTs) with active prompt lift** — needed to test the right flank of the susceptibility curve $\chi(p) \propto 4p(1-p)$ above 50% (Drink Less MRT only spans $p \in [0.06, 0.22]$).
3. **Workplace / productivity / professional-growth longitudinal behavior** — currently **0 of 49** datasets come from workplace settings.
4. **Abstinence / reduction goals (`op: "<="`, `target == 0`)** — Schema v1's `derive.enactments()` dropped `target <= 0`, excluding smoking cessation, alcohol reduction, and screen-time limit goals.

---

## 1. Social / Peer-Coupled Longitudinal Behavior (with Explicit Edges)

Schema v2 introduces a first-class `edge` event kind (`target_unit` / `group_id`, `relation`, `weight`), unlocking both new datasets and unparsed network layers in datasets we already mirror.

| Candidate | Access & License | Size & Design | What It Adds (Schema v2) | Direct Link & Reference |
|---|---|---|---|---|
| **NetHealth — Social Network Layer** *(expansion of existing dataset)* | Open download (Zenodo), **CC-BY-4.0** (commercial OK) | ~722 Notre Dame undergraduates, 2015–2019; semester friendship/alter-alter edge lists + daily Fitbit steps & sleep | Joins explicit `edge` rows to 4 years of objective daily Fitbit steps/sleep (`behavior` already built); tests peer coupling $K(z)$ across degree $z$ without joint-payout confounds | [Zenodo 10.5281/zenodo.21904040](https://doi.org/10.5281/zenodo.21904040) · Purta et al. (ISWC 2016) |
| **Copenhagen Networks — Dyadic Edge Layer** *(expansion of existing dataset)* | Open download (Figshare), license not stated (check before commercial use) | ~750 students, 28 days; `bt_symmetric.csv`, `calls.csv`, `sms.csv` already in `raw/copenhagen_networks/` | Emits time-resolved `edge` rows (Bluetooth proximity, calls, SMS) instead of collapsing pairs into daily counts; allows direct graph dynamics tests | [Figshare 10.6084/m9.figshare.7267433](https://doi.org/10.6084/m9.figshare.7267433) · Sapiezynski et al. (*Scientific Data* 2019, `10.1038/s41597-019-0325-x`) |
| **openESM Harmonized Repository** *(select dyadic / daily-life studies)* | Open download (CRAN / GitHub / Zenodo), per-study CC licenses | Meta-repository of harmonized ESM/EMA studies with standardized metadata (`openesm` R/Python ecosystem) | Source for open dyadic/couples and workplace EMA datasets under uniform codebooks | [openesmdata.org](https://openesmdata.org) · [github.com/openesm-project](https://github.com/openesm-project) |
| *Reference (non-open):* **Aral & Nicolaides (2017) Running Contagion** | Proprietary (not open) | ~1.1M runners, 5 years, weather IV for peer exercise contagion | External benchmark for peer exercise coupling $K$ in natural networks; cannot be redistributed | Aral & Nicolaides (*Nature Communications* 2017) |
| *Reference (author request):* **Centola / Zhang et al. (2015) Exercise Networks** | Controlled / author request | Randomized online social network RCTs comparing social support vs. competition | External benchmark for network topology effects on physical activity adoption | Zhang, Brackbill, Yang & Centola (*Prev. Med. Rep.* 2015) |

---

## 2. High-Baseline ($p > 0.50$) Micro-Randomized Trials (MRTs)

Testing whether prompt lift drops above 50% baseline requires within-person randomized prompts (`p_prompt` logged) on a high-frequency routine behavior (e.g., twice-daily brushing, medication taking, or frequent daily EMA).

| Candidate | Access & License | Size & Design | What It Adds (Schema v2) | Direct Link & Reference |
|---|---|---|---|---|
| **Sense2Stop MRT** | Open code & processed artifacts (GitHub); verify license | Smoking-relapse & stress-management MRT with wearable ECG stress episodes and randomized stress-intervention prompts | Within-person MRT combining continuous physiology (`measure`), stress triggers, `prompt` randomization, and abstinence/relapse risk | [github.com/StatisticalReinforcementLearningLab/S2S_primary_analysis](https://github.com/StatisticalReinforcementLearningLab/S2S_primary_analysis) · Battalio et al. (2021) |
| **Oralytics Main Trial (NCT05624489)** *(pilot n=9 already built as `oralytics_pilot`)* | Awaiting full trial data release (pilot on GitHub is GPL-3.0, already in repo with n = 9) | Twice-daily Bluetooth toothbrush oral self-care RL/MRT (~61% baseline brushing rate across 707 pilot decision points) | Once full clinical trial (N ≈ 70+) is released, provides high-baseline ($p > 0.50$) within-person RL/MRT test of the right flank of $\chi(p)$ | [NCT05624489](https://clinicaltrials.gov/study/NCT05624489) · Nahum-Shani et al. (*Contemp. Clin. Trials* 2024); pilot already in `datasets/oralytics_pilot.md` |
| **AI4U Youth Mental Health EMI MRT** | Open documentation / OSF (verify raw CSV availability on project component) | Adaptive EMI micro-randomized trial in youth (~7x/day prompts) | High-frequency daily prompts with momentary affect/context `measure` rows for within-person JITAI T1 evaluation | [OSF search: AI4U EMI MRT](https://osf.io/) · Hector Institute for AI in Psychiatry |
| *Reference (controlled):* **HeartSteps V2 / V3** | Controlled / DUA | Extended multi-month physical-activity MRTs building on HeartSteps V1 (already in repo) | Longer horizon than V1's 42 days; V1 (`github.com/klasnja/HeartStepsV1`) is in the benchmark | Klasnja et al. (2019, 2021) |

---

## 3. Workplace, Productivity & Professional-Growth Longitudinal Studies

Closing the **0 / 49** workplace gap is the single highest-leverage addition for generalizing behavioral benchmarks beyond student and clinical health samples.

| Candidate | Access & License | Size & Design | What It Adds (Schema v2) | Direct Link & Reference |
|---|---|---|---|---|
| **DailySense (Remote Workers ESM + Wearables)** | Open download (Zenodo); verify exact CC license on record | 14-day field study of remote workers: daily/momentary ESM on work style, workload, fatigue, stress, well-being + wristband physiological sensing | First open workplace ESM + wearable dataset (`prompt`/`report` + `measure` + `behavior`); directly tests whether workplace check-in persistence matches student/health studies | [Zenodo record 8334460](https://zenodo.org/record/8334460) |
| **Digital Disconnection & Well-Being / Work Procrastination** | Open download (OSF `Data.csv`); verify OSF license | $N > 170$ workers, multi-week ESM/daily diary on digital connectivity demands, goal conflicts, self-regulation, and work procrastination | Workplace self-regulation, goal conflict, and procrastination (`intention`/`behavior`/`measure`) — direct workplace counterpart to `procrastination_diaries` | [OSF dfq5a](https://osf.io/dfq5a/) · [OSF 3j64v](https://osf.io/3j64v/) · Klingelhoefer & Nguyen |
| **DOSE Watch-Based ESM Deployments** | Open download (OSF) | Multi-week high-frequency smartwatch ESM prompt-response deployments | High-resolution prompt-reaction timing (`t_exact`) for micro-EMA compliance & response latency | [OSF p3grh](https://osf.io/p3grh/) |
| *Reference (gated):* **Tesserae Project (Notre Dame)** | **Gated** — proposal + DUA required; non-profit only; **LLM use explicitly disallowed** | ~750 information workers, 1 year of wearables, phone sensing, daily EMA, and job performance | Gold-standard workplace benchmark for academic labs with DUA; **excluded from open automated fetching and LLM training** | University of Notre Dame OSF Wiki · Mattingly et al. (CHI 2019) |

---

## 4. Abstinence & Reduction Goals (`op: "<="`, `target == 0`)

Schema v2 adds `op` (`">=" | "<=" | "=="`) to `intention` events and allows `target == 0` in `derive.enactments()`, enabling direct benchmarking of cessation and reduction behaviors.

| Candidate | Access & License | Size & Design | What It Adds (Schema v2) | Direct Link & Reference |
|---|---|---|---|---|
| **ADARP (Alcohol and Drug Abuse Research Program)** | Open download (Zenodo), **CC-BY-4.0** (commercial OK) | AUD patients, up to 14 days; 4x/day EMA on cravings, stress, emotions + Empatica E4 wearable (HR, EDA, temp, accel) + alcohol use | Clean CC-BY-4.0 abstinence/reduction EMA + wearable dataset; supports `op: "<="`, `target: 0` alcohol abstinence and JITAI craving prediction | [Zenodo 10.5281/zenodo.6640290](https://doi.org/10.5281/zenodo.6640290) · Sah, McDonell, Pendry, Parent, Ghasemzadeh & Cleveland (2022) |
| **Alcohol Minimum Unit Price N-of-1 Study** | Open download (OSF `raw data 03042020.csv`) | Longitudinal daily/momentary alcohol consumption N-of-1 series | High-density within-person alcohol reduction/abstinence trajectories | [OSF 29q8g](https://osf.io/29q8g/) |
| **14-Week Undergraduate Alcohol Drinkers EMA** | Open download (OSF) | 14-week longitudinal EMA of alcohol drinking and survey compliance | Combines long-horizon EMA compliance decay with alcohol consumption behavior | [OSF d4ea8](https://osf.io/d4ea8/) |
| **Stress Biases Alcohol Choice Across Timescales** | Open download (OSF) | 14-day EMA of momentary stress, affect, and real-time alcohol choice | Tests within-person context/affect predictors (`measure`) for alcohol choice (`behavior`) | [OSF k99_ema](https://osf.io/k99_ema/) |
| **Daily Self-Control Demands & Alcohol EMA** | Open download (OSF) | Longitudinal EMA of daily self-control demands and alcohol outcomes | Clean small-cohort benchmark for within-person self-control vs. alcohol reduction | [OSF rh2sw](https://osf.io/rh2sw/) |

---

## Priority Integration Order (v2.1 Locked Holdout & Expansion)

To preserve strict out-of-sample discipline for the Track A benchmark paper (`docs/PROTOCOL.md`), new datasets should be assigned **before inspecting results** into one of two buckets:

1. **Immediate Schema v2 internal enrichments (zero new external downloads needed):**
   - Emit `edge` rows in `copenhagen_networks` (raw files already present) and `nethealth` (same CC-BY-4.0 Zenodo archive).
2. **Locked v2.1 prospective holdout additions (preregister before fetching/evaluating):**
   - **Sense2Stop MRT** (`S2S_primary_analysis`) & **Oralytics Main Trial (NCT05624489)** (when full trial data is released beyond the `n = 9` pilot already built) → preregistered MRT tests of susceptibility and stress/smoking JITAIs.
   - **ADARP** (`10.5281/zenodo.6640290`, CC-BY-4.0) → preregistered test of abstinence/reduction (`op: "<="`) and wearable-context JITAI T1.
   - **DailySense** (`zenodo.org/record/8334460`) + **Digital Disconnection** (`osf.io/dfq5a/`) → preregistered test of workplace generalization (gap 3).
