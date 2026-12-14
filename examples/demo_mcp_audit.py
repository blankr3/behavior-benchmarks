"""Live Local MCP Data Server Demo (JSON-RPC 2.0 over stdio, zero dependencies).

Demonstrates querying the 53 harmonized datasets & audited empirical findings over stdio MCP:
  1. List commercial-cleared datasets (`list_datasets`)
  2. Query raw-data audited findings (`get_audited_findings`)
  3. Search randomized behavioral intervention arms (`search_interventions`)
  4. Run a live person-level correlation on raw Schema v2 JSONL events (`analyze_dataset`)

Run:
  python3 -I examples/demo_mcp_audit.py
"""
import json, os, subprocess, sys, time

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run_mcp_batch(calls):
    reqs = [{'jsonrpc': '2.0', 'id': 0, 'method': 'initialize', 'params': {}}]
    for i, (tool, args) in enumerate(calls, 1):
        reqs.append({'jsonrpc': '2.0', 'id': i, 'method': 'tools/call', 'params': {'name': tool, 'arguments': args}})
    env = {**os.environ, 'PYTHONPATH': R}
    t0 = time.perf_counter()
    out = subprocess.check_output(
        [sys.executable, '-m', 'behavior_benchmarks.mcp_server'],
        input='\n'.join(json.dumps(r) for r in reqs) + '\n',
        text=True, cwd='/tmp', env=env,
    )
    ms = round((time.perf_counter() - t0) * 1000)
    resps = [json.loads(l) for l in out.strip().splitlines()]
    parsed = {}
    for resp in resps[1:]:
        assert not resp['result']['isError'], resp
        parsed[resp['id']] = json.loads(resp['result']['content'][0]['text'])
    return parsed, ms


def main():
    calls = [
        ('list_datasets', {'commercial_only': True}),
        ('get_audited_findings', {'query': 'automaticity'}),
        ('search_interventions', {'query': 'goal', 'commercial_only': True, 'limit': 5}),
        ('analyze_dataset', {
            'dataset': 'emolife_ema', 'mode': 'correlate',
            'metric_x': 'measure:anger_rumination', 'metric_y': 'measure:self_control',
        }),
    ]
    res, ms = run_mcp_batch(calls)
    print(f'Local stdio MCP query batch completed in {ms} ms\n')
    print(f"1. Commercial-cleared datasets in catalog: {res[1]['count']}")
    f0 = res[2]['findings'][0]
    print(f"2. Raw-data audited finding [{f0['id']}]: {f0['number']} — {f0['claim']}")
    print(f"3. Commercial-cleared randomized goal arms found: {res[3]['total_matches']}")
    c = res[4]
    print(f"4. Live emolife_ema correlation (n={c['n_units']}): anger_rumination vs self_control rho = {c['spearman_rho']:+.3f} (95% CI {c['spearman_ci95']})")


if __name__ == '__main__':
    main()
