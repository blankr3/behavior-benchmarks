"""Plug-in fingerprint layer and phase-diagram visuals. python3 -I tests/test_fingerprint.py"""
import os, random, sys, unittest
H = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(H, '..')
sys.path.insert(0, os.path.join(R, 'scripts'))
import fingerprint, schema

class Fingerprint(unittest.TestCase):
    def _synthetic(self, n_people=24, n_days=40):
        rng = random.Random(42)
        rows = []
        for p in range(n_people):
            lean = 0.25 + 0.6 * (p / max(1, n_people - 1))
            for d in range(n_days):
                rows.append(schema.ev('synth', 'custom_domain', f'u{p}', d, d, 'report',
                                      asked_by='app', answered=rng.random() < lean, within='same day'))
        return rows

    def test_valid_external_study_produces_paramagnetic_fingerprint(self):
        res = fingerprint.analyze(self._synthetic(), name='synth')
        self.assertTrue(res['valid'])
        self.assertIsNotNone(res['spin_chain'])
        self.assertLess(res['spin_chain']['lam'], 0.25)
        self.assertIn('weak-memory', res['spin_chain']['regime'])
        self.assertIsNotNone(res['stability_stayers'])
        self.assertGreater(res['stability_stayers']['rho'], 0.3)
        self.assertGreaterEqual(res['benchmarks']['n_physics_studies'], 15)

    def test_custom_behavior_allowed_by_default_and_flagged_in_strict_mode(self):
        rows = [schema.ev('ext', 'work', 'u1', 0, 0, 'behavior', behavior='work.deep_focus_min',
                          value=45, unit_of_measure='minutes', source='log', window='day')]
        ok = fingerprint.analyze(rows, name='ext', strict_taxonomy=False)
        self.assertTrue(ok['valid'])
        self.assertIn('work.deep_focus_min', ok['custom_terms']['behaviors'])
        strict = fingerprint.analyze(rows, name='ext', strict_taxonomy=True)
        self.assertFalse(strict['valid'])

    def test_invalid_row_is_rejected(self):
        bad = [{'dataset': 'x', 'kind': 'report'}]
        res = fingerprint.analyze(bad, name='x')
        self.assertFalse(res['valid'])
        self.assertTrue(res['errors'])

    def test_physics_visuals_exist(self):
        for rel in ('visuals/physics/phase_diagram.svg', 'visuals/physics/phase_diagram.png',
                    'visuals/physics/who_vs_when.svg', 'visuals/physics/who_vs_when.png',
                    'visuals/physics/susceptibility.svg', 'visuals/physics/susceptibility.png',
                    'visuals/physics/network_coupling.svg', 'visuals/physics/network_coupling.png',
                    'visuals/physics/index.html', 'visuals/streaks/index.html',
                    'exploratory/susceptibility_stepup.json', 'exploratory/streaks_calibration.json',
                    'exploratory/network_coupling.json'):
            p = os.path.join(R, rel)
            self.assertTrue(os.path.isfile(p) and os.path.getsize(p) > 200, rel)

if __name__ == '__main__':
    unittest.main()
