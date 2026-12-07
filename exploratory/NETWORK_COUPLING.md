# Real-graph peer coupling and tie dilution (NetHealth)

*Exploratory analysis on Schema v2 `edge` + `behavior` rows (`scripts/network_coupling.py` → `exploratory/network_coupling.json`).*

Uses **589 students** (572 with in-study social ties; **1,367 unique undirected ties**) followed up to 4 years with daily Fitbit steps (`wear_percent >= 50`). To eliminate campus-wide shared shocks (weather, weekends, home football games, semester breaks), every person-day `log1p(steps)` is **double-centered** by removing both the person mean and the exact calendar-day campus mean.

## Key takeaways

1. **Calendar-shock control passes cleanly:** random non-friend pairs on the same campus show same-day $r = -0.0029$ and next-day lag-1 $r = -0.0000$.
2. **Clean intimacy hierarchy, tiny natural magnitude:** same-day step coupling climbs 4× from casual friends ($+0.026$) to close friends ($+0.035$), roommates ($+0.053$), and romantic partners ($+0.116$).
3. **Next-day causal peer pull is small even for romantic partners:** lag-1 $r = +0.050$ (vs. solo day-to-day lag-1 $r = +0.294$ and vs. `gym_team` joint-cash-bonus pair $r = +0.34$).
4. **Degree scaling ($z = 1\text{–}2 \to 8+$):** per-tie coupling stays small and roughly constant ($\approx 0.03\text{–}0.04$), so total peer-mean coupling rises smoothly (~$\sqrt{z}$) from $+0.036$ to $+0.075$ same-day ($-0.000$ to $+0.047$ next-day) — real, measurable, yet far below streak-locking.

## 1. Coupling by tie intimacy (double-centered daily log-steps)

| Tie type | Pairs | Pair-days | Same-day r (95% CI) | Next-day lag-1 r (95% CI) |
|---|---|---|---|---|
| Random non-friend (campus null) | 1,744 | 475,643 | -0.003 (-0.008 to +0.003) | -0.000 (-0.005 to +0.005) |
| Friend (merely/less close) | 493 | 164,622 | +0.026 (+0.016 to +0.037) | +0.017 (+0.007 to +0.027) |
| Close friend (EspeciallyClose) | 470 | 157,162 | +0.035 (+0.024 to +0.046) | +0.021 (+0.011 to +0.033) |
| Roommate | 230 | 79,359 | +0.053 (+0.037 to +0.072) | +0.020 (+0.005 to +0.033) |
| Romantic partner | 30 | 14,612 | +0.116 (+0.036 to +0.189) | +0.050 (-0.007 to +0.094) |

Reference: solo day-to-day lag-1 persistence (double-centered) = **+0.294** (+0.283 to +0.305) across 589 people (296,429 person-days).

## 2. Degree scaling / tie dilution check

| Ego degree bin (in-study ties) | Egos | Mean z | Per-tie same-day r (95% CI) | Total peer-mean same-day r (95% CI) | Total peer-mean lag-1 r (95% CI) |
|---|---|---|---|---|---|
| 1–2 ties | 127 | 1.5 | +0.034 (+0.012 to +0.058) | +0.036 (+0.015 to +0.061) | -0.000 (-0.022 to +0.023) |
| 3–4 ties | 163 | 3.5 | +0.030 (+0.017 to +0.044) | +0.041 (+0.023 to +0.058) | +0.022 (+0.009 to +0.034) |
| 5–7 ties | 195 | 5.9 | +0.039 (+0.031 to +0.048) | +0.057 (+0.046 to +0.069) | +0.029 (+0.018 to +0.040) |
| 8+ ties | 87 | 9.4 | +0.040 (+0.031 to +0.048) | +0.075 (+0.059 to +0.090) | +0.047 (+0.033 to +0.063) |
