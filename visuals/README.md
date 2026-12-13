# Visuals Index & Provenance

Every visual in this repository is generated directly from committed JSON artifacts — zero hand-typed numbers.

| Visual | Script | Source JSON | Description |
|---|---|---|---|
| [Audited Findings Board](findings/index.html) ([PNG](findings/board.png)) | [`scripts/benchmark/findings.py`](../scripts/benchmark/findings.py) | [`results/evidence_pack.json`](../results/evidence_pack.json) | Filterable empirical findings board with deterministic confidence tiers, per-study drill-downs, and *"Does NOT say"* guardrails |
| [NetHealth Social Coupling](social_coupling.svg) ([PNG](social_coupling.png)) | [`scripts/exploratory/network_coupling.py`](../scripts/exploratory/network_coupling.py) | [`exploratory/network_coupling.json`](../exploratory/network_coupling.json) | Double-centered daily Fitbit step coupling across 589 students and 475k+ pair-days by tie intimacy and degree |
| [MCP Before/After Chat Diff](mcp_demo_card.png) | [`examples/demo_mcp_audit.py`](../examples/demo_mcp_audit.py) | Live MCP JSON-RPC | Mobile portrait comparison showing generic LLM advice vs. MCP-grounded empirical responses |

Reproduce all generated findings, HTML, SVGs, and 2× PNGs with:

```bash
bb refresh --png
```
