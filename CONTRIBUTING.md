# Contributing to behavior-benchmarks

Thank you for helping expand the open longitudinal behavioral benchmark!

## Highest-priority dataset contributions

See [docs/CANDIDATE_DATASETS.md](docs/CANDIDATE_DATASETS.md) for the four highest-impact open gaps:
1. **Workplace / productivity** longitudinal studies (ESM, daily diaries, objective logs)
2. **High-baseline ($p > 0.50$) micro-randomized trials (MRTs)** with logged randomization probabilities
3. **Peer / dyadic / social-network** cohorts using Schema v2 `edge` rows
4. **Abstinence / reduction** goals using Schema v2 `op: "<="`, `target: 0`

## Adding a new dataset in 4 steps

1. **Scaffold a Schema v2 adapter:**
   ```bash
   bb new-adapter <dataset_name> --domain workplace --url https://doi.org/... --license CC-BY-4.0
   ```
   *(Or use the `scaffold_new_adapter` tool from the built-in MCP server — see [docs/AGENT_MCP.md](docs/AGENT_MCP.md).)*
2. **Implement `fetch(raw)` and `build(raw)`** in `scripts/adapters/<dataset_name>.py`.
   - Use [`scripts/adapters/illinois_wellness.py`](scripts/adapters/illinois_wellness.py) or [`scripts/adapters/mayhugh_alcohol_ema.py`](scripts/adapters/mayhugh_alcohol_ema.py) as Schema v2 templates.
   - Pin upstream download URLs/DOIs/commits and preserve exact fractional timestamps (`t`) whenever clock time is available.
   - Set `redistribute: True` **only** if the upstream license unambiguously permits redistribution (e.g., `CC-BY-4.0`, `CC0-1.0`, `Apache-2.0`).
3. **Build, strictly validate, and refresh metadata:**
   ```bash
   bb fetch <dataset_name>
   bb validate <dataset_name> --strict
   python3 -I scripts/profiles.py
   python3 -I scripts/derive.py
   ```
   *(New `data/<dataset_name>/events.jsonl` files stay gitignored automatically — PRs commit only the adapter, updated metadata/cards, and derived benchmark outputs, never bulk raw data.)*
4. **Verify tests & findings before opening a PR:**
   ```bash
   python3 -I -m unittest discover -s tests -v
   bb refresh --check
   ```

## Adding a new analysis or visualization

- **Confirmatory benchmarks** live in `scripts/benchmark/` → `results/`.
- **Exploratory dynamics** live in `scripts/exploratory/` → `exploratory/` + `visuals/`.
- Every plot must read from a committed JSON artifact (never hardcoded numbers) and be registered in [visuals/README.md](visuals/README.md).
