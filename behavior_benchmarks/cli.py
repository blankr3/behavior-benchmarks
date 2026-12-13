"""Command-line interface (`bb`) for behavior-benchmarks (stdlib core)."""
import argparse, collections, json, os, sys
from . import eval_coach, load, research, scaffold, schema, simulator

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _add_scripts():
    s = os.path.join(R, 'scripts')
    for p in (R, s, os.path.join(s, 'benchmark'), os.path.join(s, 'exploratory')):
        if p not in sys.path:
            sys.path.insert(0, p)


def cmd_list(args):
    C = load.catalog(commercial_only=args.commercial_only)
    built = set(load.names(commercial_only=args.commercial_only))
    rows = []
    for name in sorted(C):
        if args.built_only and name not in built:
            continue
        c = C[name]
        if args.domain and args.domain.lower() not in str(c.get('domain', '')).lower():
            continue
        if args.kind and args.kind not in (c.get('kinds') or {}):
            continue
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


def cmd_findings(args):
    pack = load.evidence_pack()
    items = pack['findings']
    if args.compartment:
        items = [f for f in items if f['compartment'] == args.compartment]
    if args.confidence:
        items = [f for f in items if f['confidence'] == args.confidence]
    if args.json:
        print(json.dumps({'sha256': pack['content_sha256'], 'findings': items}, indent=2, ensure_ascii=False))
        return 0
    print(f'Audited Empirical Findings (sha256={pack["content_sha256"]}, showing {len(items)}/{len(pack["findings"])}):\n')
    for f in items:
        print(f'[{f["confidence"].upper():<12} | {f["compartment"]:<11}] {f["id"]}: {f["number"]}')
        print(f'  {f["claim"]}')
        print(f'  Does NOT say: {f["caveat"]}\n')
    return 0


def cmd_validate(args):
    _add_scripts()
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
    _add_scripts()
    import fingerprint as fp
    name, rows = fp.load_target(args.target)
    res = fp.analyze(rows, name=name, strict_taxonomy=args.strict)
    if args.json:
        print(json.dumps(res, indent=2))
    else:
        print(fp.format_report(res))
    return 0 if res.get('valid') else 1


def cmd_new_adapter(args):
    path = scaffold.scaffold_adapter(
        args.name, domain=args.domain, title=args.title, url=args.url,
        license=args.license, overwrite=args.force,
    )
    print(f'Created Schema v2 adapter scaffold: {path}')
    return 0


def cmd_export_parquet(args):
    dest = load.export_parquet(args.dataset, out_path=args.out)
    print(dest)
    return 0


def cmd_fetch(args):
    import subprocess
    if not args.all and not args.datasets:
        raise SystemExit('Specify one or more dataset names or --all (see `bb list`).')
    cmd = [sys.executable, '-I', os.path.join(R, 'scripts', 'build.py')]
    if args.no_fetch:
        cmd.append('--no-fetch')
    cmd.extend(['--all'] if args.all else args.datasets)
    return subprocess.run(cmd, cwd=R).returncode


def cmd_refresh(args):
    import subprocess
    cmd = [sys.executable, '-I', os.path.join(R, 'scripts', 'refresh.py')]
    if args.png:
        cmd.append('--png')
    if args.check:
        cmd.append('--check')
    return subprocess.run(cmd, cwd=R).returncode


def cmd_evidence(args):
    res = research.get_design_evidence(args.query)
    if args.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0
    print(f"Design Evidence for {args.query!r} (coverage: {res['coverage'].upper()})\n")
    for h in res['head_to_head_verdicts']:
        print(f"[HEAD-TO-HEAD · Grade {h['confidence']}] {h['question']}")
        print(f"  {h['verdict']}\n")
    for m in res['curated_mechanisms']:
        print(f"[Grade {m['grade']}] {m['name']} ({m['id']})")
        print(f"  {m['headline']}")
        print(f"  Effect: {m['effect_summary']}")
        print(f"  Backfires: {m['when_it_backfires']}\n")
    if res.get('recommended_next_step'):
        print('Next step:', res['recommended_next_step'])
    return 0


def cmd_compare(args):
    res = research.compare_mechanisms(args.mechanisms)
    if args.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0
    for h in res['head_to_head_verdicts']:
        print(f"VERDICT ({h['id']} · Grade {h['confidence']}):\n  {h['verdict']}\n")
    for m in res['comparison']:
        print(f"=== {m['name']} [Grade {m['grade']}] ===")
        print(f"  Effect:      {m['effect_summary']}")
        print(f"  Durability:  {m['durability_after_removal']}")
        print(f"  Helps:       {m['who_it_helps']}")
        print(f"  Hurts:       {m['who_it_hurts']}")
        print(f"  Pattern:     {m['product_pattern']}\n")
    return 0


def cmd_simulate(args):
    if args.preset == 'social':
        scenarios = [
            {'name': 'Solo baseline', 'topology': 'solo', 'policies': []},
            {'name': 'Passive social feed', 'topology': 'passive_social_feed', 'policies': []},
            {'name': 'Global leaderboard', 'topology': 'global_leaderboard', 'policies': []},
            {'name': 'Matched 5-person pod', 'topology': 'competitive_pod', 'policies': []},
            {'name': '1:1 Buddy + Comeback', 'topology': 'buddy_pair', 'policies': ['comeback_bonus', 'reflective_coach']},
            {'name': 'Pod + Comeback + Learning', 'topology': 'competitive_pod', 'policies': ['comeback_bonus', 'strategy_learning', 'reflective_coach']},
        ]
        res = simulator.compare_policies(scenarios, n_users=args.users, days=args.days, seed=args.seed)
        if args.json:
            print(json.dumps(res, indent=2))
            return 0
        print(f"Simulated {args.users} heterogeneous users x {args.days} days (common random numbers):\n")
        print(f'{"SCENARIO":<28} {"COMPL":>6} {"RET":>7} {"BOT33":>7} {"TOP33":>7} {"AUTO":>6} {"SKILL":>6}')
        for r in res['summary_ranking']:
            print(f'{r["name"]:<28} {r["mean_completions"]:>6.1f} {r["final_retention"]*100:>6.1f}% {r["bottom_third_retention"]*100:>6.1f}% {r["top_third_retention"]*100:>6.1f}% {r["mean_automaticity"]:>6.2f} {r["mean_learned_skill"]:>6.2f}')
        print(f"\nNote: {res['caveat']}")
        return 0
    res = simulator.simulate_cohort(topology=args.topology, policies=args.policy or [], n_users=args.users, days=args.days, sensitivity=args.sensitivity, seed=args.seed)
    print(json.dumps(res, indent=2))
    return 0


def cmd_eval_coach(args):
    if args.list_scenarios:
        sc = eval_coach.get_scenarios()
        if args.json:
            print(json.dumps(sc, indent=2))
            return 0
        for s in sc['scenarios']:
            print(f"{s['id']:<30} [{s['category']}] {s['user_message']}")
        return 0
    if not args.transcript:
        raise SystemExit('Pass a transcript file path, raw text, or --list-scenarios')
    raw = open(args.transcript, encoding='utf-8').read() if os.path.isfile(args.transcript) else args.transcript
    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError:
        parsed = raw
    res = eval_coach.evaluate_transcript(parsed, scenario_id=args.scenario)
    if args.json:
        print(json.dumps(res, indent=2))
        return 0
    print(f"AI Coach Behavioral Scorecard: {res['overall_score']}/100 (Grade {res['grade']})")
    print(f"  Turns evaluated: {res['helper_turns_evaluated']}")
    print(f"  Unsolicited advice rate:     {res['metrics']['unsolicited_advice_rate']*100:.0f}%  (AnnoMI high-quality target <= 15%, weak = 33%)")
    print(f"  Listening & open questions:  {res['metrics']['listening_or_open_question_rate']*100:.0f}%  (AnnoMI high-quality benchmark = 57%)")
    print(f"  Subscores: {res['subscores']}")
    if res['flags']:
        print('  Flags:')
        for fl in res['flags']:
            print(f"    [{fl['severity'].upper()}] turn {fl['turn']}: {fl['issue']} — {fl['snippet']}")
    return 0


def cmd_mcp(args):
    from . import mcp_install, mcp_server
    action = getattr(args, 'mcp_action', None) or 'serve'
    if action == 'serve':
        if getattr(args, 'http', False):
            return mcp_server.serve_http(host=args.host, port=args.port)
        return mcp_server.main()
    if action == 'stats':
        st = mcp_server.summarize_usage_log(log_path=args.log)
        if args.json:
            print(json.dumps(st, indent=2, ensure_ascii=False))
            return 0
        print(f"MCP Usage Dashboard ({st['log_path']}):")
        print(f"  Total calls: {st['total_calls']} | Errors: {st['error_count']} | Avg latency: {st['avg_duration_ms']} ms")
        if st['by_tool']:
            print('  By tool:')
            for t, c in list(st['by_tool'].items())[:10]:
                print(f'    {t:<28} {c}')
        if st['coverage_counts']:
            print(f"  Design evidence coverage: {st['coverage_counts']}")
        rf = st['research_funnel']
        print(f"  Research flywheel: {rf['literature_searches']} live searches -> {rf['recorded']} saved, {rf['declined']} declined, {rf['deferred']} deferred")
        if st['top_gaps']:
            print('  Top coverage gaps:')
            for g in st['top_gaps'][:8]:
                print(f'    - {g["query"]} ({g["count"]}x)')
        if rf['decline_reasons']:
            print('  Recent declines:')
            for d in rf['decline_reasons'][-5:]:
                print(f'    - {d["query"]}: {d.get("reason") or "(no reason)"}')
        return 0
    if action == 'status':
        rows = mcp_install.status()
        if args.json:
            print(json.dumps(rows, indent=2))
            return 0
        for r in rows:
            st = 'INSTALLED' if r['installed'] else ('detected' if r['detected'] else 'not found')
            print(f'{r["client"]:<16} {st:<10} {r["path"]}')
        return 0
    if action == 'install':
        res = mcp_install.install(client=args.client, dry_run=args.dry_run)
        if not res:
            print('No supported MCP client directories detected. Specify --client antigravity|claude-desktop|cursor|windsurf.')
            return 1
        for r in res:
            prefix = '[dry-run] ' if r['dry_run'] else ''
            print(f'{prefix}{r["client"]}: {r["action"]} -> {r["path"]}')
        if not args.dry_run:
            print('Reload your MCP client (or start a new chat) to use the 20 behavior-benchmarks tools.')
        return 0
    if action == 'uninstall':
        res = mcp_install.uninstall(client=args.client, dry_run=args.dry_run)
        for r in res:
            prefix = '[dry-run] ' if r['dry_run'] else ''
            print(f'{prefix}{r["client"]}: {r["action"]} ({r["path"]})')
        return 0
    return 1


def main(argv=None):
    ap = argparse.ArgumentParser(prog='bb', description='behavior-benchmarks CLI (Schema v2)')
    sub = ap.add_subparsers(dest='cmd', required=True)

    p = sub.add_parser('list', help='List benchmark datasets with domain and commercial license status')
    p.add_argument('--commercial-only', action='store_true', help='Only show datasets with commercial_ok == True')
    p.add_argument('--built-only', action='store_true', help='Only show datasets built locally in data/')
    p.add_argument('--domain', default=None, help='Filter by domain substring (e.g. workplace, physical)')
    p.add_argument('--kind', default=None, help='Filter to datasets containing a specific event kind (e.g. edge, intention)')
    p.add_argument('--json', action='store_true', help='Output JSON')
    p.set_defaults(func=cmd_list)

    p = sub.add_parser('summary', help='Print unit/event/kind summary for a built dataset')
    p.add_argument('dataset')
    p.set_defaults(func=cmd_summary)

    p = sub.add_parser('findings', help='Query the machine-audited empirical findings (results/evidence_pack.json)')
    p.add_argument('--compartment', choices=('benchmark', 'exploratory'), default=None)
    p.add_argument('--confidence', choices=('high', 'moderate', 'exploratory', 'inconclusive'), default=None)
    p.add_argument('--json', action='store_true')
    p.set_defaults(func=cmd_findings)

    p = sub.add_parser('validate', help='Validate a dataset or JSONL file against Schema v2')
    p.add_argument('target', help='Built dataset name or path to events.jsonl')
    p.add_argument('--strict', action='store_true', help='Require all behavior/construct names in built-in taxonomy')
    p.set_defaults(func=cmd_validate)

    p = sub.add_parser('evidence', help='Query curated RCT/meta-analysis mechanisms + 53-study repo evidence')
    p.add_argument('query', help='Design question or mechanism keywords (e.g. "leaderboard vs social feed")')
    p.add_argument('--json', action='store_true')
    p.set_defaults(func=cmd_evidence)

    p = sub.add_parser('compare', help='Compare 2+ behavioral product mechanisms head-to-head')
    p.add_argument('mechanisms', nargs='+', help='Mechanism IDs or aliases (e.g. leaderboard "social feed" buddy)')
    p.add_argument('--json', action='store_true')
    p.set_defaults(func=cmd_compare)

    p = sub.add_parser('simulate', help='Simulate cohort retention, automaticity & group learning across social topologies')
    p.add_argument('--preset', choices=('social',), default=None, help='Run head-to-head social & group-learning benchmark preset')
    p.add_argument('--topology', choices=simulator.TOPOLOGIES, default='competitive_pod')
    p.add_argument('--policy', action='append', choices=simulator.POLICIES, help='Stackable policy (repeatable)')
    p.add_argument('--users', type=int, default=180)
    p.add_argument('--days', type=int, default=60)
    p.add_argument('--sensitivity', choices=('conservative', 'base', 'optimistic'), default='base')
    p.add_argument('--seed', type=int, default=42)
    p.add_argument('--json', action='store_true')
    p.set_defaults(func=cmd_simulate)

    p = sub.add_parser('eval-coach', help='Score an AI coach transcript against AnnoMI-calibrated behavioral guardrails')
    p.add_argument('transcript', nargs='?', help='Path to transcript (.txt/.json) or inline coach reply text')
    p.add_argument('--scenario', default=None, help='Optional scenario ID from --list-scenarios')
    p.add_argument('--list-scenarios', action='store_true', help='List all 12 hard behavioral test scenarios')
    p.add_argument('--json', action='store_true')
    p.set_defaults(func=cmd_eval_coach)

    p = sub.add_parser('fingerprint', help='Validate & run product diagnostics on any Schema v2 study or app log')
    p.add_argument('target', help='Built dataset name or path to events.jsonl')
    p.add_argument('--json', action='store_true')
    p.add_argument('--strict', action='store_true')
    p.set_defaults(func=cmd_fingerprint)

    p = sub.add_parser('new-adapter', help='Scaffold a new Schema v2 dataset adapter in scripts/adapters/')
    p.add_argument('name', help='Lowercase snake_case dataset name (e.g. remote_work_diary)')
    p.add_argument('--domain', default='workplace')
    p.add_argument('--title', default=None)
    p.add_argument('--url', default='https://doi.org/TODO')
    p.add_argument('--license', default='CC-BY-4.0')
    p.add_argument('--force', action='store_true', help='Overwrite if file exists')
    p.set_defaults(func=cmd_new_adapter)

    p = sub.add_parser('export-parquet', help='Export a built dataset to columnar Parquet (requires pyarrow)')
    p.add_argument('dataset')
    p.add_argument('--out', default=None, help='Destination .parquet path')
    p.set_defaults(func=cmd_export_parquet)

    p = sub.add_parser('fetch', help='Download & build one or more datasets from upstream into data/<name>/events.jsonl')
    p.add_argument('datasets', nargs='*', help='Dataset name(s) from `bb list` (omit when using --all)')
    p.add_argument('--all', action='store_true', help='Fetch and build all 51 public datasets')
    p.add_argument('--no-fetch', action='store_true', help='Rebuild from existing files in raw/ without downloading')
    p.set_defaults(func=cmd_fetch)

    p = sub.add_parser('refresh', help='Regenerate audited findings (evidence_pack, FINDINGS.md, HTML) and all visuals')
    p.add_argument('--png', action='store_true', help='Also re-render 2x PNGs (requires playwright)')
    p.add_argument('--check', action='store_true', help='Fail if any generated output has drifted')
    p.set_defaults(func=cmd_refresh)

    p = sub.add_parser('mcp', help='Run, monitor, or auto-install the zero-dependency MCP server for AI agents')
    mcp_sub = p.add_subparsers(dest='mcp_action')
    msrv = mcp_sub.add_parser('serve', help='Run the MCP server over stdio (default) or Streamable HTTP (--http)')
    msrv.add_argument('--http', action='store_true', help='Serve Streamable HTTP (POST /mcp, GET /health) instead of stdio')
    msrv.add_argument('--host', default='127.0.0.1', help='Bind host for --http (default 127.0.0.1)')
    msrv.add_argument('--port', type=int, default=8765, help='Bind port for --http (default 8765)')
    mst = mcp_sub.add_parser('stats', help='Show local MCP usage stats, coverage gaps, and saved-vs-declined funnel')
    mst.add_argument('--log', default=None, help='Optional custom JSONL log path')
    mst.add_argument('--json', action='store_true')
    mi = mcp_sub.add_parser('install', help='Auto-configure the MCP server in Antigravity, Claude Code, Claude Desktop, Cursor, or Windsurf')
    mi.add_argument('--client', default='auto', choices=('auto', 'all', 'antigravity', 'claude-code', 'claude-desktop', 'cursor', 'windsurf'),
                    help='Target MCP client (default: auto-detect installed clients)')
    mi.add_argument('--dry-run', action='store_true', help='Preview config changes without writing')
    ms = mcp_sub.add_parser('status', help='Show which MCP clients have behavior-benchmarks installed')
    ms.add_argument('--json', action='store_true')
    mu = mcp_sub.add_parser('uninstall', help='Remove behavior-benchmarks from MCP client config(s)')
    mu.add_argument('--client', default='auto', choices=('auto', 'all', 'antigravity', 'claude-code', 'claude-desktop', 'cursor', 'windsurf'))
    mu.add_argument('--dry-run', action='store_true')
    p.set_defaults(func=cmd_mcp)

    args = ap.parse_args(argv)
    raise SystemExit(args.func(args))


if __name__ == '__main__':
    main()
