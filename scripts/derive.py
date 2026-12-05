"""Derived views over events.jsonl, defined once: enactment, lapses, asks with exposure time, splits.
Splits are by person and by hash (stable when data is added, as in large ML datasets): 60% train, 20% val, 20% test."""
import collections, hashlib, json, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); D = os.path.join(R, 'data')

class Lazy(dict):
    """{dataset: events}, loaded one dataset at a time on iteration (the full set does not fit in memory)."""
    def items(self):
        for ds in self.keys(): yield ds, self[ds]
    def values(self):
        for ds in self.keys(): yield self[ds]
    def __getitem__(self, ds):
        return [json.loads(l) for l in open(dict.__getitem__(self, ds))]

def events(datasets=None):
    E = Lazy()
    for ds in sorted(os.listdir(D)):
        p = os.path.join(D, ds, 'events.jsonl')
        if os.path.exists(p) and (datasets is None or ds in datasets): dict.__setitem__(E, ds, p)
    return E

def split_of(unit):
    h = int(hashlib.sha256(unit.encode()).hexdigest()[:8], 16) % 100
    return 'train' if h < 60 else 'val' if h < 80 else 'test'

def by_unit(rows):
    g = collections.defaultdict(list)
    for r in rows: g[r['unit']].append(r)
    return g

def enactments(ev):
    """Each intention with a measured behavior over its horizon; enacted = behavior reached the target (targets > 0 only).
    horizon 'day': the behavior row of the same unit, behavior name and day. 'week': sum of daily rows over [t, t+7), or a
    weekly row at day t. 'deadline': any behavior row of that name with value >= target between t and due_t.
    Carries the intention's strength (rescaled to 0-1 by strength_range) when the dataset rates it."""
    beh = collections.defaultdict(dict)
    for e in ev:
        if e['kind'] == 'behavior' and e['t'] is not None and e['value'] is not None:
            k = (e['unit'], e['behavior']); d = int(e['t'])
            beh[k][d] = beh[k].get(d, 0) + e['value'] if e.get('window') != 'week' else e['value']
    links = {}
    for e in ev:
        if e['kind'] == 'behavior' and e.get('link') is not None and e['t'] is not None:
            k = (e['unit'], e['link']); links[k] = min(links.get(k, e['t']), e['t'])
    weekly = {(e['unit'], e['behavior']) for e in ev if e['kind'] == 'behavior' and e.get('window') == 'week'}
    out = []
    for e in ev:
        if e['kind'] != 'intention' or not e.get('target') or e['target'] <= 0 or e['t'] is None: continue
        k = (e['unit'], e['behavior']); b = beh.get(k); t = int(e['t'])
        if not b and e.get('link') is None: continue
        b = b or {}
        if e['horizon'] == 'day': v = b.get(t)
        elif e['horizon'] == 'week':
            if k in weekly: v = b.get(t)
            else:
                days = [b[d] for d in range(t, t + 7) if d in b]; v = sum(days) if len(days) >= 4 else None
        elif e['horizon'] == 'deadline':
            if e.get('link') is not None:  # this intention's own behavior (e.g. this assessment), done by the deadline
                v = 1.0 if (e['unit'], e['link']) in links and links[(e['unit'], e['link'])] <= e['due_t'] else 0.0
            else:
                due = int(e.get('due_t', t)); v = max([b[d] for d in range(t, due + 1) if d in b], default=0)
        else: v = None
        if v is None: continue
        st = e.get('strength'); rg = e.get('strength_range')
        if st is not None and rg: st = (st - rg[0]) / (rg[1] - rg[0]) if rg[1] != rg[0] else None
        out.append({'unit': e['unit'], 't': t, 'behavior': e['behavior'], 'horizon': e['horizon'], 'target': e['target'], 'value': v,
                    'enacted': v >= e['target'], 'strength': st, 'set_by': e.get('set_by')})
    return sorted(out, key=lambda x: (x['unit'], x['t']))

def asks(ev):
    """Requests for self-report, with exposure time: days of being asked (study pauses left out)."""
    out = []
    for e in ev:
        if e['kind'] != 'report': continue
        # exposure day: days of being asked (pauses left out) when the dataset gives it, else the study day, else an inferred day
        x = e.get('exposure_day')
        if x is None: x = int(e['t']) if e['t'] is not None else e.get('day_inferred')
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
