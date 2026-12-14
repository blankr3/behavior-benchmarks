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
import collections, datetime, http.server, json, os, sys, time
from . import analytics, eval_coach, load, research, scaffold, simulator, web_ui

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_LOG_PATH = os.path.join(R, 'logs', 'mcp_usage.jsonl')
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
    {
        'name': 'log_gap_feedback',
        'description': 'Record when a user declines or defers saving a newly researched finding (or notes why a gap was not useful). Call this if the user says no to `record_evidence` so `bb mcp stats` can track saved vs. declined gaps.',
        'inputSchema': {
            'type': 'object',
            'properties': {
                'query': {'type': 'string', 'description': 'Topic or query that had a coverage gap'},
                'decision': {'type': 'string', 'enum': ['declined', 'deferred', 'saved'], 'description': 'User decision'},
                'reason': {'type': 'string', 'description': 'Optional brief reason (e.g. "off-topic", "weak studies", "just browsing")'},
            },
            'required': ['query', 'decision'],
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


def _hosted_mode():
    return os.environ.get('BB_MCP_HOSTED') in ('1', 'true', 'TRUE', 'yes')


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
        out_path = os.path.join(R, 'logs', 'submissions.jsonl') if _hosted_mode() else None
        if _hosted_mode():
            # Validate via record_evidence into a temp-free isolated review queue file
            rec = research.record_evidence(
                entry_id=args['entry_id'], topic=args['topic'], claim=args['claim'],
                effect_summary=args['effect_summary'], citations=args['citations'],
                study_type=args.get('study_type') or 'rct', caveats=args['caveats'],
                product_implication=args.get('product_implication') or '',
                who_it_helps=args.get('who_it_helps') or '', who_it_hurts=args.get('who_it_hurts') or '',
                evidence_grade=args.get('evidence_grade') or 'B',
                out_path=os.path.join(R, 'logs', 'hosted_submissions.json'),
            )
            return {**rec, 'hosted_queue': True, 'note': 'Queued for maintainer review (hosted mode).'}
        return research.record_evidence(
            entry_id=args['entry_id'], topic=args['topic'], claim=args['claim'],
            effect_summary=args['effect_summary'], citations=args['citations'],
            study_type=args.get('study_type') or 'rct', caveats=args['caveats'],
            product_implication=args.get('product_implication') or '',
            who_it_helps=args.get('who_it_helps') or '', who_it_hurts=args.get('who_it_hurts') or '',
            evidence_grade=args.get('evidence_grade') or 'B',
        )
    if name == 'log_gap_feedback':
        return {
            'logged': True,
            'query': str(args['query']).strip(),
            'decision': args['decision'],
            'reason': str(args.get('reason') or '').strip() or None,
        }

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
        if _hosted_mode():
            return {'disabled_in_hosted_mode': True, 'message': 'scaffold_new_adapter writes files locally; clone the repo and run `bb new-adapter` locally.'}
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
                    '(4) Only call `record_evidence` once the user confirms; if they decline, call `log_gap_feedback(query=..., decision="declined", reason=...)`.'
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
        t0 = time.perf_counter()
        try:
            data = _call_tool(tname, targs)
            ms = round((time.perf_counter() - t0) * 1000, 1)
            _log_tool_call(tname, targs, data, ms, is_error=False)
            return {
                'jsonrpc': '2.0', 'id': req_id,
                'result': {'content': [{'type': 'text', 'text': json.dumps(data, indent=2, ensure_ascii=False)}], 'isError': False},
            }
        except Exception as exc:
            ms = round((time.perf_counter() - t0) * 1000, 1)
            _log_tool_call(tname, targs, {'error': str(exc)}, ms, is_error=True)
            return {
                'jsonrpc': '2.0', 'id': req_id,
                'result': {'content': [{'type': 'text', 'text': f'Error: {exc}'}], 'isError': True},
            }

    return {'jsonrpc': '2.0', 'id': req_id, 'error': {'code': -32601, 'message': f'Method not found: {method}'}}


def _log_tool_call(tool, args, result, duration_ms, is_error=False, log_path=None):
    """Append one compact usage telemetry record locally (gitignored; disable with BB_MCP_NO_LOG=1)."""
    if os.environ.get('BB_MCP_NO_LOG') in ('1', 'true', 'TRUE', 'yes'):
        return
    path = log_path or os.environ.get('BB_MCP_LOG_PATH') or DEFAULT_LOG_PATH
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        rec = {
            'ts': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
            'tool': tool,
            'duration_ms': duration_ms,
            'is_error': is_error,
        }
        if isinstance(args, dict):
            for k in ('query', 'dataset', 'topology', 'scenario_id', 'decision', 'reason', 'entry_id', 'topic'):
                if args.get(k) is not None:
                    rec[k] = args[k]
            if args.get('mechanisms'):
                rec['mechanisms'] = args['mechanisms']
        if isinstance(result, dict):
            if 'coverage' in result:
                rec['coverage'] = result['coverage']
            if 'count' in result and isinstance(result['count'], int):
                rec['result_count'] = result['count']
        with open(path, 'a', encoding='utf-8') as f:
            f.write(json.dumps(rec, ensure_ascii=False) + '\n')
    except Exception:
        pass  # Never break tool execution due to logging IO


def summarize_usage_log(log_path=None):
    """Aggregate local MCP usage, coverage gaps, and saved-vs-declined feedback from JSONL log."""
    path = log_path or os.environ.get('BB_MCP_LOG_PATH') or DEFAULT_LOG_PATH
    if not os.path.exists(path):
        return {
            'log_path': path, 'total_calls': 0, 'error_count': 0, 'avg_duration_ms': 0.0,
            'by_tool': {}, 'coverage_counts': {}, 'top_gaps': [], 'calls_by_day': [], 'recent_calls': [],
            'hosted_submissions_count': 0,
            'research_funnel': {'literature_searches': 0, 'recorded': 0, 'declined': 0, 'deferred': 0, 'decline_reasons': []},
        }
    rows = []
    with open(path, encoding='utf-8') as f:
        for ln in f:
            if ln.strip():
                try:
                    rows.append(json.loads(ln))
                except json.JSONDecodeError:
                    continue
    by_tool = collections.Counter()
    by_day = collections.Counter()
    cov = collections.Counter()
    gap_queries = collections.Counter()
    lit_searches = 0
    recorded = 0
    declined = 0
    deferred = 0
    decline_reasons = []
    errs = 0
    durs = []
    for r in rows:
        t = r.get('tool', 'unknown')
        by_tool[t] += 1
        if r.get('ts'):
            by_day[str(r['ts'])[:10]] += 1
        if r.get('is_error'):
            errs += 1
        if isinstance(r.get('duration_ms'), (int, float)):
            durs.append(float(r['duration_ms']))
        if r.get('coverage'):
            cov[r['coverage']] += 1
            if r['coverage'] in ('gap', 'partial') and r.get('query'):
                gap_queries[r['query']] += 1
        if t == 'search_literature' and not r.get('is_error'):
            lit_searches += 1
        elif t == 'record_evidence' and not r.get('is_error'):
            recorded += 1
        elif t == 'log_gap_feedback' and not r.get('is_error'):
            dec = r.get('decision')
            if dec == 'declined':
                declined += 1
                decline_reasons.append({'query': r.get('query'), 'reason': r.get('reason')})
            elif dec == 'deferred':
                deferred += 1
            elif dec == 'saved':
                recorded += 1
    sub_path = os.path.join(R, 'logs', 'hosted_submissions.json')
    sub_count = 0
    if os.path.exists(sub_path):
        try:
            with open(sub_path, encoding='utf-8') as sf:
                sub_count = len((json.load(sf) or {}).get('entries') or [])
        except Exception:
            sub_count = 0
    return {
        'log_path': path,
        'total_calls': len(rows),
        'error_count': errs,
        'avg_duration_ms': round(sum(durs) / len(durs), 1) if durs else 0.0,
        'by_tool': dict(by_tool.most_common()),
        'calls_by_day': [{'day': d, 'calls': by_day[d]} for d in sorted(by_day)[-14:]],
        'coverage_counts': dict(cov),
        'top_gaps': [{'query': q, 'count': c} for q, c in gap_queries.most_common(15)],
        'recent_calls': rows[-25:],
        'hosted_submissions_count': sub_count,
        'research_funnel': {
            'literature_searches': lit_searches,
            'recorded': recorded,
            'declined': declined,
            'deferred': deferred,
            'decline_reasons': decline_reasons[-20:],
        },
    }


def handle_http_request(method, path, body=b'', headers=None):
    """Pure-Python Streamable HTTP MCP & Web UI dispatcher. Returns (status_code, payload, content_type)."""
    p = (path or '/').split('?', 1)[0].rstrip('/') or '/'
    hdrs = {k.lower(): v for k, v in (headers or {}).items()}
    if method == 'OPTIONS':
        return 204, None, 'text/plain'
    if method == 'GET' and p == '/':
        page = web_ui.render_public_home(summarize_usage_log(), hosted=_hosted_mode(), tool_count=len(TOOLS))
        return 200, page, 'text/html; charset=utf-8'
    if method == 'GET' and p == '/demo':
        return 200, web_ui.render_demo_page(live_mcp=True), 'text/html; charset=utf-8'
    if method == 'GET' and p == '/dashboard':
        return 200, web_ui.render_dashboard_page(), 'text/html; charset=utf-8'
    if method == 'GET' and p == '/health':
        return 200, {
            'status': 'ok', 'server': 'behavior-benchmarks', 'version': '3.0.0',
            'tools': len(TOOLS), 'hosted_mode': _hosted_mode(), 'mcp_endpoint': '/mcp',
        }, 'application/json; charset=utf-8'
    if method == 'GET' and p == '/stats':
        token = os.environ.get('BB_MCP_STATS_TOKEN', '').strip()
        if not token or hdrs.get('authorization') != f'Bearer {token}':
            return 403, {'error': 'Set BB_MCP_STATS_TOKEN and pass Authorization: Bearer <token>'}, 'application/json; charset=utf-8'
        return 200, summarize_usage_log(), 'application/json; charset=utf-8'
    if method == 'POST' and p == '/mcp':
        if len(body) > 256 * 1024:
            return 413, {'error': 'Request body too large (max 256 KB)'}, 'application/json; charset=utf-8'
        try:
            msg = json.loads(body.decode('utf-8', 'replace'))
        except json.JSONDecodeError as exc:
            return 400, {'jsonrpc': '2.0', 'id': None, 'error': {'code': -32700, 'message': f'Parse error: {exc}'}}, 'application/json; charset=utf-8'
        resp = handle_request(msg)
        return (202, None, 'text/plain') if resp is None else (200, resp, 'application/json; charset=utf-8')
    return 404, {'error': 'Use GET /, GET /demo, GET /dashboard, GET /health, GET /stats, or POST /mcp'}, 'application/json; charset=utf-8'


def make_http_server(host='127.0.0.1', port=8765):
    """Create a zero-dependency Streamable HTTP MCP + Web Dashboard server."""
    class _MCPHandler(http.server.BaseHTTPRequestHandler):
        def _dispatch(self, method):
            length = int(self.headers.get('Content-Length') or 0)
            body = self.rfile.read(min(length, 300 * 1024)) if length > 0 else b''
            code, payload, ctype = handle_http_request(method, self.path, body=body, headers=dict(self.headers.items()))
            self.send_response(code)
            self.send_header('Access-Control-Allow-Origin', '*')
            self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
            self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization, Mcp-Session-Id')
            if payload is not None:
                raw = payload.encode('utf-8') if isinstance(payload, str) else json.dumps(payload, ensure_ascii=False).encode('utf-8')
                self.send_header('Content-Type', ctype)
                self.send_header('Content-Length', str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)
            else:
                self.end_headers()

        def do_OPTIONS(self): self._dispatch('OPTIONS')
        def do_GET(self): self._dispatch('GET')
        def do_POST(self): self._dispatch('POST')
        def log_message(self, fmt, *args): return

    return http.server.ThreadingHTTPServer((host, port), _MCPHandler)


def serve_http(host='0.0.0.0', port=None):
    p = int(port or os.environ.get('PORT') or 8765)
    srv = make_http_server(host=host, port=p)
    sys.stderr.write(f'behavior-benchmarks MCP Streamable HTTP listening on http://{host}:{p}/mcp (hosted={_hosted_mode()})\n')
    sys.stderr.flush()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()
    return 0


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
