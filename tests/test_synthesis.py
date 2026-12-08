"""Pooling across datasets, and a page for every dataset in the catalog. python3 -I tests/test_synthesis.py"""
import json, os, sys, unittest
H = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(H, '..')
for _p in (os.path.join(R, 'scripts'), os.path.join(R, 'scripts', 'benchmark')):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import synthesis

class Pool(unittest.TestCase):
    def test_datasets_that_agree_pool_to_their_value_with_no_disagreement(self):
        p = synthesis.pool([('a', .5, [.4, .6]), ('b', .5, [.3, .7]), ('c', .5, [.45, .55])], 'rho')
        self.assertAlmostEqual(p['pooled'], .5, 2); self.assertEqual(p['i2'], 0.0); self.assertEqual(p['k'], 3)

    def test_datasets_that_disagree_give_a_wide_prediction_interval(self):
        p = synthesis.pool([('a', .1, [.05, .15]), ('b', .8, [.77, .83]), ('c', .5, [.46, .54]), ('d', -.2, [-.25, -.15])], 'rho')
        self.assertGreater(p['i2'], .9); self.assertLess(p['prediction95'][0], 0); self.assertGreater(p['prediction95'][1], .8)
        self.assertLess(p['prediction95'][0], p['ci95'][0]); self.assertGreater(p['prediction95'][1], p['ci95'][1])

    def test_an_estimate_without_an_interval_is_left_out(self):
        p = synthesis.pool([('a', .6, [.5, .7]), ('b', .6, None), ('c', .7, [.6, .8]), ('d', .5, [.5, .5])], 'auroc')
        self.assertEqual(p['datasets'], ['a', 'c'])

    def test_many_comparisons_with_no_effect_leave_none(self):
        self.assertEqual(synthesis.bh([.04, .2, .5, .03, .9, .6, .3, .7]), set())
        self.assertEqual(synthesis.bh([.0001, .2, .5, .9]), {0})

class Pages(unittest.TestCase):
    def test_every_dataset_in_the_catalog_has_a_page_with_source_and_license(self):
        C = json.load(open(os.path.join(R, 'catalog.json'))); self.assertGreaterEqual(len(C), 49)
        idx = open(os.path.join(R, 'datasets', 'README.md')).read()
        for n, c in C.items():
            page = open(os.path.join(R, 'datasets', n + '.md')).read()
            self.assertIn(c['url'], page, n); self.assertIn('| License |', page, n); self.assertIn(f'({n}.md)', idx, n)
            self.assertTrue(c.get('citation'), n); self.assertTrue(c.get('license'), n)

if __name__ == '__main__':
    unittest.main()
