"""Metric cards: how much signal each behavioral metric carries, per dataset (the behavioral version of label-noise checks).
python3 -I scripts/cards.py -> cards.json, CARDS.md   (stdlib only)

Per metric x dataset: people it can be computed for; mean and spread; floor and ceiling (share of people at 0 or 1);
reliability: the metric on odd vs even days, correlated across people and stepped up to full length (Spearman-Brown),
i.e. the share of between-person variance that is signal; test-retest: days 0-13 vs days 14-27.
"""
import os as _os, sys as _sys
_S = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
for _p in (_os.path.dirname(_S), _S, _os.path.join(_S, 'benchmark'), _os.path.join(_S, 'exploratory')):
    if _p not in _sys.path: _sys.path.insert(0, _p)
import collections, json, math, os, statistics as st, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import derive as dv
from measures import spearman, r3
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')

def rate(xs): return sum(xs) / len(xs) if xs else None

def per_person(series, f, min_n):
    """series: {unit: [(day, value)]}; f: list of values -> metric. Returns full, odd, even, early, late per person."""
    out = {}
    for u, s in series.items():
        a = [v for d, v in s]; o = [v for d, v in s if d % 2]; e = [v for d, v in s if not d % 2]
        early = [v for d, v in s if d < 14]; late = [v for d, v in s if 14 <= d < 28]
        if len(a) >= min_n:
            out[u] = (f(a), f(o) if len(o) >= min_n // 2 else None, f(e) if len(e) >= min_n // 2 else None,
                      f(early) if len(early) >= min_n // 2 else None, f(late) if len(late) >= min_n // 2 else None)
    return out

def card(name, defn, ds, P):
    if len(P) < 8: return None
    full = [v[0] for v in P.values() if v[0] is not None]
    oe = [(v[1], v[2]) for v in P.values() if v[1] is not None and v[2] is not None]
    el = [(v[3], v[4]) for v in P.values() if v[3] is not None and v[4] is not None]
    rho = spearman([a for a, _ in oe], [b for _, b in oe]) if len(oe) >= 8 else None
    rel = max(0.0, 2 * rho / (1 + rho)) if rho is not None and rho > -1 else None  # negative split-half = no between-person signal
    tr = spearman([a for a, _ in el], [b for _, b in el]) if len(el) >= 8 else None
    bounded = all(0 <= x <= 1 for x in full)
    return {'metric': name, 'definition': defn, 'dataset': ds, 'people': len(full), 'mean': r3(st.mean(full)), 'sd': r3(st.pstdev(full)),
            'floor': r3(sum(x == 0 for x in full) / len(full)) if bounded else None, 'ceiling': r3(sum(x == 1 for x in full) / len(full)) if bounded else None,
            'reliability': r3(rel), 'people_in_reliability': len(oe), 'test_retest': r3(tr), 'people_in_retest': len(el)}

def cards():
    E = dv.events(); C = []
    for ds, ev in E.items():
        asks = dv.by_unit(dv.asks(ev))
        if asks:
            s = {u: [(a['day'], a['answered']) for a in v] for u, v in asks.items()}
            C.append(card('report rate', 'answered asks / asks (EMA compliance)', ds, per_person(s, rate, 10)))
            ret = {u: [(0, any(a['answered'] for a in v if 21 <= a['day'] < 30))] for u, v in asks.items() if any(a['day'] >= 21 for a in v)}
            if ret: C.append({'metric': 'retention', 'definition': 'any answer on days 21-29 of being asked', 'dataset': ds, 'people': len(ret),
                              'mean': r3(rate([v[0][1] for v in ret.values()])), 'sd': None, 'floor': None, 'ceiling': None,
                              'reliability': None, 'people_in_reliability': 0, 'test_retest': None, 'people_in_retest': 0})
            lat = {u: [(a['day'], a['latency']) for a in v if a['latency'] is not None] for u, v in asks.items()}
            lat = {u: v for u, v in lat.items() if v}
            if lat: C.append(card('reply latency', 'median hours to reply', ds, per_person(lat, lambda x: st.median(x), 10)))
        en = dv.by_unit(dv.enactments(ev))
        if en:
            s = {u: [(x['t'], x['enacted']) for x in v] for u, v in en.items()}
            C.append(card('enactment rate', 'intentions met by the measured behavior / intentions (1 - intention-behavior gap)', ds, per_person(s, rate, 8)))
            rec = {}
            for u, v in en.items():
                for i, x in enumerate(v):
                    if not x['enacted'] and i + 2 < len(v) + 1:
                        nxt = v[i + 1:i + 3]
                        if nxt: rec.setdefault(u, []).append((x['t'], any(y['enacted'] for y in nxt)))
            C.append(card('lapse recovery', 'lapses followed by an enacted intention within the next 2 intentions / lapses', ds, per_person(rec, rate, 4)))
        pr = [e for e in ev if e['kind'] == 'prompt' and e['prompted']] or [e for e in ev if e['kind'] == 'turn' and e['role'] == 'helper' and e['t'] is not None]
        if pr and st.median(collections.Counter(e['unit'] for e in pr).values()) >= 10:  # one-off prompts (an RCT arm) are not a daily load
            s = collections.defaultdict(lambda: collections.Counter())
            for e in pr: s[e['unit']][int(e['t'])] += 1
            series = {u: [(d, c.get(d, 0)) for d in range(0, max(c) + 1)] for u, c in s.items()}
            C.append(card('prompt burden', 'prompts or helper messages per day', ds, per_person(series, st.mean, 10)))
    return [c for c in C if c]

def md(C):
    L = ['# Metric cards: how much signal each metric carries', '', 'Reliability = odd vs even days, stepped up to full length (Spearman-Brown): the share of the difference between people that is real, not day-to-day noise. 0.7 or more is usually needed to compare people; 0.9 to act on one person. Test-retest = days 0–13 vs 14–27. Code: `scripts/cards.py`.', '',
         '| Metric | Dataset | People | Mean | SD | At 0 / at 1 | Reliability | Test-retest | Read |', '|---|---|---|---|---|---|---|---|---|']
    for c in sorted(C, key=lambda c: (c['metric'], c['dataset'])):
        rel = c['reliability']; read = '-' if rel is None else 'strong' if rel >= 0.9 else 'usable for groups' if rel >= 0.7 else 'noisy' if rel >= 0.5 else 'mostly noise'
        fc = f'{c["floor"]} / {c["ceiling"]}' if c['floor'] is not None else '-'
        L.append(f'| {c["metric"]} | {c["dataset"]} | {c["people"]} | {c["mean"]} | {c["sd"] if c["sd"] is not None else "-"} | {fc} | {rel if rel is not None else "-"} ({c["people_in_reliability"]}) | {c["test_retest"] if c["test_retest"] is not None else "-"} | {read} |')
    L += ['', 'Definitions:', ''] + sorted({f'- **{c["metric"]}**: {c["definition"]}' for c in C})
    return '\n'.join(L) + '\n'

def predictors():
    """Does a person-level scale (first measurement) predict what they do? Spearman across people, 95% by resampling people."""
    from measures import boot
    E = dv.events(); out = []
    for ds, ev in E.items():
        first = {}
        for e in sorted((e for e in ev if e['kind'] == 'measure' and e['t'] is not None), key=lambda e: e['t']):
            first.setdefault((e['unit'], e['construct']), e['value'])
        if not first: continue
        targets = {}
        en = dv.by_unit(dv.enactments(ev))
        if en: targets['enactment rate'] = {u: rate([x['enacted'] for x in v]) for u, v in en.items() if len(v) >= 8}
        asks = dv.by_unit(dv.asks(ev))
        if asks: targets['report rate'] = {u: rate([a['answered'] for a in v]) for u, v in asks.items() if len(v) >= 10}
        for c in sorted({k[1] for k in first}):
            for tn, tv in targets.items():
                pairs = [(first[(u, c)], tv[u]) for u in tv if (u, c) in first]
                if len(pairs) < 15: continue
                f = lambda ps: spearman([a for a, _ in ps], [b for _, b in ps])
                out.append({'dataset': ds, 'predictor': c, 'target': tn, 'people': len(pairs), 'rho': r3(f(pairs)), 'ci95': boot(pairs, f, 1000)})
    return out

def intention_behavior():
    """The intention-behavior link where intentions are rated: does a stronger intention go with doing it?
    Day level within a person (strength minus the person's mean, vs enacted), across people (mean strength vs enactment
    rate), and the gap: intentions rated in the upper half of the scale that were not carried out ('inclined abstainers').
    Reference: intention-behavior r about 0.5 (Sheeran 2002); about half of intenders fail to act (Sheeran & Webb 2016)."""
    from measures import boot
    out = []
    for ds, ev in dv.events().items():
        rows = [r for r in dv.enactments(ev) if r['strength'] is not None]
        if len(rows) < 50: continue
        g = dv.by_unit(rows)
        mean = {u: st.mean([r['strength'] for r in v]) for u, v in g.items()}
        within = [(r['strength'] - mean[r['unit']], float(r['enacted'])) for r in rows]
        people = [(mean[u], rate([r['enacted'] for r in v])) for u, v in g.items() if len(v) >= 5]
        strong = [r for r in rows if r['strength'] >= 0.5]
        f = lambda ps: spearman([a for a, _ in ps], [b for _, b in ps])
        mv = {u: st.mean([r['value'] for r in v]) for u, v in g.items()}
        amount = [(r['strength'] - mean[r['unit']], r['value'] - mv[r['unit']]) for r in rows]
        out.append({'dataset': ds, 'intentions': len(rows), 'people': len(g), 'within_person_amount_rho': r3(f(amount)),
                    'within_person_rho': r3(f(within)), 'between_people_rho': r3(f(people)) if len(people) >= 8 else None,
                    'between_ci95': boot(people, f, 1000) if len(people) >= 8 else None,
                    'gap_strong_not_done': r3(1 - rate([r['enacted'] for r in strong])) if strong else None, 'strong_intentions': len(strong)})
    return out

def md_ib(I):
    if not I: return ''
    L = ['', '## The intention-behavior link (where intentions are rated)', '',
         'Within a person: on days the intention is stronger than usual, is it done more? Across people: do stronger intenders do more? Gap: intentions in the upper half of the scale that were not carried out. Literature: r about 0.5; about half of intenders do not act. Where the target is the intention itself (Leichter Leben: done = did at least what was intended), "done" falls with strength by construction; read "amount done" there.', '',
         '| Dataset | Intentions | People | Within person: done (rho) | Within person: amount done (rho) | Across people: done (rho, 95%) | Gap: strong intention, not done |', '|---|---|---|---|---|---|---|']
    for i in I:
        ci = f' ({i["between_ci95"][0]} to {i["between_ci95"][1]})' if i['between_ci95'] else ''
        L.append(f'| {i["dataset"]} | {i["intentions"]} | {i["people"]} | {i["within_person_rho"]} | {i["within_person_amount_rho"]} | {i["between_people_rho"]}{ci} | {i["gap_strong_not_done"]} ({i["strong_intentions"]}) |')
    return '\n'.join(L) + '\n'

def md_pred(P):
    L = ['', '## Do person-level scales predict behavior? (the intention-behavior gap)', '',
         'First measurement of each scale vs what the person then did. Spearman rho across people, 95% interval by resampling people. An interval that crosses 0 is no evidence either way.', '',
         '| Dataset | Scale | Predicts | People | rho (95%) |', '|---|---|---|---|---|']
    for p in P: L.append(f'| {p["dataset"]} | {p["predictor"]} | {p["target"]} | {p["people"]} | {p["rho"]} ({p["ci95"][0]} to {p["ci95"][1]}) |')
    return '\n'.join(L) + '\n'

if __name__ == '__main__':
    C = cards(); P = predictors(); I = intention_behavior()
    json.dump({'cards': C, 'predictors': P, 'intention_behavior': I}, open(os.path.join(R, 'results/cards.json'), 'w'), indent=1)
    out = md(C) + md_ib(I) + md_pred(P); open(os.path.join(R, 'datasets/CARDS.md'), 'w').write(out); print(out)
