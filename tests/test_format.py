"""Every events.jsonl keeps to the one format. python3 -I tests/test_format.py"""
import glob, json, os, sys, unittest
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'scripts'))
from taxonomy import ACTS, all_crosswalks, all_behaviors, all_constructs, domain_of
BEHAVIORS, CONSTRUCTS = all_behaviors(), all_constructs()
CORE = {'dataset', 'domain', 'unit', 't', 'seq', 'kind'}
KIND = {'intention': {'behavior', 'target', 'unit_of_measure', 'horizon', 'set_by'}, 'opportunity': {'available', 'planned'},
        'prompt': {'prompted', 'p_prompt'}, 'report': {'asked_by', 'answered', 'within'}, 'behavior': {'behavior', 'value', 'unit_of_measure', 'source', 'window'},
        'measure': {'construct', 'instrument', 'value'}, 'turn': {'role', 'act', 'act_source', 'native', 'text'}, 'outcome': {'name', 'value'}}

class Format(unittest.TestCase):
    def test_every_row_has_the_core_and_its_kind_fields(self):
        files = glob.glob(os.path.join(H, '..', 'data', '*', 'events.jsonl'))
        self.assertTrue(files)
        for f in files:
            for n, l in enumerate(open(f)):
                r = json.loads(l)
                self.assertTrue(CORE <= set(r), (f, n))
                self.assertIn(r['kind'], KIND, (f, n)); self.assertTrue(KIND[r['kind']] <= set(r), (f, n, r['kind']))
                self.assertEqual(r['domain'], domain_of(r['dataset']))
                self.assertTrue(r['unit'].startswith(r['dataset'] + ':'))
                if r['kind'] == 'turn': self.assertIn(r['role'], ('helper', 'client')); self.assertTrue(r['act'] is None or r['act'] in ACTS)
                if r['kind'] == 'report': self.assertIsInstance(r['answered'], bool)
                if r['kind'] in ('intention', 'behavior'): self.assertIn(r['behavior'], BEHAVIORS)
                if r['kind'] == 'measure': self.assertIn(r['construct'], CONSTRUCTS)

    def test_crosswalk_maps_only_to_shared_acts(self):
        for ds, m in all_crosswalks().items(): self.assertTrue(set(m.values()) <= set(ACTS), ds)

if __name__ == '__main__':
    unittest.main()
