"""Zero-dependency Model Context Protocol (MCP) stdio server for AI agents (Python stdlib only).

Exposes 6 structured tools so Claude Desktop, Cursor, Windsurf, Antigravity, or any MCP client
can browse the 51-study catalog, inspect Schema v2 rows, query the machine-audited evidence pack,
fingerprint external studies, and scaffold new dataset adapters in seconds.

Run:
  bb-mcp
  bb mcp
  python3 -m behavior_benchmarks.mcp_server
"""
import json, os, sys
from . import load, scaffold

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROTOCOL_VERSION = '2024-11-05'

TOOLS = [
    {
        'name': 'list_datasets',
        'description': 'List harmonized behavioral datasets with domain, unit/event counts, event kinds, and commercial_ok license status.',
        'inputSchema': {
            'type': 'object',
            'properties': {
                'commercial_only': {'type': 'boolean', 'description': 'Only return datasets with unambiguous commercial_ok == True'},
                'built_only': {'type': 'boolean', 'description': 'Only return datasets built locally in data/'},
                'domain': {'type': 'string', 'description': 'Optional case-insensitive domain filter (e.g. workplace, physical activity, alcohol)'},
                'kind': {'type': 'string', 'description': 'Optional Schema v2 event kind filter (e.g. intention, prompt, edge, person)'},
            },
        },
    },
    {
        'name': 'get_dataset_card',
        'description': 'Get full metadata card (source URL, citation, license, commercial_ok, design, event kinds, caveats) for one dataset.',
        'inputSchema': {
            'type': 'object',
            'properties': {'name': {'type': 'string', 'description': 'Dataset name (e.g. lifesnaps, nethealth, illinois_wellness)'}},
            'required': ['name'],
        },
    },
    {
        'name': 'sample_events',
        'description': 'Stream up to `limit` real Schema v2 event rows from a locally built dataset, optionally filtered by event kind.',
        'inputSchema': {
            'type': 'object',
            'properties': {
                'name': {'type': 'string', 'description': 'Built dataset name'},
                'kind': {'type': 'string', 'description': 'Optional Schema v2 kind (intention, behavior, report, prompt, measure, edge, person, etc.)'},
                'limit': {'type': 'integer', 'description': 'Max rows to return (default 5, max 50)'},
            },
            'required': ['name'],
        },
    },
    {
        'name': 'get_audited_findings',
        'description': 'Query the machine-audited empirical findings (results/evidence_pack.json) with deterministic confidence tiers, caveats, commercial license status for cited studies, and optional per-study drill-downs.',
        'inputSchema': {
            'type': 'object',
            'properties': {
                'compartment': {'type': 'string', 'enum': ['benchmark', 'exploratory']},
                'confidence': {'type': 'string', 'enum': ['high', 'moderate', 'exploratory', 'inconclusive']},
                'query': {'type': 'string', 'description': 'Optional case-insensitive keyword filter (matches id, claim, detail, caveat, or study names; e.g. "streak", "nudge", "workplace", "social")'},
                'include_studies': {'type': 'boolean', 'description': 'Include per-dataset drill-down tables enriched with license & commercial_ok (default false)'},
            },
        },
    },
    {
        'name': 'validate_and_fingerprint',
        'description': 'Validate any built dataset or external Schema v2 JSONL file and compute its behavioral persistence/stability fingerprint against the public benchmark pool.',
        'inputSchema': {
            'type': 'object',
            'properties': {
                'target': {'type': 'string', 'description': 'Built dataset name (e.g. lifesnaps) or path to an events.jsonl file'},
                'strict': {'type': 'boolean', 'description': 'Require built-in taxonomy terms (default false)'},
            },
            'required': ['target'],
        },
    },
    {
        'name': 'scaffold_new_adapter',
        'description': 'Create a ready-to-fill Schema v2 adapter file in scripts/adapters/<name>.py so you can ingest a new longitudinal behavioral dataset.',
        'inputSchema': {
            'type': 'object',
            'properties': {
                'name': {'type': 'string', 'description': 'Lowercase snake_case adapter name (e.g. dailysense_work)'},
                'domain': {'type': 'string', 'description': 'Behavioral domain (e.g. workplace, physical activity, alcohol reduction)'},
                'title': {'type': 'string', 'description': 'Short human-readable title'},
                'url': {'type': 'string', 'description': 'Upstream DOI or repository URL'},
                'license': {'type': 'string', 'description': 'License string (e.g. CC-BY-4.0, CC0-1.0)'},
            },
            'required': ['name', 'domain'],
        },
    },
]


def _call_tool(name, args):
    args = args or {}
    if name == 'list_datasets':
        C = load.catalog(commercial_only=bool(args.get('commercial_only')))
        built = set(load.names(commercial_only=bool(args.get('commercial_only'))))
        dom = (args.get('domain') or '').lower()
        kd = args.get('kind')
        out = []
        for ds in sorted(C):
            if args.get('built_only') and ds not in built:
                continue
            c = C[ds]
            if dom and dom not in str(c.get('domain', '')).lower():
                continue
            if kd and kd not in (c.get('kinds') or {}):
                continue
            out.append({
                'name': ds, 'domain': c.get('domain'), 'units': c.get('units'), 'rows': c.get('rows'),
                'commercial_ok': c.get('commercial_ok'), 'built': ds in built, 'kinds': list((c.get('kinds') or {}).keys()),
            })
        return {'count': len(out), 'datasets': out}

    if name == 'get_dataset_card':
        return load.card(args['name'])

    if name == 'sample_events':
        lim = max(1, min(int(args.get('limit') or 5), 50))
        rows = load.sample_events(args['name'], kind=args.get('kind'), limit=lim)
        return {'dataset': args['name'], 'kind': args.get('kind'), 'count': len(rows), 'events': rows}

    if name == 'get_audited_findings':
        pack = load.evidence_pack()
        cat = load.catalog()
        items = pack['findings']
        if args.get('compartment'):
            items = [f for f in items if f['compartment'] == args['compartment']]
        if args.get('confidence'):
            items = [f for f in items if f['confidence'] == args['confidence']]
        q = (args.get('query') or '').strip().lower()
        if q:
            tokens = [t for t in q.split() if t]
            def _matches(f):
                blob = ' '.join([
                    str(f.get('id', '')), str(f.get('claim', '')), str(f.get('detail', '')),
                    str(f.get('caveat', '')), str(f.get('number', '')),
                    ' '.join(str(s.get('dataset', '')) for s in (f.get('studies') or [])),
                ]).lower()
                return q in blob or all(t in blob for t in tokens)
            items = [f for f in items if _matches(f)]

        inc = bool(args.get('include_studies'))
        enriched = []
        for f in items:
            raw_studies = f.get('studies') or []
            cited_lic = {}
            studies_out = []
            for s in raw_studies:
                raw_ds = str(s.get('dataset') or '')
                ds = raw_ds.split(':', 1)[0].split(' (', 1)[0].strip()
                if ds in cat:
                    cited_lic[ds] = cat[ds].get('commercial_ok')
                    if inc:
                        studies_out.append({**s, 'license': cat[ds].get('license'), 'commercial_ok': cat[ds].get('commercial_ok')})
                elif inc:
                    studies_out.append(dict(s))
            row = {k: v for k, v in f.items() if k != 'studies'}
            if cited_lic:
                row['cited_datasets_commercial_ok'] = cited_lic
            if inc:
                row['studies'] = studies_out
            enriched.append(row)
        return {'sha256': pack['content_sha256'], 'corpus': pack['corpus'], 'count': len(enriched), 'findings': enriched}

    if name == 'validate_and_fingerprint':
        s = os.path.join(R, 'scripts')
        for p in (R, s, os.path.join(s, 'benchmark'), os.path.join(s, 'exploratory')):
            if p not in sys.path:
                sys.path.insert(0, p)
        import fingerprint as fp
        ds_name, rows = fp.load_target(args['target'])
        return fp.analyze(rows, name=ds_name, strict_taxonomy=bool(args.get('strict')))

    if name == 'scaffold_new_adapter':
        path = scaffold.scaffold_adapter(
            args['name'], domain=args['domain'], title=args.get('title'),
            url=args.get('url') or 'https://doi.org/TODO', license=args.get('license') or 'CC-BY-4.0',
        )
        return {'created': path, 'next_steps': [f'Edit fetch() and build() in {path}', f'bb fetch {args["name"]}', f'bb validate {args["name"]} --strict']}

    raise ValueError(f'Unknown tool: {name}')


def handle_request(msg):
    """Process one JSON-RPC 2.0 MCP message dict and return a response dict (or None for notifications)."""
    method = msg.get('method')
    req_id = msg.get('id')
    params = msg.get('params') or {}

    if method == 'notifications/initialized' or req_id is None:
        return None

    if method == 'initialize':
        return {
            'jsonrpc': '2.0', 'id': req_id,
            'result': {
                'protocolVersion': PROTOCOL_VERSION,
                'capabilities': {'tools': {}},
                'serverInfo': {'name': 'behavior-benchmarks', 'version': '2.1.0'},
            },
        }

    if method == 'ping':
        return {'jsonrpc': '2.0', 'id': req_id, 'result': {}}

    if method == 'tools/list':
        return {'jsonrpc': '2.0', 'id': req_id, 'result': {'tools': TOOLS}}

    if method == 'tools/call':
        tname = params.get('name')
        targs = params.get('arguments') or {}
        try:
            data = _call_tool(tname, targs)
            return {
                'jsonrpc': '2.0', 'id': req_id,
                'result': {'content': [{'type': 'text', 'text': json.dumps(data, indent=2, ensure_ascii=False)}], 'isError': False},
            }
        except Exception as exc:
            return {
                'jsonrpc': '2.0', 'id': req_id,
                'result': {'content': [{'type': 'text', 'text': f'Error: {exc}'}], 'isError': True},
            }

    return {'jsonrpc': '2.0', 'id': req_id, 'error': {'code': -32601, 'message': f'Method not found: {method}'}}


def main():
    """Run newline-delimited JSON-RPC 2.0 MCP loop on stdin/stdout."""
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError as exc:
            resp = {'jsonrpc': '2.0', 'id': None, 'error': {'code': -32700, 'message': f'Parse error: {exc}'}}
        else:
            resp = handle_request(msg)
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + '\n')
            sys.stdout.flush()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
