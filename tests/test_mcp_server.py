"""Tests for the zero-dependency stdio MCP server and adapter scaffolding."""
import json, os, sys, tempfile, unittest

H = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(H, '..')
if R not in sys.path:
    sys.path.insert(0, R)

from behavior_benchmarks import mcp_install, mcp_server, scaffold


class MCPServerTests(unittest.TestCase):
    def test_initialize_and_tools_list(self):
        r1 = mcp_server.handle_request({'jsonrpc': '2.0', 'id': 1, 'method': 'initialize', 'params': {}})
        self.assertEqual(r1['result']['serverInfo']['name'], 'behavior-benchmarks')
        r2 = mcp_server.handle_request({'jsonrpc': '2.0', 'id': 2, 'method': 'tools/list'})
        names = {t['name'] for t in r2['result']['tools']}
        self.assertTrue({'list_datasets', 'get_dataset_card', 'sample_events', 'get_audited_findings',
                         'validate_and_fingerprint', 'scaffold_new_adapter'} <= names)

    def test_list_sample_and_findings_tools(self):
        r = mcp_server.handle_request({
            'jsonrpc': '2.0', 'id': 3, 'method': 'tools/call',
            'params': {'name': 'list_datasets', 'arguments': {'commercial_only': True, 'domain': 'workplace'}},
        })
        self.assertFalse(r['result']['isError'])
        data = json.loads(r['result']['content'][0]['text'])
        self.assertEqual([d['name'] for d in data['datasets']], ['illinois_wellness'])

        r2 = mcp_server.handle_request({
            'jsonrpc': '2.0', 'id': 4, 'method': 'tools/call',
            'params': {'name': 'sample_events', 'arguments': {'name': 'mayhugh_alcohol_ema', 'kind': 'intention', 'limit': 3}},
        })
        self.assertFalse(r2['result']['isError'])
        ev_data = json.loads(r2['result']['content'][0]['text'])
        self.assertEqual(ev_data['count'], 3)
        self.assertEqual(ev_data['events'][0]['op'], '<=')

        r3 = mcp_server.handle_request({
            'jsonrpc': '2.0', 'id': 5, 'method': 'tools/call',
            'params': {'name': 'get_audited_findings', 'arguments': {'confidence': 'high'}},
        })
        self.assertFalse(r3['result']['isError'])
        f_data = json.loads(r3['result']['content'][0]['text'])
        self.assertEqual(f_data['count'], 3)
        self.assertIn('cited_datasets_commercial_ok', f_data['findings'][0])

        # Keyword query + per-study commercial_ok enrichment
        r4 = mcp_server.handle_request({
            'jsonrpc': '2.0', 'id': 6, 'method': 'tools/call',
            'params': {'name': 'get_audited_findings', 'arguments': {'query': 'workplace', 'include_studies': True}},
        })
        self.assertFalse(r4['result']['isError'])
        q_data = json.loads(r4['result']['content'][0]['text'])
        self.assertGreaterEqual(q_data['count'], 1)
        iw = [f for f in q_data['findings'] if f['id'] == 'illinois-wellness-rct'][0]
        self.assertIs(iw['cited_datasets_commercial_ok']['illinois_wellness'], True)
        self.assertIs(iw['studies'][0]['commercial_ok'], True)
        self.assertEqual(iw['studies'][0]['license'], 'CC0-1.0')

    def test_scaffold_adapter_generates_valid_python(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = scaffold.scaffold_adapter('demo_work_diary', domain='workplace', out_dir=tmp)
            self.assertTrue(os.path.isfile(p))
            with open(p, encoding='utf-8') as f:
                code = f.read()
            compile(code, p, 'exec')
            self.assertIn("DS, DOMAIN = 'demo_work_diary', 'workplace'", code)

    def test_mcp_installer_auto_merge_and_uninstall(self):
        with tempfile.TemporaryDirectory() as tmp:
            # Simulate an existing Antigravity config with another MCP server
            ag_cfg = os.path.join(tmp, '.gemini', 'config', 'mcp_config.json')
            os.makedirs(os.path.dirname(ag_cfg), exist_ok=True)
            with open(ag_cfg, 'w', encoding='utf-8') as f:
                json.dump({'mcpServers': {'other-tool': {'command': 'echo'}}, 'extraKey': True}, f)

            # Dry run leaves file untouched
            dry = mcp_install.install(client='auto', home=tmp, dry_run=True)
            self.assertEqual([(r['client'], r['action']) for r in dry], [('antigravity', 'installed')])
            with open(ag_cfg, encoding='utf-8') as f:
                self.assertNotIn('behavior-benchmarks', json.load(f)['mcpServers'])

            # Real install merges safely and preserves existing servers + top-level keys
            res = mcp_install.install(client='auto', home=tmp)
            self.assertEqual([(r['client'], r['action']) for r in res], [('antigravity', 'installed')])
            with open(ag_cfg, encoding='utf-8') as f:
                saved = json.load(f)
            self.assertTrue(saved['extraKey'])
            self.assertIn('other-tool', saved['mcpServers'])
            self.assertIn('behavior-benchmarks', saved['mcpServers'])
            self.assertEqual(saved['mcpServers']['behavior-benchmarks']['command'], 'python3')

            # Idempotent re-install
            res2 = mcp_install.install(client='auto', home=tmp)
            self.assertEqual(res2[0]['action'], 'unchanged')

            # Status reports installed
            st = {r['client']: r for r in mcp_install.status(home=tmp)}
            self.assertTrue(st['antigravity']['installed'])
            self.assertFalse(st['cursor']['detected'])

            # Uninstall removes only behavior-benchmarks
            un = mcp_install.uninstall(client='auto', home=tmp)
            self.assertEqual(un[0]['action'], 'removed')
            with open(ag_cfg, encoding='utf-8') as f:
                after = json.load(f)
            self.assertIn('other-tool', after['mcpServers'])
            self.assertNotIn('behavior-benchmarks', after['mcpServers'])


if __name__ == '__main__':
    unittest.main()
