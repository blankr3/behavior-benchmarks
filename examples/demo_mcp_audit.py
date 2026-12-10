"""Live 5-claim product audit via the zero-dependency MCP server (JSON-RPC 2.0 over stdio).

Demonstrates how any AI agent connected to `behavior-benchmarks` MCP answers 5 common
habit/coaching product assumptions directly from harmonized data in under a second.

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
    elapsed_ms = round((time.perf_counter() - t0) * 1000)
    resps = [json.loads(l) for l in out.strip().splitlines()]
    parsed = {}
    for resp in resps[1:]:
        txt = resp['result']['content'][0]['text']
        parsed[resp['id']] = {'_error': txt} if resp['result']['isError'] else json.loads(txt)
    return parsed, elapsed_ms


def run_audit():
    calls = [
        ('get_audited_findings', {'query': 'persistence'}),
        ('get_audited_findings', {'query': 'drink-less-susceptibility'}),
        ('get_audited_findings', {'query': 'survive'}),
        ('get_audited_findings', {'query': 'gym-team-pairs'}),
        ('get_coaching_insights', {'dataset': 'annomi'}),
        ('analyze_dataset', {'dataset': 'habit_automaticity_daily', 'mode': 'correlate',
                             'metric_x': 'measure:enjoyment', 'metric_y': 'measure:habit_automaticity'}),
        ('analyze_dataset', {'dataset': 'habit_automaticity_daily', 'mode': 'correlate',
                             'metric_x': 'measure:time_consistency', 'metric_y': 'measure:habit_automaticity'}),
        ('analyze_dataset', {'dataset': 'habit_automaticity_daily', 'mode': 'aggregate',
                             'kind': 'behavior', 'field_filters': {'value': 0}, 'group_by': 'barrier',
                             'value_field': 'value', 'limit': 10}),
    ]
    res, ms = run_mcp_batch(calls)

    f_pers = res[1]['findings'][0]
    f_susc = res[2]['findings'][0]
    f_surv = res[3]['findings'][0]
    f_team = res[4]['findings'][0]
    annomi = res[5]['listening_vs_advice_outcomes']['annomi']
    enjoy = res[6] if '_error' not in res[6] else None
    time_c = res[7] if '_error' not in res[7] else None
    barriers = {g['group']: (g['stats']['n'], g['n_units']) for g in res[8]['groups']} if '_error' not in res[8] else None

    return {
        'elapsed_ms': ms,
        'corpus': res[1]['corpus'],
        'persistence': {'number': f_pers['number'], 'confidence': f_pers['confidence']},
        'enjoyment_vs_auto': {'rho': enjoy['spearman_rho'], 'ci95': enjoy['spearman_ci95'], 'n': enjoy['n_units']} if enjoy else None,
        'time_vs_auto': {'rho': time_c['spearman_rho'], 'ci95': time_c['spearman_ci95'], 'n': time_c['n_units']} if time_c else None,
        'susceptibility': {'number': f_susc['number'], 'confidence': f_susc['confidence']},
        'fdr_survive': {'number': f_surv['number'], 'confidence': f_surv['confidence']},
        'gym_pairs': {'number': f_team['number'], 'confidence': f_team['confidence'], 'detail': f_team['detail']},
        'barriers': barriers,
        'annomi': annomi,
    }


def main():
    a = run_audit()
    print(f'Live MCP 5-Claim Audit completed in {a["elapsed_ms"]} ms '
          f'({a["corpus"]["datasets"]} studies, {a["corpus"]["events"]:,} events)\n')
    extra = (f'; enjoyment vs automaticity rho={a["enjoyment_vs_auto"]["rho"]:+.2f} vs time consistency rho={a["time_vs_auto"]["rho"]:+.2f}'
             if a['enjoyment_vs_auto'] else ' (run `bb fetch habit_automaticity_daily` for automaticity correlations)')
    print(f'1. Solo streaks: {a["persistence"]["number"]} weak-memory ({a["persistence"]["confidence"]}){extra}')
    print(f'2. Reminders for inactive users: {a["susceptibility"]["number"]} ({a["susceptibility"]["confidence"]}); '
          f'only {a["fdr_survive"]["number"]} randomized arms survive FDR ({a["fdr_survive"]["confidence"]})')
    print(f'3. 3-person groups: {a["gym_pairs"]["number"]} ({a["gym_pairs"]["confidence"]}) — {a["gym_pairs"]["detail"]}')
    b = a['barriers']
    if b:
        print(f'4. Why habits are missed (n=175, 9,416 days): Busy/no time={b.get("No time / busy / distracted")}, '
              f'Low motivation={b.get("Low motivation")}, Forgot={b.get("Forgot")}, Too difficult={b.get("Too difficult")}')
    else:
        print('4. Why habits are missed: run `bb fetch habit_automaticity_daily` to query 9,416 daily barrier rows live.')
    an = a['annomi']
    print(f'5. AI coach giving advice (annomi, n={an["conversations"]}): '
          f'advice rho={an["advice_vs_outcome_rho"]:+.2f} {an["advice_95"]} vs listening rho={an["listening_vs_outcome_rho"]:+.2f} {an["listening_95"]}')


if __name__ == '__main__':
    main()
