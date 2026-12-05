"""The dataset catalog: one row per dataset, from datasets.json (adapters) plus the five datasets built by common.py.
python3 -I scripts/catalog.py -> DATASETS.md   (stdlib only)"""
import collections, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from taxonomy import DOMAIN
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')

LEGACY = {  # built by common.py; full credit in README
    'heartsteps': ('HeartSteps V1: micro-randomized walking prompts', 'https://github.com/klasnja/HeartStepsV1', 'see source', True),
    'lifesnaps': ('LifeSnaps: Fitbit, daily surveys, self-set step goals', 'https://doi.org/10.5281/zenodo.7229547', 'CC-BY-4.0', True),
    'uic': ('UIC health-coaching SMS', 'https://github.com/uic-nlp-lab/virtualcoachdata', 'see source', True),
    'annomi': ('AnnoMI: expert-coded motivational interviewing', 'https://github.com/uccollab/AnnoMI', 'public domain', True),
    'esconv': ('ESConv: emotional-support chats with strategies', 'https://github.com/thu-coai/Emotional-Support-Conversation', 'CC-BY-NC-4.0', True)}
KINDS = ('intention', 'opportunity', 'prompt', 'report', 'behavior', 'measure', 'turn', 'outcome')

def rows():
    meta = json.load(open(os.path.join(R, 'datasets.json')))
    out = []
    for ds, (title, url, lic, red) in LEGACY.items():
        p = os.path.join(R, 'data', ds, 'events.jsonl')
        if not os.path.exists(p): continue
        k, units = collections.Counter(), set()
        for l in open(p):
            e = json.loads(l); k[e['kind']] += 1; units.add(e['unit'])
        out.append({'name': ds, 'title': title, 'domain': DOMAIN[ds], 'url': url, 'license': lic, 'units': len(units), 'rows': sum(k.values()), 'kinds': dict(k), 'access': 'open download'})
    for ds, m in meta.items():
        out.append({**m, 'units': int(m['units']), 'rows': int(m['rows'])})
    return sorted(out, key=lambda r: (r['domain'], r['name']))

def md(rs):
    n_units, n_rows = sum(r['units'] for r in rs), sum(r['rows'] for r in rs)
    L = ['# Datasets', '', f'{len(rs)} datasets, {len(collections.Counter(r["domain"] for r in rs))} domains, {n_units:,} units (people or conversations), {n_rows:,} events. '
         'Built by `scripts/build.py` (adapters in `scripts/adapters/`) and `scripts/common.py`. Data that may not be redistributed, or is large, is not in git: rebuild it from the source. Code: `scripts/catalog.py`.', '',
         '| Domain | Dataset | What | Units | Events | Kinds | License | Access |', '|---|---|---|---|---|---|---|---|']
    for r in rs:
        k = ', '.join(x for x in KINDS if r['kinds'].get(x))
        L.append(f'| {r["domain"]} | [{r["name"]}]({r["url"]}) | {r["title"][:110]} | {r["units"]:,} | {r["rows"]:,} | {k} | {r["license"]} | {r.get("access", "")[:60]} |')
    return '\n'.join(L) + '\n'

if __name__ == '__main__':
    out = md(rows()); open(os.path.join(R, 'DATASETS.md'), 'w').write(out); print(out[:600])
