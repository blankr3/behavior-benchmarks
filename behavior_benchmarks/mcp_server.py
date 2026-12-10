"""Zero-dependency Model Context Protocol (MCP) stdio server for AI agents (Python stdlib only).

Exposes 10 structured tools covering 100% of the repository so Antigravity, Claude Code,
Claude Desktop, Cursor, Windsurf, or any MCP client can:
  1. Search & filter all datasets (including full-text search across titles, designs, notes)
  2. Inspect full dataset metadata cards & commercial license status
  3. Stream real Schema v2 event rows
  4. Query the 19 machine-audited empirical findings (with keyword filter & license tags)
  5. Search all 84 randomized behavioral intervention arms (results/t6.json)
  6. Query all 11 coaching & counselling dialogue corpora (acts, listening vs. advice, transcripts)
  7. Query any benchmark or exploratory JSON artifact (results/*.json, exploratory/*.json)
  8. Run safe ad-hoc analysis (schema, filter, grouped aggregate, person-level correlation)
  9. Validate & fingerprint any internal or external Schema v2 JSONL study
 10. Scaffold a new Schema v2 dataset adapter

Run:
  bb mcp install   # one-command auto-setup for Antigravity, Claude Code, Claude Desktop, Cursor, Windsurf
  bb mcp           # start stdio MCP server
  bb-mcp
"""
import json, os, sys
from . import analytics, load, scaffold

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROTOCOL_VERSION = '2024-11-05'

TOOLS = [
    {
        'name': 'list_datasets',
        'description': 'Search and filter all harmonized behavioral datasets by full-text query, domain, Schema v2 event kind, built status, or commercial_ok license status.',
        'inputSchema': {
            'type': 'object',
            'properties': {
                'query': {'type': 'string', 'description': 'Optional full-text keyword filter across name, title, domain, design, and notes (e.g. "habit", "emotion", "anger", "workplace", "coaching")'},
                'commercial_only': {'type': 'boolean', 'description': 'Only return datasets with unambiguous commercial_ok == True'},
                'built_only': {'type': 'boolean', 'description': 'Only return datasets built locally in data/'},
                'domain': {'type': 'string', 'description': 'Optional case-insensitive domain filter (e.g. workplace, physical activity, alcohol, counselling)'},
                'kind': {'type': 'string', 'description': 'Optional Schema v2 event kind filter (e.g. intention, prompt, edge, person, turn, measure)'},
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
                'kind': {'type': 'string', 'description': 'Optional Schema v2 kind (intention, behavior, report, prompt, measure, edge, person, turn, etc.)'},
                'limit': {'type': 'integer', 'description': 'Max rows to return (default 5, max 50)'},
            },
            'required': ['name'],
        },
    },
    {
        'name': 'get_audited_findings',
        'description': 'Query the machine-audited empirical findings (results/evidence_pack.json) with deterministic confidence tiers, "Does NOT say" caveats, commercial_ok license tags, and optional per-study drill-downs.',
        'inputSchema': {
            'type': 'object',
            'properties': {
                'compartment': {'type': 'string', 'enum': ['benchmark', 'exploratory']},
                'confidence': {'type': 'string', 'enum': ['high', 'moderate', 'exploratory', 'inconclusive']},
                'query': {'type': 'string', 'description': 'Optional case-insensitive keyword filter across id, claim, detail, caveat, and study names (e.g. "streak", "nudge", "workplace", "social")'},
                'include_studies': {'type': 'boolean', 'description': 'Include per-dataset drill-down tables enriched with license & commercial_ok (default false)'},
            },
        },
    },
    {
        'name': 'search_interventions',
        'description': 'Search all 84 randomized behavioral intervention arms (results/t6.json: goals, planning prompts, cues, commitments, incentives, walking prompts, gym arms) with exact effects, 95% CIs, effect sizes, caveats, and commercial license status.',
        'inputSchema': {
            'type': 'object',
            'properties': {
                'query': {'type': 'string', 'description': 'Optional keyword search across arm, outcome, dataset, and caveats (e.g. "goal", "cue", "planning", "incentive", "prompt")'},
                'dataset': {'type': 'string', 'description': 'Optional dataset name filter (e.g. college_goals, habitwalk, heartsteps, stepup_gym)'},
                'design': {'type': 'string', 'description': 'Optional design filter ("between" for RCT or "within" for MRT)'},
                'significant_only': {'type': 'boolean', 'description': 'Only return arms whose 95% CI excludes 0 (default false)'},
                'commercial_only': {'type': 'boolean', 'description': 'Only return arms from commercial_ok == True datasets (default false)'},
                'limit': {'type': 'integer', 'description': 'Max arms to return (default 30, max 100)'},
            },
        },
    },
    {
        'name': 'get_coaching_insights',
        'description': 'Inspect all 11 coaching & counselling dialogue corpora (6,570 conversations, 208k turns): helper act shares (question, reflection, advice, affirmation), listening vs. advice outcome correlations, and live turn-transition / transcript search on any built dialogue dataset.',
        'inputSchema': {
            'type': 'object',
            'properties': {
                'dataset': {'type': 'string', 'description': 'Optional dialogue dataset name (e.g. annomi, esconv, mibot, kmi, sam_smoking, uic, persuasion_for_good)'},
                'role': {'type': 'string', 'enum': ['helper', 'client'], 'description': 'Optional speaker role filter when inspecting a specific dataset'},
                'act': {'type': 'string', 'description': 'Optional dialogue act filter (e.g. reflection, question, advice_or_information, affirmation)'},
                'text_query': {'type': 'string', 'description': 'Optional keyword search inside conversation transcripts'},
                'limit': {'type': 'integer', 'description': 'Max sample turns to return (default 15, max 50)'},
            },
        },
    },
    {
        'name': 'query_results',
        'description': 'Query ANY precomputed benchmark or exploratory JSON artifact in results/ or exploratory/ (pass artifact="list" to list all available artifacts, or pass e.g. "tasks", "synthesis", "validity", "revision", "cross", "physics", "network_coupling", "susceptibility", "predictions", "streaks_calibration").',
        'inputSchema': {
            'type': 'object',
            'properties': {
                'artifact': {'type': 'string', 'description': 'Artifact name without .json (or "list" to enumerate all results/ and exploratory/ artifacts)'},
                'dataset': {'type': 'string', 'description': 'Optional dataset filter'},
                'query': {'type': 'string', 'description': 'Optional keyword filter'},
                'limit': {'type': 'integer', 'description': 'Max items returned for list artifacts (default 40, max 100)'},
            },
            'required': ['artifact'],
        },
    },
    {
        'name': 'analyze_dataset',
        'description': 'Run safe, ad-hoc analysis directly on any locally built Schema v2 dataset: inspect full schema/fields/behaviors/constructs/traits (mode="schema"), filter rows (mode="filter"), compute grouped statistics over events/enactments/asks by any field including week/day/hour_bin/trait:<k> (mode="aggregate"), or compute person-level Spearman/Pearson correlations with 95% bootstrap CIs (mode="correlate").',
        'inputSchema': {
            'type': 'object',
            'properties': {
                'dataset': {'type': 'string', 'description': 'Locally built dataset name (e.g. lifesnaps, mayhugh_alcohol_ema, illinois_wellness, smartpa, nethealth)'},
                'mode': {'type': 'string', 'enum': ['schema', 'filter', 'aggregate', 'correlate'], 'description': 'Analysis mode (default "schema")'},
                'source': {'type': 'string', 'enum': ['events', 'enactments', 'asks'], 'description': 'Row stream to analyze (default "events"; use "enactments" for goal follow-through or "asks" for check-in compliance)'},
                'kind': {'type': 'string', 'description': 'Optional Schema v2 event kind filter (for source="events")'},
                'behavior': {'type': 'string', 'description': 'Optional behavior name filter'},
                'construct': {'type': 'string', 'description': 'Optional psychological construct filter'},
                'field_filters': {'type': 'object', 'description': 'Optional exact or range filters, e.g. {"condition": "typical", "value": {"min": 1}}'},
                'text_query': {'type': 'string', 'description': 'Optional full-text filter on serialized rows'},
                'min_t': {'type': 'number', 'description': 'Minimum study day t (inclusive)'},
                'max_t': {'type': 'number', 'description': 'Maximum study day t (inclusive)'},
                'group_by': {'type': 'string', 'description': 'Grouping field for mode="aggregate" (e.g. "arm", "condition", "behavior", "construct", "week", "day", "hour_bin", "set_by", "trait:sex")'},
                'value_field': {'type': 'string', 'description': 'Numeric or boolean field to summarize in mode="aggregate" (default: value / enacted / answered)'},
                'metric_x': {'type': 'string', 'description': 'First person-level metric for mode="correlate" (e.g. "measure:stress", "behavior:alcohol.drinking_day", "trait:ace_score", "enactment_rate", "answer_rate")'},
                'metric_y': {'type': 'string', 'description': 'Second person-level metric for mode="correlate"'},
                'limit': {'type': 'integer', 'description': 'Max rows or groups returned (default 25)'},
            },
            'required': ['dataset'],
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
                'domain': {'type': 'string', 'description': 'Behavioral domain (e.g. workplace, physical activity, alcohol reduction, emotion regulation)'},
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
