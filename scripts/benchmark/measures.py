"""Headline numbers for every dataset, from the standardized files only (stdlib, no model calls).
python3 -I scripts/measures.py -> results.json. Intervals: 95%, bootstrap over people or conversations (seed 0)."""
import os as _os, sys as _sys
_S = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
for _p in (_os.path.dirname(_S), _S, _os.path.join(_S, 'benchmark'), _os.path.join(_S, 'exploratory')):
    if _p not in _sys.path: _sys.path.insert(0, _p)
import collections, json, math, os, random, statistics as st
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); D = os.path.join(R, 'data')
rnd = random.Random(0)
load = lambda ds, f: [json.loads(l) for l in open(os.path.join(D, ds, f))] if os.path.exists(os.path.join(D, ds, f)) else None
r3 = lambda x: None if x is None else round(x, 3)

def boot(groups, f, B=1000):
    """groups: list of units (people / conversations); f(list of units) -> number."""
    v = []
    for _ in range(B):
        x = f([groups[rnd.randrange(len(groups))] for _ in groups])
        if x is not None and not math.isnan(x): v.append(x)
    v.sort(); return [r3(v[int(.025 * len(v))]), r3(v[int(.975 * len(v)) - 1])]

def ranks(a):
    """Average ranks, so ties share a rank."""
    o = sorted(range(len(a)), key=lambda i: a[i]); r = [0.0] * len(a); i = 0
    while i < len(o):
        j = i
        while j + 1 < len(o) and a[o[j + 1]] == a[o[i]]: j += 1
        for k in range(i, j + 1): r[o[k]] = (i + j) / 2
        i = j + 1
    return r

def spearman(x, y):
    a, b = ranks(x), ranks(y); ma, mb = st.mean(a), st.mean(b)
    num = sum((p - ma) * (q - mb) for p, q in zip(a, b)); den = math.sqrt(sum((p - ma) ** 2 for p in a) * sum((q - mb) ** 2 for q in b))
    return num / den if den else float('nan')

def heartsteps():
    P = load('heartsteps', 'decision_points.jsonl')
    if not P: return None
    by = collections.defaultdict(list)
    for p in P: by[p['person']].append(p)
    units = list(by.values())
    avail = lambda us: sum(p['available'] is True for u in us for p in u) / sum(len(u) for u in us)
    sent = lambda us: [p for u in us for p in u if p['sent']]
    ans = lambda us: (lambda s: sum(p['answered'] for p in s) / len(s))(sent(us))
    wk = {w: r3(ans([[p for p in u if p['day'] // 7 + 1 == w] for u in units])) for w in range(1, 7)}
    return {'people': len(units), 'decision_points': len(P), 'available': r3(avail(units)), 'available_95': boot(units, avail),
            'prompts_answered': r3(ans(units)), 'prompts_answered_95': boot(units, ans), 'answered_by_week': wk,
            'note': 'Causal effect of the prompt and trial power: bench/behavior/heartsteps.py in the System Design Copilot repo.'}

def annomi():
    T = load('annomi', 'turns.jsonl')
    if not T: return None
    multi = [t for t in T if t['speaker'] == 'helper' and len(t['codes']) > 1]
    pairs = agree = 0
    for t in multi:
        v = list(t['codes'].values())
        for i in range(len(v)):
            for j in range(i + 1, len(v)): pairs += 1; agree += v[i] == v[j]
    conv = {t['conversation']: t['quality'] for t in T}
    return {'conversations': len(conv), 'low_quality': sum(q == 'low' for q in conv.values()), 'turns': len(T),
            'helper_turns_coded_by_several': len(multi), 'expert_pair_agreement': r3(agree / pairs),
            'note': 'LLM judge vs experts (kappa 0.77; experts with each other 0.81): bench/behavior/annomi.py in the copilot repo.'}

def esconv():
    C, T = load('esconv', 'conversations.jsonl'), load('esconv', 'turns.jsonl')
    if not C: return None
    by = collections.defaultdict(list)
    for t in T: by[t['conversation']].append(t)
    S = ['Question', 'Restatement or Paraphrasing', 'Reflection of feelings', 'Self-disclosure', 'Affirmation and Reassurance', 'Providing Suggestions', 'Information', 'Others']
    rows = []
    for c in C:
        if c['distress_before'] is None or c['distress_after'] is None: continue
        h = [t['codes'].get('crowd') for t in by[c['conversation']] if t['speaker'] == 'helper' and t['codes'].get('crowd')]
        if not h: continue
        share = {s: h.count(s) / len(h) for s in S}
        rows.append((c['distress_before'] - c['distress_after'], share, c['rated_empathy']))
    drop = lambda us: st.mean(u[0] for u in us)
    cor = {s: r3(spearman([u[1][s] for u in rows], [u[0] for u in rows])) for s in S}
    adv = lambda us: spearman([u[1]['Providing Suggestions'] + u[1]['Information'] for u in us], [u[0] for u in us])
    lis = lambda us: spearman([u[1]['Restatement or Paraphrasing'] + u[1]['Reflection of feelings'] + u[1]['Question'] for u in us], [u[0] for u in us])
    return {'conversations': len(C), 'with_outcome': len(rows), 'helper_strategy_counts': dict(collections.Counter(t['codes'].get('crowd') for t in T if t['speaker'] == 'helper' and t['codes'])),
            'distress_drop_1_to_5_scale': r3(drop(rows)), 'distress_drop_95': boot(rows, drop),
            'strategy_share_vs_distress_drop_spearman': cor,
            'advice_and_information_share_vs_drop': r3(adv(rows)), 'advice_95': boot(rows, adv),
            'questions_and_reflections_share_vs_drop': r3(lis(rows)), 'listening_95': boot(rows, lis),
            'note': 'Observational: strategies were not randomized, and the helper picks them in response to the seeker.'}

def uic():
    from datetime import datetime
    T = load('uic', 'turns.jsonl')
    if not T: return None
    by = collections.defaultdict(list)
    for t in T: by[t['conversation']].append(t)
    def parse(s):
        for f in ('%Y-%m-%d %H:%M:%S', '%Y/%m/%d %H:%M'):
            try: return datetime.strptime(s.strip(), f)
            except ValueError: pass
    units = []
    for c, ts in by.items():
        ts = [t for t in ts if parse(t['time'])]
        if not ts: continue
        t0 = parse(ts[0]['time']); ev = []
        for i, t in enumerate(ts):
            if t['speaker'] != 'helper': continue
            nxt = next((u for u in ts[i + 1:] if u['speaker'] == 'client' or u['speaker'] == 'helper'), None)
            replied = nxt is not None and nxt['speaker'] == 'client' and (parse(nxt['time']) - parse(t['time'])).total_seconds() < 24 * 3600
            ev.append(((parse(t['time']) - t0).days // 7 + 1, replied))
        units.append(ev)
    rate = lambda us: (lambda e: sum(r for _, r in e) / len(e))([e for u in us for e in u])
    wk = {w: r3(rate([[e for e in u if e[0] == w] for u in units if any(e[0] == w for e in u)])) for w in range(1, 9)}
    first = lambda us: rate([[e for e in u if e[0] <= 2] for u in us])
    last = lambda us: rate([[e for e in u if e[0] >= 7] for u in us if any(e[0] >= 7 for e in u)])
    return {'people': len(units), 'messages': len(T), 'coach_messages_answered_within_24h': r3(rate(units)), 'answered_95': boot(units, rate),
            'answered_by_week': wk, 'weeks_1_2': r3(first(units)), 'weeks_7_8': r3(last(units))}

def lifesnaps():
    P = load('lifesnaps', 'days.jsonl')
    if not P: return None
    by = collections.defaultdict(list)
    for p in P: by[p['person']].append(p)
    # surveys ran in two rounds with a ~3-month pause: count reporting only on days the survey was running (>= 10% of people reported),
    # and time as days of being asked, so the pause is not read as people dropping off
    on = collections.defaultdict(list)
    for p in P: on[p['day']].append(p['any_report'])
    running = {d for d, v in on.items() if sum(v) / len(v) >= 0.10}
    for u in by.values():
        n = 0
        for x in sorted(u, key=lambda x: x['day']):
            x['asked_index'] = n if x['day'] in running else None; n += x['day'] in running
    units = list(by.values())
    def share(us, key, cond=lambda x: True, lo=0, hi=10 ** 6, idx='day_index'):
        d = [x for u in us for x in u if x[idx] is not None and lo <= x[idx] < hi and cond(x)]
        return sum(bool(x[key]) for x in d) / len(d) if d else None
    rep = lambda us: share(us, 'any_report', idx='asked_index')
    met = lambda us: share(us, 'goal_met', lambda x: x['goal_met'] is not None)
    # does reporting depend on how the day went? steps on days with vs without a report, within person
    diff = []
    for u in units:
        a = [x['steps'] for x in u if x['steps'] and x['any_report']]; b = [x['steps'] for x in u if x['steps'] and not x['any_report']]
        if len(a) > 5 and len(b) > 5: diff.append(st.mean(a) / st.mean(b) - 1)
    return {'people': len(units), 'person_days': len(P),
            'days_with_a_self_report': r3(rep(units)), 'report_95': boot(units, rep),
            'survey_days': len(running), 'study_days': len(on),
            'report_by_30_days_asked': {m: r3(share(units, 'any_report', lo=30 * (m - 1), hi=30 * m, idx='asked_index')) for m in range(1, 5)},
            'days_with_steps_recorded': r3(share(units, 'steps')),
            'days_with_a_self_set_step_goal': sum(x['goal_met'] is not None for x in P),
            'self_set_step_goal_met': r3(met(units)), 'goal_met_95': boot(units, met),
            'goal_met_by_month': {m: r3(share(units, 'goal_met', lambda x: x['goal_met'] is not None, 30 * (m - 1), 30 * m)) for m in range(1, 5)},
            'steps_on_reported_vs_unreported_days': r3(st.median(diff)) if diff else None, 'people_in_that_comparison': len(diff),
            'note': 'Goal met = Fitbit steps reached the bottom of the range the person chose that day.'}

if __name__ == '__main__':
    out = {k: f() for k, f in (('heartsteps', heartsteps), ('annomi', annomi), ('esconv', esconv), ('uic', uic), ('lifesnaps', lifesnaps))}
    json.dump(out, open(os.path.join(R, 'results/results.json'), 'w'), indent=1); print(json.dumps(out, indent=1))
