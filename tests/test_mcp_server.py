"""Tests for the zero-dependency stdio MCP server and adapter scaffolding."""
import json, os, sys, tempfile, unittest

H = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(H, '..')
if R not in sys.path:
    sys.path.insert(0, R)

from behavior_benchmarks import mcp_server, scaffold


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

    def test_scaffold_adapter_generates_valid_python(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = scaffold.scaffold_adapter('demo_work_diary', domain='workplace', out_dir=tmp)
            self.assertTrue(os.path.isfile(p))
            code = open(p, encoding='utf-8').read()
            compile(code, p, 'exec')
            self.assertIn("DS, DOMAIN = 'demo_work_diary', 'workplace'", code)


if __name__ == '__main__':
    unittest.main()
