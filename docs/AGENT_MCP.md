# AI Agent & MCP Server Integration (`bb-mcp`)

`behavior-benchmarks` ships a **zero-dependency Model Context Protocol (MCP) stdio server** (`behavior_benchmarks/mcp_server.py`, Python stdlib only) exposing **20 structured tools** across 4 layers: curated mechanism evidence + live OpenAlex/PubMed/Zenodo/OSF research (with local monitoring & refusal tracking), cohort & group-learning simulation, AnnoMI-calibrated AI coach evaluation, and full ad-hoc analytics over 53 harmonized behavioral studies.

## 1. One-step setup (no manual JSON editing)

### Option A — Tell your agent to install it
Copy this single sentence into Antigravity, Claude Code, Cursor, or Windsurf:

> *"Clone `https://github.com/blankr3/behavior-benchmarks` and run `python3 -m behavior_benchmarks.cli mcp install` to connect its MCP server."*

### Option B — Run one command yourself
```bash
python3 -m behavior_benchmarks.cli mcp install          # auto-detects Antigravity, Claude Code, Claude Desktop, Cursor, Windsurf
python3 -m behavior_benchmarks.cli mcp status
python3 -m behavior_benchmarks.cli mcp stats            # view local tool usage, top gaps & saved vs. declined funnel
python3 -m behavior_benchmarks.cli mcp serve --http     # optional Streamable HTTP endpoint (POST /mcp, GET /health)
python3 -m behavior_benchmarks.cli mcp uninstall
```

Supported `--client` flags: `auto` (default), `antigravity`, `claude-code`, `claude-desktop`, `cursor`, `windsurf`, `all`.

### Option C — Zero-config workspace discovery (Claude Code)
Opening this repo in Claude Code auto-discovers [`.mcp.json`](../.mcp.json) with zero setup.

## 2. All 20 MCP Tools

### Layer 1 — Mechanism Evidence & Live Literature Flywheel
| Tool | What it does |
|---|---|
| `get_design_evidence` | Primary entry point for product design questions. Searches curated RCTs/meta-analyses, agent-learned evidence, and our 53 studies; explicitly flags gaps (`coverage: strong \| partial \| gap`). |
| `compare_mechanisms` | Head-to-head comparison of 2+ product mechanisms (`["leaderboard", "social feed", "buddy"]`) with DOIs, effect sizes, durability, who it helps/hurts, and backfire modes. |
| `search_literature` | Live zero-API-key search over **OpenAlex + PubMed** filtered to RCTs & meta-analyses (returns DOIs, PMIDs, citation counts, and abstracts). |
| `search_open_datasets` | Live search across **Zenodo + OSF** for open downloadable behavioral datasets with license & `commercial_ok` status. |
| `record_evidence` | **Opt-in only:** Persists a newly verified finding (strictly requiring a valid DOI/PMID and caveats) into local `evidence/learned_findings.json`. Agent explicitly asks user before calling. |
| `log_gap_feedback` | Records when a user declines or defers saving a newly researched gap (plus optional reason) so `bb mcp stats` tracks saved vs. declined conversion. |

### Layer 2 — Cohort & Group-Learning Simulator
| Tool | What it does |
|---|---|
| `simulate_cohort` | Simulates heterogeneous user cohorts across 30–180 days under any social topology (`solo`, `global_leaderboard`, `competitive_pod`, `passive_social_feed`, `buddy_pair`, `cooperative_team`) and stackable policies (`comeback_bonus`, `forgiving_streak`, `adaptive_nudges`, `reflective_coach`, `strategy_learning`). |
| `compare_policies` | Head-to-head multi-scenario simulation on the exact same cohort with Bottom/Middle/Top baseline tercile splits, conservative/optimistic sensitivity bands, and full empirical anchors. |

### Layer 3 — Runnable AI Coach Eval Harness
| Tool | What it does |
|---|---|
| `get_coach_scenarios` | Returns 12 hard, evidence-grounded user scenarios (post-3-miss shame, busy/distracted barrier, emotional parenting trigger, advice resistance, leaderboard demoralization, etc.). |
| `evaluate_coach_transcript` | Scores any AI coach transcript or single reply against AnnoMI-calibrated behavioral guardrails (advice restraint vs. 11%/33% human MI benchmark, listening & open questions vs. 57%, autonomy/non-shaming, barrier accuracy). |

### Layer 4 — 53-Study Harmonized Data Foundation & Analytics
| Tool | What it does |
|---|---|
| `list_datasets` | Full-text `query` search + filters (`commercial_only`, `built_only`, `domain`, Schema v2 `kind`) across all 53 studies. |
| `get_dataset_card` | Full metadata card (URL, citation, license, `commercial_ok`, design, caveats). |
| `sample_events` | Stream up to 50 real Schema v2 rows from any built dataset. |
| `get_audited_findings` | Query `results/evidence_pack.json` by `compartment`, `confidence`, or keyword `query`, with automatic `commercial_ok` license tags. |
| `search_interventions` | Search all 84 randomized intervention arms (`results/t6.json`) with effects, 95% CIs, caveats & `commercial_ok`. |
| `get_coaching_insights` | Inspect all 11 coaching & counselling dialogue corpora (6,570 dialogues, 208k turns): act shares, listening vs. advice correlations, turn transitions, and transcript search. |
| `query_results` | Query any JSON artifact in `results/` or `exploratory/` (`artifact="list"` enumerates all). |
| `analyze_dataset` | Safe ad-hoc analysis on any built dataset: `schema`, `filter`, `aggregate` (by any field including `week`, `day`, `hour_bin`, `trait:<k>`), or `correlate` (Spearman/Pearson + 95% bootstrap CI). |
| `validate_and_fingerprint` | Validate any built study or external app log `.jsonl` and compute plain-English product diagnostics (carryover, 3-miss churn cliff, stayer stability, benchmark percentiles). |
| `scaffold_new_adapter` | Generate a ready-to-fill Schema v2 adapter file in `scripts/adapters/<name>.py`. |

## 3. Manual JSON (for custom MCP clients)

```json
{
  "mcpServers": {
    "behavior-benchmarks": {
      "command": "python3",
      "args": ["-m", "behavior_benchmarks.mcp_server"],
      "env": {
        "PYTHONPATH": "/absolute/path/to/behavior-benchmarks"
      }
    }
  }
}
```
