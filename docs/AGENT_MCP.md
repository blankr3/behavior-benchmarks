# AI Agent & MCP Server Integration (`bb-mcp`)

`behavior-benchmarks` ships a **zero-dependency Model Context Protocol (MCP) stdio server** (`behavior_benchmarks/mcp_server.py`) using only Python's standard library. Any MCP-compatible agent client (Claude Desktop, Cursor, Windsurf, Antigravity) can directly browse the 51-study catalog, inspect Schema v2 rows, query the 19 machine-audited empirical findings, fingerprint external JSONL studies, and scaffold new dataset adapters.

## 1. Install

```bash
pip install -e .
```

## 2. Configure your MCP client

Add this entry to your MCP config (e.g., `claude_desktop_config.json`, `.cursor/mcp.json`, or Antigravity MCP config):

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

*(Or use `"command": "bb-mcp"` if your Python scripts bin directory is on `PATH`.)*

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

- **Quick data loading:** *"Use `list_datasets` to find commercial-cleared studies with `intention` and `behavior` rows, then `sample_events` on `lifesnaps`."*
- **Grounded fact-checking:** *"Call `get_audited_findings(confidence='high', include_studies=true)` and summarize what holds across domains."*
- **Adding a new dataset:** *"Call `scaffold_new_adapter(name='remote_work_esm', domain='workplace', url='...', license='CC-BY-4.0')`, implement `fetch()` and `build()`, then validate with `bb validate remote_work_esm --strict`."*
