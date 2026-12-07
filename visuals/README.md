# Visuals

Everything here is made from the data and documents in this repo. Nothing here is a source: the numbers live in `results/`, `exploratory/` and `findings.json`.

| Visual | What it is | Open |
|---|---|---|
| **Findings board** | Every finding as a card, with its number and how far it can be trusted. Filter by status and by source. | [findings/index.html](findings/index.html), picture: [findings/board.png](findings/board.png) |
| **Why streaks break** | An interactive model: rows of people, tiles of days, and what changes when people are tied together. A model, not a result. | [streaks/index.html](streaks/index.html) |
| **Behavioral phase diagram** | Empirical phase diagram of 15 studies (temporal persistence vs. between-person field variance) and linear-response prompt susceptibility. | [physics/index.html](physics/index.html), pictures: [phase_diagram.png](physics/phase_diagram.png), [susceptibility.png](physics/susceptibility.png) |
| **60-second summary** | A narrated video of the main results. | [video/research-summary-60s.mp4](video/research-summary-60s.mp4) |

GitHub shows the HTML files as code. The live versions are at <https://blankr3.github.io/behavior-benchmarks/visuals/> (`findings/`, `streaks/`, `physics/`) and update on every push to main.

To rebuild: the board with `python scripts/findings.py` then `node scripts/findings_shot.js`; the phase diagram with `python3 -I scripts/phase_diagram.py`; the video slides with `video/slides.js`.
