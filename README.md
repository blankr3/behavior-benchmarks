# behavior-benchmarks

**Do solo habit streaks actually lock in? Do nudges rescue low performers? Do friends make you exercise more?**

We harmonized **53 public longitudinal behavioral studies** (**692,311 people/conversations**, **9.89M events**, **20 domains**) into one zero-dependency open format (Schema v2) to find out — and shipped the loader, CLI, Jupyter quickstart, audited visual essay, and a full-coverage 10-tool MCP server for AI agents.

**Explore live (no install needed):**
[**Audited Findings Board (19 cards)**](https://blankr3.github.io/behavior-benchmarks/visuals/findings/) · [**4-Act Visual Essay**](https://blankr3.github.io/behavior-benchmarks/visuals/physics/) · [**Interactive Streaks & Tie-Dilution Simulator**](https://blankr3.github.io/behavior-benchmarks/visuals/streaks/) · [**Browse All 53 Datasets**](datasets/README.md)

[![Persistence map across 15 check-in studies and 6 self-set goal studies](visuals/physics/phase_diagram.png)](https://blankr3.github.io/behavior-benchmarks/visuals/physics/)

---

## Start here — what do you want to do?

| Goal | Fastest entry point |
|---|---|
| **Read the main findings** (with confidence tiers, caveats & per-study tables) | [FINDINGS.md](FINDINGS.md) · [Interactive Board](https://blankr3.github.io/behavior-benchmarks/visuals/findings/) |
| **See the 4 charts & interactive simulator** | [4-Act Visual Essay](https://blankr3.github.io/behavior-benchmarks/visuals/physics/) · [Streaks Simulator](https://blankr3.github.io/behavior-benchmarks/visuals/streaks/) · [Visuals Index](visuals/README.md) |
| **Load & analyze the 51 datasets in Python** | [Demo 1 below](#1-load-data-python-cli--notebook) · [`examples/quickstart.ipynb`](examples/quickstart.ipynb) |
| **Regenerate all findings & charts** | [Demo 2 below](#2-regenerate-findings--visualizations) (`bb refresh --png`) |
| **Benchmark your own study or add a dataset** | [Demo 3 below](#3-benchmark-your-own-study-or-add-a-new-dataset) · [CONTRIBUTING.md](CONTRIBUTING.md) |
| **Connect an AI agent (Claude / Cursor / Antigravity)** | [Demo 4 below](#4-connect-an-ai-agent-zero-dependency-mcp-server) · [docs/AGENT_MCP.md](docs/AGENT_MCP.md) |

---

## Four 60-second demos

First, install the zero-dependency core package (Python 3.9+ standard library only; `pandas`, `numpy`, `scikit-learn`, `pyarrow`, and `playwright` are optional):

```bash
git clone https://github.com/blankr3/behavior-benchmarks.git
cd behavior-benchmarks
pip install -e .
```

### 1. Load data (Python, CLI & Notebook)

Filter by commercial license (`25` datasets cleared), domain, or Schema v2 event kind, stream events, compute derived enactments, or load the audited findings pack:

```bash
bb list --commercial-only --kind person     # filter catalog from terminal
python3 -I examples/load_and_analyze.py     # runnable end-to-end Python demo
```

```python
import behavior_benchmarks as bb

bb.names(commercial_only=True)              # 25 commercial-cleared studies
bb.card('illinois_wellness')                # 4,834 employees, QJE 2019 workplace RCT (CC0-1.0)
bb.sample_events('mayhugh_alcohol_ema', kind='intention', limit=1)

# Derived enactments (handles self-set goals + directional abstinence op='<=' & target=0)
rows = list(bb.events('lifesnaps', ('intention', 'behavior')))
done = bb.enactments(rows)
print(f"LifeSnaps daily step goals met: {sum(d['enacted'] for d in done) / len(done):.1%}")  # 76.9%

# Optional pandas / Parquet
# df = bb.load_df('illinois_wellness', kind='behavior')
# bb.export_parquet('mayhugh_alcohol_ema')
```

- **Interactive notebook:** [`examples/quickstart.ipynb`](examples/quickstart.ipynb) (tested in CI on every push)
- **Fetch any of the other 48 studies on demand:** `bb fetch habit_automaticity_daily nethealth` (or `bb fetch --all`) — 5 small CC0/CC-BY showcase datasets (`lifesnaps`, `mayhugh_alcohol_ema`, `gym_team`, `illinois_wellness`, `emolife_ema`) are bundled in git for instant offline demos and CI; all 53 are reproducible directly from their original open archives.

### 2. Regenerate findings & visualizations

Every chart and card is generated deterministically from committed JSON artifacts — zero hand-typed numbers, and GitHub Actions automatically verifies & refreshes PNGs on pushes to `main`.

```bash
bb refresh --check    # verify FINDINGS.md, HTML & SVGs match source JSONs (zero drift)
bb refresh --png      # regenerate evidence_pack.json, FINDINGS.md, HTML, SVGs & 2x PNGs
```

```text
Wrote results/evidence_pack.json (19 audited findings, sha256=ea9ad32a304ece54)
19 machine-audited findings -> FINDINGS.md, visuals/findings/index.html
visuals/physics/{phase_diagram,who_vs_when,susceptibility,network_coupling}.svg
UP TO DATE: all 7 generated findings & visual files match source JSONs.
```

[![Audited findings board](visuals/findings/board.png)](https://blankr3.github.io/behavior-benchmarks/visuals/findings/)

### 3. Benchmark your own study or add a new dataset

Validate and place any external EMA, habit, coaching, or workplace `.jsonl` file against the 51-study benchmark in seconds — or scaffold a permanent adapter:

```bash
bb validate lifesnaps --strict
bb fingerprint lifesnaps                        # or pass path/to/my_study.jsonl
python3 -I examples/plug_in_study.py            # 30-line worked example
```

Sample output from `bb fingerprint`:

```text
=== Behavioral Physics Fingerprint: demo_work_focus ===
Schema: OK (25 units, 1,000 events, median span 37.4 days; kinds={'person': 25, 'edge': 25, 'report': 950})
Spin chain (n=25): J=0.039 [-0.053, 0.148], lambda=0.037, xi=0.303 asks, between-person field=13%
  Regime: weak-memory regime (xi < 1 ask)
  Benchmark rank (n=15 public studies): lambda at 13.3th pct; field variance at 26.7th pct
Dropout-free stability (stayers >= day 28, n=25): rho=0.67 [0.32, 0.905] (84.6th pct of 13 studies)
```

To contribute a new public dataset permanently (see [CONTRIBUTING.md](CONTRIBUTING.md) & [docs/CANDIDATE_DATASETS.md](docs/CANDIDATE_DATASETS.md)):

```bash
bb new-adapter my_study --domain workplace --url https://doi.org/... --license CC-BY-4.0
# Fill fetch() & build() in scripts/adapters/my_study.py, then:
bb fetch my_study && bb validate my_study --strict
python3 -I scripts/profiles.py && python3 -I scripts/derive.py
```

### 4. Connect an AI agent (one command — zero manual JSON)

Plug `behavior-benchmarks` straight into **Antigravity, Claude Desktop, Cursor, Windsurf, or Claude Code** via our pure-stdlib MCP server (`behavior_benchmarks/mcp_server.py`).

- **Fastest way (tell your agent):**
  > *"Clone `https://github.com/blankr3/behavior-benchmarks` and run `python3 -m behavior_benchmarks.cli mcp install` to connect its MCP server."*
- **Or run one command locally** (auto-detects installed clients and merges safely without touching existing configs):

```bash
bb mcp install                 # auto-detects Antigravity, Claude Code, Claude Desktop, Cursor, Windsurf
bb mcp status                  # check where it is installed
```

*(Opening this repo in Claude Code auto-discovers [`.mcp.json`](.mcp.json) with zero setup.)*

Exposes **10 structured tools covering 100% of the repo** (`list_datasets`, `get_dataset_card`, `sample_events`, `get_audited_findings`, `search_interventions`, `get_coaching_insights`, `query_results`, `analyze_dataset`, `validate_and_fingerprint`, `scaffold_new_adapter`) so any agent can search all 84 randomized intervention arms, inspect the 11 coaching dialogue corpora, run safe ad-hoc filtering/aggregation/correlation over raw event streams, or scaffold new adapters. Run the live 5-claim audit yourself (`python3 -I examples/demo_mcp_audit.py`) or see **[docs/AGENT_MCP.md](docs/AGENT_MCP.md)**.

[![Live MCP 5-claim audit: Standard LLM vs. Agent + behavior-benchmarks MCP](visuals/mcp_demo_card.png)](docs/AGENT_MCP.md)

---

## Headline audited empirical findings

All 19 empirical findings are generated programmatically from computed JSONs into [`results/evidence_pack.json`](results/evidence_pack.json) and graded by a deterministic confidence rubric. Expand per-study tables and **"Does NOT say"** guardrails on the **[interactive Findings Board](https://blankr3.github.io/behavior-benchmarks/visuals/findings/)** or in **[FINDINGS.md](FINDINGS.md)**.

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

## How the pipeline works

```text
  51 Public Studies (Zenodo, OSF, GitHub, Figshare, HF — CSV, XLSX, SAV, JSON, logs)
        │  bb fetch <name>  (downloads raw files into gitignored raw/<name>/)
        ▼
  Normalization Layer (scripts/adapters/*.py + Schema v2 validator & taxonomy check)
        │  writes sorted data/<name>/events.jsonl (4 showcase studies in git; 51 on demand)
        ▼
  Derived Views & Analyses (derive.py enactments/asks → scripts/benchmark & exploratory)
        │  writes audited numeric artifacts: results/*.json & exploratory/*.json
        ▼
  Deterministic Outputs (bb refresh --png)
        └─▶ results/evidence_pack.json, FINDINGS.md, GitHub Pages visuals, CLI & MCP server
```

## Corpus & Schema v2 at a glance

- **53 studies across 20 domains** (**5** small CC0/CC-BY showcase datasets bundled in `data/` for offline quickstart & CI; **all 53** reproducible via `bb fetch`; **26** commercial-cleared): physical activity (17), study (7), counselling (6), mental health (3), smoking (3), alcohol (3), workplace (1 — Illinois Workplace Wellness QJE RCT), habit formation (1 — daily intention, automaticity & cue consistency), emotion regulation (1 — momentary anger rumination & self-control EMA), plus finance, reading, oral health, giving, digital use, digital wellbeing, procrastination, social contact, coaching, emotional support, and mixed EMA.
- **11 Schema v2 event kinds:** `intention` (with directional `op`: `>=`, `<=`, `==` for abstinence), `opportunity`, `prompt`, `report`, `behavior`, `measure`, `turn`, `outcome`, plus v2 `person` (static traits), `edge` (peer/roommate/partner graphs), and `observation` (active/wear/censoring windows). Full spec: [docs/DESIGN.md](docs/DESIGN.md).
- **Perspective & invitation:** Built from a physicist and technologist lens trying to make longitudinal behavioral studies easy to load, audit, and test quantitatively. Every finding ships with explicit confidence tiers, negative controls, and `"Does NOT say"` guardrails — behavioral scientists and researchers are warmly invited to scrutinize the rubric, challenge interpretations, or open a PR with a new study.

## Repository layout

```text
behavior-benchmarks/
├── behavior_benchmarks/     # Installable zero-dependency Python package (`bb` CLI + `bb-mcp` server)
├── scripts/
│   ├── adapters/            # All 51 public dataset adapters (one file per study)
│   ├── build.py             # Fetch + build + strictly validate any adapter
│   ├── profiles.py          # Refresh catalog.json + datasets/*.md
│   ├── refresh.py           # One-command refresh & CI drift check (`bb refresh`)
│   ├── benchmark/           # Confirmatory analyses, digest.py, findings.py, interpret.py
│   └── exploratory/         # Non-preregistered dynamics: physics.py, network_coupling.py, phase_diagram.py
├── datasets/                # Auto-generated card per dataset (source, license, commercial_ok, stats)
├── results/                 # Machine-audited benchmark tables + canonical `evidence_pack.json`
├── exploratory/             # Clearly separated exploratory outputs (`PHYSICS.md`, `NETWORK_COUPLING.md`, ...)
├── visuals/                 # Live GitHub Pages: audited findings board, 4-act essay, interactive streaks model
├── examples/                # `quickstart.ipynb`, `load_and_analyze.py`, `plug_in_study.py`
├── docs/                    # `DESIGN.md`, `PROTOCOL.md`, `GAPS.md`, `CANDIDATE_DATASETS.md`, `AGENT_MCP.md`
└── tests/                   # Unit tests across all 51 datasets, Schema v2, verifier & MCP server
```

## Credit, citation, and licenses

Cite the original papers: every [dataset page](datasets/README.md) lists its source URL, citation, license, and `commercial_ok` status (`True` / `False` / `unknown`). Only 5 small CC0/CC-BY showcase datasets (`lifesnaps`, `mayhugh_alcohol_ema`, `gym_team`, `illinois_wellness`, `emolife_ema`) are bundled in git for offline quickstart and CI; all 53 datasets are fetched directly from their upstream archives via `bb fetch` under their original terms. To cite this benchmark repository itself, use [CITATION.cff](CITATION.cff) (or GitHub's *Cite this repository* button). Repository code: **MIT**.
