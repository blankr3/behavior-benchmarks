# behavior-benchmarks

**53 harmonized public longitudinal behavioral studies in one Schema v2 event format** — **692,311 units**, **9.89M events**, **20 domains**, **26 commercial-cleared** (zero-dependency Python 3.9+ stdlib core).

Every published behavioral study normally ships in incompatible SPSS `.sav`, Stata `.dta`, Excel, or custom CSV formats with undocumented missing codes. This repository provides reproducible download-and-build adapters (`scripts/adapters/`), a strict event schema (`Schema v2`), explicit upstream license auditing (`commercial_ok`), and machine-audited cross-study empirical benchmarks computed directly from the raw event logs.

**Explore:**
[**Audited Empirical Findings Board**](https://blankr3.github.io/behavior-benchmarks/visuals/findings/) · [**Browse All 53 Datasets**](datasets/README.md) · [**Schema v2 Spec**](FORMAT.md) · [**10-Tool Data MCP Server**](docs/AGENT_MCP.md) · [**Jupyter Quickstart**](examples/quickstart.ipynb)

---

## What Harmonization Unlocks (Examples Directly From the Raw Logs)

Because all 53 studies share one event schema (`intention`, `behavior`, `prompt`, `report`, `measure`, `turn`, `edge`, `opportunity`), cross-study queries take a few lines of Python instead of weeks of per-study ETL. All 19 audited findings live in [FINDINGS.md](FINDINGS.md) and [`results/evidence_pack.json`](results/evidence_pack.json):

- **Person vs. day predictability (pooled across self-set goal studies):** Past follow-through predicts **who** acts next (**AUROC 0.76**, replicated across domains) far better than **which day** a given person will slip (**AUROC 0.42** within-person).
- **The 3-miss cliff vs. actual habit automaticity:** Across 7 unpaid apps, **40–77%** of users never return after 3 consecutive misses (vs. **0–2%** in paid/structured trials). Yet in `habit_automaticity_daily` (`5,762` transitions, user-clustered bootstrap), measured habit automaticity (SRBAI 1–7) still **grows** after 1–3 missed days (**`+0.079`**, 95% CI `+0.054` to `+0.107`), and only stalls at **4–7 missed days (`-0.024`)**.
- **Notification cadence fatigue vs. copy variation (raw MRT logs):** In `heartsteps` (5x/day randomized prompts, `4,820` decision points), Week-1 lift (**`+107` steps** in 30 min, CI `+54` to `+156`) collapses by Weeks 3–6 (**`-17` steps**, CI `-54` to `+13`). In `drink_less_mrt` (1x/day 8pm push, `10,470` days), lift stays positive overall (**`+4.3 pp`**, CI `+2.4` to `+6.3 pp`), while freshly written varied copy (`34.1%`) vs. identical default copy (`34.4%`) differs by **`-0.3 pp`** (CI `-2.7` to `+2.2 pp`).
- **Natural peer coupling (`nethealth`, 475k+ Fitbit pair-days):** Double-centered daily step correlations rise with tie intimacy (`+0.026` casual friend → `+0.116` romantic partner vs. `+0.004` campus non-friend null).
- **Coaching dialogue style (`annomi`, 133 sessions, 4,882 helper turns):** Listening/reflection correlates positively with MI session quality (`ρ = +0.491`) while direct advice correlates negatively (`ρ = -0.552`; `11%` advice share in high-quality sessions vs. `33%` in low-quality).

---

## Quickstart (Zero Dependencies — Python 3.9+)

```bash
git clone https://github.com/blankr3/behavior-benchmarks.git
cd behavior-benchmarks
pip install -e .
```

Five small CC0 / CC-BY showcase datasets (`emolife_ema`, `illinois_wellness`, `lifesnaps`, `mayhugh_alcohol_ema`, `smoking_lapse_ema`) are bundled in `data/` so examples and CI work offline immediately. Fetch any of the remaining public studies on demand:

```bash
bb list                                           # all 53 datasets, domains, commercial_ok status
bb list --commercial-only                         # 26 unambiguously commercial-cleared studies
bb fetch heartsteps drink_less_mrt habitwalk      # download & normalize from upstream into data/
bb findings --confidence high                     # query machine-audited findings (results/evidence_pack.json)
bb validate lifesnaps --strict                    # validate against Schema v2
bb fingerprint path/to/your_app_logs.jsonl        # benchmark your own logs against the 53-study pool
```

### Python API

```python
import behavior_benchmarks as bb

# Inspect commercial-cleared built datasets
bb.names(commercial_only=True)

# Stream normalized Schema v2 events across any dataset
rows = list(bb.events('mayhugh_alcohol_ema', ('intention', 'behavior')))
en = bb.enactments(rows)

# Run ad-hoc person-level correlations or group aggregates
bb.analyze_dataset('emolife_ema', mode='correlate',
                   metric_x='measure:anger_rumination', metric_y='measure:self_control')

# Query audited cross-study findings & randomized intervention arms
pack = bb.evidence_pack()
arms = bb.search_interventions(query='goal', commercial_only=True)
```

### Optional Local MCP Server (10 Data Tools, Stdio Only)

If you use Claude Code, Cursor, Windsurf, or Antigravity and want your coding agent to query the 53 harmonized datasets, raw event rows, and audited JSON artifacts directly:

```bash
bb mcp install        # auto-configures detected local MCP clients (no cloud/telemetry)
```

*(Opening this repo in Claude Code also auto-discovers [`.mcp.json`](.mcp.json).)* Tool reference: **[docs/AGENT_MCP.md](docs/AGENT_MCP.md)**.

---

## Repository Layout

| Path | Contents |
|---|---|
| [`behavior_benchmarks/`](behavior_benchmarks/) | Zero-dependency Python package (`schema`, `load`, `derive`, `analytics`, `scaffold`, `mcp_server`, `mcp_install`, `cli`) |
| [`scripts/adapters/`](scripts/adapters/) | 53 reproducible upstream fetch-and-normalize adapters → Schema v2 JSONL |
| [`scripts/benchmark/`](scripts/benchmark/) | Reproducible empirical analyses (`raw_probes.py`, `digest.py`, `findings.py`, `t6.py`, `synthesis.py`, `revision.py`) |
| [`datasets/`](datasets/) | One provenance, citation, license, and caveat card per dataset ([index](datasets/README.md)) |
| [`results/`](results/) | Computed JSON benchmark artifacts (`evidence_pack.json`, `raw_probes.json`, `synthesis.json`, `t6.json`, `cross.json`) |
| [`exploratory/`](exploratory/) | Single-cohort exploratory analyses ([`NETWORK_COUPLING.md`](exploratory/NETWORK_COUPLING.md)) |
| [`visuals/`](visuals/) | Machine-audited HTML findings board and NetHealth social coupling plot ([index](visuals/README.md)) |
| [`examples/`](examples/) | Runnable Python scripts and [`quickstart.ipynb`](examples/quickstart.ipynb) |

---

## Contributing a Dataset

```bash
bb new-adapter my_study_name --domain workplace --license CC-BY-4.0
# Implement fetch() and build() in scripts/adapters/my_study_name.py
bb fetch my_study_name
bb validate my_study_name --strict
```

See [CONTRIBUTING.md](CONTRIBUTING.md), [FORMAT.md](FORMAT.md), and [GAPS.md](GAPS.md) for schema rules, license policy, and known blind spots.
