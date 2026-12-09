"""Unified loader with license classification (commercial_ok) and optional Parquet export (stdlib core)."""
import collections, json, os, sys
from . import derive, schema

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(R, 'data')

_COMMERCIAL_EXACT = {
    'CC-BY-4.0', 'CC-BY-SA-4.0', 'CC0-1.0', 'Apache-2.0', 'MIT', 'BSD-3-Clause',
    'public domain (US government work)',
}


def commercial_ok(license_str):
    """Classify a dataset license string into True, False, or 'unknown' for commercial use."""
    if not license_str or not isinstance(license_str, str):
        return 'unknown'
    s = license_str.strip()
    if s in _COMMERCIAL_EXACT:
        return True
    low = s.lower()
    if any(tok in low for tok in ('-nc', 'non-commercial', 'noncommercial', 'academic use only', 'research use')):
        return False
    return 'unknown'


def catalog(commercial_only=False):
    """{name: card} for all datasets in catalog.json, augmented with commercial_ok."""
    p = os.path.join(R, 'catalog.json')
    if not os.path.exists(p):
        return {}
    with open(p) as f:
        C = json.load(f)
    out = {}
    for k, v in C.items():
        c_ok = v.get('commercial_ok') if 'commercial_ok' in v else commercial_ok(v.get('license'))
        if commercial_only and c_ok is not True:
            continue
        out[k] = {**v, 'commercial_ok': c_ok}
    return out


def names(commercial_only=False, data_dir=None):
    """Sorted names of datasets built locally (optionally filtered to commercial_ok == True)."""
    root = data_dir or D
    if not os.path.isdir(root):
        return []
    built = sorted(d for d in os.listdir(root) if os.path.exists(os.path.join(root, d, 'events.jsonl')))
    if not commercial_only:
        return built
    C = catalog(commercial_only=True)
    return [n for n in built if n in C]


def card(name):
    return catalog()[name]


def events(name, kind=None, data_dir=None):
    """Stream rows of one dataset, optionally filtered by event kind."""
    root = data_dir or D
    p = os.path.join(root, name, 'events.jsonl')
    if not os.path.exists(p):
        raise FileNotFoundError(
            f"Dataset '{name}' is not built locally yet. Run: bb fetch {name}  (or python3 -I scripts/build.py {name})"
        )
    kinds = {kind} if isinstance(kind, str) else set(kind) if kind else None
    with open(p) as f:
        for l in f:
            r = json.loads(l)
            if kinds is None or r['kind'] in kinds:
                yield r


def enactments(name, data_dir=None):
    return derive.enactments(list(events(name, ('intention', 'behavior'), data_dir=data_dir)))


def asks(name, data_dir=None):
    return derive.asks(list(events(name, 'report', data_dir=data_dir)))


def summary(name, data_dir=None):
    k, units, span = collections.Counter(), set(), collections.defaultdict(lambda: [1e18, -1e18])
    for r in events(name, data_dir=data_dir):
        k[r['kind']] += 1
        units.add(r['unit'])
        if r['t'] is not None:
            s = span[r['unit']]
            s[0] = min(s[0], r['t'])
            s[1] = max(s[1], r['t'])
    days = sorted(b - a for a, b in span.values())
    return {
        'units': len(units),
        'events': sum(k.values()),
        'kinds': {x: k[x] for x in schema.KINDS if k[x]},
        'median_days_observed': round(days[len(days) // 2], 1) if days else None,
    }


def sample_events(name, kind=None, limit=10, data_dir=None):
    """Return up to `limit` event dicts from a built dataset (fast streaming preview)."""
    out = []
    for r in events(name, kind=kind, data_dir=data_dir):
        out.append(r)
        if len(out) >= limit:
            break
    return out


def load_df(name, kind=None, limit=None, data_dir=None):
    """Load events of a built dataset into a pandas DataFrame (requires optional `pandas`)."""
    try:
        import pandas as pd
    except ImportError as exc:
        raise ImportError('load_df() requires pandas: pip install pandas') from exc
    if limit is not None:
        rows = sample_events(name, kind=kind, limit=limit, data_dir=data_dir)
    else:
        rows = list(events(name, kind=kind, data_dir=data_dir))
    return pd.DataFrame(rows)


def evidence_pack():
    """Load the machine-audited empirical findings digest (results/evidence_pack.json)."""
    p = os.path.join(R, 'results', 'evidence_pack.json')
    if not os.path.exists(p):
        raise FileNotFoundError('Missing results/evidence_pack.json — run: python3 -I scripts/benchmark/digest.py')
    with open(p, encoding='utf-8') as f:
        return json.load(f)


def export_parquet(name, out_path=None, data_dir=None):
    """Optional columnar Parquet export (requires optional `pyarrow`).

    Stores core columns natively plus kind-specific fields JSON-encoded in `payload` so arbitrary
    heterogeneous event kinds serialize cleanly into one flat columnar table.
    """
    try:
        import pyarrow as pa
        import pyarrow.parquet as pq
    except ImportError as exc:
        raise ImportError('Parquet export requires pyarrow: pip install "behavior-benchmarks[parquet]"') from exc

    core_cols = ('dataset', 'domain', 'unit', 't', 'seq', 'kind')
    cols = {c: [] for c in core_cols}
    cols['payload'] = []
    for r in events(name, data_dir=data_dir):
        for c in core_cols:
            cols[c].append(r[c])
        extra = {k: v for k, v in r.items() if k not in core_cols}
        cols['payload'].append(json.dumps(extra, ensure_ascii=False))
    table = pa.table({
        'dataset': pa.array(cols['dataset'], type=pa.string()),
        'domain': pa.array(cols['domain'], type=pa.string()),
        'unit': pa.array(cols['unit'], type=pa.string()),
        't': pa.array(cols['t'], type=pa.float64()),
        'seq': pa.array(cols['seq'], type=pa.int64()),
        'kind': pa.array(cols['kind'], type=pa.string()),
        'payload': pa.array(cols['payload'], type=pa.string()),
    })
    root = data_dir or D
    dest = out_path or os.path.join(root, name, 'events.parquet')
    pq.write_table(table, dest, compression='snappy')
    return dest
