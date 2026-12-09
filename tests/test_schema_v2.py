"""Schema v2, derive v2 (abstinence targets & t_exact), license classification, and CLI tests.
python3 -I tests/test_schema_v2.py
"""
import io, os, sys, unittest
from contextlib import redirect_stdout

H = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(H, '..')
if R not in sys.path:
    sys.path.insert(0, R)

import behavior_benchmarks as bb
from behavior_benchmarks import cli, derive, load, schema


class SchemaV2Tests(unittest.TestCase):
    def test_new_v2_kinds_pass_validation(self):
        rows = [
            schema.ev('demo', 'work', 'u1', 0.0, 0, 'person', traits={'age_band': '30-39', 'role': 'engineer'}),
            schema.ev('demo', 'work', 'u1', 0.5, 1, 'edge', target_unit='demo:u2', relation='buddy', weight=1.0),
            schema.ev('demo', 'work', 'u1', 0.0, 2, 'observation', status='active', start_t=0.0, end_t=14.0, channel='wearable'),
            schema.ev('demo', 'work', 'u1', 14.0, 3, 'observation', status='censored'),
        ]
        for r in rows:
            self.assertIsNone(schema.check(r, set(), set(), set(), strict_taxonomy=False), r)

    def test_strict_type_and_range_checks(self):
        base = schema.ev('demo', 'health', 'u1', 1.25, 0, 'prompt', prompted=True, p_prompt=0.5)
        self.assertIsNone(schema.check(base, set(), set(), set(), strict_taxonomy=False))

        bad_p = {**base, 'p_prompt': 1.5}
        self.assertIn('p_prompt', schema.check(bad_p, set(), set(), set(), strict_taxonomy=False))

        bad_t = {**base, 't': float('nan')}
        self.assertIn('t must be', schema.check(bad_t, set(), set(), set(), strict_taxonomy=False))

        bad_edge = schema.ev('demo', 'health', 'u1', 0, 0, 'edge', relation='peer')
        self.assertIn('target_unit', schema.check(bad_edge, set(), set(), set(), strict_taxonomy=False))

        bad_obs = schema.ev('demo', 'health', 'u1', 0, 0, 'observation', status='bogus')
        self.assertIn('observation.status', schema.check(bad_obs, set(), set(), set(), strict_taxonomy=False))

        bad_op = schema.ev('demo', 'health', 'u1', 0, 0, 'intention', behavior='alcohol.drinks',
                           target=0, unit_of_measure='drinks', horizon='day', set_by='self', op='!=')
        self.assertIn('intention.op', schema.check(bad_op, {'alcohol.drinks'}, set(), set()))

    def test_abstinence_target_zero_and_t_exact_preserved(self):
        rows = [
            schema.ev('quit', 'alcohol', 'u1', 0.25, 0, 'intention', behavior='alcohol.drinks',
                      target=0, op='<=', unit_of_measure='drinks', horizon='day', set_by='self'),
            schema.ev('quit', 'alcohol', 'u1', 0.85, 1, 'behavior', behavior='alcohol.drinks',
                      value=0, unit_of_measure='drinks', source='self_report', window='day'),
            schema.ev('quit', 'alcohol', 'u1', 1.30, 2, 'intention', behavior='alcohol.drinks',
                      target=0, op='<=', unit_of_measure='drinks', horizon='day', set_by='self'),
            schema.ev('quit', 'alcohol', 'u1', 1.90, 3, 'behavior', behavior='alcohol.drinks',
                      value=2, unit_of_measure='drinks', source='self_report', window='day'),
            # Backward compat: default op='>=' still ignores target == 0
            schema.ev('quit', 'alcohol', 'u1', 2.10, 4, 'intention', behavior='alcohol.drinks',
                      target=0, unit_of_measure='drinks', horizon='day', set_by='self'),
            schema.ev('quit', 'alcohol', 'u1', 2.50, 5, 'behavior', behavior='alcohol.drinks',
                      value=0, unit_of_measure='drinks', source='self_report', window='day'),
        ]
        en = derive.enactments(rows)
        self.assertEqual(len(en), 2)
        self.assertTrue(en[0]['enacted'])
        self.assertFalse(en[1]['enacted'])
        self.assertEqual(en[0]['t_exact'], 0.25)
        self.assertEqual(en[1]['t_exact'], 1.30)
        self.assertEqual(en[0]['op'], '<=')
        self.assertEqual(en[0]['intention_class'], 'self_goal')

    def test_asks_preserves_t_exact(self):
        rows = [
            schema.ev('ext', 'health', 'u1', 2.75, 0, 'report', asked_by='app', answered=True, within='1 hour'),
        ]
        a = derive.asks(rows)
        self.assertEqual(len(a), 1)
        self.assertEqual(a[0]['day'], 2)
        self.assertEqual(a[0]['t_exact'], 2.75)

    def test_commercial_license_classification(self):
        self.assertIs(load.commercial_ok('CC-BY-4.0'), True)
        self.assertIs(load.commercial_ok('CC0-1.0'), True)
        self.assertIs(load.commercial_ok('Apache-2.0'), True)
        self.assertIs(load.commercial_ok('CC-BY-NC-4.0'), False)
        self.assertIs(load.commercial_ok('academic use only (UCSD Book Graph terms)'), False)
        self.assertEqual(load.commercial_ok('none stated on figshare'), 'unknown')
        self.assertEqual(load.commercial_ok('public domain per the paper; no license file'), 'unknown')
        self.assertIs(load.commercial_ok('per study: CC-BY-4.0, CC-BY-NC-4.0'), False)
        comm = load.names(commercial_only=True)
        self.assertIn('lifesnaps', comm)
        self.assertNotIn('esconv', comm)
        self.assertNotIn('uic', comm)

    def test_cli_list_and_summary(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            with self.assertRaises(SystemExit) as cm:
                cli.main(['list', '--commercial-only'])
            self.assertEqual(cm.exception.code, 0)
        self.assertIn('lifesnaps', buf.getvalue())
        self.assertNotIn('esconv', buf.getvalue())

    def test_missing_dataset_suggests_bb_fetch(self):
        with self.assertRaises(FileNotFoundError) as cm:
            list(load.events('nonexistent_study_xyz'))
        self.assertIn('bb fetch nonexistent_study_xyz', str(cm.exception))


if __name__ == '__main__':
    unittest.main()
