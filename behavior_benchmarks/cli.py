"""Command-line interface (`bb`) for behavior-benchmarks (stdlib core)."""
import argparse, collections, json, os, sys
from . import load, schema

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _scripts_dir():
    s = os.path.join(R, 'scripts')
    if s not in sys.path:
        sys.path.insert(0, s)
    return s


def cmd_list(args):
    C = load.catalog(commercial_only=args.commercial_only)
    built = set(load.names(commercial_only=args.commercial_only))
    rows = []
    for name in sorted(C):
        if args.built_only and name not in built:
            continue
        c = C[name]
        rows.append((name, c.get('domain', '-'), c.get('units', '-'), c.get('commercial_ok', 'unknown'), 'built' if name in built else 'fetch'))
    if args.json:
        print(json.dumps([{'name': n, 'domain': d, 'units': u, 'commercial_ok': ok, 'status': st} for n, d, u, ok, st in rows], indent=2))
        return 0
    print(f'{"DATASET":<26} {"DOMAIN":<24} {"UNITS":>7} {"COMMERCIAL":<10} STATUS')
    for n, d, u, ok, st in rows:
        print(f'{n:<26} {str(d)[:23]:<24} {str(u):>7} {str(ok):<10} {st}')
    print(f'\nTotal: {len(rows)} datasets')
    return 0


def cmd_summary(args):
    print(json.dumps(load.summary(args.dataset), indent=2))
    return 0


def cmd_validate(args):
    _scripts_dir()
    import taxonomy
    target = args.target
    path = target if os.path.isfile(target) else os.path.join(R, 'data', target, 'events.jsonl')
    if not os.path.isfile(path):
        raise SystemExit(f'Not found: {target}')
    B, C, A = taxonomy.all_behaviors(), taxonomy.all_constructs(), set(taxonomy.ACTS)
    errs = collections.Counter()
    n = 0
    with open(path) as f:
        for line in f:
            if not line.strip():
                continue
            n += 1
            p = schema.check(json.loads(line), B, C, A, strict_taxonomy=args.strict)
            if p:
                errs[p] += 1
    if errs:
        print(f'INVALID ({sum(errs.values())} errors across {n:,} rows):')
        for k, v in errs.most_common(10):
            print(f'  {v:,}x {k}')
        return 1
    print(f'VALID: {n:,} rows pass Schema v{schema.SCHEMA_VERSION}' + (' (strict taxonomy)' if args.strict else ''))
    return 0


def cmd_fingerprint(args):
    _scripts_dir()
    import fingerprint as fp
    name, rows = fp.load_target(args.target)
    res = fp.analyze(rows, name=name, strict_taxonomy=args.strict)
    if args.json:
        print(json.dumps(res, indent=2))
    else:
        print(fp.format_report(res))
    return 0 if res.get('valid') else 1


def cmd_export_parquet(args):
    dest = load.export_parquet(args.dataset, out_path=args.out)
    print(dest)
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(prog='bb', description='behavior-benchmarks CLI (Schema v2)')
    sub = ap.add_subparsers(dest='cmd', required=True)

    p = sub.add_parser('list', help='List benchmark datasets with domain and commercial license status')
    p.add_argument('--commercial-only', action='store_true', help='Only show datasets with commercial_ok == True')
    p.add_argument('--built-only', action='store_true', help='Only show datasets built locally in data/')
    p.add_argument('--json', action='store_true', help='Output JSON')
    p.set_defaults(func=cmd_list)

    p = sub.add_parser('summary', help='Print unit/event/kind summary for a built dataset')
    p.add_argument('dataset')
    p.set_defaults(func=cmd_summary)

    p = sub.add_parser('validate', help='Validate a dataset or JSONL file against Schema v2')
    p.add_argument('target', help='Built dataset name or path to events.jsonl')
    p.add_argument('--strict', action='store_true', help='Require all behavior/construct names in built-in taxonomy')
    p.set_defaults(func=cmd_validate)

    p = sub.add_parser('fingerprint', help='Compute behavioral-physics fingerprint for any study')
    p.add_argument('target', help='Built dataset name or path to events.jsonl')
    p.add_argument('--json', action='store_true')
    p.add_argument('--strict', action='store_true')
    p.set_defaults(func=cmd_fingerprint)

    p = sub.add_parser('export-parquet', help='Export a built dataset to columnar Parquet (requires pyarrow)')
    p.add_argument('dataset')
    p.add_argument('--out', default=None, help='Destination .parquet path')
    p.set_defaults(func=cmd_export_parquet)

    args = ap.parse_args(argv)
    raise SystemExit(args.func(args))


if __name__ == '__main__':
    main()
