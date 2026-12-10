# AI Agent & MCP Server Integration (`bb-mcp`)

`behavior-benchmarks` ships a **zero-dependency Model Context Protocol (MCP) stdio server** (`behavior_benchmarks/mcp_server.py`) using only Python's standard library. It exposes **10 structured tools covering the entire repository** so Antigravity, Claude Code, Claude Desktop, Cursor, Windsurf, or any MCP client can search all 53 studies, all 19 audited findings, all 84 randomized intervention arms, all 11 coaching dialogue corpora, every benchmark/exploratory JSON artifact, and run safe ad-hoc analytics directly on raw Schema v2 event streams.

## 1. One-step setup (no manual JSON editing)

### Option A — Tell your agent to install it
Copy this single sentence into Antigravity, Claude Code, Cursor, or Windsurf:

> *"Clone `https://github.com/blankr3/behavior-benchmarks` and run `python3 -m behavior_benchmarks.cli mcp install` to connect its MCP server."*

### Option B — Run one command yourself
From inside your cloned repo:

```bash
python3 -m behavior_benchmarks.cli mcp install          # auto-detects installed clients (or `bb mcp install` after `pip install -e .`)
python3 -m behavior_benchmarks.cli mcp status           # verify installation
python3 -m behavior_benchmarks.cli mcp uninstall        # remove cleanly anytime
```

Supported `--client` flags: `auto` (default), `antigravity`, `claude-code`, `claude-desktop`, `cursor`, `windsurf`, `all`. Add `--dry-run` to preview changes without writing.

### Option C — Zero-config workspace discovery (Claude Code)
If you open this repository in Claude Code, the root [`.mcp.json`](../.mcp.json) is discovered automatically with zero setup.

## 2. Manual JSON (for custom MCP clients)

If you use another MCP client, add this entry (works from any working directory, no `pip install` required):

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

## 3. All 10 MCP tools (100% repo coverage)

| Tool | What it does |
|---|---|
| `list_datasets` | Full-text `query` search + filters (`commercial_only`, `built_only`, `domain`, Schema v2 `kind`) across all 53 studies |
| `get_dataset_card` | Return source URL, citation, license, `commercial_ok`, design, event counts, and caveats for any study |
| `sample_events` | Stream up to 50 real Schema v2 rows from any built dataset (optionally filtered by `kind`) |
| `get_audited_findings` | Query `results/evidence_pack.json` by `compartment`, `confidence`, or keyword `query`, with automatic `commercial_ok` license tags & per-study drill-downs |
| `search_interventions` | Search all **84 randomized behavioral intervention arms** (`results/t6.json`: goals, planning prompts, cues, commitments, incentives, walking prompts, gym arms) with exact effects, 95% CIs, caveats & `commercial_ok` |
| `get_coaching_insights` | Inspect all **11 coaching & counselling dialogue corpora** (6,570 conversations, 208k turns): helper act shares, listening vs. advice outcome correlations, turn transitions & transcript keyword search |
| `query_results` | Query **any** precomputed JSON in `results/` or `exploratory/` (`artifact="list"` enumerates all; supports `dataset` and `query` filters) |
| `analyze_dataset` | Run safe ad-hoc analysis directly on any built dataset: `mode="schema"` (fields/behaviors/constructs/traits), `"filter"`, `"aggregate"` (group events/enactments/asks by any field including `week`, `day`, `hour_bin`, `trait:<k>`), or `"correlate"` (person-level Spearman/Pearson + 95% bootstrap CI) |
| `validate_and_fingerprint` | Validate any built dataset or external `.jsonl` file and place its persistence/stability against the public benchmark pool |
| `scaffold_new_adapter` | Generate a ready-to-fill Schema v2 adapter file in `scripts/adapters/<name>.py` so an agent can ingest a new dataset cleanly |

## 4. Example agent workflows

- **Product & intervention audit:** *"Search `search_interventions(query='goal')` and `get_audited_findings(query='streak')` to see which behavioral moves actually beat control."*
- **AI coaching agent grounding:** *"Call `get_coaching_insights(dataset='annomi')` to compare listening vs. advice correlations and inspect real helper-to-client turn transitions."*
- **Ad-hoc data science without writing scripts:** *"Run `analyze_dataset(dataset='emolife_ema', mode='correlate', metric_x='measure:anger_rumination', metric_y='measure:self_control')` or `analyze_dataset(dataset='habit_automaticity_daily', mode='aggregate', kind='behavior', field_filters={'value': 0}, group_by='barrier')`."*
- **Adding a new dataset:** *"Call `scaffold_new_adapter(name='remote_work_esm', domain='workplace', url='...', license='CC-BY-4.0')`, implement `fetch()` and `build()`, then run `bb fetch remote_work_esm && bb validate remote_work_esm --strict`."*
