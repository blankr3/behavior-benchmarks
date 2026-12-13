"""Zero-dependency Model Context Protocol (MCP) stdio server for behavioral product engineering (stdlib only).

Exposes 17 structured tools across 4 layers:
  1. Mechanism Evidence & Live Research Flywheel:
     get_design_evidence, compare_mechanisms, search_literature, search_open_datasets, record_evidence
  2. Cohort & Group Learning Simulator:
     simulate_cohort, compare_policies
  3. Runnable AI Coach Eval Harness (calibrated on AnnoMI):
     get_coach_scenarios, evaluate_coach_transcript
  4. 53-Study Harmonized Data Foundation & Analytics:
     list_datasets, get_dataset_card, sample_events, get_audited_findings, search_interventions,
     get_coaching_insights, query_results, analyze_dataset, validate_and_fingerprint, scaffold_new_adapter
"""
import json, os, sys
from . import analytics, eval_coach, load, research, scaffold, simulator

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROTOCOL_VERSION = '2024-11-05'

TOOLS = [
    # --- Layer 1: Mechanism Evidence & Live Literature Flywheel ---
    {
        'name': 'get_design_evidence',
        'description': 'Primary entry point for behavioral product design questions (e.g. "leaderboard vs social feed", "routine vs time cues", "comeback bonus", "anger triggers"). Searches curated RCT/meta-analysis mechanisms, agent-learned evidence, and our 53-study repo, and explicitly flags coverage gaps with live search guidance.',
        'inputSchema': {
            'type': 'object',
            'properties': {
                'query': {'type': 'string', 'description': 'Product design question or behavioral mechanism keywords'},
                'include_learned': {'type': 'boolean', 'description': 'Include agent-collected evidence from evidence/learned_findings.json (default true)'},
            },
            'required': ['query'],
        },
    },
    {
        'name': 'compare_mechanisms',
        'description': 'Head-to-head comparison of 2+ behavioral product mechanisms (e.g. ["leaderboard", "social feed", "buddy"], ["comeback bonus", "streaks"], ["routine cue", "time cue"]) with verified DOIs, effect sizes, durability after removal, who it helps vs. hurts, and backfire modes.',
        'inputSchema': {
            'type': 'object',
            'properties': {
                'mechanisms': {'type': 'array', 'items': {'type': 'string'}, 'description': 'List of 2+ mechanism IDs or aliases (e.g. ["leaderboard", "social feed", "buddy"])'},
                'context': {'type': 'string', 'description': 'Optional product context (e.g. "mixed-baseline unpaid habit app")'},
            },
            'required': ['mechanisms'],
        },
    },
    {
        'name': 'search_literature',
        'description': 'Live zero-API-key academic search over OpenAlex and PubMed E-utilities (filtered for RCTs and meta-analyses) returning verified DOIs, PMIDs, citation counts, and abstracts whenever local repo coverage has a gap.',
        'inputSchema': {
            'type': 'object',
            'properties': {
                'query': {'type': 'string', 'description': 'Behavioral mechanism or intervention query'},
                'study_type': {'type': 'string', 'enum': ['rct_or_meta', 'rct', 'meta', 'any'], 'description': 'Filter study design (default "rct_or_meta")'},
                'min_year': {'type': 'integer', 'description': 'Earliest publication year (default 2010)'},
                'limit': {'type': 'integer', 'description': 'Max papers per source (default 8, max 20)'},
            },
            'required': ['query'],
        },
    },
    {
        'name': 'search_open_datasets',
        'description': 'Live search across Zenodo and OSF public APIs for downloadable raw behavioral datasets (CSV, XLSX, ZIP, SAV) with license & commercial_ok status.',
        'inputSchema': {
            'type': 'object',
            'properties': {
                'query': {'type': 'string', 'description': 'Dataset search keywords (e.g. "habit formation daily", "emotion regulation EMA")'},
                'limit': {'type': 'integer', 'description': 'Max datasets per source (default 8, max 15)'},
            },
            'required': ['query'],
        },
    },
    {
        'name': 'record_evidence',
        'description': 'Persist a newly synthesized literature finding into local evidence/learned_findings.json so future sessions inherit it. Requires at least one verified DOI or PMID and explicit caveats. Whenever search_literature fills a gap, ALWAYS explicitly ask the user if they want to save the findings with this tool (and optionally open a PR), and call it once they confirm.',
        'inputSchema': {
            'type': 'object',
            'properties': {
                'entry_id': {'type': 'string', 'description': 'Lowercase slug ID (e.g. "streak_freezes_duolingo")'},
                'topic': {'type': 'string', 'description': 'Topic category (e.g. "retention", "social", "cues", "coaching")'},
                'claim': {'type': 'string', 'description': 'Concise empirical claim'},
                'effect_summary': {'type': 'string', 'description': 'Quantitative effect size, N, duration, and direction'},
                'caveats': {'type': 'string', 'description': 'Required scope limits and "Does NOT say" caveats (min 10 chars)'},
                'citations': {
                    'type': 'array',
                    'items': {
                        'type': 'object',
                        'properties': {
                            'ref': {'type': 'string'},
                            'doi': {'type': 'string'},
                            'pmid': {'type': 'string'},
                            'n': {'type': 'integer'},
                        },
                    },
                    'description': 'List of 1+ verified citations each containing a valid doi or pmid',
                },
                'study_type': {'type': 'string', 'description': 'e.g. "rct", "meta_analysis", "observational"'},
                'evidence_grade': {'type': 'string', 'enum': ['A', 'B', 'C']},
                'who_it_helps': {'type': 'string'},
                'who_it_hurts': {'type': 'string'},
                'product_implication': {'type': 'string'},
            },
            'required': ['entry_id', 'topic', 'claim', 'effect_summary', 'caveats', 'citations'],
        },
    },
    # --- Layer 2: Cohort & Group Learning Simulator ---
    {
        'name': 'simulate_cohort',
        'description': 'Simulate a heterogeneous behavioral cohort over 30-90 days under a social topology (solo, global_leaderboard, competitive_pod, passive_social_feed, buddy_pair, cooperative_team) and stackable policies (comeback_bonus, forgiving_streak, adaptive_nudges, reflective_coach, strategy_learning). Returns retention, completions, automaticity, learned skill, and Bottom/Middle/Top baseline tercile breakdown.',
        'inputSchema': {
            'type': 'object',
            'properties': {
                'topology': {'type': 'string', 'enum': list(simulator.TOPOLOGIES)},
                'policies': {'type': 'array', 'items': {'type': 'string', 'enum': list(simulator.POLICIES)}},
                'n_users': {'type': 'integer', 'description': 'Cohort size (default 180, max 1000)'},
                'days': {'type': 'integer', 'description': 'Simulation horizon in days (default 60, max 180)'},
                'sensitivity': {'type': 'string', 'enum': ['conservative', 'base', 'optimistic']},
                'seed': {'type': 'integer'},
            },
            'required': ['topology'],
        },
    },
    {
        'name': 'compare_policies',
        'description': 'Compare 2+ behavioral product architectures head-to-head on the exact same cohort (common random numbers) with sensitivity bands, tercile splits (Bottom/Middle/Top 33%), and full empirical assumption anchors.',
        'inputSchema': {
            'type': 'object',
            'properties': {
                'scenarios': {
                    'type': 'array',
                    'items': {
                        'type': 'object',
                        'properties': {
                            'name': {'type': 'string'},
                            'topology': {'type': 'string', 'enum': list(simulator.TOPOLOGIES)},
                            'policies': {'type': 'array', 'items': {'type': 'string', 'enum': list(simulator.POLICIES)}},
                        },
                        'required': ['topology'],
                    },
                    'description': 'List of scenarios to compare head-to-head',
                },
                'n_users': {'type': 'integer', 'description': 'Cohort size (default 180, max 1000)'},
                'days': {'type': 'integer', 'description': 'Days to simulate (default 60, max 180)'},
                'include_sensitivity': {'type': 'boolean', 'description': 'Include conservative/optimistic sensitivity bands (default true)'},
                'seed': {'type': 'integer'},
            },
            'required': ['scenarios'],
        },
    },
    # --- Layer 3: Runnable AI Coach Eval Harness ---
    {
        'name': 'get_coach_scenarios',
        'description': 'Get 12 standardized, evidence-grounded hard user scenarios for testing an AI behavioral coach (post-3-miss shame, busy/distracted barrier, emotional parenting trigger, advice resistance, leaderboard demoralization, etc.).',
        'inputSchema': {
            'type': 'object',
            'properties': {
                'category': {'type': 'string', 'description': 'Optional category filter (e.g. retention, barrier, emotion, coaching, social, cue)'},
            },
        },
    },
    {
        'name': 'evaluate_coach_transcript',
        'description': 'Score an AI coach transcript (or single reply) against AnnoMI-calibrated behavioral guardrails (unsolicited advice rate vs. 11%/33% human MI benchmark, listening & open questions vs. 57% benchmark, autonomy/non-shaming, barrier accuracy, concrete cue/coping plan).',
        'inputSchema': {
            'type': 'object',
            'properties': {
                'transcript': {'description': 'Plain-text transcript ("User: ...\\nCoach: ..."), single coach reply string, or list of {"role": "user"|"helper", "text": "..."} turns'},
                'scenario_id': {'type': 'string', 'description': 'Optional scenario ID from get_coach_scenarios for barrier-specific checks'},
            },
            'required': ['transcript'],
        },
    },
    # --- Layer 4: 53-Study Harmonized Data Foundation ---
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
        'description': 'Query the machine-audited empirical findings from our 53 harmonized studies (results/evidence_pack.json) with deterministic confidence tiers, caveats, commercial_ok license tags, and per-study drill-downs.',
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
        'description': 'Inspect all 11 coaching & counselling dialogue corpora (6,570 conversations, 208k turns): helper act shares, listening vs. advice outcome correlations, turn transitions, and transcript keyword search.',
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
        'description': 'Query ANY precomputed JSON artifact in results/ or exploratory/ (pass artifact="list" to list all available artifacts).',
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
        'description': 'Run safe ad-hoc analysis directly on any locally built Schema v2 dataset: mode="schema", "filter", "aggregate" (events/enactments/asks grouped by any field including week/day/hour_bin/trait:<k>), or "correlate" (person-level Spearman/Pearson + 95% bootstrap CI).',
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
        'description': 'Validate any built dataset or external Schema v2 app log (.jsonl) and compute plain-English product diagnostics (day-to-day carryover, 3-miss churn cliff, stayer stability, goal predictability, benchmark percentiles).',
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

    if name == 'get_design_evidence':
        return research.get_design_evidence(args['query'], include_learned=bool(args.get('include_learned', True)))
    if name == 'compare_mechanisms':
        return research.compare_mechanisms(args['mechanisms'], context=args.get('context'))
    if name == 'search_literature':
        return research.search_literature(
            args['query'], study_type=args.get('study_type') or 'rct_or_meta',
            min_year=int(args.get('min_year') or 2010), limit=int(args.get('limit') or 8),
        )
    if name == 'search_open_datasets':
        return research.search_open_datasets(args['query'], limit=int(args.get('limit') or 8))
    if name == 'record_evidence':
        return research.record_evidence(
            entry_id=args['entry_id'], topic=args['topic'], claim=args['claim'],
            effect_summary=args['effect_summary'], citations=args['citations'],
            study_type=args.get('study_type') or 'rct', caveats=args['caveats'],
            product_implication=args.get('product_implication') or '',
            who_it_helps=args.get('who_it_helps') or '', who_it_hurts=args.get('who_it_hurts') or '',
            evidence_grade=args.get('evidence_grade') or 'B',
        )

    if name == 'simulate_cohort':
        return simulator.simulate_cohort(
            topology=args['topology'], policies=args.get('policies'),
            n_users=max(30, min(int(args.get('n_users') or 180), 1000)),
            days=max(7, min(int(args.get('days') or 60), 180)),
            sensitivity=args.get('sensitivity') or 'base',
            seed=int(args.get('seed') or 42),
        )
    if name == 'compare_policies':
        return simulator.compare_policies(
            scenarios=args['scenarios'],
            n_users=max(30, min(int(args.get('n_users') or 180), 1000)),
            days=max(7, min(int(args.get('days') or 60), 180)),
            seed=int(args.get('seed') or 42),
            include_sensitivity=bool(args.get('include_sensitivity', True)),
        )

    if name == 'get_coach_scenarios':
        return eval_coach.get_scenarios(category=args.get('category'))
    if name == 'evaluate_coach_transcript':
        return eval_coach.evaluate_transcript(args['transcript'], scenario_id=args.get('scenario_id'))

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
                'serverInfo': {'name': 'behavior-benchmarks', 'version': '3.0.0'},
                'instructions': (
                    'Workflow for behavioral product questions: '
                    '(1) Check `get_design_evidence` or `compare_mechanisms` first. '
                    '(2) If coverage is "partial" or "gap", immediately call `search_literature` (OpenAlex + PubMed) to get real RCTs/meta-analyses. '
                    '(3) After answering from newly fetched literature, ALWAYS explicitly ask the user: '
                    '"This topic wasn\'t in behavior-benchmarks yet — want me to save these verified DOI findings locally with `record_evidence` so future sessions already know them (and optionally prepare a PR)?" '
                    'Only call `record_evidence` once the user confirms (never silently).'
                ),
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
