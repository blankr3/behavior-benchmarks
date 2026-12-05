"""Derived views over events.jsonl, defined once: enactment, lapses, asks with exposure time, splits.
Splits are by person and by hash (stable when data is added, as in large ML datasets): 60% train, 20% val, 20% test."""
import collections, hashlib, json, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); D = os.path.join(R, 'data')

def events(datasets=None):
    E = {}
    for ds in sorted(os.listdir(D)):
        p = os.path.join(D, ds, 'events.jsonl')
        if os.path.exists(p) and (datasets is None or ds in datasets): E[ds] = [json.loads(l) for l in open(p)]
    return E

def split_of(unit):
    h = int(hashlib.sha256(unit.encode()).hexdigest()[:8], 16) % 100
    return 'train' if h < 60 else 'val' if h < 80 else 'test'

def by_unit(rows):
    g = collections.defaultdict(list)
    for r in rows: g[r['unit']].append(r)
    return g

def enactments(ev):
    """Each intention with a measured behavior in its horizon: enacted = behavior reached the target (targets > 0 only)."""
    beh = {(e['unit'], e['behavior'], int(e['t'])): e['value'] for e in ev if e['kind'] == 'behavior' and e['t'] is not None}
    out = []
    for e in ev:
        if e['kind'] == 'intention' and e['horizon'] == 'day' and e['target'] and e['target'] > 0:
            v = beh.get((e['unit'], e['behavior'], int(e['t'])))
            if v is not None: out.append({'unit': e['unit'], 't': int(e['t']), 'target': e['target'], 'value': v, 'enacted': v >= e['target']})
    return sorted(out, key=lambda x: (x['unit'], x['t']))

def asks(ev):
    """Requests for self-report, with exposure time: days of being asked (study pauses left out)."""
    out = []
    for e in ev:
        if e['kind'] != 'report': continue
        x = e['asked_index'] if e.get('asked_index') is not None else (int(e['t']) if e['t'] is not None else None)
        if x is not None: out.append({'unit': e['unit'], 'day': x, 'answered': e['answered'], 'latency': e.get('latency')})
    return out

def write_splits():
    S = {}
    for ds, ev in events().items():
        units = sorted({e['unit'] for e in ev})
        S[ds] = {k: [u for u in units if split_of(u) == k] for k in ('train', 'val', 'test')}
    json.dump(S, open(os.path.join(R, 'splits.json'), 'w'), indent=0)
    for ds, s in S.items(): print(ds, {k: len(v) for k, v in s.items()})

if __name__ == '__main__':
    write_splits()
