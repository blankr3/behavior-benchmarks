"""Verify audited evidence_pack.json, FINDINGS.md, visuals/findings/index.html, and constrained-LLM verifier."""
import os, sys, unittest

_S = os.path.join(os.path.dirname(__file__), '..', 'scripts')
for _p in (_S, os.path.join(_S, 'benchmark')):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import findings
import interpret


class Findings(unittest.TestCase):
    def test_evidence_pack_valid_and_outputs_current(self):
        pack = findings.load()
        self.assertGreaterEqual(len(pack['findings']), 15)
        # Ensure zero WIP literature cards ever leak into the audited findings board
        for item in pack['findings']:
            self.assertNotIn('literature/', item['source_file'])
        with open(os.path.join(findings.R, 'FINDINGS.md'), encoding='utf-8') as f:
            self.assertEqual(f.read(), findings.md(pack))
        with open(os.path.join(findings.R, 'visuals/findings/index.html'), encoding='utf-8') as f:
            self.assertEqual(f.read(), findings.page(pack))

    def test_llm_verifier_catches_hallucinated_numbers_and_confidence_upgrades(self):
        pack = findings.load()
        good = {
            'executive_summary': ['Across 51 datasets, early answering predicts later answering at rho 0.615.'],
            'interpretations': [
                {
                    'id': f['id'],
                    'confidence': f['confidence'],
                    'plain_english': f['claim'],
                    'does_not_say': f['caveat'],
                    'implication': 'Design ongoing support structures rather than assuming solo momentum.',
                }
                for f in pack['findings']
            ],
        }
        self.assertEqual(interpret.verify_interpretations(pack, good), [])

        bad = {
            'executive_summary': ['A totally invented 73.81% lift across studies.'],
            'interpretations': [
                {**good['interpretations'][0], 'confidence': 'exploratory', 'plain_english': 'Hallucinated 99.4% accuracy.'},
                *good['interpretations'][1:],
            ],
        }
        errs = interpret.verify_interpretations(pack, bad)
        self.assertTrue(any('confidence mismatch' in e for e in errs), errs)
        self.assertTrue(any('99.4%' in e for e in errs), errs)
        self.assertTrue(any('73.81%' in e for e in errs), errs)


if __name__ == '__main__':
    unittest.main()
