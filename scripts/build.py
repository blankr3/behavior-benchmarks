"""Build datasets from adapters: python3 -I scripts/build.py <name> [<name> ...] | --all  [--no-fetch]
Fetches into raw/<name>/, builds rows, checks every row against the schema and taxonomy, writes data/<name>/events.jsonl,
records META in datasets.json, and keeps .gitignore in step with each dataset's license."""
import collections, importlib, json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
R = os.path.join(H, '..')
import schema, taxonomy

def names():
    return sorted(f[:-3] for f in os.listdir(os.path.join(H, 'adapters')) if f.endswith('.py') and not f.startswith('_'))

def run(name, fetch=True):
    m = importlib.import_module(f'adapters.{name}')
    raw = os.path.join(R, 'raw', name); os.makedirs(raw, exist_ok=True)
    if fetch: m.fetch(raw)
    rows = m.build(raw)
    B, C, A = taxonomy.all_behaviors(), taxonomy.all_constructs(), set(taxonomy.ACTS)
    bad = collections.Counter()
    for r in rows:
        p = schema.check(r, B, C, A)
        if p: bad[p] += 1
    if bad: raise SystemExit(f'{name}: {sum(bad.values())} bad rows: {dict(bad.most_common(5))}')
    rows.sort(key=lambda r: (r['unit'], r['t'] if r['t'] is not None else 1e9, r['seq'], schema.KINDS.index(r['kind'])))
    os.makedirs(os.path.join(R, 'data', name), exist_ok=True)
    with open(os.path.join(R, 'data', name, 'events.jsonl'), 'w') as o:
        for r in rows: o.write(json.dumps(r, ensure_ascii=False) + '\n')
    meta = dict(m.META, units=len({r['unit'] for r in rows}), rows=len(rows), kinds=dict(collections.Counter(r['kind'] for r in rows)))
    p = os.path.join(R, 'datasets.json'); D = json.load(open(p)) if os.path.exists(p) else {}
    D[name] = meta; json.dump(D, open(p, 'w'), indent=1, ensure_ascii=False)
    gi = os.path.join(R, '.gitignore'); lines = open(gi).read().splitlines(); line = f'data/{name}/'
    big = os.path.getsize(os.path.join(R, 'data', name, 'events.jsonl')) > 50 * 2 ** 20  # git hosts refuse big files: fetch + build instead
    if (big or not m.META.get('redistribute')) and line not in lines: open(gi, 'a').write(line + '\n')
    print(name, meta['units'], 'units', meta['kinds'])

if __name__ == '__main__':
    a = sys.argv[1:]; fetch = '--no-fetch' not in a; a = [x for x in a if not x.startswith('--no')]
    for n in (names() if a == ['--all'] else a): run(n, fetch)
