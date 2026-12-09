# AI Agent & MCP Server Integration (`bb-mcp`)

`behavior-benchmarks` ships a **zero-dependency Model Context Protocol (MCP) stdio server** (`behavior_benchmarks/mcp_server.py`) using only Python's standard library. Any MCP-compatible agent client (Antigravity, Claude Desktop, Claude Code, Cursor, Windsurf) can directly browse the 51-study catalog, inspect Schema v2 rows, query the 19 machine-audited empirical findings, fingerprint external JSONL studies, and scaffold new dataset adapters.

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

Supported `--client` flags: `auto` (default), `antigravity`, `claude-desktop`, `cursor`, `windsurf`, `all`. Add `--dry-run` to preview changes without writing.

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

## 3. Available MCP tools

| Tool | What it does |
|---|---|
| `list_datasets` | Filter all 51 studies by `commercial_only`, `built_only`, `domain`, or Schema v2 `kind` |
| `get_dataset_card` | Return source URL, citation, license, `commercial_ok`, design, event counts, and caveats |
| `sample_events` | Stream up to 50 real Schema v2 rows from any built dataset (optionally filtered by `kind`) |
| `get_audited_findings` | Query `results/evidence_pack.json` by `compartment` (`benchmark`/`exploratory`) or `confidence` (`high`/`moderate`/`exploratory`/`inconclusive`), with optional per-study drill-downs |
| `validate_and_fingerprint` | Validate any built dataset or external `.jsonl` file and place its persistence/stability against the public benchmark pool |
| `scaffold_new_adapter` | Generate a ready-to-fill Schema v2 adapter file in `scripts/adapters/<name>.py` so an agent can ingest a new dataset cleanly |

## 4. Example agent workflows

- **Product / design gut-check:** *"Call `get_audited_findings(include_studies=true)` and summarize what holds up across domains about notifications, solo streaks, and peer accountability — and what the data says does NOT work."*
- **Quick data loading:** *"Use `list_datasets` to find commercial-cleared studies with `intention` and `behavior` rows, then `sample_events` on `lifesnaps`."*
- **Adding a new dataset:** *"Call `scaffold_new_adapter(name='remote_work_esm', domain='workplace', url='...', license='CC-BY-4.0')`, implement `fetch()` and `build()`, then run `bb fetch remote_work_esm && bb validate remote_work_esm --strict`."*
