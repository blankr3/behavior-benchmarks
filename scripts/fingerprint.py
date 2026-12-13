"""Product telemetry diagnostics & benchmark placement for any Schema v2 study or app log (stdlib only).

Usage:
  python3 -I scripts/fingerprint.py lifesnaps                 # any built dataset in data/
  python3 -I scripts/fingerprint.py path/to/my_study.jsonl    # any external JSONL file
  python3 -I scripts/fingerprint.py my_study.jsonl --json     # machine-readable output
  python3 -I scripts/fingerprint.py my_study.jsonl --strict   # also require built-in taxonomy terms

Validates every row against Schema v2, computes day-to-day carryover, 3-miss churn risk,
dropout-free stayer stability, and between- vs. within-person goal predictability, then
places your cohort against the public benchmark pool with plain-English product takeaways.
"""
import argparse, collections, json, math, os, random, sys

H = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(H, '..')
for _p in (R, H, os.path.join(H, 'benchmark')):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import derive as dv, revision as rev, schema, taxonomy

r3 = lambda x: None if x is None or (isinstance(x, float) and math.isnan(x)) else round(float(x), 3)


def validate_rows(rows, strict_taxonomy=False):
    """Validate event rows against Schema v2 (11 kinds). Returns (errors, custom_terms)."""
    B, C, A = taxonomy.all_behaviors(), taxonomy.all_constructs(), set(taxonomy.ACTS)
    errs, custom = collections.Counter(), {'behaviors': set(), 'constructs': set()}
    for r in rows:
        p = schema.check(r, B, C, A, strict_taxonomy=False)
        if p:
            errs[p] += 1
            continue
        kd = r['kind']
        if kd in ('intention', 'behavior') and r.get('behavior') not in B:
            custom['behaviors'].add(r.get('behavior'))
            if strict_taxonomy:
                errs[f'behavior {r.get("behavior")} not in taxonomy'] += 1
        if kd == 'measure' and r.get('construct') not in C:
            custom['constructs'].add(r.get('construct'))
            if strict_taxonomy:
                errs[f'construct {r.get("construct")} not in taxonomy'] += 1
    return dict(errs), {k: sorted(v) for k, v in custom.items() if v}


def pct_rank(val, ref_vals):
    if val is None or not ref_vals:
        return None
    less = sum(x < val for x in ref_vals)
    eq = sum(x == val for x in ref_vals)
    return round(100.0 * (less + 0.5 * eq) / len(ref_vals), 1)


def reference_pool():
    """Load public benchmark reference distributions from results/revision.json."""
    ref = {'report_rho': [], 'between_auroc': [], 'within_auroc': []}
    r_path = os.path.join(R, 'results', 'revision.json')
    if os.path.exists(r_path):
        with open(r_path, encoding='utf-8') as f:
            RV = json.load(f)
        rv_rows = RV if isinstance(RV, list) else RV.get('rows', [])
        for row in rv_rows:
            an = row.get('analysis', '')
            who = row.get('who', '')
            if an == 'report rate, days 0-13 vs 14-27' and who == 'still active on day 28 or later':
                ref['report_rho'].append(row['est'])
            if an == 'past rate tells whether the next self-set intention is carried out (AUROC)' and 'across everyone' in who:
                ref['between_auroc'].append(row['est'])
            if an == 'past rate tells whether the next self-set intention is carried out (AUROC)' and 'within one person' in who:
                ref['within_auroc'].append(row['est'])
    return ref


def _carryover(seqs, n_boot=200, seed=42):
    """Estimate mean within-person day-to-day carryover P(1|1) - P(1|0) and between-person variance share."""
    def _one(sample):
        vals, all_x, by_p = [], [], []
        for s in sample:
            if len(s) < 6:
                continue
            all_x.extend(s)
            by_p.append(sum(s) / len(s))
            c11 = sum(1 for a, b in zip(s, s[1:]) if a == 1 and b == 1)
            c10 = sum(1 for a, b in zip(s, s[1:]) if a == 1 and b == 0)
            c01 = sum(1 for a, b in zip(s, s[1:]) if a == 0 and b == 1)
            c00 = sum(1 for a, b in zip(s, s[1:]) if a == 0 and b == 0)
            if c11 + c10 > 0 and c01 + c00 > 0:
                vals.append(c11 / (c11 + c10) - c01 / (c01 + c00))
        if len(vals) < 5 or not all_x:
            return None, None
        mean_c = sum(vals) / len(vals)
        p_all = sum(all_x) / len(all_x)
        tot_v = p_all * (1 - p_all)
        mp = sum(by_p) / len(by_p)
        bp_v = sum((x - mp) ** 2 for x in by_p) / max(1, len(by_p) - 1)
        share = min(1.0, bp_v / tot_v) if tot_v > 0 else 0.0
        return mean_c, share

    est, share = _one(seqs)
    if est is None:
        return None
    rng = random.Random(seed)
    boots = []
    for _ in range(n_boot):
        s = [seqs[rng.randrange(len(seqs))] for _ in range(len(seqs))]
        b_est, _ = _one(s)
        if b_est is not None:
            boots.append(b_est)
    boots.sort()
    ci = [r3(boots[int(0.025 * len(boots))]), r3(boots[int(0.975 * len(boots))])] if len(boots) >= 20 else None
    return {
        'people': len(seqs),
        'carryover': r3(est),
        'carryover_ci95': ci,
        'between_person_share': r3(share),
        'summary': 'low day-to-day carryover (engagement is driven by person-level habits/baseline, not streak momentum)'
                   if est < 0.25 else 'moderate-to-strong day-to-day carryover',
    }


def _three_miss_churn(seqs):
    """Share of people who never return after their first run of 3 consecutive misses (with >=7 future prompts)."""
    hit, gone = 0, 0
    for s in seqs:
        for i in range(len(s) - 9):
            if s[i] == 0 and s[i + 1] == 0 and s[i + 2] == 0:
                hit += 1
                if sum(s[i + 3:]) == 0:
                    gone += 1
                break
    if hit < 5:
        return None
    return {'people_with_3_misses': hit, 'never_returned': gone, 'churn_rate': r3(gone / hit)}


def analyze(rows, name='study', strict_taxonomy=False):
    """Compute Schema v2 validation + plain-English product diagnostics on an iterable of event dicts."""
    rows = list(rows)
    errors, custom = validate_rows(rows, strict_taxonomy=strict_taxonomy)
    if errors:
        return {'name': name, 'valid': False, 'errors': errors, 'custom_terms': custom}

    kinds = collections.Counter(r['kind'] for r in rows)
    units = {r['unit'] for r in rows}
    span = collections.defaultdict(lambda: [1e18, -1e18])
    for r in rows:
        if r['t'] is not None:
            s = span[r['unit']]
            s[0] = min(s[0], r['t'])
            s[1] = max(s[1], r['t'])
    days = sorted(b - a for a, b in span.values())
    out = {
        'name': name, 'valid': True, 'custom_terms': custom,
        'summary': {
            'units': len(units), 'events': len(rows), 'kinds': dict(kinds),
            'median_days_observed': round(days[len(days) // 2], 1) if days else None,
        },
        'carryover': None, 'three_miss_churn': None,
        'stability_stayers': None, 'self_set_intentions': None,
        'benchmarks': {}, 'product_takeaways': [],
    }

    asks_by_u = dv.by_unit(dv.asks(rows))
    P_seq = []
    for a in asks_by_u.values():
        a = sorted(((x['day'], x['answered']) for x in a), key=lambda q: q[0])
        t0 = a[0][0]
        P_seq.append([(d - t0, x) for d, x in a])
    full_seqs = [[int(x) for _, x in a] for a in P_seq]
    active_seqs = [s[:len(s) - s[::-1].index(1)] for s in full_seqs if 1 in s]

    if len(active_seqs) >= 10:
        out['carryover'] = _carryover(active_seqs)
    if len(full_seqs) >= 10:
        out['three_miss_churn'] = _three_miss_churn(full_seqs)

    # Dropout-free stability among stayers (active >= day 28)
    early, late = [], []
    for a in P_seq:
        last_yes = max((d for d, x in a if x), default=-1)
        if last_yes < 28:
            continue
        e = [x for d, x in a if 0 <= d < 14]
        l = [x for d, x in a if 14 <= d < 28]
        if len(e) >= 3 and len(l) >= 3:
            early.append(sum(e) / len(e))
            late.append(sum(l) / len(l))
    if len(early) >= 15:
        est = rev.spearman(early, late)
        ci = rev.boot(list(zip(early, late)), lambda p: rev.spearman([a for a, _ in p], [b for _, b in p]))
        out['stability_stayers'] = {'people': len(early), 'rho': r3(est), 'rho_ci': [r3(ci[0]), r3(ci[1])] if ci else None}

    # Self-set daily/weekly intention follow-through (between-person vs within-person)
    en = [e for e in dv.enactments(rows) if e['intention_class'] == 'self_goal']
    if len(en) >= 50:
        by_u = dv.by_unit(en)
        across, within = [], []
        for u, es in by_u.items():
            es.sort(key=lambda e: (e['t'], e.get('t_exact', e['t'])))
            u_pairs = []
            for i, e in enumerate(es):
                past = [p['enacted'] for p in es[:i] if p['t'] < e['t']]
                if len(past) >= 2:
                    s = sum(past) / len(past)
                    across.append((u, s, int(e['enacted'])))
                    u_pairs.append((s, int(e['enacted'])))
            if len(u_pairs) >= 4 and len({y for _, y in u_pairs}) == 2:
                within.append(rev.auroc([s for s, _ in u_pairs], [y for _, y in u_pairs]))
        b_est = rev.auroc([s for _, s, _ in across], [y for _, _, y in across]) if across else None
        b_ci = rev.boot_groups(across, lambda g: rev.auroc([s for _, s, _ in g], [y for _, _, y in g])) if across else None
        w_est = (sum(within) / len(within)) if len(within) >= 10 else None
        out['self_set_intentions'] = {
            'events': len(en), 'people': len(by_u),
            'between_person_auroc': r3(b_est), 'between_ci': [r3(b_ci[0]), r3(b_ci[1])] if b_ci else None,
            'within_person_auroc': r3(w_est),
        }

    ref = reference_pool()
    out['benchmarks'] = {
        'n_stability_studies': len(ref['report_rho']),
        'n_goal_studies': len(ref['between_auroc']),
        'stability_rho_percentile': pct_rank(out['stability_stayers']['rho'], ref['report_rho']) if out['stability_stayers'] else None,
        'between_auroc_percentile': pct_rank(out['self_set_intentions']['between_person_auroc'], ref['between_auroc']) if out['self_set_intentions'] else None,
    }

    # Plain-English product takeaways
    tips = []
    if out['carryover'] and out['carryover']['carryover'] is not None:
        if out['carryover']['carryover'] < 0.25:
            tips.append('Low day-to-day carryover (< 0.25): rigid solo streaks will not lock users in; focus on enjoyment, routine cues, and comeback mechanics.')
        else:
            tips.append('Meaningful day-to-day carryover (>= 0.25): momentum features and streak recovery can amplify retention.')
    if out['three_miss_churn'] and out['three_miss_churn']['churn_rate'] >= 0.30:
        tips.append(f"High 3-miss churn ({out['three_miss_churn']['churn_rate']*100:.0f}% never return): intervene after miss 1-2 with a comeback bonus or supportive check-in.")
    if out['stability_stayers'] and out['stability_stayers']['rho'] is not None and out['stability_stayers']['rho'] >= 0.45:
        tips.append('Strong early-to-late stability among stayers: week-1 engagement already identifies who needs higher-touch onboarding.')
    out['product_takeaways'] = tips
    return out


def format_report(res):
    if not res.get('valid'):
        lines = [f"INVALID ({res['name']}):"]
        for k, v in sorted(res.get('errors', {}).items(), key=lambda kv: -kv[1])[:10]:
            lines.append(f'  {v}x {k}')
        return '\n'.join(lines)
    s = res['summary']
    L = [
        f"=== Behavioral Product Diagnostics: {res['name']} ===",
        f"Schema v2: OK ({s['units']:,} units, {s['events']:,} events, median span {s['median_days_observed']} days; kinds={s['kinds']})",
    ]
    if res.get('custom_terms'):
        L.append(f"Custom taxonomy terms (allowed in open mode): {res['custom_terms']}")
    if res['carryover']:
        c = res['carryover']
        L.append(f"Day-to-day carryover (n={c['people']}): {c['carryover']:+.3f} (CI {c['carryover_ci95']}), between-person variance share={c['between_person_share']*100:.0f}%")
        L.append(f"  -> {c['summary']}")
    if res['three_miss_churn']:
        m = res['three_miss_churn']
        L.append(f"3-miss churn cliff: {m['never_returned']}/{m['people_with_3_misses']} ({m['churn_rate']*100:.0f}%) never returned after 3 straight misses")
    if res['stability_stayers']:
        st = res['stability_stayers']
        pct = res['benchmarks'].get('stability_rho_percentile')
        L.append(f"Stayer stability (>= day 28, n={st['people']}): rho={st['rho']} {st['rho_ci']}" + (f" ({pct}th pct of {res['benchmarks']['n_stability_studies']} studies)" if pct is not None else ''))
    if res['self_set_intentions']:
        si = res['self_set_intentions']
        L.append(f"Self-set goals ({si['events']:,} events, n={si['people']}): who-follows-through AUROC={si['between_person_auroc']} {si['between_ci']}; within-person AUROC={si['within_person_auroc']}")
    if res['product_takeaways']:
        L.append('Product takeaways:')
        for t in res['product_takeaways']:
            L.append(f'  - {t}')
    return '\n'.join(L)


def load_target(target):
    path = target if os.path.isfile(target) else os.path.join(R, 'data', target, 'events.jsonl')
    if not os.path.isfile(path):
        raise SystemExit(f'Not found: {target} (pass a built dataset name in data/ or a path to an events.jsonl file)')
    name = os.path.basename(os.path.dirname(os.path.abspath(path))) if os.path.isfile(target) else target
    with open(path, encoding='utf-8') as f:
        rows = [json.loads(line) for line in f if line.strip()]
    return name, rows


def main():
    ap = argparse.ArgumentParser(description='Validate & diagnose any Schema v2 study or product log against the public benchmark pool.')
    ap.add_argument('target', help='Built dataset name (e.g. lifesnaps) or path to an events.jsonl file')
    ap.add_argument('--json', action='store_true', help='Print machine-readable JSON')
    ap.add_argument('--strict', action='store_true', help='Require all behaviors/constructs to be in built-in taxonomy')
    args = ap.parse_args()
    name, rows = load_target(args.target)
    res = analyze(rows, name=name, strict_taxonomy=args.strict)
    print(json.dumps(res, indent=2) if args.json else format_report(res))
    sys.exit(0 if res.get('valid') else 1)


if __name__ == '__main__':
    main()
