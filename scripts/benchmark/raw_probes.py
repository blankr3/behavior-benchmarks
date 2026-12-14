"""Reproducible participant-clustered raw-event probes over harmonized Schema v2 JSONLs (stdlib only).

Usage:
  python3 -I scripts/benchmark/raw_probes.py -> results/raw_probes.json

Computes 2,000-draw user-clustered bootstrap 95% CIs directly from raw participant logs for:
  1. Notification cadence fatigue (heartsteps 5x/day Wk 1 vs Wks 3-6) and copy variation
     (drink_less_mrt 1x/day 8pm: push vs none, plus fresh 'new' vs identical 'standard' copy).
  2. Habit automaticity trajectory across 0, 1-3, and 4-7 consecutive missed days
     (habit_automaticity_daily, SRBAI 1-7 scale).
  3. Randomized daily morning commitment prompt on sensor brisk walking (habitwalk).
"""
import collections, json, math, os, random, sys

H = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(H, '..', '..')
if R not in sys.path:
    sys.path.insert(0, R)

from behavior_benchmarks import load

OUT = os.path.join(R, 'results', 'raw_probes.json')


def _r3(x):
    return None if x is None else round(float(x), 3)


def _cluster_boot_diff(by_u, seed=42, B=2000):
    """User-clustered bootstrap for difference of means: by_u[u] = (sum1, n1, sum0, n0)."""
    us = sorted(by_u)

    def stat(sample_us):
        s1 = n1 = s0 = n0 = 0.0
        for u in sample_us:
            a, b, c, d = by_u[u]
            s1 += a; n1 += b; s0 += c; n0 += d
        return ((s1 / n1) - (s0 / n0)) if (n1 and n0) else None

    est = stat(us)
    rng = random.Random(seed)
    vals = []
    for _ in range(B):
        v = stat([rng.choice(us) for _ in range(len(us))])
        if v is not None:
            vals.append(v)
    vals.sort()
    s1 = sum(v[0] for v in by_u.values()); n1 = int(sum(v[1] for v in by_u.values()))
    s0 = sum(v[2] for v in by_u.values()); n0 = int(sum(v[3] for v in by_u.values()))
    return {
        'est': _r3(est),
        'ci95': [_r3(vals[int(0.025 * len(vals))]), _r3(vals[int(0.975 * len(vals))])],
        'mean_treated': _r3(s1 / n1) if n1 else None,
        'mean_control': _r3(s0 / n0) if n0 else None,
        'n_users': len(us),
        'n_treated': n1,
        'n_control': n0,
    }


def _cluster_boot_mean(by_u, seed=42, B=2000):
    """User-clustered bootstrap for mean: by_u[u] = list[float]."""
    us = sorted(u for u, xs in by_u.items() if xs)

    def stat(sample_us):
        s = n = 0.0
        for u in sample_us:
            xs = by_u[u]
            s += sum(xs); n += len(xs)
        return (s / n) if n else 0.0

    est = stat(us)
    rng = random.Random(seed)
    vals = sorted(stat([rng.choice(us) for _ in range(len(us))]) for _ in range(B))
    return {
        'est': _r3(est),
        'ci95': [_r3(vals[int(0.025 * B)]), _r3(vals[int(0.975 * B)])],
        'n_users': len(us),
        'n_obs': sum(len(by_u[u]) for u in us),
    }


def compute():
    # 1. HeartSteps (5x/day micro-randomized activity prompts: Week 1 vs Weeks 3-6)
    hs_pr = {}
    hs_wk1 = collections.defaultdict(lambda: [0.0, 0, 0.0, 0])
    hs_wk36 = collections.defaultdict(lambda: [0.0, 0, 0.0, 0])
    for e in load.events('heartsteps'):
        k = e.get('kind')
        key = (e['unit'], e['t'], e.get('seq'))
        if k == 'prompt':
            hs_pr[key] = 1 if e.get('prompted') else 0
        elif k == 'behavior' and key in hs_pr and isinstance(e.get('value'), (int, float)):
            wk = min(6, int(e['t'] // 7) + 1)
            p = hs_pr[key]
            u = e['unit']
            target = hs_wk1 if wk == 1 else (hs_wk36 if wk >= 3 else None)
            if target is not None:
                if p:
                    target[u][0] += e['value']; target[u][1] += 1
                else:
                    target[u][2] += e['value']; target[u][3] += 1

    # 2. Drink Less MRT (1x/day 8pm randomized push: push vs none + new vs standard copy)
    dl_pr, dl_beh = {}, {}
    for e in load.events('drink_less_mrt'):
        k, u, day = e.get('kind'), e['unit'], int(math.floor(e['t']))
        if k == 'prompt':
            dl_pr[(u, day)] = (1 if e.get('prompted') else 0, e.get('arm'))
        elif k == 'behavior' and e.get('behavior') == 'app_engagement.sessions':
            dl_beh[(u, day)] = 1 if (e.get('value') or 0) > 0 else 0

    dl_all = collections.defaultdict(lambda: [0.0, 0, 0.0, 0])
    dl_late = collections.defaultdict(lambda: [0.0, 0, 0.0, 0])
    dl_copy = collections.defaultdict(lambda: [0.0, 0, 0.0, 0])
    for (u, day), (p, arm) in dl_pr.items():
        if (u, day) in dl_beh:
            y = dl_beh[(u, day)]
            if p:
                dl_all[u][0] += y; dl_all[u][1] += 1
            else:
                dl_all[u][2] += y; dl_all[u][3] += 1
            if day >= 22:
                if p:
                    dl_late[u][0] += y; dl_late[u][1] += 1
                else:
                    dl_late[u][2] += y; dl_late[u][3] += 1
            if arm == 'new':
                dl_copy[u][0] += y; dl_copy[u][1] += 1
            elif arm == 'standard':
                dl_copy[u][2] += y; dl_copy[u][3] += 1

    # 3. Habit Automaticity Daily (SRBAI 1-7 delta across 0, 1, 2, 3, 1-3, 4-7 missed days)
    ha_days = collections.defaultdict(dict)
    for e in load.events('habit_automaticity_daily'):
        u, t, k = e['unit'], e['t'], e.get('kind')
        if k == 'behavior':
            ha_days[u].setdefault(t, {})['did'] = 1 if (e.get('value') or 0) > 0 else 0
        elif k == 'measure' and e.get('construct') == 'habit_automaticity':
            ha_days[u].setdefault(t, {})['auto'] = e.get('value')

    by_gap = {g: collections.defaultdict(list) for g in ('0', '1', '2', '3', '1-3', '4-7')}
    for u, dmap in ha_days.items():
        last_t = last_a = None
        for t in sorted(dmap):
            row = dmap[t]
            if row.get('did') == 1 and row.get('auto') is not None:
                if last_t is not None:
                    gap = int(t - last_t) - 1
                    delta = row['auto'] - last_a
                    if gap == 0:
                        by_gap['0'][u].append(delta)
                    elif gap in (1, 2, 3):
                        by_gap[str(gap)][u].append(delta)
                        by_gap['1-3'][u].append(delta)
                    elif 4 <= gap <= 7:
                        by_gap['4-7'][u].append(delta)
                last_t, last_a = t, row['auto']

    # 4. HabitWalk (randomized morning commitment prompt -> sensor brisk walk mins)
    hw_p, hw_b = {}, {}
    for e in load.events('habitwalk'):
        k, u, d = e.get('kind'), e['unit'], e.get('study_day')
        if d is None:
            continue
        if k == 'prompt' and e.get('arm') == 'commitment':
            hw_p[(u, d)] = 1 if e.get('prompted') else 0
        elif k == 'behavior':
            hw_b[(u, d)] = e.get('value') or 0.0
    hw_u = collections.defaultdict(lambda: [0.0, 0, 0.0, 0])
    for (u, d), p in hw_p.items():
        if (u, d) in hw_b:
            if p:
                hw_u[u][0] += hw_b[(u, d)]; hw_u[u][1] += 1
            else:
                hw_u[u][2] += hw_b[(u, d)]; hw_u[u][3] += 1

    out = {
        'method': 'User-clustered bootstrap (B=2000, seed=42) over harmonized Schema v2 JSONLs.',
        'heartsteps_cadence': {
            'week_1_steps_30m': _cluster_boot_diff(hs_wk1),
            'weeks_3_to_6_steps_30m': _cluster_boot_diff(hs_wk36),
        },
        'drink_less_mrt': {
            'push_vs_none_all_weeks': _cluster_boot_diff(dl_all),
            'push_vs_none_weeks_4_5': _cluster_boot_diff(dl_late),
            'new_vs_standard_copy': _cluster_boot_diff(dl_copy),
        },
        'habit_automaticity_misses': {g: _cluster_boot_mean(by_gap[g]) for g in ('0', '1', '2', '3', '1-3', '4-7')},
        'habitwalk_commitment_mins': _cluster_boot_diff(hw_u),
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump(out, f, indent=2)
    print(f'Wrote {OUT}')
    return out


if __name__ == '__main__':
    compute()
