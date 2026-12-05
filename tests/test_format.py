"""Every events.jsonl keeps to the one format. python3 -I tests/test_format.py"""
import glob, json, os, sys, unittest
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'scripts'))
from common import ACTS, CROSSWALK, DOMAIN
CORE = {'dataset', 'domain', 'unit', 'day', 'seq', 'kind'}
KIND = {'ask': {'asked_by', 'answered', 'within', 'exposure_day'}, 'goal': {'goal_met'}, 'outcome': {'name', 'value'},
        'turn': {'role', 'act', 'act_source', 'native', 'text'}}

class Format(unittest.TestCase):
    def test_every_row_has_the_core_and_its_kind_fields(self):
        files = glob.glob(os.path.join(H, '..', 'data', '*', 'events.jsonl'))
        self.assertTrue(files)
        for f in files:
            for n, l in enumerate(open(f)):
                r = json.loads(l)
                self.assertTrue(CORE <= set(r), (f, n))
                self.assertIn(r['kind'], KIND, (f, n)); self.assertTrue(KIND[r['kind']] <= set(r), (f, n, r['kind']))
                self.assertEqual(r['domain'], DOMAIN[r['dataset']])
                self.assertTrue(r['unit'].startswith(r['dataset'] + ':'))
                if r['kind'] == 'turn': self.assertIn(r['role'], ('helper', 'client')); self.assertTrue(r['act'] is None or r['act'] in ACTS)
                if r['kind'] == 'ask': self.assertIsInstance(r['answered'], bool)

    def test_crosswalk_maps_only_to_shared_acts(self):
        for ds, m in CROSSWALK.items(): self.assertTrue(set(m.values()) <= set(ACTS), ds)

if __name__ == '__main__':
    unittest.main()
