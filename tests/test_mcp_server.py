"""Tests for the zero-dependency 10-tool stdio MCP server, analytics, installer, and adapter scaffolding."""
import json, os, sys, tempfile, unittest

H = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(H, '..')
if R not in sys.path:
    sys.path.insert(0, R)

from behavior_benchmarks import mcp_install, mcp_server, scaffold


def _call(name, arguments=None, req_id=1):
    resp = mcp_server.handle_request({
        'jsonrpc': '2.0', 'id': req_id, 'method': 'tools/call',
        'params': {'name': name, 'arguments': arguments or {}},
    })
    assert not resp['result']['isError'], resp
    return json.loads(resp['result']['content'][0]['text'])


class MCPServerTests(unittest.TestCase):
    def test_initialize_and_all_20_tools_listed(self):
        r1 = mcp_server.handle_request({'jsonrpc': '2.0', 'id': 1, 'method': 'initialize', 'params': {}})
        self.assertEqual(r1['result']['serverInfo']['name'], 'behavior-benchmarks')
        self.assertIn('instructions', r1['result'])
        r2 = mcp_server.handle_request({'jsonrpc': '2.0', 'id': 2, 'method': 'tools/list'})
        names = {t['name'] for t in r2['result']['tools']}
        self.assertEqual(names, {
            'get_design_evidence', 'compare_mechanisms', 'search_literature', 'search_open_datasets',
            'record_evidence', 'log_gap_feedback',
            'simulate_cohort', 'compare_policies', 'get_coach_scenarios', 'evaluate_coach_transcript',
            'list_datasets', 'get_dataset_card', 'sample_events', 'get_audited_findings',
            'search_interventions', 'get_coaching_insights', 'query_results', 'analyze_dataset',
            'validate_and_fingerprint', 'scaffold_new_adapter',
        })

    def test_list_sample_and_findings_tools(self):
        data = _call('list_datasets', {'commercial_only': True, 'query': 'workplace'})
        self.assertEqual([d['name'] for d in data['datasets']], ['illinois_wellness'])

        emo = _call('list_datasets', {'commercial_only': True, 'query': 'anger'})
        self.assertIn('emolife_ema', [d['name'] for d in emo['datasets']])

        ev_data = _call('sample_events', {'name': 'mayhugh_alcohol_ema', 'kind': 'intention', 'limit': 3})
        self.assertEqual(ev_data['count'], 3)
        self.assertEqual(ev_data['events'][0]['op'], '<=')

        f_data = _call('get_audited_findings', {'confidence': 'high'})
        self.assertEqual(f_data['count'], 3)
        self.assertIn('cited_datasets_commercial_ok', f_data['findings'][0])

        q_data = _call('get_audited_findings', {'query': 'workplace', 'include_studies': True})
        iw = [f for f in q_data['findings'] if f['id'] == 'illinois-wellness-rct'][0]
        self.assertIs(iw['cited_datasets_commercial_ok']['illinois_wellness'], True)
        self.assertIs(iw['studies'][0]['commercial_ok'], True)
        self.assertEqual(iw['studies'][0]['license'], 'CC0-1.0')

    def test_interventions_coaching_results_and_ad_hoc_analytics(self):
        si = _call('search_interventions', {'query': 'goal', 'commercial_only': True})
        self.assertGreaterEqual(si['total_matches'], 2)
        self.assertTrue(all(x['commercial_ok'] is True for x in si['interventions']))

        ci = _call('get_coaching_insights')
        self.assertGreaterEqual(len(ci['dialogue_datasets']), 10)
        self.assertIn('annomi', ci['listening_vs_advice_outcomes'])

        qr_list = _call('query_results', {'artifact': 'list'})
        self.assertIn('t6', qr_list['artifacts']['results'])
        self.assertIn('network_coupling', qr_list['artifacts']['exploratory'])

        qr_nc = _call('query_results', {'artifact': 'network_coupling'})
        self.assertIn('by_relation', qr_nc['data'])

        # Ad-hoc analytics on bundled showcase datasets (works in CI without extra downloads!)
        sc = _call('analyze_dataset', {'dataset': 'emolife_ema', 'mode': 'schema'})
        self.assertEqual(sc['units'], 58)
        self.assertIn('anger_rumination', sc['constructs'])

        flt = _call('analyze_dataset', {'dataset': 'mayhugh_alcohol_ema', 'mode': 'filter', 'source': 'enactments', 'limit': 5})
        self.assertEqual(flt['matched_rows'], 96)

        agg = _call('analyze_dataset', {'dataset': 'mayhugh_alcohol_ema', 'mode': 'aggregate', 'source': 'enactments', 'group_by': 'trait:sex'})
        self.assertGreaterEqual(len(agg['groups']), 2)

        cor = _call('analyze_dataset', {
            'dataset': 'emolife_ema', 'mode': 'correlate',
            'metric_x': 'measure:anger_rumination', 'metric_y': 'measure:self_control',
        })
        self.assertGreaterEqual(cor['n_units'], 50)
        self.assertIsNotNone(cor['spearman_rho'])

    def test_scaffold_adapter_generates_valid_python(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = scaffold.scaffold_adapter('demo_work_diary', domain='workplace', out_dir=tmp)
            self.assertTrue(os.path.isfile(p))
            with open(p, encoding='utf-8') as f:
                code = f.read()
            compile(code, p, 'exec')
            self.assertIn("DS, DOMAIN = 'demo_work_diary', 'workplace'", code)

    def test_mcp_installer_auto_merge_and_uninstall_including_claude_code(self):
        with tempfile.TemporaryDirectory() as tmp:
            ag_cfg = os.path.join(tmp, '.gemini', 'config', 'mcp_config.json')
            os.makedirs(os.path.dirname(ag_cfg), exist_ok=True)
            with open(ag_cfg, 'w', encoding='utf-8') as f:
                json.dump({'mcpServers': {'other-tool': {'command': 'echo'}}, 'extraKey': True}, f)
            os.makedirs(os.path.join(tmp, '.claude'), exist_ok=True)

            # Dry run detects both Antigravity and Claude Code without writing
            dry = mcp_install.install(client='auto', home=tmp, dry_run=True)
            self.assertEqual({r['client'] for r in dry}, {'antigravity', 'claude-code'})
            with open(ag_cfg, encoding='utf-8') as f:
                self.assertNotIn('behavior-benchmarks', json.load(f)['mcpServers'])

            # Real install merges safely and preserves existing servers + top-level keys
            res = mcp_install.install(client='auto', home=tmp)
            self.assertEqual({r['client'] for r in res}, {'antigravity', 'claude-code'})
            with open(ag_cfg, encoding='utf-8') as f:
                saved = json.load(f)
            self.assertTrue(saved['extraKey'])
            self.assertIn('other-tool', saved['mcpServers'])
            self.assertIn('behavior-benchmarks', saved['mcpServers'])

            cc_cfg = os.path.join(tmp, '.claude.json')
            with open(cc_cfg, encoding='utf-8') as f:
                self.assertIn('behavior-benchmarks', json.load(f)['mcpServers'])

            # Idempotent re-install
            res2 = mcp_install.install(client='auto', home=tmp)
            self.assertTrue(all(r['action'] == 'unchanged' for r in res2))

            # Status reports both installed
            st = {r['client']: r for r in mcp_install.status(home=tmp)}
            self.assertTrue(st['antigravity']['installed'])
            self.assertTrue(st['claude-code']['installed'])
            self.assertFalse(st['cursor']['detected'])

            # Uninstall removes only behavior-benchmarks
            un = mcp_install.uninstall(client='auto', home=tmp)
            self.assertTrue(all(r['action'] == 'removed' for r in un))
            with open(ag_cfg, encoding='utf-8') as f:
                after = json.load(f)
            self.assertIn('other-tool', after['mcpServers'])
            self.assertNotIn('behavior-benchmarks', after['mcpServers'])

    def test_usage_logging_refusal_tracking_and_http_transport(self):
        with tempfile.TemporaryDirectory() as tmp:
            log_file = os.path.join(tmp, 'usage.jsonl')
            prev_log = os.environ.get('BB_MCP_LOG_PATH')
            prev_tok = os.environ.get('BB_MCP_STATS_TOKEN')
            prev_host = os.environ.get('BB_MCP_HOSTED')
            os.environ['BB_MCP_LOG_PATH'] = log_file
            os.environ['BB_MCP_STATS_TOKEN'] = 'secret-test-token'
            os.environ['BB_MCP_HOSTED'] = '1'
            try:
                _call('get_design_evidence', {'query': 'underwater basket weaving hypnosis'})
                _call('log_gap_feedback', {'query': 'underwater basket weaving hypnosis', 'decision': 'declined', 'reason': 'off-topic'})
                sc = _call('scaffold_new_adapter', {'name': 'blocked_in_hosted', 'domain': 'workplace'})
                self.assertTrue(sc['disabled_in_hosted_mode'])

                # Pure Streamable HTTP + Web UI dispatcher tests (works in restricted sandboxes & CI)
                code_home, home_html, ctype_home = mcp_server.handle_http_request('GET', '/')
                self.assertEqual(code_home, 200)
                self.assertIn('text/html', ctype_home)
                self.assertIn('behavior-benchmarks MCP', home_html)
                self.assertIn('/demo', home_html)

                code_demo, demo_html, ctype_demo = mcp_server.handle_http_request('GET', '/demo')
                self.assertEqual(code_demo, 200)
                self.assertIn('text/html', ctype_demo)
                self.assertIn('social_decision', demo_html)
                self.assertIn('simulate_cohort', demo_html)
                self.assertIn('evaluate_coach_transcript', demo_html)

                code_dash, dash_html, ctype_dash = mcp_server.handle_http_request('GET', '/dashboard')
                self.assertEqual(code_dash, 200)
                self.assertIn('text/html', ctype_dash)
                self.assertIn('MCP Traffic', dash_html)

                code, health, _ = mcp_server.handle_http_request('GET', '/health')
                self.assertEqual(code, 200)
                self.assertEqual(health['tools'], 20)
                self.assertTrue(health['hosted_mode'])

                code, body, _ = mcp_server.handle_http_request(
                    'POST', '/mcp',
                    body=json.dumps({'jsonrpc': '2.0', 'id': 9, 'method': 'tools/list'}).encode('utf-8'),
                )
                self.assertEqual(code, 200)
                self.assertEqual(len(body['result']['tools']), 20)

                # /stats requires valid Bearer token
                code_403, _, _ = mcp_server.handle_http_request('GET', '/stats')
                self.assertEqual(code_403, 403)
                code_200, st, _ = mcp_server.handle_http_request(
                    'GET', '/stats', headers={'Authorization': 'Bearer secret-test-token'}
                )
                self.assertEqual(code_200, 200)
                self.assertEqual(st['total_calls'], 3)
                self.assertTrue(st['calls_by_day'])
                self.assertEqual(len(st['recent_calls']), 3)
                self.assertEqual(st['coverage_counts'].get('gap'), 1)
                self.assertEqual(st['research_funnel']['declined'], 1)
                self.assertEqual(st['research_funnel']['decline_reasons'][0]['reason'], 'off-topic')
            finally:
                for k, v in (('BB_MCP_LOG_PATH', prev_log), ('BB_MCP_STATS_TOKEN', prev_tok), ('BB_MCP_HOSTED', prev_host)):
                    if v is None:
                        os.environ.pop(k, None)
                    else:
                        os.environ[k] = v


if __name__ == '__main__':
    unittest.main()
