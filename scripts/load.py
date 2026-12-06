"""The loader: every dataset through the same four calls, whatever its source looked like.

    import load
    load.names()                      # datasets built on this machine
    load.card('lifesnaps')            # source, citation, license, design, what a reader must know
    load.events('lifesnaps', 'intention')   # rows of one kind (or all kinds), in time order per unit
    load.enactments('lifesnaps')      # derived: each intention joined to the behavior over its horizon

Rows are plain dicts with the same core fields everywhere (dataset, domain, unit, t, seq, kind) and the fields of their
kind (scripts/schema.py). Standard library only.  python3 -I scripts/load.py lifesnaps  prints a summary.
"""
import collections, json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
R = os.path.join(H, '..'); D = os.path.join(R, 'data')
import schema

def names():
    return sorted(d for d in os.listdir(D) if os.path.exists(os.path.join(D, d, 'events.jsonl')))

def catalog():
    """{name: card} for all datasets in the catalog, built here or not (catalog.json, written by scripts/profiles.py)."""
    return json.load(open(os.path.join(R, 'catalog.json')))

def card(name):
    return catalog()[name]

def events(name, kind=None):
    """Yields rows of one dataset, one at a time (big datasets do not fit in memory as a list)."""
    p = os.path.join(D, name, 'events.jsonl')
    if not os.path.exists(p): raise FileNotFoundError(f'{name} is not built here: python3 -I scripts/build.py {name}')
    kinds = {kind} if isinstance(kind, str) else set(kind) if kind else None
    for l in open(p):
        r = json.loads(l)
        if kinds is None or r['kind'] in kinds: yield r

def enactments(name):
    import derive
    return derive.enactments(list(events(name, ('intention', 'behavior'))))

def asks(name):
    import derive
    return derive.asks(list(events(name, 'report')))

def summary(name):
    k, units, span = collections.Counter(), set(), collections.defaultdict(lambda: [1e18, -1e18])
    for r in events(name):
        k[r['kind']] += 1; units.add(r['unit'])
        if r['t'] is not None: s = span[r['unit']]; s[0] = min(s[0], r['t']); s[1] = max(s[1], r['t'])
    days = sorted(b - a for a, b in span.values())
    return {'units': len(units), 'events': sum(k.values()), 'kinds': {x: k[x] for x in schema.KINDS if k[x]},
            'median_days_observed': round(days[len(days) // 2], 1) if days else None}

if __name__ == '__main__':
    for n in sys.argv[1:] or names(): print(n, summary(n))
