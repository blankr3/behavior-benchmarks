# behavior-benchmarks

**An open behavioral product engineering kit for the AI-native age.**

Built on **53 harmonized public longitudinal behavioral studies** (**692,311 people/conversations**, **9.89M events**, **20 domains**, **26 commercial-cleared**) in one zero-dependency Schema v2 event format — with **four practical layers on top** for teams and AI agents building real habit, health, learning, or coaching products:

1. **Verified Mechanism Registry (`bb compare` / `bb evidence`):** Head-to-head RCT & meta-analysis evidence (exact DOIs + raw repo receipts) on real product choices — *matched competitive pods vs. passive social feeds*, *1:1 supporters*, *routine vs. time cues*, *comeback bonuses vs. rigid streaks*, *reflective listening vs. direct advice*.
2. **Self-Expanding Live Literature Search (`search_literature` / `record_evidence`):** When local evidence has a gap, any connected agent queries **OpenAlex + PubMed** (RCTs & meta-analyses) and **Zenodo + OSF** (open datasets) with zero API keys — and can opt-in persist verified DOI-backed findings locally so your knowledge base compounds over time.
3. **Cohort & Group-Learning Simulator (`bb simulate`):** Data-anchored, transparent multi-agent simulator comparing social topologies (`solo`, `global_leaderboard`, `competitive_pod`, `passive_social_feed`, `buddy_pair`, `cooperative_team`) and policies (`comeback_bonus`, `forgiving_streak`, `adaptive_nudges`, `reflective_coach`, `strategy_learning`) split by **Bottom / Middle / Top baseline thirds** with sensitivity bands.
4. **Runnable AI Coach Eval Harness (`bb eval-coach`):** 12 hard real-world behavioral scenarios + an automated scorecard calibrated against **133 expert-coded human MI sessions (`annomi`)** (high-quality coaches: `11%` advice vs. `33%` weak, `57%` listening & open questions).

**Explore live:**
[**Why MCP? Unedited A/B Proof & Playground**](https://blankr3.github.io/behavior-benchmarks/visuals/demo/) · [**Audited Empirical Findings Board**](https://blankr3.github.io/behavior-benchmarks/visuals/findings/) · [**Browse All 53 Datasets**](datasets/README.md) · [**20-Tool MCP Server Guide**](docs/AGENT_MCP.md) · [**Interactive Jupyter Quickstart**](examples/quickstart.ipynb)

### What does the MCP give that regular Claude doesn't?

In our [unedited 3-prompt A/B evaluation](evidence/ab_demo_proof.json) ([interactive visual view](https://blankr3.github.io/behavior-benchmarks/visuals/demo/)):

| Real Product Question | Regular LLM (0 Tools) | Same LLM + `behavior-benchmarks` MCP |
|---|---|---|
| **1. Leaderboard vs. Social Feed vs. 5-Person Pods** | Misattributed Patel 2016 (a financial lottery trial) to gamification (`+900–1,600` steps/day, invented `d`), 0 DOIs, no follow-up check. | Exact verified DOIs (`Zhang 2016 +90%`; `Patel 2019 +920` & `+569` 12-wk follow-up; `Patel 2021 +606`) + NetHealth passive coupling (`r = +0.026–0.035`). |
| **2. Day-60 Bottom-33% Retention Stress-Test (N=300)** | **Fabricated a 16-cell table from thin air** and got Passive Feed direction backward (`32.3%` beating Solo `31.7%`). | Seeded `compare_policies` simulation (`seed=42`): Passive Feed loses across every tier (`29.3%` vs `33.3%`), Global Leaderboard crushes Bottom-33% to `1.0%`, Pod+Comeback lifts Bottom-33% to `23.0%` (`9%–43%` band). |
| **3. Audit & Rewrite a Relapse AI Coach Reply** | Wrote a strong empathetic rewrite (`97/100` when graded), but couldn't score either reply programmatically or gate CI. | Deterministic AnnoMI-calibrated CI grader (`133` sessions, `4,882` turns): Draft **`12/100` (Grade D, 3 flags)** → Verified Rewrite **`100/100` (Grade A, 0 flags)**. |

---

## Quickstart (zero dependencies — Python 3.9+ stdlib)

```bash
git clone https://github.com/blankr3/behavior-benchmarks.git
cd behavior-benchmarks
pip install -e .
```

### 1. Compare product mechanisms head-to-head

```bash
bb compare leaderboard "social feed" buddy
bb evidence "routine cue vs time cue"
```

*Example finding:* Across Zhang & Centola (2016, `N = 790`) and Patel et al. (2019 `N = 602`; 2021 `N = 361`), **small matched competitive pods (3–6 peers)** beat passive social feeds by **+90% attendance** and were the only arm retaining gains after follow-up (`+569` steps/day), whereas unstructured social feeds fell **below solo control** via downward norm ratcheting.

### 2. Simulate group compounding & bottom-tier churn across topologies

```bash
bb simulate --preset social --users 300 --days 60
```

```text
SCENARIO                      COMPL   RET60   BOT33   TOP33   AUTO  SKILL
Pod + Comeback + Learning      35.1   71.7%   46.0%   92.0%   0.63   0.47
1:1 Buddy + Comeback           33.1   68.3%   43.0%   84.0%   0.62   0.46
Matched 5-person pod           27.7   51.3%   14.0%   82.0%   0.51   0.19
Global leaderboard             21.2   37.7%    1.0%   78.0%   0.39   0.14
Solo baseline                  17.5   33.3%    3.0%   68.0%   0.34   0.12
Passive social feed            16.7   29.3%    2.0%   66.0%   0.33   0.12
```

*(Calibrated mechanistic sandbox — every anchor citation and conservative/optimistic sensitivity band is returned alongside the output.)*

### 3. Grade your AI coach against real human coaching benchmarks

```bash
bb eval-coach --list-scenarios
bb eval-coach "Sounds like work really buried you today — completely understandable. What would a realistic backup window look like on late days, or would you like two quick options?" --scenario busy_distracted_barrier
```

Scores unsolicited advice restraint (target `<= 15%`, vs. `11%` high-quality / `33%` weak in `annomi`), reflective listening & open questions (`57%` benchmark), autonomy/non-shaming tone, barrier diagnosis accuracy, and evidence alignment.

### 4. Connect any AI agent in 1 command (20 MCP tools — zero manual JSON)

- **Tell your agent:**
  > *"Clone `https://github.com/blankr3/behavior-benchmarks` and run `python3 -m behavior_benchmarks.cli mcp install` to connect its MCP server."*
- **Or run locally:**
  ```bash
  bb mcp install                 # auto-detects Antigravity, Claude Code, Claude Desktop, Cursor, Windsurf
  bb mcp stats                   # local telemetry: top tools, coverage gaps & saved vs. declined funnel
  bb mcp serve --http            # optional Streamable HTTP server (POST /mcp, GET /health)
  ```

*(Opening this repo in Claude Code also auto-discovers [`.mcp.json`](.mcp.json) with zero setup.)* Full 20-tool reference: **[docs/AGENT_MCP.md](docs/AGENT_MCP.md)**.

### 5. Load harmonized data or diagnose your own app's logs

```python
import behavior_benchmarks as bb

bb.names(commercial_only=True)                                   # commercial-cleared local datasets
en = bb.enactments(list(bb.events('mayhugh_alcohol_ema', ('intention', 'behavior'))))
ev = bb.get_design_evidence('leaderboard vs social feed')        # curated RCTs + 53-study receipts
sim = bb.simulate_cohort('competitive_pod', policies=['comeback_bonus', 'strategy_learning'])
score = bb.evaluate_transcript('Sounds tough. What got in the way today?', scenario_id='post_3_miss_shame')
```

Diagnose your own product's Schema v2 logs against the 53-study reference pool:

```bash
bb fingerprint lifesnaps                      # or path/to/your_app_logs.jsonl
bb fetch habit_automaticity_daily nethealth   # download any of the other 48 studies on demand
```

---

## Architecture & data policy

```text
  53 Public Studies (Zenodo, OSF, GitHub, Figshare, HF — CSV, XLSX, SAV, JSON, dialogues)
        │  bb fetch <name>  (downloads into gitignored raw/<name>/)
        ▼
  Schema v2 Normalization (scripts/adapters/*.py + strict validator & taxonomy)
        │  5 small CC0/CC-BY showcase studies bundled in git (~23 MB); all 53 on demand
        ▼
  Benchmarks & Audited Findings (scripts/benchmark/ → results/evidence_pack.json, t6.json, cross.json)
        ▼
  AI-Native Product Layers (behavior_benchmarks/ + 19-tool MCP server + bb CLI)
   ├── Mechanism Registry & Live OpenAlex/PubMed/Zenodo/OSF Research (research.py)
   ├── Data-Anchored Cohort & Group-Learning Simulator (simulator.py)
   ├── AnnoMI-Calibrated AI Coach Eval Harness (eval_coach.py)
   └── Safe Ad-Hoc Analytics & Product Telemetry Diagnostics (analytics.py, fingerprint.py)
```

- **53 studies across 20 domains** (**5** small CC0/CC-BY showcase datasets bundled in `data/` for offline quickstart & CI: `lifesnaps`, `mayhugh_alcohol_ema`, `gym_team`, `illinois_wellness`, `emolife_ema`; **all 53** reproducible via `bb fetch`; **26** commercial-cleared).
- **11 Schema v2 event kinds:** `intention` (with directional `op`: `>=`, `<=`, `==` for abstinence), `opportunity`, `prompt`, `report`, `behavior`, `measure`, `turn`, `outcome`, `person`, `edge`, and `observation`. Full spec: [docs/DESIGN.md](docs/DESIGN.md).
- **Automated CI verification:** Every push runs all unit tests, Python examples, `examples/quickstart.ipynb`, and `bb refresh --png` via [`.github/workflows/ci-and-refresh.yml`](.github/workflows/ci-and-refresh.yml).

---

## Repository map

| Folder / File | Purpose |
|---|---|
| [`behavior_benchmarks/`](behavior_benchmarks/) | Zero-dependency Python package: `load`, `schema`, `derive`, `analytics`, `research`, `simulator`, `eval_coach`, `mcp_server`, `mcp_install`, `scaffold`, `cli` |
| [`evidence/`](evidence/) | Curated peer-reviewed mechanism registry ([`mechanisms.json`](evidence/mechanisms.json)) & opt-in compounding agent evidence ([`learned_findings.json`](evidence/learned_findings.json)) |
| [`FINDINGS.md`](FINDINGS.md) & [`visuals/findings/`](visuals/findings/index.html) | Machine-audited empirical findings generated deterministically from [`results/evidence_pack.json`](results/evidence_pack.json) |
| [`datasets/`](datasets/README.md) & [`catalog.json`](catalog.json) | 53 dataset cards with source URLs, citations, licenses, `commercial_ok` status, and schemas |
| [`scripts/adapters/`](scripts/adapters/) | 53 reproducible Schema v2 dataset adapters |
| [`scripts/benchmark/`](scripts/benchmark/) | Confirmatory benchmarks (`tasks.py`, `t6.py`, `cross.py`, `synthesis.py`, `revision.py`, `digest.py`, `findings.py`) |
| [`examples/`](examples/) | [`quickstart.ipynb`](examples/quickstart.ipynb), [`load_and_analyze.py`](examples/load_and_analyze.py), [`plug_in_study.py`](examples/plug_in_study.py), [`demo_mcp_audit.py`](examples/demo_mcp_audit.py) |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | How to add a new dataset, mechanism citation, coaching scenario, or benchmark |

---

## Credit, citation, and licenses

Cite the original study papers: every [dataset page](datasets/README.md) lists its source URL, citation, license, and `commercial_ok` status (`True` / `False` / `unknown`). To cite this repository, use [CITATION.cff](CITATION.cff). Repository code: **MIT**.
