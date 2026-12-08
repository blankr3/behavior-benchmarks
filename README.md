# Behavior benchmarks

> **v2.1 · Pure Open Behavioral Benchmark:** **51 harmonized longitudinal datasets** across **18 domains** (**692,078 units**, **9.83M events**) in **Schema v2** (11 event kinds, directional abstinence targets, exact timestamps, explicit `edge`/`person`/`observation` kinds, and `commercial_ok` license flags). Zero-dependency installable Python library, `bb` CLI, **Jupyter quickstart notebook**, and **zero-dependency MCP server (`bb-mcp`)** for AI agents.

**Live interactive pages (GitHub Pages):**
**[Audited Findings Board (19 cards)](https://blankr3.github.io/behavior-benchmarks/visuals/findings/)** · **[4-Act Visual Essay](https://blankr3.github.io/behavior-benchmarks/visuals/physics/)** · **[Interactive Streaks & Tie-Dilution Model](https://blankr3.github.io/behavior-benchmarks/visuals/streaks/)** · **[Visuals & Provenance Index](visuals/README.md)**

## Quick navigation

| I want to… | Go here |
|---|---|
| **Read the 19 machine-audited empirical findings** (with per-study tables & caveats) | [FINDINGS.md](FINDINGS.md) · [Interactive board](https://blankr3.github.io/behavior-benchmarks/visuals/findings/) |
| **Explore the 4-act charts & interactive streaks simulator** | [4-act essay](https://blankr3.github.io/behavior-benchmarks/visuals/physics/) · [Streaks model](https://blankr3.github.io/behavior-benchmarks/visuals/streaks/) · [visuals/README.md](visuals/README.md) |
| **Run the interactive Jupyter Quickstart** | [`examples/quickstart.ipynb`](examples/quickstart.ipynb) · [`examples/load_and_analyze.py`](examples/load_and_analyze.py) |
| **Connect an AI agent via MCP (`bb-mcp`)** | [docs/AGENT_MCP.md](docs/AGENT_MCP.md) |
| **Browse all 51 datasets, sources & commercial licenses** | [datasets/README.md](datasets/README.md) · `bb list --commercial-only` |
| **Benchmark my own study in 60 seconds** | `bb fingerprint path/to/my_study.jsonl` · [`examples/plug_in_study.py`](examples/plug_in_study.py) |
| **Add a new dataset** | `bb new-adapter <name>` · [Add a dataset](#add-a-dataset) · [CANDIDATE_DATASETS.md](docs/CANDIDATE_DATASETS.md) |
| **Inspect statistical audits & preregistration protocol** | [PROTOCOL.md](docs/PROTOCOL.md) · [GAPS.md](docs/GAPS.md) · [SYNTHESIS.md](results/SYNTHESIS.md) |

---

## Clean physical repository structure

Every layer lives in its own compartment with zero mixing of unverified drafts:

```text
behavior-benchmarks/
├── behavior_benchmarks/     # Installable zero-dependency Python package (`bb` CLI + `bb-mcp` server)
│   ├── schema.py            # Schema v2 (11 event kinds, strict type & range validator)
│   ├── derive.py            # Enactments (directional op + t_exact), asks, 60/20/20 person splits
│   ├── load.py              # Streaming loader, commercial_ok filter, load_df(), Parquet, evidence_pack()
│   ├── scaffold.py          # Generates new Schema v2 adapters (`bb new-adapter`)
│   ├── cli.py               # `bb` CLI (`list`, `summary`, `findings`, `validate`, `fingerprint`, `new-adapter`, `mcp`)
│   └── mcp_server.py        # Zero-dependency stdio MCP server for Claude/Cursor/Antigravity agents
├── scripts/
│   ├── adapters/            # All 51 public dataset adapters (one file per study)
│   ├── build.py             # Fetch + build + strictly validate any adapter
│   ├── profiles.py          # Refresh catalog.json + datasets/*.md
│   ├── benchmark/           # Confirmatory analyses, digest.py -> evidence_pack.json, findings.py, interpret.py
│   └── exploratory/         # Non-preregistered dynamics: physics.py, network_coupling.py, susceptibility.py
├── datasets/                # Auto-generated card for every dataset (source, license, commercial_ok, stats)
├── results/                 # Machine-audited benchmark tables + canonical `evidence_pack.json`
├── exploratory/             # Clearly separated exploratory outputs (`PHYSICS.md`, `NETWORK_COUPLING.md`, ...)
├── visuals/                 # Live GitHub Pages: audited findings board, 4-act essay, interactive streaks model
├── examples/                # `quickstart.ipynb`, `load_and_analyze.py`, `plug_in_study.py`
├── docs/                    # `DESIGN.md`, `PROTOCOL.md`, `GAPS.md`, `CANDIDATE_DATASETS.md`, `AGENT_MCP.md`
└── tests/                   # Automated verification across all 51 datasets, Schema v2, verifier & MCP server
```

[![Audited findings board](visuals/findings/board.png)](https://blankr3.github.io/behavior-benchmarks/visuals/findings/)

---

## Install & load data in 30 seconds

The core package requires **only Python 3.9+ standard library** (`pandas`, `numpy`, `scikit-learn`, `pyarrow`, and `playwright` are optional extras).

```bash
pip install -e .                          # installs `behavior_benchmarks`, `bb`, and `bb-mcp`
bb list --commercial-only                 # 25 datasets with unambiguous commercial licenses
bb list --domain workplace                # filter by domain or --kind edge|intention|prompt
bb findings --confidence high             # print high-confidence audited findings in terminal
bb validate illinois_wellness --strict    # validate every row against Schema v2 + taxonomy
```

```python
import behavior_benchmarks as bb

bb.names(commercial_only=True)            # locally built datasets cleared for commercial use
bb.card('illinois_wellness')              # source, citation, license, commercial_ok, design
bb.sample_events('mayhugh_alcohol_ema', kind='intention', limit=3)

# Compute derived enactments (supports directional op='<=', target=0 abstinence & exact t_exact)
rows = list(bb.events('lifesnaps', ('intention', 'behavior')))
done = bb.enactments(rows)
print(f"LifeSnaps daily step goals met: {sum(d['enacted'] for d in done) / len(done):.1%}")

# Load the machine-audited empirical digest directly
pack = bb.evidence_pack()
```

- **Jupyter notebook:** open [`examples/quickstart.ipynb`](examples/quickstart.ipynb)
- **Runnable Python scripts:** `python3 -I examples/load_and_analyze.py` and `python3 -I examples/plug_in_study.py`
- **Pandas / Parquet (optional):** `bb.load_df('illinois_wellness', kind='behavior')` or `bb export-parquet lifesnaps`
- **Build non-committed datasets locally:** `python3 -I scripts/build.py nethealth copenhagen_networks` (or `--all`)

---

## Connect an AI agent (zero-dependency MCP server)

Give Claude Desktop, Cursor, Windsurf, or Antigravity direct tool access to browse the 51-study catalog, stream Schema v2 samples, query `evidence_pack.json`, fingerprint studies, and scaffold new adapters — **zero extra packages required**:

```json
{
  "mcpServers": {
    "behavior-benchmarks": {
      "command": "python3",
      "args": ["-m", "behavior_benchmarks.mcp_server"],
      "cwd": "/absolute/path/to/behavior-benchmarks"
    }
  }
}
```

Full tool reference & example agent prompts: **[docs/AGENT_MCP.md](docs/AGENT_MCP.md)**.

---

## Corpus at a glance

| | |
|---|---|
| **Datasets** | **51** unified under `scripts/adapters/` (**22** committed in `data/`; **29** fetched & built on demand; **25** cleared for commercial use) |
| **Domains** | **18**: physical activity (17), study (7), counselling (6), mental health (3), smoking (3), alcohol (3), workplace (1 — Illinois Workplace Wellness QJE RCT), plus finance, reading, oral health, giving, digital use, digital wellbeing, procrastination, social contact, coaching, emotional support, mixed EMA |
| **Size** | **692,078** units (people or conversations), **9.83 million** events |
| **Schema v2 coverage** | 19 intention+behavior, 16 prompt/RCT, 24 self-report/EMA, 11 helping-dialogue, 2 explicit social graphs (`edge`: `nethealth`, `copenhagen_networks`), 3 baseline `person` tables |

## One format (Schema v2)

| Kind | What it is | Main fields |
|---|---|---|
| `intention` | a goal or plan the person holds | `behavior`, `target`, optional `op` (`>=`, `<=`, `==` for abstinence), `horizon`, `set_by`, `strength` |
| `opportunity` | a moment the behavior or a prompt could happen | `available`, `planned` |
| `prompt` | something delivered to the person, randomized or not | `prompted`, `p_prompt` in `[0, 1]`, `content`, `arm` |
| `report` | a request for self-report, and whether an answer came | `asked_by`, `answered` (bool), `latency`, `value` |
| `behavior` | what was done, measured or reported | `behavior`, `value`, `unit_of_measure`, `source`, `window` |
| `measure` | a scored scale or momentary state | `construct`, `instrument`, `value` |
| `turn` | a turn in a helping conversation | `role`, `act` (`question`, `reflection`, `advice_or_information`, `affirmation`, `other`), `text` |
| `outcome` | a result for the whole person or conversation | `name`, `value` |
| `person` *(v2)* | static baseline demographics / traits | `traits` (dict), optional `cohort`, `arm` |
| `edge` *(v2)* | explicit peer, roommate, partner, or group tie | `target_unit` or `group_id`, `relation`, optional `weight`, `directed` |
| `observation` *(v2)* | explicit active, wear-time, pause, or censoring window | `status` (`active`, `censored`, `paused`, `wear`), optional `start_t`, `end_t` |

---

## Headline audited empirical findings

Every number below is generated programmatically by [`scripts/benchmark/digest.py`](scripts/benchmark/digest.py) into [`results/evidence_pack.json`](results/evidence_pack.json) and graded by a deterministic confidence rubric. See **[FINDINGS.md](FINDINGS.md)** or the **[interactive board](https://blankr3.github.io/behavior-benchmarks/visuals/findings/)** to expand per-study tables and caveats.

| Finding | Estimate | Confidence | Scope |
|---|---|---|---|
| Early answering predicts later answering (among stayers ≥ day 28) | **rho 0.61** (0.55 to 0.67) | **High (Replicated)** | 13 studies, 7 domains |
| Week-1 answering flags quiet weeks 2–4 (among stayers) | **AUROC 0.86** (0.81 to 0.90) | **High (Replicated)** | 5 studies, 4 domains |
| Past resolved follow-through predicts *who* acts on next self-set goal | **AUROC 0.76** (0.66 to 0.83) | **High (Replicated)** | 8 studies, 3 domains |
| Early self-set enactment predicts later enactment (Goodreads excluded) | **rho 0.61** (0.41 to 0.76) | **Moderate** | 6 studies, 2 domains |
| Illinois Workplace Wellness 2-yr RCT (gym, sick leave, productivity) | **+0.52 visits/yr** (-0.38 to +1.41) | **Moderate (Null)** | 4,834 employees (*QJE*) |
| Within one person, cumulative past rate tells *which day* they slip | **AUROC 0.42** (0.35 to 0.48) | **Inconclusive (No signal)** | 6 studies, 2 domains |
| Solo day-to-day Markov persistence (check-ins & self-set goals) | **14/15 & 6/6** (all goals λ ≤ 0.125) | **Exploratory** | 15 check-in, 6 goal studies |
| Real-graph Fitbit step coupling (NetHealth, double-centered) | **+0.026 → +0.116** (8+ ties lag-1 +0.047) | **Exploratory** | 589 students, 475k pair-days |
| Drink Less MRT prompt lift scales with baseline (untested > 35%) | **+7.4 vs +15.2 pp** (p < 0.0001 vs flat) | **Exploratory** | 349 users (StepUp arch p = 0.34) |

---

## Plug in your own study (60 seconds)

```bash
bb fingerprint lifesnaps                        # run on any built dataset
bb fingerprint path/to/my_study.jsonl --json    # validate & benchmark your own study
python3 -I examples/plug_in_study.py            # worked 30-line example
```

## Add a dataset

1. **Scaffold a ready-to-fill Schema v2 adapter:**
   ```bash
   bb new-adapter my_study --domain workplace --url https://doi.org/... --license CC-BY-4.0
   ```
   *(Or ask your MCP-connected AI agent to call `scaffold_new_adapter`.)*
2. **Implement `fetch(raw)` and `build(raw)`** in `scripts/adapters/my_study.py` (see [`illinois_wellness.py`](scripts/adapters/illinois_wellness.py) and [`mayhugh_alcohol_ema.py`](scripts/adapters/mayhugh_alcohol_ema.py) as Schema v2 templates, and [scripts/adapters/README.md](scripts/adapters/README.md) for the exact contract).
3. **Build, strictly validate, and refresh catalog:**
   ```bash
   python3 -I scripts/build.py my_study
   bb validate my_study --strict
   python3 -I scripts/profiles.py && python3 -I scripts/derive.py
   python3 -I -m unittest discover -s tests -v
   ```

## Rebuild pipelines

```bash
# 1. Data & catalog (all 51 adapters)
python3 -I scripts/build.py --all
python3 -I scripts/profiles.py
python3 -I scripts/derive.py

# 2. Audited benchmarks & automated findings/visuals refresh
python3 -I scripts/benchmark/revision.py
python3 -I scripts/benchmark/synthesis.py
bb refresh --png                                  # regenerates evidence_pack.json, FINDINGS.md, HTML, SVGs & 2x PNGs
bb refresh --check                                # CI drift check (also runs automatically in GitHub Actions)
python3 -I scripts/benchmark/interpret.py --dry-run  # optional constrained-LLM interpreter + numeric verifier

# 3. Exploratory dynamics & visuals (scripts/exploratory/)
python3 -I scripts/exploratory/physics.py
python3 -I scripts/exploratory/network_coupling.py
python3 -I scripts/exploratory/phase_diagram.py

# 4. Run full test suite
python3 -I -m unittest discover -s tests -v
```

## Credit and licenses

Cite the original papers: every [dataset page](datasets/README.md) lists its source URL, citation, license, and `commercial_ok` status (`True` / `False` / `unknown`). Data is committed in `data/` only where the source license explicitly allows redistribution and file size permits; all other datasets are fetched directly from their upstream archive under their original terms. Repository code: **MIT**.
