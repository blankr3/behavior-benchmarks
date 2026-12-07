"""Derived views over events.jsonl (Schema v2, stdlib only): enactment, asks, splits.

Upgrades in v2:
- Preserves exact fractional timestamps (`t_exact`) alongside integer day (`t` / `day`).
- Supports directional targets (`op`: '>=' default, '<=' for abstinence/reduction including target == 0, '==').
- Adds explicit `intention_class` ('self_goal', 'external_deadline', 'wishlist', 'other').
- Safe on external/in-memory event lists without assuming datasets.json entries.
"""
import collections, hashlib, json, os

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(R, 'data')


class Lazy(dict):
    """{dataset: events}, loaded one dataset at a time on iteration."""
    def items(self):
        for ds in self.keys():
            yield ds, self[ds]

    def values(self):
        for ds in self.keys():
            yield self[ds]

    def __getitem__(self, ds):
        return [json.loads(l) for l in open(dict.__getitem__(self, ds))]


def events(datasets=None, data_dir=None):
    E = Lazy()
    root = data_dir or D
    if not os.path.isdir(root):
        return E
    for ds in sorted(os.listdir(root)):
        p = os.path.join(root, ds, 'events.jsonl')
        if os.path.exists(p) and (datasets is None or ds in datasets):
            dict.__setitem__(E, ds, p)
    return E


def split_of(unit):
    h = int(hashlib.sha256(unit.encode()).hexdigest()[:8], 16) % 100
    return 'train' if h < 60 else 'val' if h < 80 else 'test'


def by_unit(rows):
    g = collections.defaultdict(list)
    for r in rows:
        g[r['unit']].append(r)
    return g


def intention_class(e):
    """Classify an intention row cleanly so self-set goals are never mixed with deadlines or wishlists."""
    h, sb = e.get('horizon'), e.get('set_by')
    if h == 'none':
        return 'wishlist'
    if h == 'deadline' or (sb is not None and sb != 'self'):
        return 'external_deadline'
    if sb == 'self' and h in ('day', 'week'):
        return 'self_goal'
    return 'other'


def _meets_target(v, target, op):
    if op == '<=':
        return v <= target
    if op == '==':
        return v == target
    return v >= target


def enactments(ev):
    """Each intention joined to its measured behavior over its horizon.

    Directional targets (Schema v2):
      op == '>=' (default): requires target > 0 (backward-compatible with v1 where target == 0 meant 'no goal').
      op in ('<=', '=='): allows target >= 0 (supports abstinence goals such as target == 0 cigarettes/drinks).
    Preserves `t_exact` (untruncated float/int `t`) alongside integer `t` (day index).
    """
    beh = collections.defaultdict(dict)
    for e in ev:
        if e['kind'] == 'behavior' and e['t'] is not None and e['value'] is not None:
            k = (e['unit'], e['behavior'])
            d = int(e['t'])
            beh[k][d] = beh[k].get(d, 0) + e['value'] if e.get('window') != 'week' else e['value']
    links = {}
    for e in ev:
        if e['kind'] == 'behavior' and e.get('link') is not None and e['t'] is not None:
            links.setdefault((e['unit'], e['link']), []).append((e['t'], e['value']))
    weekly = {(e['unit'], e['behavior']) for e in ev if e['kind'] == 'behavior' and e.get('window') == 'week'}
    out = []
    for e in ev:
        if e['kind'] != 'intention' or e['t'] is None:
            continue
        target = e.get('target')
        op = e.get('op') or '>='
        if target is None:
            continue
        if op == '>=' and target <= 0:
            continue
        if op in ('<=', '==') and target < 0:
            continue
        k = (e['unit'], e['behavior'])
        b = beh.get(k)
        t_exact = e['t']
        t = int(t_exact)
        if not b and e.get('link') is None:
            continue
        b = b or {}
        if e['horizon'] == 'day':
            v = b.get(t)
        elif e['horizon'] == 'week':
            if k in weekly:
                v = b.get(t)
            else:
                days = [b[d] for d in range(t, t + 7) if d in b]
                v = sum(days) if len(days) >= 4 else None
        elif e['horizon'] == 'deadline' or e.get('link') is not None:
            if e.get('link') is not None:
                due = e.get('due_t')
                done = [val for tt, val in links.get((e['unit'], e['link']), []) if due is None or tt <= due]
                v = max(done) if done else 0.0
            else:
                due = int(e.get('due_t', t))
                v = max([b[d] for d in range(t, due + 1) if d in b], default=0)
        else:
            v = None
        if v is None:
            continue
        st = e.get('strength')
        rg = e.get('strength_range')
        if st is not None and rg:
            st = (st - rg[0]) / (rg[1] - rg[0]) if rg[1] != rg[0] else None
        out.append({
            'unit': e['unit'], 't': t, 't_exact': t_exact, 'behavior': e['behavior'],
            'horizon': e['horizon'], 'target': target, 'op': op, 'value': v,
            'enacted': _meets_target(v, target, op), 'strength': st,
            'set_by': e.get('set_by'), 'intention_class': intention_class(e),
        })
    return sorted(out, key=lambda x: (x['unit'], x['t_exact']))


def _asks_unknown(ds):
    """Units whose unanswered asks were not logged (only answers kept): compliance cannot be computed for them."""
    p = os.path.join(R, 'datasets.json')
    if not os.path.exists(p):
        return lambda u: False
    with open(p) as f:
        meta = json.load(f).get(ds)
    if meta is None:
        return lambda u: False
    if meta.get('asks_logged') is False:
        return lambda u: True
    st = meta.get('studies') or {}
    bad = {sid for sid, v in st.items() if isinstance(v, dict) and v.get('asks_known') is False}
    return lambda u: u.split(':', 1)[1].split('_', 1)[0] in bad if bad else False


def asks(ev, include_inferred=False):
    """Requests for self-report, with exposure time (`day`) and exact timestamp (`t_exact`)."""
    out, unknown = [], None
    for e in ev:
        if e['kind'] != 'report':
            continue
        if e.get('inferred') and not include_inferred:
            continue
        if unknown is None:
            unknown = _asks_unknown(e['dataset'])
        if unknown(e['unit']):
            continue
        x = e.get('exposure_day')
        if x is None:
            x = int(e['t']) if e['t'] is not None else e.get('day_inferred')
        if x is not None:
            out.append({
                'unit': e['unit'], 'day': x, 't_exact': e['t'],
                'answered': e['answered'], 'latency': e.get('latency'),
            })
    return out


def write_splits():
    """The split is a fixed function of the unit id (split_of): recorded here as the rule plus counts."""
    S = {'rule': 'sha256(unit)[:8] as int % 100: <60 train, <80 val, else test', 'counts': {}}
    for ds, ev in events().items():
        units = {e['unit'] for e in ev}
        S['counts'][ds] = dict(collections.Counter(split_of(u) for u in units))
        print(ds, S['counts'][ds])
    json.dump(S, open(os.path.join(R, 'splits.json'), 'w'), indent=1)
