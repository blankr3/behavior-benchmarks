"""Corrected analyses for GAPS.md items 6 and 7, on the datasets whose events are on this machine.
python3 -I scripts/revision.py -> REVISION.md, revision.json   (stdlib only)

Gap 6, dropout. The earlier numbers count people who stopped as "answering nothing later", which inflates "early predicts later".
  a. Stability among people who stayed: early (days 0-13) vs later (days 14-27) rates, only for people still active on or after day 28.
  b. Dropout on its own: of people still being asked on day 28, the share with no answer from day 28 on, and whether the week-1
     answer rate tells who (AUROC). Among those who stayed: does the week-1 rate tell who answers under half in weeks 2-4.
  c. Runs of misses: "never answers again after 3+ misses", only where at least 14 more asks over at least 14 more days follow.
Gap 7, intentions. Only self-set intentions for a day or a week; the past rate uses only intentions already resolved.
  d. AUROC of the past rate for the next intention, across everyone (mostly who) and within each person (when).
Days count from each person's first ask or intention. 95% intervals by resampling people.
"""
import os as _os, sys as _sys
_S = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
for _p in (_os.path.dirname(_S), _S, _os.path.join(_S, 'benchmark'), _os.path.join(_S, 'exploratory')):
    if _p not in _sys.path: _sys.path.insert(0, _p)
import collections, json, math, os, random, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import derive as dv
from measures import spearman
from synthesis import pool
R = os.path.join(H, '..', '..'); rnd = random.Random(0); r3 = lambda x: None if x is None else round(x, 3)
rate = lambda x: sum(x) / len(x) if x else None

def auroc(pos, neg):
    if not pos or not neg: return None
    allv = sorted([(v, 1) for v in pos] + [(v, 0) for v in neg]); ranks, i = {}, 0
    while i < len(allv):
        j = i
        while j < len(allv) and allv[j][0] == allv[i][0]: j += 1
        for k in range(i, j): ranks[k] = (i + j + 1) / 2
        i = j
    s = sum(ranks[k] for k, (_, y) in enumerate(allv) if y)
    return (s - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg))

def boot(items, f, B=400):
    v = [x for x in (f([items[rnd.randrange(len(items))] for _ in items]) for _ in range(B)) if x is not None and not math.isnan(x)]
    if len(v) < B / 2: return None
    v.sort(); return [r3(v[int(.025 * len(v))]), r3(v[int(.975 * len(v)) - 1])]

def people(ev):
    en = dv.by_unit([e for e in dv.enactments(ev)]); asks = dv.by_unit(dv.asks(ev)); P = {}
    for u in set(en) | set(asks):
        e = sorted((r['t'], r['enacted'], r['horizon'], r['set_by']) for r in en.get(u, [])); a = sorted((x['day'], x['answered']) for x in asks.get(u, []))
        t0 = min([x[0] for x in e] + [x[0] for x in a])
        P[u] = {'e': [(d - t0, x, h, s) for d, x, h, s in e], 'a': [(d - t0, x) for d, x in a]}
        act = [d for d, x in P[u]['a'] if x] + [d for d, *_ in P[u]['e']]
        P[u]['last_active'] = max(act) if act else -1
        P[u]['last_asked'] = max([d for d, _ in P[u]['a']], default=-1)
    return P

def row(ds, analysis, who, n, est, ci, **k): return {'dataset': ds, 'analysis': analysis, 'who': who, 'people': n, 'est': r3(est), 'ci95': ci, **k}

def stability(P, ds):
    out = []
    for name, get in (('report rate, days 0-13 vs 14-27', lambda p, lo, hi: [x for d, x in p['a'] if lo <= d < hi]),
                      ('enactment rate, days 0-13 vs 14-27', lambda p, lo, hi: [x for d, x, h, s in p['e'] if s == 'self' and h in ('day', 'week') and lo <= d < hi])):
        need = 5 if name.startswith('report') else 4
        for who, keep in (('everyone', lambda p: True), ('still active on day 28 or later', lambda p: p['last_active'] >= 28)):
            rows = [(rate(get(p, 0, 14)), rate(get(p, 14, 28))) for p in P.values() if keep(p) and len(get(p, 0, 14)) >= need and len(get(p, 14, 28)) >= need]
            if len(rows) < 15: continue
            f = lambda rs: spearman([r[0] for r in rs], [r[1] for r in rs])
            if f(rows) is not None: out.append(row(ds, name, who, len(rows), f(rows), boot(rows, f), scale='rho'))
    return out

def dropout(P, ds):
    out = []
    risk = [p for p in P.values() if p['last_asked'] >= 28 and len([1 for d, _ in p['a'] if d < 7]) >= 3]
    if len(risk) >= 15:
        gone = [p for p in risk if not any(x for d, x in p['a'] if d >= 28)]
        out.append(row(ds, 'share with no answer from day 28 on, of people still being asked', 'asked on day 28 or later', len(risk), len(gone) / len(risk), None, scale='share'))
        rows = [(rate([x for d, x in p['a'] if d < 7]), p in gone) for p in risk]
        f = lambda rs: auroc([-r[0] for r in rs if r[1]], [-r[0] for r in rs if not r[1]])
        if min(len(gone), len(risk) - len(gone)) >= 10: out.append(row(ds, 'week-1 answer rate tells who is gone by day 28 (AUROC)', 'asked on day 28 or later', len(risk), f(rows), boot(rows, f), scale='auroc'))
    stay = [p for p in P.values() if p['last_active'] >= 28 and len([1 for d, _ in p['a'] if d < 7]) >= 3 and len([1 for d, _ in p['a'] if 7 <= d < 28]) >= 5]
    rows = [(rate([x for d, x in p['a'] if d < 7]), rate([x for d, x in p['a'] if 7 <= d < 28]) < .5) for p in stay]
    f = lambda rs: auroc([-r[0] for r in rs if r[1]], [-r[0] for r in rs if not r[1]])
    if len(rows) >= 15 and min(sum(q for _, q in rows), sum(not q for _, q in rows)) >= 10:
        out.append(row(ds, 'week-1 answer rate tells who answers under half in weeks 2-4 (AUROC)', 'still active on day 28 or later', len(rows), f(rows), boot(rows, f), scale='auroc'))
    return out

def runs(P, ds):
    per = {}
    for u, p in P.items():
        a, k, allv, cond = p['a'], 0, [], []
        for i in range(len(a) - 1):
            k = 0 if a[i][1] else k + 1
            if k >= 3:
                again = any(x for _, x in a[i + 1:]); allv.append(again)
                if len(a) - i - 1 >= 14 and a[-1][0] - a[i][0] >= 14: cond.append(again)
        per[u] = (allv, cond)
    out = []
    for j, who in ((0, 'every run of 3+ misses'), (1, 'runs with 14+ more asks over 14+ more days')):
        have = [u for u in per if per[u][j]]
        if len(have) < 15: continue
        f = lambda us: 1 - rate([x for u in us for x in per[u][j]])
        out.append(row(ds, 'never answers again after 3+ misses in a row', who, len(have), f(have), boot(have, f, 300), scale='share', decisions=sum(len(per[u][j]) for u in have)))
    return out

def intentions(P, ds):
    """Self-set day or week intentions. The past rate at an intention = the share carried out among earlier intentions whose window had closed."""
    pts = {}
    for u, p in P.items():
        e = [(d, x, 1 if h == 'day' else 7) for d, x, h, s in p['e'] if s == 'self' and h in ('day', 'week')]; rows = []
        for i, (d, x, _) in enumerate(e):
            past = [y for dd, y, w in e[:i] if dd + w <= d]
            if len(past) >= 3: rows.append((rate(past), x))
        if rows: pts[u] = rows
    if len(pts) < 15: return []
    us = list(pts); out = []
    f = lambda us_: auroc([r for u in us_ for r, x in pts[u] if x], [r for u in us_ for r, x in pts[u] if not x])
    out.append(row(ds, 'past rate tells whether the next self-set intention is carried out (AUROC)', 'across everyone: mostly who follows through', len(us), f(us), boot(us, f, 300), scale='auroc', intentions=sum(len(v) for v in pts.values())))
    def within(us_):
        v = [a for a in (auroc([r for r, x in pts[u] if x], [r for r, x in pts[u] if not x]) for u in us_ if len(pts[u]) >= 10) if a is not None]
        return sum(v) / len(v) if len(v) >= 10 else None
    if within(us) is not None:
        n = sum(1 for u in us if len(pts[u]) >= 10 and len({x for _, x in pts[u]}) == 2)
        out.append(row(ds, 'past rate tells whether the next self-set intention is carried out (AUROC)', 'within each person: which day', n, within(us), boot(us, within, 300), scale='auroc'))
    return out

def md(X, C):
    L = ['# Corrected analyses: dropout, and what counts as an intention', '',
         '> **Status, Dec 6, 2026.** These redo the analyses that [GAPS.md](../docs/GAPS.md) items 6 and 7 found wrong. They use the datasets that could be rebuilt on the machine that ran them (' + str(len(dv.events())) + ' of ' + f'{len(C)}); {len({x["dataset"] for x in X})} of those have enough asks or intentions per person to enter at least one table. The questions were chosen after seeing the data. Code: `scripts/revision.py`.', '']
    def table(title, lead, analyses, fmt=lambda x: x):
        rows = [x for x in X if x['analysis'] in analyses]
        if not rows: return
        L.extend([f'## {title}', '', lead, '', '| What | Who | Dataset | People | Estimate (95%) |', '|---|---|---|---|---|'])
        for x in sorted(rows, key=lambda x: (analyses.index(x['analysis']), x['dataset'], x['who'] != 'everyone' and not x['who'].startswith(('every', 'across', 'asked')))):
            c = f' ({x["ci95"][0]} to {x["ci95"][1]})' if x['ci95'] else ''
            L.append(f'| {x["analysis"]} | {x["who"]} | {x["dataset"]} | {x["people"]} | {x["est"]}{c} |')
        pooled = []
        for a in analyses:
            for who in sorted({x['who'] for x in rows if x['analysis'] == a}):
                it = [(x['dataset'], x['est'], x['ci95']) for x in rows if x['analysis'] == a and x['who'] == who]; sc = next(x['scale'] for x in rows if x['analysis'] == a)
                p = pool(it, sc) if sc != 'share' else None           # shares differ by study design: shown, not pooled
                if p: pooled.append(f'| {a} | {who} | {p["k"]} | **{p["pooled"]}** ({p["ci95"][0]} to {p["ci95"][1]}) | {"-" if not p["prediction95"] else str(p["prediction95"][0]) + " to " + str(p["prediction95"][1])} |')
        if pooled: L.extend(['', 'Pooled (random effects):', '', '| What | Who | Datasets | Pooled (95%) | A new dataset (95% prediction) |', '|---|---|---|---|---|'] + pooled)
        L.append('')
    table('1. Is engagement stable, once dropout is taken out?', 'Spearman rho across people. "Everyone" repeats the earlier method on the same datasets, for comparison. Enactment rate includes only self-set daily or weekly intentions (excluding course deadlines and Goodreads wishlists).',
          ['report rate, days 0-13 vs 14-27', 'enactment rate, days 0-13 vs 14-27'])
    table('2. Dropout on its own', 'AUROC: 0.5 = the week-1 rate tells nothing. The first AUROC is still partly mechanical: someone who answered nothing in week 1 has often already left.',
          ['share with no answer from day 28 on, of people still being asked', 'week-1 answer rate tells who is gone by day 28 (AUROC)', 'week-1 answer rate tells who answers under half in weeks 2-4 (AUROC)'])
    table('3. After three misses in a row', 'The share of such runs after which the person never answers again. The earlier figure counted runs near the end of a person\'s data, where "never again" is nearly certain.',
          ['never answers again after 3+ misses in a row'])
    table('4. Self-set intentions only, past rate from resolved intentions only', 'Leaves out course deadlines, books shelved to read and goals set by a coach or a bot. "Within each person" is the mean of per-person AUROCs for people with 10+ intentions and both outcomes; a value under 0.5 there is expected by construction (within one person, a run of successes raises the past rate just before a failure), so read it as "no day-level signal", not as a reversed effect.',
          ['past rate tells whether the next self-set intention is carried out (AUROC)'])
    return '\n'.join(L) + '\n'

if __name__ == '__main__':
    X = []
    for ds, ev in dv.events().items():
        if not any(e['kind'] in ('intention', 'report') for e in ev): continue
        P = people(ev); X += stability(P, ds) + dropout(P, ds) + runs(P, ds) + intentions(P, ds); print(ds, flush=True)
    json.dump(X, open(os.path.join(R, 'results/revision.json'), 'w'), indent=1)
    out = md(X, json.load(open(os.path.join(R, 'catalog.json')))); open(os.path.join(R, 'results/REVISION.md'), 'w').write(out); print(out)
