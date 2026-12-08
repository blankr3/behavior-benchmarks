"""Predictive validity of early metrics, and what a run of misses means.
python3 -I scripts/validity.py -> VALIDITY.md, validity.json   (stdlib only)

1. Early metrics (days 0-13 of each person) vs later outcomes (days 14-27): Spearman across people, 95% by resampling people.
   Partial rho: the early metric's link to the later outcome after taking out the early enactment rate (or report rate),
   i.e. does it add anything beyond the simplest metric.
2. Runs of misses: chance the next intention is enacted (or the next ask answered) after 0, 1, 2, 3+ misses in a row,
   and the chance the person never answers again. 95% by resampling people.
"""
import os as _os, sys as _sys
_S = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
for _p in (_os.path.dirname(_S), _S, _os.path.join(_S, 'benchmark'), _os.path.join(_S, 'exploratory')):
    if _p not in _sys.path: _sys.path.insert(0, _p)
import collections, json, math, os, random, statistics as st, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import derive as dv
from measures import spearman, r3
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
rnd = random.Random(0)

def rate(x): return sum(x) / len(x) if x else None

def boot(items, f, B=400):
    v = []
    for _ in range(B):
        x = f([items[rnd.randrange(len(items))] for _ in items])
        if x is not None and not math.isnan(x): v.append(x)
    if not v: return None
    v.sort(); return [r3(v[int(.025 * len(v))]), r3(v[int(.975 * len(v)) - 1])]

def partial(x, y, z):
    """Spearman partial correlation of x and y, controlling for z (rank-based)."""
    rxy, rxz, ryz = spearman(x, y), spearman(x, z), spearman(y, z)
    if None in (rxy, rxz, ryz) or abs(rxz) >= 1 or abs(ryz) >= 1: return None
    return (rxy - rxz * ryz) / math.sqrt((1 - rxz ** 2) * (1 - ryz ** 2))

def recovery(seq):
    """Lapses followed by an enacted intention within the next 2 days / lapses. seq: [(day, enacted)]."""
    out = []
    for i, (d, e) in enumerate(seq):
        if not e:
            nxt = [x for dd, x in seq[i + 1:] if dd <= d + 2 and dd > d]
            if nxt or any(dd > d + 2 for dd, _ in seq[i + 1:]): out.append(any(nxt))
    return rate(out)

def person_windows(ev):
    en = dv.by_unit(dv.enactments(ev)); asks = dv.by_unit(dv.asks(ev)); P = {}
    for u in set(en) | set(asks):
        e = [(r['t'], r['enacted'], r['strength']) for r in en.get(u, [])]
        a = [(x['day'], x['answered']) for x in asks.get(u, [])]
        t0 = min([d for d, *_ in e] + [d for d, _ in a])
        e = [(d - t0, x, s) for d, x, s in e]; a = [(d - t0, x) for d, x in a]
        early_e = [(d, x) for d, x, _ in e if d < 14]; late_e = [x for d, x, _ in e if 14 <= d < 28]
        early_a = [x for d, x in a if d < 14]; late_a = [x for d, x in a if 14 <= d < 28]
        strength = [s for d, _, s in e if d < 14 and s is not None]
        P[u] = {'enact_early': rate([x for _, x in early_e]) if len(early_e) >= 4 else None,
                'recovery_early': recovery(early_e) if sum(not x for _, x in early_e) >= 2 else None,
                'report_early': rate(early_a) if len(early_a) >= 5 else None,
                'strength_early': st.mean(strength) if len(strength) >= 4 else None,
                'enact_late': rate(late_e) if len(late_e) >= 4 else None,
                'report_late': rate(late_a) if len(late_a) >= 5 else None,
                'active_late': (any(late_a) or bool(late_e)) if (a and max(d for d, _ in a) >= 14) or late_e else None}
    return P

PAIRS = [('report_early', 'report_late', None), ('report_early', 'enact_late', None), ('enact_early', 'enact_late', None),
         ('recovery_early', 'enact_late', 'enact_early'), ('strength_early', 'enact_late', 'enact_early'), ('report_early', 'active_late', None),
         ('enact_early', 'active_late', None), ('recovery_early', 'active_late', 'enact_early')]
NAMES = {'report_early': 'report rate, days 0-13', 'report_late': 'report rate, days 14-27', 'enact_early': 'enactment rate, days 0-13',
         'enact_late': 'enactment rate, days 14-27', 'recovery_early': 'return within 2 days after a miss, days 0-13',
         'strength_early': 'rated intention strength, days 0-13', 'active_late': 'any report or intention in days 14-27'}

def validity(P, ds):
    out = []
    for a, b, ctl in PAIRS:
        rows = [(p[a], float(p[b]), p[ctl] if ctl else None) for p in P.values() if p[a] is not None and p[b] is not None and (ctl is None or p[ctl] is not None)]
        if len(rows) < 15 or len({r[1] for r in rows}) < 2: continue
        f = lambda rs: spearman([r[0] for r in rs], [r[1] for r in rs])
        g = (lambda rs: partial([r[0] for r in rs], [r[1] for r in rs], [r[2] for r in rs])) if ctl else None
        out.append({'dataset': ds, 'early': a, 'later': b, 'people': len(rows), 'rho': r3(f(rows)), 'ci95': boot(rows, f),
                    'beyond': ctl, 'partial_rho': r3(g(rows)) if g else None, 'partial_ci95': boot(rows, g) if g else None})
    return out

def runs(ev, ds):
    """After k misses in a row: chance the next one is done, and chance there is never another success."""
    out = []
    for kind, seqs in (('intentions', {u: [r['enacted'] for r in v] for u, v in dv.by_unit(dv.enactments(ev)).items()}),
                       ('asks', {u: [a['answered'] for a in sorted(v, key=lambda a: a['day'])] for u, v in dv.by_unit(dv.asks(ev)).items()})):
        if len(seqs) < 15: continue
        per = {}  # unit -> {k: [next done]}, {k: [ever done again]}
        for u, s in seqs.items():
            nx, ever, k = collections.defaultdict(list), collections.defaultdict(list), 0
            for i in range(len(s) - 1):
                k = 0 if s[i] else k + 1; kk = min(k, 3)
                nx[kk].append(s[i + 1]); ever[kk].append(any(s[i + 1:]))
            per[u] = (nx, ever)
        units = list(per)
        for k in range(4):
            have = [u for u in units if per[u][0].get(k)]
            if len(have) < 15: continue
            # pooled over decisions, resampled by person
            f = lambda us, k=k, j=0: rate([x for u in us for x in per[u][j][k]])
            out.append({'dataset': ds, 'of': kind, 'misses_in_a_row': k, 'people': len(have), 'decisions': sum(len(per[u][0][k]) for u in have),
                        'next_done': r3(f(have)), 'next_ci95': boot(have, f, 300),
                        'never_again': r3(1 - f(have, k, 1)), 'never_ci95': boot(have, lambda us, k=k: 1 - rate([x for u in us for x in per[u][1][k]]), 300)})
    return out

def md(V, Rn):
    L = ['# Do early metrics predict later behavior? What does a run of misses mean?', '', '> **⚠ Under revision (Dec 6, 2026).** Two independent reviews found serious problems in the claims and methods here. Read [GAPS.md](../docs/GAPS.md) before citing or acting on any result.', '',
         'Days are counted from each person\'s first intention or ask. Spearman rho across people, 95% by resampling people. '
         '"Beyond" = partial rho after taking out the early enactment rate: does the metric add anything to the simplest one. Code: `scripts/validity.py`.', '',
         '## 1. Early metric (days 0-13) vs later outcome (days 14-27)', '',
         '| Early metric | Later outcome | Dataset | People | rho (95%) | Beyond early enactment rate (95%) |', '|---|---|---|---|---|---|']
    for v in sorted(V, key=lambda v: (PAIRS.index(next(p for p in PAIRS if p[0] == v['early'] and p[1] == v['later'])), v['dataset'])):
        ci = f' ({v["ci95"][0]} to {v["ci95"][1]})' if v['ci95'] else ''
        pc = (f'{v["partial_rho"]} ({v["partial_ci95"][0]} to {v["partial_ci95"][1]})' if v['partial_ci95'] else str(v['partial_rho'])) if v['beyond'] else '-'
        L.append(f'| {NAMES[v["early"]]} | {NAMES[v["later"]]} | {v["dataset"]} | {v["people"]} | {v["rho"]}{ci} | {pc} |')
    L += ['', '## 2. After k misses in a row', '', 'Next done: chance the next intention is enacted (or the next ask answered). Never again: chance there is no later success at all. 3 = 3 or more.', '',
          '| Dataset | Of | Misses in a row | People | Decisions | Next done (95%) | Never again (95%) |', '|---|---|---|---|---|---|---|']
    for r in sorted(Rn, key=lambda r: (r['of'], r['dataset'], r['misses_in_a_row'])):
        f = lambda x, c: f'{x} ({c[0]} to {c[1]})' if c else str(x)
        L.append(f'| {r["dataset"]} | {r["of"]} | {r["misses_in_a_row"]} | {r["people"]} | {r["decisions"]} | {f(r["next_done"], r["next_ci95"])} | {f(r["never_again"], r["never_ci95"])} |')
    return '\n'.join(L) + '\n'

if __name__ == '__main__':
    V, Rn = [], []
    for ds, ev in dv.events().items():
        if not any(e['kind'] in ('intention', 'report') for e in ev): continue
        P = person_windows(ev); V += validity(P, ds); Rn += runs(ev, ds); print(ds, flush=True)
    json.dump({'validity': V, 'runs': Rn}, open(os.path.join(R, 'results/validity.json'), 'w'), indent=1)
    out = md(V, Rn); open(os.path.join(R, 'results/VALIDITY.md'), 'w').write(out); print(out)
