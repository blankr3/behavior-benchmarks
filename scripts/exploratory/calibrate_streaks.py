"""Reproducible calibration for visuals/streaks/index.html from exploratory/physics.json & exploratory/predictions.json.
python3 -I scripts/calibrate_streaks.py  ->  exploratory/streaks_calibration.json   (stdlib only)

Checks:
  1. Median solo coupling J and persistence lambda across the 15 studies in exploratory/physics.json.
  2. Exact 1:1 causal coupling K1 that reproduces gym_team's observed 3-week pair correlation (r = 0.34).
  3. Expected 30-day outcomes (all 12 people, bottom 3 baselines, typical green streak) across the two levers.
"""
import os as _os, sys as _sys
_S = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
for _p in (_os.path.dirname(_S), _S, _os.path.join(_S, 'benchmark'), _os.path.join(_S, 'exploratory')):
    if _p not in _sys.path: _sys.path.insert(0, _p)
import json, math, os, random
H = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(H, '..', '..')
OUT = os.path.join(R, 'exploratory', 'streaks_calibration.json')

sig = lambda z: 1.0 / (1.0 + math.exp(-z))
P0 = [0.07, 0.11, 0.16, 0.22, 0.30, 0.38, 0.46, 0.54, 0.62, 0.70, 0.78, 0.85]
H0 = [math.log(p / (1.0 - p)) for p in P0]

def pair_corr(K1, two_J, days=21, trials=1000, seed=0):
    """3-week mean-activity correlation between two equal-baseline partners under causal 1:1 coupling K1."""
    rng = random.Random(seed)
    xs, ys = [], []
    for _ in range(trials):
        a = 1 if rng.random() < 0.5 else -1
        b = 1 if rng.random() < 0.5 else -1
        sa = sb = 0
        for _ in range(days):
            na = 1 if rng.random() < sig(two_J * a + 2.0 * K1 * b) else -1
            nb = 1 if rng.random() < sig(two_J * b + 2.0 * K1 * a) else -1
            a, b = na, nb; sa += (a == 1); sb += (b == 1)
        xs.append(sa / days); ys.append(sb / days)
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    vx = sum((x - mx) ** 2 for x in xs); vy = sum((y - my) ** 2 for y in ys)
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / math.sqrt(vx * vy)

def calibrate_k1(target_r, two_J):
    lo, hi = 0.0, 0.5
    for _ in range(18):
        mid = (lo + hi) / 2
        if pair_corr(mid, two_J) < target_r: lo = mid
        else: hi = mid
    k1 = round((lo + hi) / 2, 3)
    return k1, round(pair_corr(k1, two_J), 3)

ORDER = {
    'alone':   [11, 10, 9, 8, 7, 6, 5, 4, 3, 2, 1, 0],
    'pair':    [11, 0, 10, 1, 9, 2, 8, 3, 7, 4, 6, 5],
    'similar': [11, 10, 9, 8, 7, 6, 5, 4, 3, 2, 1, 0],
    'mixed':   [11, 8, 5, 2, 10, 7, 4, 1, 9, 6, 3, 0],
    'cohort':  [11, 10, 9, 8, 7, 6, 5, 4, 3, 2, 1, 0],
}

def peers_of(r, mode):
    if mode == 'alone': return []
    if mode == 'cohort': return [k for k in range(12) if k != r]
    ord_ = ORDER[mode]; pos = ord_.index(r); sz = 2 if mode == 'pair' else 4
    pod = (pos // sz) * sz
    return [k for k in ord_[pod:pod + sz] if k != r]

def sim_scenario(dh, mode, two_J, K1, trials=400, seed=1337):
    rng = random.Random(seed); R_, C = 12, 30
    peers = [peers_of(r, mode) for r in range(R_)]
    done = bot = streak = 0.0
    for _ in range(trials):
        S = [[0] * C for _ in range(R_)]
        for r in range(R_): S[r][0] = 1 if rng.random() < sig(H0[r] + dh) else -1
        for c in range(1, C):
            for r in range(R_):
                ps = peers[r]
                soc = 2.0 * K1 * sum(S[k][c - 1] for k in ps)
                S[r][c] = 1 if rng.random() < sig(H0[r] + dh + two_J * S[r][c - 1] + soc) else -1
        runs = []
        for r in range(R_):
            cur = 0
            for c in range(C):
                if S[r][c] == 1: done += 1; bot += (r < 3); cur += 1
                elif cur: runs.append(cur); cur = 0
            if cur: runs.append(cur)
        streak += (sum(runs) / len(runs) if runs else 0.0)
    return {'dh': dh, 'odds_mult': round(math.exp(dh), 2), 'mode': mode, 'degree_z': len(peers[0]),
            'total_pull': round(len(peers[0]) * K1, 2),
            'all_done': round(done / (trials * R_ * C), 3),
            'bottom3_done': round(bot / (trials * 3 * C), 3),
            'typical_streak_days': round(streak / trials, 2)}

def main():
    P = json.load(open(os.path.join(R, 'exploratory', 'physics.json')))
    PR = json.load(open(os.path.join(R, 'exploratory', 'predictions.json')))
    Js = sorted(v['A']['J'] for v in P.values() if 'A' in v)
    lams = sorted(v['A']['lam'] for v in P.values() if 'A' in v)
    med_J, med_lam = Js[len(Js) // 2], lams[len(lams) // 2]
    pair_row = next(x for x in PR['teams'] if x['arm'] == 'team of two')
    target_r = pair_row['incentive']['r']
    k1, achieved_r = calibrate_k1(target_r, 2.0 * med_J)
    scenarios = [
        sim_scenario(0.00, 'alone', 2 * med_J, k1),
        sim_scenario(1.38, 'alone', 2 * med_J, k1),
        sim_scenario(0.70, 'pair', 2 * med_J, k1),
        sim_scenario(0.00, 'similar', 2 * med_J, k1),
        sim_scenario(0.70, 'mixed', 2 * med_J, k1),
        sim_scenario(0.00, 'cohort', 2 * med_J, k1),
        sim_scenario(0.70, 'cohort', 2 * med_J, k1),
    ]
    out = {
        'anchors': {
            'n_physics_studies': len(Js), 'median_J': med_J, 'median_lambda': med_lam,
            'gym_pair_target_r': target_r, 'calibrated_K1': k1, 'simulated_pair_r': achieved_r,
            'baselines_P0': P0, 'drink_less_max_dh': 1.38,
        },
        'scenarios': scenarios,
    }
    with open(OUT, 'w') as o: json.dump(out, o, indent=1)
    print(f'Median J={med_J}, lambda={med_lam}; calibrated K1={k1} -> r={achieved_r} (target {target_r})')
    for s in scenarios:
        print(f"  dh={s['dh']:4.2f} {s['mode']:7s} (z={s['degree_z']:2d}, pull={s['total_pull']:4.2f}) -> all={s['all_done']:.0%}  bottom3={s['bottom3_done']:.0%}  streak={s['typical_streak_days']:.1f}d")

if __name__ == '__main__':
    main()
