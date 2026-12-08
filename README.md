# Behavior benchmarks

> **Status (v2.1, Dec 2026 — Track A):** **51 harmonized longitudinal datasets** across **18 domains** (692k units, 9.8M events) in **Schema v2** (11 event kinds, directional abstinence targets, exact timestamps, explicit `edge`/`person`/`observation` kinds, and `commercial_ok` license flags), packaged with a zero-dependency Python library & `bb` CLI (`pyproject.toml`). Track A protocol and locked v2.2 holdout manifest: [PROTOCOL.md](docs/PROTOCOL.md) · [benchmark_protocol.json](benchmark_protocol.json). Literature notes in [`literature/`](literature/README.md) are parked as WIP.

**Live interactive pages (GitHub Pages):**
**[Audited Findings Board (19 empirical cards)](https://blankr3.github.io/behavior-benchmarks/visuals/findings/)** · **[4-Act Visual Essay](https://blankr3.github.io/behavior-benchmarks/visuals/physics/)** · **[Interactive Streaks & Tie-Dilution Model](https://blankr3.github.io/behavior-benchmarks/visuals/streaks/)** · **[All Visuals Index](visuals/README.md)**

## Quick navigation — start where you need

| I want to… | Go here |
|---|---|
| **Read the 19 machine-audited empirical findings** (zero WIP literature) | [FINDINGS.md](FINDINGS.md) · [Interactive board with per-study drill-down](https://blankr3.github.io/behavior-benchmarks/visuals/findings/) |
| **See the key charts & interactive model** | [visuals/README.md](visuals/README.md) (every plot + parser + generator) · [4-act essay](https://blankr3.github.io/behavior-benchmarks/visuals/physics/) · [Streaks model](https://blankr3.github.io/behavior-benchmarks/visuals/streaks/) |
| **Browse all 51 datasets, sources & licenses** | [datasets/README.md](datasets/README.md) · `bb list --commercial-only` |
| **Load & analyze data in Python / CLI** | [Load data (3 lines)](#load-data-3-lines) · [Schema v2 format](#one-format-schema-v2) |
| **Run the audited digest & constrained-LLM interpreter** | `scripts/digest.py` → `results/evidence_pack.json` · `scripts/interpret.py` |
| **Benchmark my own study in 60 seconds** | [Plug in your own study](#plug-in-your-own-study-60-seconds) (`bb fingerprint`) |
| **Add a new dataset to the repo** | [Add a dataset](#add-a-dataset) · [Candidate dataset roadmap](docs/CANDIDATE_DATASETS.md) |
| **Check statistical rigor, audits & preregistration** | [GAPS.md](docs/GAPS.md) · [PROTOCOL.md](docs/PROTOCOL.md) · [SYNTHESIS.md](results/SYNTHESIS.md) · [REVISION.md](results/REVISION.md) |

---

## Four strict compartments (no mixing of evidence levels)

To keep audited data cleanly separated from exploratory models and unfinished drafts, the repo is organized into four strict compartments:

| Compartment | Folders & Files | Status |
|---|---|---|
| **1. Core Data & Schema v2** | `behavior_benchmarks/`, `scripts/adapters/` (51), `data/`, `datasets/`, `catalog.json`, `splits.json` | **Production** — 18/18 tests passing, zero-dependency core, 25 commercial-cleared |
| **2. Audited Empirical Digest & Benchmarks** | [`results/evidence_pack.json`](results/evidence_pack.json), [`FINDINGS.md`](FINDINGS.md), [`visuals/findings/`](visuals/findings/index.html), `results/` (`SYNTHESIS.md`, `REVISION.md`, `TASKS.md`, `T6.md`), `scripts/digest.py`, `scripts/interpret.py` | **Machine-audited** — every number generated from code, deterministic confidence rubric, per-study drill-down |
| **3. Exploratory Dynamics & Social Graphs** | [`exploratory/`](exploratory/README.md) (`PHYSICS.md`, `NETWORK_COUPLING.md`, `SUSCEPTIBILITY.md`), [`visuals/physics/`](visuals/physics/index.html), [`visuals/streaks/`](visuals/streaks/index.html) | **Exploratory** — explicitly labeled *not preregistered*, hypothesis-generating |
| **4. Quarantined WIP Drafts** | [`literature/`](literature/README.md), [`paper/`](paper/PAPER.md), archived `visuals/video/` | **WIP / Excluded** — never mixed into `evidence_pack.json` or the Findings Board |

---

## Corpus at a glance

It exists to answer one question with evidence instead of opinion: **how well can the gap between intention and behavior be predicted, and what closes it?**

| | |
|---|---|
| **Datasets** | **51** unified under `scripts/adapters/` (**22** committed in `data/`; **29** fetched & built on demand; **25** cleared for commercial use via `commercial_ok: True`) |
| **Domains** | **18**: physical activity (17), study (7), counselling (6), mental health (3), smoking (3), alcohol (3), workplace (1 — Illinois Workplace Wellness QJE RCT), plus finance, reading, oral health, giving, digital use, digital wellbeing, procrastination, social contact, coaching, emotional support, mixed EMA |
| **Size** | **692,078** units (people or conversations), **9.83 million** events |
| **Intentions & measured behavior** | 19 datasets (including Schema v2 `op: "<="`, `target: 0` abstinence in `mayhugh_alcohol_ema`) |
| **Prompts / randomized interventions** | 16 datasets (including workplace RCT `illinois_wellness`, `drink_less_mrt`, `heartsteps`, `staywell_mrt`, `stepup_gym`) |
| **Self-report / EMA requests** | 24 datasets |
| **Helping conversations** | 11 datasets |
| **Explicit social networks (`edge`)** | 2 datasets (`nethealth`: 5,036 dated friend/roommate/partner ties; `copenhagen_networks`: 9,199 call/SMS/proximity ties) |

[![The findings board](visuals/findings/board.png)](https://blankr3.github.io/behavior-benchmarks/visuals/findings/)

---

## Where everything lives

| Folder / File | What is in it | Start with |
|---|---|---|
| [`FINDINGS.md`](FINDINGS.md) & [`results/evidence_pack.json`](results/evidence_pack.json) | All 19 machine-audited empirical findings (Benchmark + Exploratory; zero WIP literature), with per-study tables & confidence rules | [FINDINGS.md](FINDINGS.md) |
| [`visuals/`](visuals/README.md) | Master plot provenance index + live GitHub Pages: findings board, 4-act essay, real-graph coupling chart, interactive streaks model, 60s video | [visuals/README.md](visuals/README.md) |
| [`datasets/`](datasets/README.md) | One auto-generated card per dataset: source, license + `commercial_ok`, event breakdown, task results | [datasets/README.md](datasets/README.md) |
| [`results/`](results/README.md) | Pooled cross-dataset tables, dropout-free revisions, RCT comparisons, forecasting & JITAI baselines | [SYNTHESIS.md](results/SYNTHESIS.md), [REVISION.md](results/REVISION.md), [TASKS.md](results/TASKS.md) |
| [`exploratory/`](exploratory/README.md) | Non-preregistered dynamics: Markov persistence (check-ins & self-set goals), susceptibility audits, NetHealth real-graph peer coupling | [PHYSICS.md](exploratory/PHYSICS.md), [NETWORK_COUPLING.md](exploratory/NETWORK_COUPLING.md) |
| [`docs/`](docs/README.md) | Schema design, Track A protocol, external audit log (`GAPS.md`), curated candidate datasets for open blind spots | [PROTOCOL.md](docs/PROTOCOL.md), [GAPS.md](docs/GAPS.md), [CANDIDATE_DATASETS.md](docs/CANDIDATE_DATASETS.md) |
| [`paper/`](paper/PAPER.md) | Working Track A paper, figures, and PDF | [PAPER.md](paper/PAPER.md), [paper.pdf](paper/paper.pdf) |
| [`literature/`](literature/README.md) | **WIP (living evidence companion):** unregistered working notes on BCTs, retention, therapy traditions, and AI delivery | [literature/README.md](literature/README.md) |
| `behavior_benchmarks/`, `scripts/`, `tests/` | Installable zero-dependency Schema v2 package + `bb` CLI, all 51 adapters, analyses, and 18 unit tests | [scripts/adapters/README.md](scripts/adapters/README.md) |
| `catalog.json`, `datasets.json`, `splits.json`, `benchmark_protocol.json` | Machine-readable catalog, local build metadata, deterministic 60/20/20 person splits, and locked v2.2 holdout manifest | [`benchmark_protocol.json`](benchmark_protocol.json) |

---

## Load data (3 lines)

The core package (`behavior_benchmarks/`) uses **Python's standard library only** (`numpy`, `scikit-learn`, `pyarrow`, and `playwright` are strictly optional).

```bash
pip install -e .                          # installs `behavior_benchmarks` + `bb` CLI (zero required deps)
bb list --commercial-only                 # list all 25 datasets with unambiguous commercial licenses
bb summary lifesnaps                      # inspect unit, event, and kind counts
bb validate illinois_wellness --strict    # validate every row against Schema v2 + taxonomy
bb export-parquet lifesnaps               # optional columnar Parquet export (needs `pyarrow`)
```

```python
import behavior_benchmarks as bb

bb.names(commercial_only=True)            # locally built datasets cleared for commercial use
bb.card('illinois_wellness')              # source, citation, license, commercial_ok, design
for e in bb.events('lifesnaps', 'intention'): ...
done = bb.enactments(list(bb.events('lifesnaps', ('intention', 'behavior'))))
sum(d['enacted'] for d in done) / len(done)   # 0.77: daily step goals met
```

*(Backward-compatible `python3 -I scripts/load.py` and `python3 -I scripts/...` continue to work without installing.)*

To fetch and build any of the 29 non-committed datasets locally:

```bash
python3 -I scripts/build.py nethealth copenhagen_networks   # one or more datasets
python3 -I scripts/build.py --all                           # all 51 adapters
```

---

## One format (Schema v2)

Every raw source — Fitbit export, bank statement, workplace HR table, social network survey, counselling transcript, or university click log — is mapped into one JSONL event stream (`data/<dataset>/events.jsonl`) with **11 event kinds** (8 core v1 kinds + 3 Schema v2 kinds):

| Kind | What it is | Main fields |
|---|---|---|
| `intention` | a goal or plan the person holds | `behavior`, `target`, optional `op` (`>=`, `<=`, `==` for abstinence), `horizon`, `set_by`, `strength` |
| `opportunity` | a moment the behavior or a prompt could happen | `available`, `planned` |
| `prompt` | something delivered to the person, randomized or not | `prompted`, `p_prompt` in `[0, 1]`, `content`, `arm` |
| `report` | a request for self-report, and whether an answer came | `asked_by`, `answered` (bool), `latency`, `value` |
| `behavior` | what was done, measured or reported | `behavior`, `value`, `unit_of_measure`, `source`, `window` |
| `measure` | a scored scale or momentary state | `construct` (self-efficacy, craving, stress, productivity…), `instrument`, `value` |
| `turn` | a turn in a helping conversation | `role`, `act` (`question`, `reflection`, `advice_or_information`, `affirmation`, `other`), `text` |
| `outcome` | a result for the whole person or conversation | `name`, `value` |
| `person` *(v2)* | static baseline demographics / traits | `traits` (dict), optional `cohort`, `arm` |
| `edge` *(v2)* | explicit peer, roommate, partner, or group tie | `target_unit` or `group_id`, `relation`, optional `weight`, `directed` |
| `observation` *(v2)* | explicit active, wear-time, pause, or censoring window | `status` (`active`, `censored`, `paused`, `wear`), optional `start_t`, `end_t` |

Every row carries `dataset`, `domain`, `unit` (`"<dataset>:<id>"`), `t` (days since the unit's first event, float when time-of-day is known, `None` if unknown), `seq` (int), and `kind`.

Derived views (`behavior_benchmarks/derive.py`) compute **enactment** (preserving exact `t_exact`, directional `op`, and `intention_class`), **asks** (exposure days + `t_exact`), and deterministic hash-based 60/20/20 person **splits** (`splits.json`).

---

## Main empirical findings

Full tables with leave-one-dataset-out and leave-one-domain-out checks: [SYNTHESIS.md](results/SYNTHESIS.md), [REVISION.md](results/REVISION.md), [PHYSICS.md](exploratory/PHYSICS.md), [NETWORK_COUPLING.md](exploratory/NETWORK_COUPLING.md), and [FINDINGS.md](FINDINGS.md).

### 1. Pooled cross-dataset benchmarks (dropout-corrected; self-set goals only)

| Finding | Pooled (95% CI) | Datasets (domains) | New dataset (95% prediction) |
|---|---|---|---|
| **Holds across domains** | | | |
| Among stayers (active ≥ day 28), early answer rate predicts later answer rate | **rho 0.61** (0.55 to 0.67) | 13 (7) | 0.45 to 0.74 |
| Among stayers, week-1 answer rate tells who answers under half in weeks 2–4 | **AUROC 0.86** (0.81 to 0.90) | 5 (4) | 0.80 to 0.91 |
| Past resolved follow-through predicts next self-set intention across people (*who*) | **AUROC 0.76** (0.66 to 0.83) | 8 (3) | 0.51 to 0.90 |
| **Positive on average; wide prediction interval** | | | |
| Among stayers, early self-set enactment predicts later enactment (Goodreads excluded) | **rho 0.61** (0.41 to 0.76) | 6 (2) | 0.07 to 0.88 |
| Week-1 answer rate predicts who is gone by day 28 | **AUROC 0.84** (0.72 to 0.92) | 4 (4) | 0.47 to 0.97 |
| **Not supported / no signal** | | | |
| Within one person, cumulative past rate tells *which day* they follow through | **AUROC 0.42** (0.35 to 0.48) | 6 (2) | no day-level signal |
| Rated intention strength alone predicts enactment | **AUROC 0.60** (0.43 to 0.74) | 2 (2) | too few studies |
| Return-after-a-miss adds signal beyond plain enactment rate | **partial rho 0.08** (-0.01 to 0.18) | 8 (3) | -0.02 to 0.18 |

### 2. Exploratory dynamics, real social graphs & workplace RCTs

- **Weak day-to-day persistence on BOTH check-ins and actual self-set goals ([PHYSICS.md](exploratory/PHYSICS.md)):** 14 of 15 check-in studies (median $\lambda = 0.11$) **and all 6 self-set daily/weekly goal studies** (median $\lambda = 0.09$, all $\le 0.125$; LifeSnaps drops from `0.396` on check-ins to `0.000` on daily step goals) sit in the weak-memory regime ($\xi < 1$ step). Stability is in *who* the person is, not yesterday's streak.
- **Real-graph peer coupling is real, climbs with intimacy & ties — and stays small ([NETWORK_COUPLING.md](exploratory/NETWORK_COUPLING.md)):** Across 589 Notre Dame students and 475k+ double-centered Fitbit pair-days (campus non-friend null `0.000`), same-day step coupling climbs 4× from casual friends (`+0.026`) → close friends (`+0.035`) → roommates (`+0.053`) → romantic partners (`+0.116`). Across ego degree $z$, per-tie coupling stays ~`0.03–0.04` while total peer-mean coupling climbs gently (~$\sqrt{z}$) to `+0.075` same-day / `+0.047` next-day at `8+` friends — far too weak to lock streaks without engineered incentives (vs. solo lag-1 `+0.294` and paid `gym_team` pairs `+0.34`).
- **Workplace wellness & randomized nudges ([T6.md](results/T6.md), [illinois_wellness.md](datasets/illinois_wellness.md)):** In our first workplace RCT (`illinois_wellness`, 4,834 university employees, QJE 2019), a 2-year workplace wellness program showed no detectable lift on objective campus gym visits (`+0.52/yr`, 95% CI `-0.38` to `+1.41`), sick leave (`+0.14 days/yr`), or administrative productivity (`-0.09 SD`). Across the 12 earlier trials (84 arms), 18 survive BH correction (15 from StepUp's shared-control megastudy; 3 outside it: Drink Less evening prompts and 3-person paid gym teams while paid). In Drink Less MRT (`n = 349`), nudges add least at the bottom (`+7 pp` vs. `+15 pp`, flat effect rejected $p < 0.0001$), while testing the arch above 50% remains open (StepUp 52-week ANCOVA is inconclusive, $p = 0.34$).

---

## Plug in your own study (60 seconds)

Validate and fingerprint any external EMA, coaching, habit, or workplace JSONL file against the public benchmark pool with zero extra dependencies:

```bash
bb fingerprint lifesnaps                        # run on any built dataset
bb fingerprint path/to/my_study.jsonl           # run on your own Schema v2 JSONL file
bb fingerprint path/to/my_study.jsonl --json    # machine-readable JSON output
python3 -I examples/plug_in_study.py            # 30-line worked example
```

It checks every row against Schema v2, computes dropout-free stability, self-set intention enactment (*who* vs. *which day*), Markov persistence (`J`, `λ`, `ξ`, between-person variance share), and Weibull survival `k`, and places your study by percentile against the public pool.

---

## Add a dataset

Adding a new public study permanently takes **one self-contained file**: `scripts/adapters/<name>.py` (see [scripts/adapters/README.md](scripts/adapters/README.md) for the exact contract, or copy [mayhugh_alcohol_ema.py](scripts/adapters/mayhugh_alcohol_ema.py) / [illinois_wellness.py](scripts/adapters/illinois_wellness.py) as Schema v2 templates).

1. **Create `scripts/adapters/<name>.py`** exporting `META` (title, domain, URL, citation, license, `redistribute`, design, caveats), `TAXONOMY` (any new behaviors, constructs, or helper-act crosswalks), `fetch(raw)`, and `build(raw)` using `schema.ev(...)`.
2. **Build and strictly validate:**
   ```bash
   python3 -I scripts/build.py <name>
   bb validate <name> --strict
   ```
3. **Refresh the catalog, splits, and dataset page:**
   ```bash
   python3 -I scripts/profiles.py && python3 -I scripts/derive.py
   ```
4. **Verify all tests pass:**
   ```bash
   python3 -I -m unittest discover -s tests -v
   ```

See [docs/CANDIDATE_DATASETS.md](docs/CANDIDATE_DATASETS.md) for the highest-priority open gaps (high-baseline MRTs, high-frequency workplace ESM, social/dyadic cohorts, abstinence studies).

---

## Rebuild everything

All scripts run with Python's standard library unless `uv run --with ...` is shown. Run Python with `-I` on downloaded data so local folders never shadow modules.

```bash
# 1. Fetch & build all 51 adapters (single unified build path)
python3 -I scripts/build.py --all
python3 -I scripts/profiles.py          # -> catalog.json, datasets/*.md, datasets/profiles.json
python3 -I scripts/derive.py            # -> splits.json

# 2. Core benchmark tables (results/)
python3 -I scripts/revision.py          # -> results/REVISION.md, revision.json
python3 -I scripts/cards.py             # -> datasets/CARDS.md, results/cards.json
python3 -I scripts/validity.py          # -> results/VALIDITY.md, validity.json
python3 -I scripts/cross.py             # -> results/CROSS.md, cross.json
uv run --with numpy --with scikit-learn python -I scripts/tasks.py  # -> results/TASKS.md, tasks.json
uv run --with numpy python -I scripts/stepup_replication.py         # -> results/stepup_replication.json
uv run --with numpy python -I scripts/t6.py                         # -> results/T6.md, t6.json
python3 -I scripts/synthesis.py         # -> results/SYNTHESIS.md, synthesis.json

# 3. Audited digest, optional constrained-LLM interpreter, & visuals
python3 -I scripts/digest.py            # -> results/evidence_pack.json (100% deterministic, zero hand-typed stats)
python3 -I scripts/findings.py          # -> FINDINGS.md, visuals/findings/index.html
python3 -I scripts/interpret.py --dry-run   # optional: --provider anthropic|openai|gemini + numeric verifier
python3 -I scripts/physics.py           # -> exploratory/PHYSICS.md, physics.json
python3 -I scripts/network_coupling.py  # -> exploratory/NETWORK_COUPLING.md, visuals/physics/network_coupling.svg
python3 -I scripts/phase_diagram.py     # -> visuals/physics/phase_diagram.svg, who_vs_when.svg, susceptibility.svg
uv run --with numpy python -I scripts/susceptibility.py
uv run --with numpy python -I scripts/predictions.py
# Add --png (with `--with playwright`) to phase_diagram.py / network_coupling.py to refresh 2x PNGs

# 4. Verify all 18 tests across all 51 datasets
python3 -I -m unittest discover -s tests -v
```

## Credit and licenses

Cite the original papers: every [dataset page](datasets/README.md) lists its source URL, citation, license, and `commercial_ok` status (`True` / `False` / `unknown`). Data is committed in `data/` only where the source license explicitly allows redistribution and file size permits; all other datasets are fetched directly from their upstream archive under their original terms. Repository code: **MIT**. Architecture rationale: [DESIGN.md](docs/DESIGN.md).
