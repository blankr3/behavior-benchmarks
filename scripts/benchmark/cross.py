"""Cross-domain analytics, from data/*/events.jsonl only (the one format). Stdlib only.
python3 -I scripts/cross.py -> cross.json, CROSS.md, cross.svg

Four questions asked the same way in every dataset that can answer them:
  1. Answering when asked: share of asks answered, by week of being asked (exposure_day; study pauses left out).
  2. Is answering a trait? Each person's answer rate on odd vs even days (split-half, Spearman-Brown).
  3. What helpers do: the shared helper acts (question, reflection, advice_or_information, affirmation, other) by source.
  4. Does listening go with a better outcome? Share of questions + reflections vs the dataset's outcome.
"""
import os as _os, sys as _sys
_S = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
for _p in (_os.path.dirname(_S), _S, _os.path.join(_S, 'benchmark'), _os.path.join(_S, 'exploratory')):
    if _p not in _sys.path: _sys.path.insert(0, _p)
import collections, json, math, os, random, statistics as st, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from taxonomy import ACTS
import derive as dv
from measures import spearman, boot, r3
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); D = os.path.join(R, 'data')
rnd = random.Random(0)
COLOR = {'heartsteps': '#257de0', 'uic': '#f47230', 'lifesnaps': '#00b894'}
ACOLOR = {'question': '#6a4ce2', 'reflection': '#008a17', 'advice_or_information': '#ee7fac', 'affirmation': '#f2a600', 'other': '#a8a8a8'}
DARK_TEXT = {'advice_or_information', 'affirmation', 'other'}  # light bars get dark numbers
LABEL = {'heartsteps': 'HeartSteps: app prompt (activity)', 'uic': 'UIC: text from a coach (health coaching)', 'lifesnaps': 'LifeSnaps: daily check-in (activity)'}

def events():
    E = collections.defaultdict(list)
    for ds in sorted(os.listdir(D)):
        p = os.path.join(D, ds, 'events.jsonl')
        if os.path.exists(p):
            for l in open(p): E[ds].append(json.loads(l))
    return E

def answering(E, weeks=12):
    out = {}
    for ds, ev in E.items():
        asks = dv.asks(ev)
        reps = [e for e in ev if e['kind'] == 'report']
        if not asks: continue
        by = collections.defaultdict(list)
        for e in asks: by[e['unit']].append(e)
        units = list(by.values())
        rate = lambda us, w=None: (lambda a: sum(x['answered'] for x in a) / len(a) if a else None)([x for u in us for x in u if w is None or x['day'] // 7 + 1 == w])
        wk = {}
        for w in range(1, weeks + 1):
            have = [u for u in units if any(x['day'] // 7 + 1 == w for x in u)]
            if len(have) >= 10: wk[w] = {'rate': r3(rate(have, w)), 'ci95': boot(have, lambda us, w=w: rate(us, w), 400), 'people': len(have)}
        # split-half: odd vs even days, per person with at least 10 asks in each half
        a, b = [], []
        for u in units:
            o = [x['answered'] for x in u if x['day'] % 2]; e = [x['answered'] for x in u if not x['day'] % 2]
            if len(o) >= 10 and len(e) >= 10: a.append(sum(o) / len(o)); b.append(sum(e) / len(e))
        rho = spearman(a, b) if len(a) > 5 else None
        # does week 1 predict weeks 2-4? per person with asks in both
        w1, later = [], []
        for u in units:
            x = [v['answered'] for v in u if v['day'] < 7]; y = [v['answered'] for v in u if 7 <= v['day'] < 28]
            if len(x) >= 3 and len(y) >= 5: w1.append(sum(x) / len(x)); later.append(sum(y) / len(y))
        pairs = list(zip(w1, later))
        early = spearman(w1, later) if len(w1) > 5 else None
        low = [l for f, l in pairs if f < 0.5]; high = [l for f, l in pairs if f >= 0.5]
        out[ds] = {'domain': ev[0]['domain'], 'asked_by': reps[0]['asked_by'], 'answer_window': reps[0]['within'], 'people': len(units), 'asks': len(asks),
                   'answered': r3(rate(units)), 'answered_95': boot(units, rate, 400), 'by_week': wk,
                   'week1_to_week4': r3(wk[4]['rate'] / wk[1]['rate']) if 1 in wk and 4 in wk else None,
                   'split_half_rho': r3(rho),
                   'week1_predicts_weeks_2_4_rho': r3(early), 'week1_95': boot(pairs, lambda us: spearman([p[0] for p in us], [p[1] for p in us]), 400) if len(pairs) > 5 else None,
                   'weeks_2_4_if_week1_below_half': r3(st.mean(low)) if low else None, 'weeks_2_4_if_week1_half_or_more': r3(st.mean(high)) if high else None,
                   'people_below_half_in_week1': len(low), 'people_in_week1_test': len(pairs), 'trait_reliability': r3(2 * rho / (1 + rho)) if rho and rho > 0 else None, 'people_in_split_half': len(a)}
    return out

def acts(E):
    groups = {}
    for ds, ev in E.items():
        t = [e for e in ev if e['kind'] == 'turn' and e['role'] == 'helper' and e['act']]
        if not t: continue
        if ds == 'annomi':
            q = {e['unit']: e['value'] for e in ev if e['kind'] == 'outcome' and e['name'] == 'mi_quality_high'}  # noqa
            groups['annomi, high-quality MI'] = [e for e in t if q.get(e['unit']) == 1]
            groups['annomi, low-quality MI'] = [e for e in t if q.get(e['unit']) == 0]
        else: groups[ds] = t
    out = {}
    for g, t in groups.items():
        by = collections.defaultdict(list)
        for e in t: by[e['unit']].append(e['act'])
        units = list(by.values())
        sh = lambda us, a: (lambda x: x.count(a) / len(x))([v for u in us for v in u])
        out[g] = {'domain': t[0]['domain'], 'coded_by': t[0]['act_source'], 'conversations': len(units), 'helper_turns': len(t),
                  'share': {a: r3(sh(units, a)) for a in ACTS}, 'share_95': {a: boot(units, lambda us, a=a: sh(us, a), 400) for a in ACTS}}
    return out

def listening(E):
    """Per conversation: share of helper turns that are questions or reflections, against the dataset's outcome."""
    out = {}
    for ds, name, good in (('annomi', 'mi_quality_high', lambda e: e['value']), ('esconv', 'distress', lambda e: e['before'] - e['value'])):
        ev = E.get(ds)
        if not ev: continue
        oc = {e['unit']: good(e) for e in ev if (e['kind'] == 'outcome' and e.get('name') == name) or (e['kind'] == 'measure' and e.get('construct') == name)}
        by = collections.defaultdict(list)
        for e in ev:
            if e['kind'] == 'turn' and e['role'] == 'helper' and e['act']: by[e['unit']].append(e['act'])
        rows = [(sum(a in ('question', 'reflection') for a in v) / len(v), sum(a == 'advice_or_information' for a in v) / len(v), oc[u]) for u, v in by.items() if u in oc and v]
        f = lambda us, i: spearman([x[i] for x in us], [x[2] for x in us])
        out[ds] = {'outcome': 'high-quality MI (1) vs low (0)' if ds == 'annomi' else 'drop in distress, 1-5 scale', 'conversations': len(rows),
                   'listening_vs_outcome_rho': r3(f(rows, 0)), 'listening_95': boot(rows, lambda us: f(us, 0), 400),
                   'advice_vs_outcome_rho': r3(f(rows, 1)), 'advice_95': boot(rows, lambda us: f(us, 1), 400)}
    return out

def svg(res):
    W, H1 = 980, 330
    A = res['answering']; x0, x1, y0, y1 = 70, 450, 50, 270
    X = lambda w: x0 + (w - 1) * (x1 - x0) / 11; Y = lambda v: y1 - v * (y1 - y0)
    g = [f'<line x1="{x0}" x2="{x1}" y1="{Y(t)}" y2="{Y(t)}" stroke="#e6e6e6"/><text x="{x0 - 8}" y="{Y(t) + 4}" text-anchor="end" class="ax">{int(t * 100)}%</text>' for t in (0, .25, .5, .75, 1)]
    g += [f'<text x="{X(w)}" y="{y1 + 18}" text-anchor="middle" class="ax">{w}</text>' for w in range(1, 13)]
    g.append(f'<text x="{(x0 + x1) / 2}" y="{y1 + 36}" text-anchor="middle" class="ax">week of being asked (study pauses left out)</text>')
    leg = []; byw = {}
    for ds, a in A.items():  # each dataset: a thin grey line (hover for its name); the middle across datasets in one bold colour
        pts = sorted((int(w), v) for w, v in a['by_week'].items())
        for w, v in pts: byw.setdefault(w, []).append(v['rate'])
        g.append(f'<polyline points="{" ".join(f"{X(w)},{Y(v["rate"])}" for w, v in pts)}" fill="none" stroke="#bdbdbd" stroke-width="1.5"><title>{LABEL.get(ds, ds)}</title></polyline>')
        g += [f'<circle cx="{X(w)}" cy="{Y(v["rate"])}" r="6" fill="transparent"><title>{LABEL.get(ds, ds)}, week {w}: {round(100 * v["rate"])}% ({v["people"]} people)</title></circle>' for w, v in pts]
    med = [(w, st.median(v)) for w, v in sorted(byw.items()) if len(v) >= 8]
    if med:
        g.append(f'<polyline points="{" ".join(f"{X(w)},{Y(v)}" for w, v in med)}" fill="none" stroke="#e4002b" stroke-width="3.5"/>')
        g += [f'<circle cx="{X(w)}" cy="{Y(v)}" r="4.5" fill="#e4002b" stroke="#fff" stroke-width="2"><title>middle of {len(byw[w])} datasets, week {w}: {round(100 * v)}%</title></circle>' for w, v in med]
        w, v = med[-1]
        g.append(f'<text x="{X(w) + 8}" y="{Y(v) - 10}" class="lab" fill="#e4002b" style="font-weight:600">middle: {round(100 * v)}%</text>')
    leg.append(f'<text x="{x0}" y="{y1 + 58}" class="lab"><tspan fill="#e4002b" font-weight="600">Red</tspan>: the middle dataset each week, while 8+ datasets are still running.</text>'
               f'<text x="{x0}" y="{y1 + 76}" class="lab">Grey: one line per dataset ({len(A)}); hover for names in cross.svg.</text>')
    left = f'<text x="{x0 - 60}" y="24" class="h">Answering when asked, by week</text>' + ''.join(g) + ''.join(leg)
    # right: stacked bars of helper acts
    B = res['acts']; bx0, bx1, by0 = 640, 950, 50; bh = 26
    r = [f'<text x="{bx0 - 150}" y="24" class="h">What helpers do (share of turns)</text>']
    for i, (gname, v) in enumerate(B.items()):
        y = by0 + i * (bh + 30); x = bx0
        r.append(f'<text x="{bx0 - 8}" y="{y + 11}" text-anchor="end" class="lab">{gname.replace("annomi, ", "AnnoMI, ").replace("esconv", "ESConv").replace("uic", "UIC coach")}</text>')
        r.append(f'<text x="{bx0 - 8}" y="{y + 25}" text-anchor="end" class="ax">{v["domain"]}, {"synthetic" if v["coded_by"] == "synthetic" else "coded by " + v["coded_by"]}</text>')
        for a in ACTS:
            w = (bx1 - bx0) * v['share'][a]
            if w > 0: r.append(f'<rect x="{x}" y="{y}" width="{max(w - 2, 1)}" height="{bh}" rx="3" fill="{ACOLOR[a]}"><title>{a}: {round(100 * v["share"][a])}%</title></rect>')
            if w > 26: r.append(f'<text x="{x + w / 2 - 1}" y="{y + 17}" text-anchor="middle" class="in" fill="{'#191919' if a in DARK_TEXT else '#fff'}">{round(100 * v["share"][a])}</text>')
            x += w
    yl = by0 + len(B) * (bh + 30)
    r += [f'<rect x="{bx0 - 150 + 120 * (i % 3)}" y="{yl + 18 * (i // 3)}" width="11" height="11" rx="3" fill="{ACOLOR[a]}"/><text x="{bx0 - 132 + 120 * (i % 3)}" y="{yl + 10 + 18 * (i // 3)}" class="lab">{a.replace("_or_", " or ")}</text>' for i, a in enumerate(ACTS)]
    H1 = max(H1, yl + 18 * ((len(ACTS) + 2) // 3) - 40)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H1 + 60}" viewBox="0 0 {W} {H1 + 60}" font-family="-apple-system,Segoe UI,Roboto,sans-serif">'
            '<style>.h{font-size:15px;font-weight:600;fill:#191919}.lab{font-size:12px;fill:#191919}.ax{font-size:11px;fill:#666}.in{font-size:11px;font-weight:600}</style>'
            f'<rect width="100%" height="100%" fill="#fff"/>{left}{"".join(r)}</svg>')

def md(res):
    L = ['# Cross-domain analytics', '', 'Built from `data/*/events.jsonl` only (`scripts/cross.py`). 95% intervals: bootstrap over people or conversations.', '', '![Cross-domain chart](cross.png)', '', 'Hover details: [cross.svg](cross.svg) (desktop browser).', '',
         '## 1. Answering when asked', '', '| Dataset | Domain | Asked by | Counted as answered | People | Answered | Week 4 ÷ week 1 | Answering as a trait (split-half) | Week 1 predicts weeks 2–4 (rho, 95%) | Weeks 2–4 if week 1 under half / half or more |', '|---|---|---|---|---|---|---|---|---|---|']
    for ds, a in res['answering'].items():
        pct = lambda x: f'{round(100 * x)}%' if x is not None else '-'
        ci = lambda c, f=lambda v: v: f' ({f(c[0])} to {f(c[1])})' if c else ''
        L.append(f'| {ds} | {a["domain"]} | {a["asked_by"]} | {a["answer_window"]} | {a["people"]} | {pct(a["answered"])}{ci(a["answered_95"], lambda v: round(100 * v))} | {a["week1_to_week4"]} | {a["trait_reliability"]} ({a["people_in_split_half"]} people) | {a["week1_predicts_weeks_2_4_rho"]}{ci(a["week1_95"])}, {a["people_in_week1_test"]} people | {pct(a["weeks_2_4_if_week1_below_half"])} ({a["people_below_half_in_week1"]} people) / {pct(a["weeks_2_4_if_week1_half_or_more"])} |')
    L += ['', '## 2. What helpers do', '', '| Source | Domain | Coded by | Conversations | ' + ' | '.join(ACTS) + ' |', '|---|---|---|---|' + '---|' * len(ACTS)]
    for g, v in res['acts'].items():
        L.append(f'| {g} | {v["domain"]} | {v["coded_by"]} | {v["conversations"]} | ' + ' | '.join(f'{round(100 * v["share"][a])}%' for a in ACTS) + ' |')
    L += ['', '## 3. Does listening go with a better outcome?', '', '| Dataset | Outcome | Conversations | Questions + reflections vs outcome (rho, 95%) | Advice or information vs outcome |', '|---|---|---|---|---|']
    for ds, v in res['listening'].items():
        L.append(f'| {ds} | {v["outcome"]} | {v["conversations"]} | {v["listening_vs_outcome_rho"]} ({v["listening_95"][0]} to {v["listening_95"][1]}) | {v["advice_vs_outcome_rho"]} ({v["advice_95"][0]} to {v["advice_95"][1]}) |')
    L += ['', '## Read with care', '',
          '- "Answered" means different things: a thumbs up or down before the next prompt (HeartSteps), a reply within 24 hours (UIC), any check-in that day (LifeSnaps). Compare shapes over time more than levels.',
          '- Helper acts come from experts (AnnoMI), the helpers themselves (ESConv) and a model (UIC). The map from each dataset\'s codes to the five shared acts is `CROSSWALK` in `scripts/taxonomy.py` (adapters add their own). AnnoMI has no affirmation code: its affirmations sit in "other".',
          '- LifeSnaps ran its daily surveys in two rounds with a pause of about three months; only days when the survey was running count as asks.',
          '- AnnoMI is staged demonstrations, chosen to contrast good and poor practice; ESConv is observational. Neither shows cause.',
          '- The AnnoMI listening result is partly circular: experts rate MI quality largely by reflections and absence of unasked advice. It shows the scheme is consistent, not that listening works.',
          '- UIC\'s labels come from a model whose scheme has no reflection label, so its 0% reflection is guaranteed, not a finding (`CANNOT_CODE` in `taxonomy.py`).']
    return '\n'.join(L) + '\n'

if __name__ == '__main__':
    E = events()
    res = {'answering': answering(E), 'acts': acts(E), 'listening': listening(E)}
    json.dump(res, open(os.path.join(R, 'results/cross.json'), 'w'), indent=1)
    open(os.path.join(R, 'results/cross.svg'), 'w').write(svg(res).replace('><', '>\n<'))  # one element per line, so text viewers can open it
    open(os.path.join(R, 'results/CROSS.md'), 'w').write(md(res))
    print(md(res))
