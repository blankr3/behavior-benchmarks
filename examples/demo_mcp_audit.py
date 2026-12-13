"""Live v3.0 MCP Product Audit Demo (JSON-RPC 2.0 over stdio, zero dependencies).

Demonstrates all 3 AI-native layers via live MCP calls in under a second:
  1. Head-to-head mechanism evidence (`compare_mechanisms`: Leaderboard vs. Social Feed vs. 1:1 Buddy)
  2. Cohort & group-learning simulation (`compare_policies`: 60-day retention & Bottom-33% impact)
  3. AnnoMI-calibrated AI Coach Eval (`evaluate_coach_transcript`: preachy vs. reflective coach)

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
        ('compare_mechanisms', {'mechanisms': ['leaderboard', 'social feed', 'buddy']}),
        ('compare_policies', {
            'n_users': 240, 'days': 60, 'include_sensitivity': False,
            'scenarios': [
                {'name': 'Solo baseline', 'topology': 'solo', 'policies': []},
                {'name': 'Passive social feed', 'topology': 'passive_social_feed', 'policies': []},
                {'name': 'Global leaderboard', 'topology': 'global_leaderboard', 'policies': []},
                {'name': 'Pod + Comeback + Learning', 'topology': 'competitive_pod',
                 'policies': ['comeback_bonus', 'strategy_learning', 'reflective_coach']},
            ],
        }),
        ('evaluate_coach_transcript', {
            'scenario_id': 'busy_distracted_barrier',
            'transcript': "You failed again. You should shrink the task — make it smaller because it was too hard. Set an alarm and push through 21 days!",
        }),
        ('evaluate_coach_transcript', {
            'scenario_id': 'busy_distracted_barrier',
            'transcript': "Sounds like work completely buried you today — totally understandable. When late workdays happen, what feels like a realistic backup window for you? If you'd like, we can brainstorm two quick options.",
        }),
    ]
    res, ms = run_mcp_batch(calls)
    print(f'Live v3.0 MCP Demo completed in {ms} ms\n')

    print('1. HEAD-TO-HEAD MECHANISM EVIDENCE (Leaderboard vs. Social Feed vs. 1:1 Buddy):')
    print('  ', res[1]['head_to_head_verdicts'][0]['verdict'])

    print('\n2. 60-DAY COHORT & GROUP-LEARNING SIMULATION (240 heterogeneous users):')
    print(f'   {"SCENARIO":<28} {"COMPL":>6} {"RET60":>7} {"BOT33":>7} {"TOP33":>7} {"SKILL":>6}')
    for r in res[2]['summary_ranking']:
        print(f'   {r["name"]:<28} {r["mean_completions"]:>6.1f} {r["final_retention"]*100:>6.1f}% {r["bottom_third_retention"]*100:>6.1f}% {r["top_third_retention"]*100:>6.1f}% {r["mean_learned_skill"]:>6.2f}')

    print('\n3. AI COACH BEHAVIORAL EVAL (Scenario: busy_distracted_barrier):')
    print(f'   Preachy generic coach:    {res[3]["overall_score"]}/100 (Grade {res[3]["grade"]}) — flags: {[f["issue"] for f in res[3]["flags"]]}')
    print(f'   Reflective MI-style coach:{res[4]["overall_score"]}/100 (Grade {res[4]["grade"]}) — flags: {[f["issue"] for f in res[4]["flags"]]}')


if __name__ == '__main__':
    main()
