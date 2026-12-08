# Visuals & Plots Index

Every chart, interactive model, and summary visual in this repository is listed below with its full provenance chain: **raw/standardized data → parser & JSON → plot generator → output files**.

Live on GitHub Pages (rebuilds on every push to `main`): <https://blankr3.github.io/behavior-benchmarks/visuals/>

## Interactive & Exploratory Physics Visuals (`visuals/`)

| Visual | Output & Live Link | Data & Parser | Generator | Rebuild command |
|---|---|---|---|---|
| **The physics of follow-through** (3-act essay) | [physics/index.html](physics/index.html) ([live](https://blankr3.github.io/behavior-benchmarks/visuals/physics/)) | `exploratory/physics.json`, `results/revision.json`, `exploratory/susceptibility.json`, `exploratory/susceptibility_stepup.json` | [phase_diagram.py](../scripts/phase_diagram.py) | `uv run --with playwright python -I scripts/phase_diagram.py --png` |
| **Behavioral phase diagram** (15 studies) | [phase_diagram.png](physics/phase_diagram.png), [svg](physics/phase_diagram.svg) | `data/*/events.jsonl` → [physics.py](../scripts/physics.py) → `exploratory/physics.json` | [phase_diagram.py](../scripts/phase_diagram.py) | `python3 -I scripts/physics.py && uv run --with playwright python -I scripts/phase_diagram.py --png` |
| **Who vs. Which Day** (8 self-set intention studies) | [who_vs_when.png](physics/who_vs_when.png), [svg](physics/who_vs_when.svg) | `data/*/events.jsonl` → [revision.py](../scripts/revision.py) → `results/revision.json` | [phase_diagram.py](../scripts/phase_diagram.py) | `python3 -I scripts/revision.py && uv run --with playwright python -I scripts/phase_diagram.py --png` |
| **Nudge susceptibility audit** (Drink Less + StepUp 52-wk check) | [susceptibility.png](physics/susceptibility.png), [svg](physics/susceptibility.svg) | `data/drink_less_mrt/` → [susceptibility.py](../scripts/susceptibility.py) → `exploratory/susceptibility.json`; StepUp 52-wk ANCOVA → `exploratory/susceptibility_stepup.json` | [phase_diagram.py](../scripts/phase_diagram.py) | `uv run --with numpy python -I scripts/susceptibility.py && uv run --with playwright python -I scripts/phase_diagram.py --png` |
| **Real-graph peer coupling & degree scaling** (NetHealth, 475k pair-days) | [network_coupling.png](physics/network_coupling.png), [svg](physics/network_coupling.svg) | `data/nethealth/events.jsonl` (Schema v2 `edge` + `behavior`) → [network_coupling.py](../scripts/network_coupling.py) → `exploratory/network_coupling.json` | [network_coupling.py](../scripts/network_coupling.py) | `uv run --offline --no-project --with playwright python -I scripts/network_coupling.py --png` |
| **Why solo streaks break** (interactive causal model) | [streaks/index.html](streaks/index.html) ([live](https://blankr3.github.io/behavior-benchmarks/visuals/streaks/)) | Anchors calibrated by [calibrate_streaks.py](../scripts/calibrate_streaks.py) → `exploratory/streaks_calibration.json` (from `physics.json` & `predictions.json`) | Hand-built HTML/Canvas (`visuals/streaks/index.html`) | `python3 -I scripts/calibrate_streaks.py` |
| **Audited Findings board** (19 empirical findings, per-study drill-down, zero WIP literature) | [findings/index.html](findings/index.html) ([live](https://blankr3.github.io/behavior-benchmarks/visuals/findings/)), [board.png](findings/board.png) | `results/evidence_pack.json` ← [digest.py](../scripts/digest.py) | [findings.py](../scripts/findings.py) | `python3 -I scripts/digest.py && python3 -I scripts/findings.py` |
| **60-second summary video** *(v0.1 archive — predates v2.1 51-study audit)* | [research-summary-60s.mp4](video/research-summary-60s.mp4), [gif](video/research-summary-60s.gif) | v0.1 snapshot | [video/slides.js](video/slides.js) | Archived |

## Paper & Results Figures (`paper/`, `results/`)

| Figure | Output | Data & Parser | Generator | Rebuild command |
|---|---|---|---|---|
| **Paper figures 1–6** (`fig1_loop` … `fig6_moves`) | [paper/fig1_loop.png](../paper/fig1_loop.png) … [fig6_moves.png](../paper/fig6_moves.png) (+ `.svg`) | `results/synthesis.json`, `results/t6.json`, `results/stepup_replication.json`, literature tables | [figures.py](../scripts/figures.py) + [figures_png.js](../scripts/figures_png.js) | `python3 -I scripts/figures.py && node scripts/figures_png.js` |
| **Cross-dataset answering & helper acts** | [results/cross.png](../results/cross.png), [svg](../results/cross.svg) | `data/*/events.jsonl` → [cross.py](../scripts/cross.py) → `results/cross.json` | [cross.py](../scripts/cross.py) + [render_png.py](../scripts/render_png.py) | `python3 -I scripts/cross.py && uv run --with playwright python -I scripts/render_png.py` |

## Convention for adding any new plot

1. **Data parsing** writes a reproducible JSON artifact under `results/` (confirmatory) or `exploratory/` (exploratory).
2. **Plot generation** reads only that JSON (never hardcoded chat output) and writes `.svg` (and `.png` via `--png` or Playwright) into `visuals/<topic>/`.
3. **Register** the new plot in the index table above and add an existence/integrity check in `tests/`.
