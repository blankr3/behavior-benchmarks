"""Zero-dependency local stdio Model Context Protocol (MCP) server for querying the 53 harmonized datasets.

Exposes 10 data & benchmark tools (stdlib only):
  list_datasets, get_dataset_card, sample_events, get_audited_findings, search_interventions,
  get_coaching_insights, query_results, analyze_dataset, validate_and_fingerprint, scaffold_new_adapter
"""
import json, os, sys
from . import analytics, load, scaffold

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROTOCOL_VERSION = '2024-11-05'

TOOLS = [
    {
        'name': 'list_datasets',
        'description': 'Search and filter all 53 harmonized behavioral datasets by full-text query, domain, Schema v2 event kind, built status, or commercial_ok license status.',
        'inputSchema': {
            'type': 'object',
            'properties': {
                'query': {'type': 'string', 'description': 'Optional full-text keyword filter across name, title, domain, design, and notes'},
                'commercial_only': {'type': 'boolean', 'description': 'Only return datasets with unambiguous commercial_ok == True'},
                'built_only': {'type': 'boolean', 'description': 'Only return datasets built locally in data/'},
                'domain': {'type': 'string'},
                'kind': {'type': 'string'},
            },
        },
    },
    {
        'name': 'get_dataset_card',
        'description': 'Get full metadata card (source URL, citation, license, commercial_ok, design, event kinds, caveats) for one dataset.',
        'inputSchema': {
            'type': 'object',
            'properties': {'name': {'type': 'string'}},
            'required': ['name'],
        },
    },
    {
        'name': 'sample_events',
        'description': 'Stream up to `limit` real Schema v2 event rows from a locally built dataset, optionally filtered by event kind.',
        'inputSchema': {
            'type': 'object',
            'properties': {
                'name': {'type': 'string'},
                'kind': {'type': 'string'},
                'limit': {'type': 'integer'},
            },
            'required': ['name'],
        },
    },
    {
        'name': 'get_audited_findings',
        'description': 'Query machine-audited empirical findings computed directly from the 53 harmonized datasets (results/evidence_pack.json) with deterministic confidence tiers, caveats, license status, and per-study rows.',
        'inputSchema': {
            'type': 'object',
            'properties': {
                'compartment': {'type': 'string', 'enum': ['benchmark', 'exploratory']},
                'confidence': {'type': 'string', 'enum': ['high', 'moderate', 'exploratory', 'inconclusive']},
                'query': {'type': 'string'},
                'include_studies': {'type': 'boolean'},
            },
        },
    },
    {
        'name': 'search_interventions',
        'description': 'Search all 84 randomized behavioral intervention arms (results/t6.json) with exact effects, 95% CIs, caveats, and commercial license status.',
        'inputSchema': {
            'type': 'object',
            'properties': {
                'query': {'type': 'string'},
                'dataset': {'type': 'string'},
                'design': {'type': 'string'},
                'significant_only': {'type': 'boolean'},
                'commercial_only': {'type': 'boolean'},
                'limit': {'type': 'integer'},
            },
        },
    },
    {
        'name': 'get_coaching_insights',
        'description': 'Inspect the 11 coaching & counselling dialogue corpora (6,570 conversations, 208k turns): helper act shares, listening vs. advice correlations, turn transitions, and transcript keyword search.',
        'inputSchema': {
            'type': 'object',
            'properties': {
                'dataset': {'type': 'string'},
                'role': {'type': 'string', 'enum': ['helper', 'client']},
                'act': {'type': 'string'},
                'text_query': {'type': 'string'},
                'limit': {'type': 'integer'},
            },
        },
    },
    {
        'name': 'query_results',
        'description': 'Query precomputed JSON artifacts in results/ or exploratory/ (pass artifact="list" to list all available artifacts).',
        'inputSchema': {
            'type': 'object',
            'properties': {
                'artifact': {'type': 'string'},
                'dataset': {'type': 'string'},
                'query': {'type': 'string'},
                'limit': {'type': 'integer'},
            },
            'required': ['artifact'],
        },
    },
    {
        'name': 'analyze_dataset',
        'description': 'Run ad-hoc analysis directly on any locally built Schema v2 dataset: mode="schema", "filter", "aggregate" (events/enactments/asks grouped by any field including week/day/hour_bin/trait:<k>), or "correlate" (person-level Spearman/Pearson + 95% bootstrap CI).',
        'inputSchema': {
            'type': 'object',
            'properties': {
                'dataset': {'type': 'string'},
                'mode': {'type': 'string', 'enum': ['schema', 'filter', 'aggregate', 'correlate']},
                'source': {'type': 'string', 'enum': ['events', 'enactments', 'asks']},
                'kind': {'type': 'string'},
                'behavior': {'type': 'string'},
                'construct': {'type': 'string'},
                'field_filters': {'type': 'object'},
                'text_query': {'type': 'string'},
                'min_t': {'type': 'number'},
                'max_t': {'type': 'number'},
                'group_by': {'type': 'string'},
                'value_field': {'type': 'string'},
                'metric_x': {'type': 'string'},
                'metric_y': {'type': 'string'},
                'limit': {'type': 'integer'},
            },
            'required': ['dataset'],
        },
    },
    {
        'name': 'validate_and_fingerprint',
        'description': 'Validate any built dataset or external Schema v2 log (.jsonl) and compute empirical diagnostics benchmarked against the 53-study pool.',
        'inputSchema': {
            'type': 'object',
            'properties': {
                'target': {'type': 'string', 'description': 'Built dataset name or path to an events.jsonl file'},
                'strict': {'type': 'boolean'},
            },
            'required': ['target'],
        },
    },
    {
        'name': 'scaffold_new_adapter',
        'description': 'Create a ready-to-fill Schema v2 adapter file in scripts/adapters/<name>.py for ingesting a new dataset.',
        'inputSchema': {
            'type': 'object',
            'properties': {
                'name': {'type': 'string'},
                'domain': {'type': 'string'},
                'title': {'type': 'string'},
                'url': {'type': 'string'},
                'license': {'type': 'string'},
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
        q = (args.get('query') or '').strip()
        out = []
        for ds in sorted(C):
            if args.get('built_only') and ds not in built:
                continue
            c = C[ds]
            if dom and dom not in str(c.get('domain', '')).lower():
                continue
            if kd and kd not in (c.get('kinds') or {}):
                continue
            if q:
                blob = ' '.join(str(c.get(k, '')) for k in ('name', 'title', 'domain', 'design', 'notes', 'behaviors', 'constructs'))
                if not analytics._match_query(blob, q):
                    continue
            out.append({
                'name': ds, 'title': c.get('title'), 'domain': c.get('domain'), 'units': c.get('units'),
                'rows': c.get('rows'), 'license': c.get('license'), 'commercial_ok': c.get('commercial_ok'),
                'built': ds in built, 'kinds': list((c.get('kinds') or {}).keys()),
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

    if name == 'search_interventions':
        return analytics.search_interventions(
            query=args.get('query'), dataset=args.get('dataset'), design=args.get('design'),
            significant_only=bool(args.get('significant_only')),
            commercial_only=bool(args.get('commercial_only')),
            limit=args.get('limit') or 30,
        )

    if name == 'get_coaching_insights':
        return analytics.get_coaching_insights(
            dataset=args.get('dataset'), role=args.get('role'),
            act=args.get('act'), text_query=args.get('text_query'),
            limit=args.get('limit') or 15,
        )

    if name == 'query_results':
        art = str(args.get('artifact') or '').strip()
        if art.lower() in ('list', '*'):
            return {'artifacts': analytics.list_result_artifacts()}
        return analytics.query_results(
            artifact=art, dataset=args.get('dataset'),
            query=args.get('query'), limit=args.get('limit') or 40,
        )

    if name == 'analyze_dataset':
        return analytics.analyze_dataset(
            dataset=args['dataset'],
            mode=args.get('mode') or 'schema',
            source=args.get('source') or 'events',
            kind=args.get('kind'),
            behavior=args.get('behavior'),
            construct=args.get('construct'),
            field_filters=args.get('field_filters'),
            text_query=args.get('text_query'),
            min_t=args.get('min_t'),
            max_t=args.get('max_t'),
            group_by=args.get('group_by'),
            value_field=args.get('value_field'),
            metric_x=args.get('metric_x'),
            metric_y=args.get('metric_y'),
            limit=args.get('limit') or 25,
        )

    if name == 'validate_and_fingerprint':
        s = os.path.join(R, 'scripts')
        for p in (R, s, os.path.join(s, 'benchmark')):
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
                'serverInfo': {'name': 'behavior-benchmarks', 'version': '2.2.0'},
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
