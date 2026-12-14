# Local MCP Data Server (10 Tools, Zero Dependencies)

`behavior-benchmarks` includes a lightweight, local-only stdio Model Context Protocol (MCP) server built purely on the Python standard library. It exposes direct read/query access to the **53 harmonized datasets**, **raw Schema v2 event logs**, **19 machine-audited empirical findings**, and **84 randomized intervention arms**—with no cloud backend, no API keys, and no telemetry.

---

## Quick Setup

```bash
git clone https://github.com/blankr3/behavior-benchmarks.git
cd behavior-benchmarks
pip install -e .
bb mcp install          # auto-detects Antigravity, Claude Code, Claude Desktop, Cursor, Windsurf
```

Other commands:
```bash
bb mcp status           # inspect detected clients
bb mcp uninstall        # remove from client configs
bb mcp serve            # run raw JSON-RPC 2.0 loop over stdio
```

Opening this repo in Claude Code also auto-discovers [`.mcp.json`](../.mcp.json).

---

## Available Tools (10)

| Tool | Purpose |
|---|---|
| `list_datasets` | Search and filter all 53 harmonized datasets by keyword, domain, Schema v2 kind, built status, or `commercial_ok`. |
| `get_dataset_card` | Return full provenance metadata (source URL, citation, license, `commercial_ok`, design, caveats). |
| `sample_events` | Stream up to 50 real Schema v2 JSONL rows from a locally built dataset, optionally filtered by `kind`. |
| `get_audited_findings` | Query all 19 machine-audited cross-study findings (`results/evidence_pack.json`) with CIs, caveats, license tags, and per-study rows. |
| `search_interventions` | Search all 84 randomized intervention arms (`results/t6.json`) by keyword, dataset, design, significance, or `commercial_ok`. |
| `get_coaching_insights` | Inspect the 11 coaching & counselling corpora (`6,570` conversations, `208k` turns) and search real utterances. |
| `query_results` | Query any precomputed JSON artifact in `results/` or `exploratory/` (pass `artifact="list"` to enumerate). |
| `analyze_dataset` | Run ad-hoc `schema`, `filter`, `aggregate`, or person-level `correlate` (with 95% bootstrap CI) directly over raw `data/<name>/events.jsonl`. |
| `validate_and_fingerprint` | Validate any built dataset or external Schema v2 log (`.jsonl`) and compute benchmark diagnostics against the 53-study pool. |
| `scaffold_new_adapter` | Generate a starter Schema v2 adapter file in `scripts/adapters/<name>.py`. |

> **Note on local data:** Five small CC0/CC-BY showcase datasets are bundled in `data/` by default. To query raw event rows for any of the other 48 studies, run `bb fetch <dataset_name>` first.
