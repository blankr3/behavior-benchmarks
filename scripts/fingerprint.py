"""Plug-in behavioral-physics fingerprint for any study in the 8-kind event schema (stdlib only).

Usage:
  python3 -I scripts/fingerprint.py lifesnaps                 # any built dataset in data/
  python3 -I scripts/fingerprint.py path/to/my_study.jsonl    # any external JSONL file
  python3 -I scripts/fingerprint.py my_study.jsonl --json     # machine-readable output
  python3 -I scripts/fingerprint.py my_study.jsonl --strict   # also require built-in taxonomy terms

Validates every row against schema.py, computes dropout-free stability, self-set intention
enactment (between-person vs within-person), spin-chain parameters (J, lambda, xi, field share),
and absorbing-state survival (Weibull k), then places the study against the public reference pool.
"""
import argparse, collections, json, math, os, sys
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
R = os.path.join(H, '..')
import derive as dv, physics as ph, revision as rev, schema, taxonomy

r3 = lambda x: None if x is None or (isinstance(x, float) and math.isnan(x)) else round(float(x), 3)

def validate_rows(rows, strict_taxonomy=False):
    """Validate event rows against the 8-kind schema. Returns (errors, custom_terms)."""
    B, C, A = taxonomy.all_behaviors(), taxonomy.all_constructs(), set(taxonomy.ACTS)
    errs, custom = collections.Counter(), {'behaviors': set(), 'constructs': set()}
    for r in rows:
        if not schema.CORE <= set(r):
            errs[f'missing core {sorted(schema.CORE - set(r))}'] += 1; continue
        kd = r['kind']
        if kd not in schema.REQUIRED:
            errs[f'unknown kind {kd}'] += 1; continue
        miss = schema.REQUIRED[kd] - set(r)
        if miss: errs[f'{kd} missing {sorted(miss)}'] += 1
        if not str(r['unit']).startswith(str(r['dataset']) + ':'):
            errs['unit must start with dataset:'] += 1
        if kd == 'report' and not isinstance(r['answered'], bool):
            errs['report.answered must be bool'] += 1
        if kd == 'turn' and r['act'] is not None and r['act'] not in A:
            errs[f'unknown turn.act {r["act"]}'] += 1
        if kd in ('intention', 'behavior') and r.get('behavior') not in B:
            custom['behaviors'].add(r.get('behavior'))
            if strict_taxonomy: errs[f'behavior {r.get("behavior")} not in taxonomy'] += 1
        if kd == 'measure' and r.get('construct') not in C:
            custom['constructs'].add(r.get('construct'))
            if strict_taxonomy: errs[f'construct {r.get("construct")} not in taxonomy'] += 1
    return dict(errs), {k: sorted(v) for k, v in custom.items() if v}

def pct_rank(val, ref_vals):
    """Empirical percentile rank of val within ref_vals (0..100)."""
    if val is None or not ref_vals: return None
    less = sum(x < val for x in ref_vals)
    eq = sum(x == val for x in ref_vals)
    return round(100.0 * (less + 0.5 * eq) / len(ref_vals), 1)

def reference_pool():
    """Load public benchmark reference distributions from exploratory/physics.json and results/revision.json."""
    ref = {'lam': [], 'between_share': [], 'weibull_k': [], 'report_rho': [], 'between_auroc': []}
    p_path = os.path.join(R, 'exploratory', 'physics.json')
    if os.path.exists(p_path):
        P = json.load(open(p_path))
        for v in P.values():
            if 'A' in v:
                ref['lam'].append(v['A']['lam'])
                ref['between_share'].append(v['A']['between_share'])
            if 'C' in v and v['C'].get('k') is not None:
                ref['weibull_k'].append(v['C']['k'])
    r_path = os.path.join(R, 'results', 'revision.json')
    if os.path.exists(r_path):
        RV = json.load(open(r_path))
        rv_rows = RV if isinstance(RV, list) else RV.get('rows', [])
        for row in rv_rows:
            if row.get('analysis') == 'report rate, days 0-13 vs 14-27' and row.get('who') == 'still active on day 28 or later':
                ref['report_rho'].append(row['est'])
            if row.get('analysis') == 'past rate tells whether the next self-set intention is carried out (AUROC)' and 'across everyone' in row.get('who', ''):
                ref['between_auroc'].append(row['est'])
    return ref

def analyze(rows, name='study', strict_taxonomy=False):
    """Compute schema validation + behavioral-physics fingerprint on an iterable of event dicts."""
    rows = list(rows)
    errors, custom = validate_rows(rows, strict_taxonomy=strict_taxonomy)
    if errors:
        return {'name': name, 'valid': False, 'errors': errors, 'custom_terms': custom}

    kinds = collections.Counter(r['kind'] for r in rows)
    units = {r['unit'] for r in rows}
    span = collections.defaultdict(lambda: [1e18, -1e18])
    for r in rows:
        if r['t'] is not None:
            s = span[r['unit']]; s[0] = min(s[0], r['t']); s[1] = max(s[1], r['t'])
    days = sorted(b - a for a, b in span.values())
    out = {
        'name': name, 'valid': True, 'custom_terms': custom,
        'summary': {'units': len(units), 'events': len(rows), 'kinds': dict(kinds),
                    'median_days_observed': round(days[len(days) // 2], 1) if days else None},
        'spin_chain': None, 'survival': None, 'stability_stayers': None, 'self_set_intentions': None, 'benchmarks': {},
    }

    # 1. Spin-chain parameters on active answer sequences (up to each person's last answer)
    asks_by_u = dv.by_unit(dv.asks(rows))
    P_seq = []
    for a in asks_by_u.values():
        a = sorted(((x['day'], x['answered']) for x in a), key=lambda q: q[0])
        t0 = a[0][0]
        P_seq.append([(d - t0, x) for d, x in a])
    S_act = [[int(x) for _, x in a] for a in P_seq]
    S_act = [s[:len(s) - s[::-1].index(1)] for s in S_act if 1 in s]
    C = ph.chains(S_act)
    if len(C) >= 15:
        lam = ph.med([c['lam'] for c in C])
        tot_n = sum(len(c['s']) for c in C)
        p_all = sum(sum(c['s']) for c in C) / max(1, tot_n)
        between = 1.0 - sum(c['rate'] * (1 - c['rate']) * len(c['s']) for c in C) / max(1e-9, p_all * (1 - p_all) * tot_n)
        xi = -1.0 / math.log(lam) if lam and 0 < lam < 1 else None
        regime = 'disordered paramagnet (xi < 1 ask)' if lam is not None and lam < 0.25 else ('streak-locking (xi > 2 asks)' if lam is not None and lam >= 0.6 else 'intermediate coupling')
        out['spin_chain'] = {
            'people': len(C), 'J': r3(ph.med([c['J'] for c in C])),
            'J_ci95': ph.boot(C, lambda cs: ph.med([c['J'] for c in cs])),
            'lam': r3(lam), 'xi_asks': r3(xi), 'between_share': r3(between), 'regime': regime,
        }

    # 2. Absorbing-state survival (Weibull k)
    T = ph.absorb(P_seq)
    if len(T) >= 30 and sum(e for _, e, _ in T) >= 20:
        k = ph.weibull([(t, e) for t, e, _ in T])
        out['survival'] = {'people': len(T), 'gone_silent': sum(e for _, e, _ in T), 'weibull_k': r3(k),
                           'k_ci95': ph.boot(T, lambda ts: ph.weibull([(t, e) for t, e, _ in ts]))}

    # 3. Dropout-free stability & self-set intention enactment ("who" vs "which day")
    P_rev = rev.people(rows)
    for row in rev.stability(P_rev, name):
        if row['analysis'] == 'report rate, days 0-13 vs 14-27' and row['who'] == 'still active on day 28 or later':
            out['stability_stayers'] = {'people': row['people'], 'rho': row['est'], 'ci95': row['ci95']}
    intent_res = {}
    for row in rev.intentions(P_rev, name):
        key = 'between_people_auroc' if 'across everyone' in row['who'] else 'within_person_auroc'
        intent_res[key] = {'people': row['people'], 'auroc': row['est'], 'ci95': row['ci95']}
    if intent_res: out['self_set_intentions'] = intent_res

    # 4. Placement against the public benchmark pool
    ref = reference_pool()
    if out['spin_chain']:
        out['benchmarks']['lam_percentile'] = pct_rank(out['spin_chain']['lam'], ref['lam'])
        out['benchmarks']['between_share_percentile'] = pct_rank(out['spin_chain']['between_share'], ref['between_share'])
        out['benchmarks']['n_physics_studies'] = len(ref['lam'])
    if out['stability_stayers']:
        out['benchmarks']['stability_percentile'] = pct_rank(out['stability_stayers']['rho'], ref['report_rho'])
        out['benchmarks']['n_stability_studies'] = len(ref['report_rho'])
    return out

def load_target(target):
    if os.path.isfile(target):
        name = os.path.splitext(os.path.basename(target))[0]
        return name, [json.loads(l) for l in open(target) if l.strip()]
    p = os.path.join(R, 'data', target, 'events.jsonl')
    if os.path.isfile(p):
        return target, [json.loads(l) for l in open(p) if l.strip()]
    raise SystemExit(f'Not found: {target} (pass a built dataset name in data/ or a path to an events.jsonl file)')

def format_report(res):
    if not res['valid']:
        return f"INVALID SCHEMA ({res['name']}): {res['errors']}"
    s = res['summary']
    L = [f"=== Behavioral Physics Fingerprint: {res['name']} ===",
         f"Schema: OK ({s['units']:,} units, {s['events']:,} events, median span {s['median_days_observed']} days; kinds={s['kinds']})"]
    if res['custom_terms']:
        L.append(f"Note: custom taxonomy terms accepted: {res['custom_terms']}")
    if res['spin_chain']:
        sc = res['spin_chain']; b = res['benchmarks']
        L.append(f"Spin chain (n={sc['people']}): J={sc['J']} {sc['J_ci95']}, lambda={sc['lam']}, xi={sc['xi_asks']} asks, between-person field={round(100 * sc['between_share'])}%")
        L.append(f"  Regime: {sc['regime']}")
        if b.get('n_physics_studies'):
            L.append(f"  Benchmark rank (n={b['n_physics_studies']} public studies): lambda at {b['lam_percentile']}th pct; field variance at {b['between_share_percentile']}th pct")
    else:
        L.append("Spin chain: not enough active ask sequences (need 15+ people with 30+ asks, >=3 answers & >=3 misses)")
    if res['stability_stayers']:
        st = res['stability_stayers']; b = res['benchmarks']
        L.append(f"Dropout-free stability (stayers >= day 28, n={st['people']}): rho={st['rho']} {st['ci95']} ({b.get('stability_percentile')}th pct of {b.get('n_stability_studies')} studies)")
    if res['self_set_intentions']:
        si = res['self_set_intentions']
        if 'between_people_auroc' in si:
            x = si['between_people_auroc']; L.append(f"Self-set intentions (between-person 'who', n={x['people']}): AUROC={x['auroc']} {x['ci95']}")
        if 'within_person_auroc' in si:
            x = si['within_person_auroc']; L.append(f"Self-set intentions (within-person 'which day', n={x['people']}): AUROC={x['auroc']} {x['ci95']}")
    if res['survival']:
        sv = res['survival']
        L.append(f"Absorbing-state survival (n={sv['people']}, {sv['gone_silent']} silent 14+d): Weibull k={sv['weibull_k']} {sv['k_ci95']}")
    return '\n'.join(L)

if __name__ == '__main__':
    ap = argparse.ArgumentParser(description='Validate and fingerprint any behavioral dataset in the 8-kind schema.')
    ap.add_argument('target', help='Built dataset name (e.g. lifesnaps) or path to an events.jsonl file')
    ap.add_argument('--json', action='store_true', help='Print JSON output')
    ap.add_argument('--strict', action='store_true', help='Require all behavior/construct names to exist in taxonomy.py')
    args = ap.parse_args()
    name, rows = load_target(args.target)
    res = analyze(rows, name=name, strict_taxonomy=args.strict)
    print(json.dumps(res, indent=1) if args.json else format_report(res))
    if not res['valid']: sys.exit(1)
