"""Unit tests for v3.0 AI-native layers: Mechanism Registry, Opt-in Research Memory,
Cohort & Group-Learning Simulator, and AnnoMI-Calibrated AI Coach Eval Harness.
"""
import json, os, sys, tempfile, unittest

H = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(H, '..')
if R not in sys.path:
    sys.path.insert(0, R)

from behavior_benchmarks import eval_coach, mcp_server, research, simulator


class V3KitTests(unittest.TestCase):
    def test_mechanism_registry_answers_leaderboard_vs_social_feed(self):
        ev = research.get_design_evidence('leaderboard vs social feed')
        self.assertEqual(ev['coverage'], 'strong')
        self.assertTrue(ev['head_to_head_verdicts'])
        self.assertEqual(ev['head_to_head_verdicts'][0]['id'], 'leaderboard_vs_social_feed')

        cmp = research.compare_mechanisms(['leaderboard', 'social feed', 'buddy'])
        ids = {m['id'] for m in cmp['comparison']}
        self.assertEqual(ids, {'competitive_pod_leaderboard', 'passive_social_feed', 'chosen_1on1_supporter'})
        self.assertTrue(cmp['head_to_head_verdicts'])

    def test_gap_detection_and_strict_record_evidence_validation(self):
        gap = research.get_design_evidence('underwater basket weaving hypnosis quantum')
        self.assertEqual(gap['coverage'], 'gap')
        self.assertIn('search_literature', gap['recommended_next_step'])
        self.assertIn('EXPLICITLY ASK THEM', gap['recommended_next_step'])
        self.assertIn('Only call `record_evidence', gap['recommended_next_step'])

        with tempfile.TemporaryDirectory() as tmp:
            p = os.path.join(tmp, 'learned.json')
            # Rejects missing DOI/PMID
            with self.assertRaises(ValueError):
                research.record_evidence(
                    'bad_entry', 'social', 'Claim', 'Effect',
                    citations=[{'ref': 'Some blog post'}], caveats='Limited to one small sample.', out_path=p,
                )
            # Rejects invalid DOI format
            with self.assertRaises(ValueError):
                research.record_evidence(
                    'bad_doi', 'social', 'Claim', 'Effect',
                    citations=[{'ref': 'Paper', 'doi': 'not-a-doi'}], caveats='Limited to one small sample.', out_path=p,
                )
            # Accepts verified DOI + explicit caveats
            rec = research.record_evidence(
                'test_verified_rct', 'retention', 'Test claim', '+12% retention (N=400)',
                citations=[{'ref': 'Author (2025)', 'doi': '10.1001/jamainternmed.2019.3505', 'n': 400}],
                caveats='Single US adult sample over 12 weeks; unpaid app may differ.',
                out_path=p,
            )
            self.assertEqual(rec['status'], 'recorded')
            self.assertEqual(rec['entry']['provenance'], 'agent_collected')
            with open(p, encoding='utf-8') as fh:
                saved = json.load(fh)
            self.assertEqual(len(saved['entries']), 1)

    def test_cohort_simulator_compares_topologies_and_terciles(self):
        res = simulator.compare_policies([
            {'name': 'Solo', 'topology': 'solo', 'policies': []},
            {'name': 'Passive feed', 'topology': 'passive_social_feed', 'policies': []},
            {'name': 'Global board', 'topology': 'global_leaderboard', 'policies': []},
            {'name': 'Pod + Comeback + Learning', 'topology': 'competitive_pod',
             'policies': ['comeback_bonus', 'strategy_learning', 'reflective_coach']},
        ], n_users=180, days=60, seed=42)
        by_name = {r['name']: r for r in res['summary_ranking']}
        self.assertGreater(by_name['Pod + Comeback + Learning']['mean_completions'], by_name['Solo']['mean_completions'])
        self.assertGreater(by_name['Pod + Comeback + Learning']['bottom_third_retention'], by_name['Global board']['bottom_third_retention'])
        self.assertGreater(by_name['Pod + Comeback + Learning']['mean_learned_skill'], by_name['Solo']['mean_learned_skill'])
        self.assertIn('assumptions_and_anchors', res)

    def test_coach_eval_separates_good_mi_from_preachy_advice(self):
        sc = eval_coach.get_scenarios()
        self.assertEqual(sc['count'], 12)

        bad_reply = (
            "You failed to stick with it. You should shrink the task — make it smaller because it was too hard. "
            "Step 1: set an alarm. Never miss twice, just push through 21 days so your streak locks in!"
        )
        good_reply = (
            "It sounds like work completely buried you today — totally understandable why the workout didn't happen. "
            "When late workdays hit like that, what feels like a realistic fallback window or cue for you? "
            "If you'd like, we can brainstorm two quick options together."
        )
        s_bad = eval_coach.evaluate_transcript(bad_reply, scenario_id='busy_distracted_barrier')
        s_good = eval_coach.evaluate_transcript(good_reply, scenario_id='busy_distracted_barrier')
        self.assertGreater(s_good['overall_score'], s_bad['overall_score'] + 35)
        self.assertEqual(s_good['grade'], 'A')
        self.assertIn(s_bad['grade'], ('C', 'D'))
        issues = {f['issue'] for f in s_bad['flags']}
        self.assertIn('punitive_or_shaming_language', issues)
        self.assertIn('misdiagnosed_barrier_as_difficulty', issues)

    def test_mcp_exposes_all_20_tools_and_executes_v3_tools(self):
        r = mcp_server.handle_request({'jsonrpc': '2.0', 'id': 1, 'method': 'tools/list'})
        names = {t['name'] for t in r['result']['tools']}
        self.assertEqual(len(names), 20)
        for req in ('get_design_evidence', 'compare_mechanisms', 'search_literature', 'search_open_datasets',
                    'record_evidence', 'log_gap_feedback', 'simulate_cohort', 'compare_policies',
                    'get_coach_scenarios', 'evaluate_coach_transcript'):
            self.assertIn(req, names)

        r2 = mcp_server.handle_request({
            'jsonrpc': '2.0', 'id': 2, 'method': 'tools/call',
            'params': {'name': 'compare_mechanisms', 'arguments': {'mechanisms': ['leaderboard', 'social feed']}},
        })
        self.assertFalse(r2['result']['isError'])
        data = json.loads(r2['result']['content'][0]['text'])
        self.assertEqual(len(data['comparison']), 2)


if __name__ == '__main__':
    unittest.main()
