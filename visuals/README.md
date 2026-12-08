# Visuals & Plots Index

Every chart and interactive visual in this public repository is listed below with its full provenance chain: **normalized data → parser & JSON → plot generator → output files**.

Live on GitHub Pages (rebuilds on every push to `main`): <https://blankr3.github.io/behavior-benchmarks/visuals/>

## Live Public Visuals (`visuals/`)

| Visual | Output & Live Link | Data & Parser | Generator | Rebuild command |
|---|---|---|---|---|
| **Audited Findings board** (19 empirical findings, per-study drill-down) | [findings/index.html](findings/index.html) ([live](https://blankr3.github.io/behavior-benchmarks/visuals/findings/)), [board.png](findings/board.png) | `results/evidence_pack.json` ← [digest.py](../scripts/benchmark/digest.py) | [findings.py](../scripts/benchmark/findings.py) | `python3 -I scripts/benchmark/digest.py && python3 -I scripts/benchmark/findings.py` |
| **4-Act empirical visual essay** | [physics/index.html](physics/index.html) ([live](https://blankr3.github.io/behavior-benchmarks/visuals/physics/)) | `exploratory/physics.json`, `results/revision.json`, `exploratory/susceptibility.json`, `exploratory/susceptibility_stepup.json`, `exploratory/network_coupling.json` | [phase_diagram.py](../scripts/exploratory/phase_diagram.py) + [network_coupling.py](../scripts/exploratory/network_coupling.py) | `uv run --with playwright python -I scripts/exploratory/phase_diagram.py --png` |
| **Persistence map** (15 check-in + 6 self-set goal studies) | [phase_diagram.png](physics/phase_diagram.png), [svg](physics/phase_diagram.svg) | `data/*/events.jsonl` → [physics.py](../scripts/exploratory/physics.py) → `exploratory/physics.json` | [phase_diagram.py](../scripts/exploratory/phase_diagram.py) | `python3 -I scripts/exploratory/physics.py && uv run --with playwright python -I scripts/exploratory/phase_diagram.py --png` |
| **Who vs. Which Day** (8 self-set intention studies) | [who_vs_when.png](physics/who_vs_when.png), [svg](physics/who_vs_when.svg) | `data/*/events.jsonl` → [revision.py](../scripts/benchmark/revision.py) → `results/revision.json` | [phase_diagram.py](../scripts/exploratory/phase_diagram.py) | `python3 -I scripts/benchmark/revision.py && uv run --with playwright python -I scripts/exploratory/phase_diagram.py --png` |
| **Nudge susceptibility audit** (Drink Less + StepUp 52-wk check) | [susceptibility.png](physics/susceptibility.png), [svg](physics/susceptibility.svg) | `data/drink_less_mrt/` → [susceptibility.py](../scripts/exploratory/susceptibility.py) → `exploratory/susceptibility.json`; StepUp 52-wk ANCOVA → `exploratory/susceptibility_stepup.json` | [phase_diagram.py](../scripts/exploratory/phase_diagram.py) | `uv run --with numpy python -I scripts/exploratory/susceptibility.py && uv run --with playwright python -I scripts/exploratory/phase_diagram.py --png` |
| **Real-graph peer coupling & degree scaling** (NetHealth, 475k+ pair-days) | [network_coupling.png](physics/network_coupling.png), [svg](physics/network_coupling.svg) | `data/nethealth/events.jsonl` (Schema v2 `edge` + `behavior`) → [network_coupling.py](../scripts/exploratory/network_coupling.py) → `exploratory/network_coupling.json` | [network_coupling.py](../scripts/exploratory/network_coupling.py) | `uv run --with playwright python -I scripts/exploratory/network_coupling.py --png` |
| **Why solo streaks break** (interactive causal & tie-dilution model) | [streaks/index.html](streaks/index.html) ([live](https://blankr3.github.io/behavior-benchmarks/visuals/streaks/)) | Anchors calibrated by [calibrate_streaks.py](../scripts/exploratory/calibrate_streaks.py) → `exploratory/streaks_calibration.json` | Hand-built HTML/Canvas (`visuals/streaks/index.html`) | `python3 -I scripts/exploratory/calibrate_streaks.py` |
| **Cross-dataset answering & helper acts** | [results/cross.png](../results/cross.png), [svg](../results/cross.svg) | `data/*/events.jsonl` → [cross.py](../scripts/benchmark/cross.py) → `results/cross.json` | [cross.py](../scripts/benchmark/cross.py) | `python3 -I scripts/benchmark/cross.py` |

## Convention for adding any new plot

1. **Data parsing** writes a reproducible JSON artifact under `results/` (benchmark) or `exploratory/` (exploratory).
2. **Plot generation** reads only that JSON (never hardcoded values) and writes `.svg` (and `.png` via `--png`) into `visuals/<topic>/`.
3. **Register** the new plot in the index table above and add an existence check in `tests/`.
