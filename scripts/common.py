"""The one format: data/<dataset>/events.jsonl, built from each dataset's standardized native files.
Schema and kinds: DESIGN.md. Vocabulary: taxonomy.py.  python3 -I scripts/common.py
"""
import collections, json, os, sys
from datetime import date, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from taxonomy import ACTS, CROSSWALK, DOMAIN, CANNOT_CODE  # noqa: F401  (ACTS re-exported for other scripts)
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); D = os.path.join(R, 'data')
SOURCE = {'annomi': 'experts', 'esconv': 'crowd', 'uic': 'model'}
KINDS = ('intention', 'opportunity', 'prompt', 'report', 'behavior', 'measure', 'turn', 'outcome')

def read(ds, f):
    p = os.path.join(D, ds, f)
    return [json.loads(l) for l in open(p)] if os.path.exists(p) else None

def write(ds, rows):
    rows.sort(key=lambda r: (str(r['unit']), r['t'] if r['t'] is not None else 1e9, r['seq'], KINDS.index(r['kind'])))
    with open(os.path.join(D, ds, 'events.jsonl'), 'w') as o:
        for r in rows: o.write(json.dumps(r, ensure_ascii=False) + '\n')
    print(ds, dict(collections.Counter(r['kind'] for r in rows)))

def ev(ds, unit, t, seq, kind, **k):
    return {'dataset': ds, 'domain': DOMAIN[ds], 'unit': f'{ds}:{unit}', 't': t, 'seq': seq, 'kind': kind, **k}

def heartsteps():
    P = read('heartsteps', 'decision_points.jsonl')
    if not P: return
    rows = []
    for p in P:
        t = p['day'] + (p['point'] % 5) / 5  # five decision points a day
        rows.append(ev('heartsteps', p['person'], t, p['point'], 'opportunity', available=p['available'], planned=False))
        if p['available'] and p['sent'] is not None:
            rows.append(ev('heartsteps', p['person'], t, p['point'], 'prompt', prompted=bool(p['sent']), p_prompt=p['p_send'], content=p['option']))
        if p['sent']:
            rows.append(ev('heartsteps', p['person'], t, p['point'], 'report', asked_by='app', answered=bool(p['answered']), latency=None,
                           value=p['answer'] if p['answered'] else None, within='until the next prompt'))
        if p['outcome'] is not None:
            rows.append(ev('heartsteps', p['person'], t, p['point'], 'behavior', behavior='physical_activity.walk_after_prompt', value=p['outcome'],
                           before=p['outcome_before'], unit_of_measure='steps', source='sensor', window='30 min after the decision point'))
    for u in read('heartsteps', 'people.jsonl') or []:
        for k, c, ins, t in (('selfeff.intake', 'self_efficacy', 'Self-efficacy for physical activity', 0), ('selfeff.exit', 'self_efficacy', 'Self-efficacy for physical activity', 42),
                             ('consc', 'conscientiousness', 'Conscientiousness items', 0), ('metmins.intake', 'activity_level', 'IPAQ', 0), ('metmins.exit', 'activity_level', 'IPAQ', 42)):
            try: v = float(u.get(k))
            except (TypeError, ValueError): continue
            rows.append(ev('heartsteps', u['person'], t, 0, 'measure', construct=c, instrument=ins, value=v, when='intake' if t == 0 else 'exit'))
    write('heartsteps', rows)

def lifesnaps():
    P = read('lifesnaps', 'days.jsonl')
    if not P: return
    # Daily surveys ran in two rounds with a ~3-month pause: a day counts as asked only when the survey was running
    # (at least 10% of people with data reported that date).
    on = collections.defaultdict(list)
    for p in P: on[p['day']].append(p['any_report'])
    running = {d for d, v in on.items() if sum(v) / len(v) >= 0.10}
    first, rows, n = {}, [], collections.Counter()
    for p in P: first[p['person']] = min(first.get(p['person'], p['day']), p['day'])
    for p in sorted(P, key=lambda p: (p['person'], p['day'])):
        t = p['day_index']
        if p['day'] in running:
            rows.append(ev('lifesnaps', p['person'], t, 0, 'report', asked_by='app', answered=bool(p['any_report']), latency=None,
                           value={'mood': p['mood'], 'place': p['place']} if p['mood'] is not None else None, within='the same day', asked_index=n[p['person']], exposure_day=n[p['person']]))
            n[p['person']] += 1
        if p['step_goal'] is not None:
            rows.append(ev('lifesnaps', p['person'], t, 1, 'intention', behavior='physical_activity.steps', target=p['step_goal'][0], target_range=p['step_goal'],
                           unit_of_measure='steps', horizon='day', cue=None, set_by='self'))
        if p['steps'] is not None:
            rows.append(ev('lifesnaps', p['person'], t, 2, 'behavior', behavior='physical_activity.steps', value=p['steps'], unit_of_measure='steps', source='sensor', window='day'))
    for m in read('lifesnaps', 'measures.jsonl') or []:
        if m['person'] in first:
            rows.append(ev('lifesnaps', m['person'], (date.fromisoformat(m['date']) - date.fromisoformat(first[m['person']])).days, 3, 'measure',
                           construct=m['construct'], instrument=m['instrument'], value=m['value']))
    write('lifesnaps', rows)

def turns(ds):
    T = read(ds, 'turns.jsonl')
    if not T: return
    by = collections.defaultdict(list)
    for t in T: by[t['conversation']].append(t)
    parse = lambda s: datetime.strptime(s, '%Y-%m-%d %H:%M:%S') if s else None
    rows = []
    for c, ts in by.items():
        ts.sort(key=lambda t: t['turn'])
        t0 = parse(ts[0].get('time')) if ds == 'uic' else None
        for i, t in enumerate(ts):
            when = parse(t.get('time')) if ds == 'uic' else None
            tt = round((when - t0).total_seconds() / 86400, 4) if when and t0 else None
            native = [t['codes'].get('model_act')] if ds == 'uic' else [v for k, v in t['codes'].items()]
            native = [x for x in native if x]
            nat = collections.Counter(native).most_common(1)[0][0] if native else None  # several coders: majority
            act = CROSSWALK[ds].get(nat) if t['speaker'] == 'helper' else None
            rows.append(ev(ds, c, tt, i, 'turn', role=t['speaker'], act=act, act_source=SOURCE[ds] if act else None, native=nat, text=t['text'],
                           coders=len(t['codes']) if ds == 'annomi' else None))
            if ds == 'uic' and t['speaker'] == 'helper' and when:
                nx = ts[i + 1] if i + 1 < len(ts) else None
                lat = (parse(nx['time']) - when).total_seconds() / 3600 if nx is not None and nx['speaker'] == 'client' and parse(nx['time']) else None
                rows.append(ev(ds, c, tt, i, 'report', asked_by='person', answered=lat is not None and lat < 24, latency=round(lat, 2) if lat is not None else None,
                               value=None, within='24 hours', asked_index=None))
    if ds == 'esconv':
        for c in read('esconv', 'conversations.jsonl') or []:
            if c['distress_before'] is not None and c['distress_after'] is not None:
                rows.append(ev(ds, c['conversation'], None, 10 ** 6, 'measure', construct='distress', instrument='seeker rating 1-5', value=c['distress_after'], before=c['distress_before']))
    if ds == 'annomi':
        q = {t['conversation']: t['quality'] for t in T}
        for c, v in q.items(): rows.append(ev(ds, c, None, 10 ** 6, 'outcome', name='mi_quality_high', value=1 if v == 'high' else 0))
    write(ds, rows)

if __name__ == '__main__':
    heartsteps(); lifesnaps()
    for ds in ('uic', 'annomi', 'esconv'): turns(ds)
