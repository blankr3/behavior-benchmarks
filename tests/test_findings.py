import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))
import findings


class Findings(unittest.TestCase):
    def test_records_valid_and_outputs_current(self):
        items = findings.load()  # checks fields, status, basis, unique ids, source files exist
        self.assertGreater(len(items), 0)
        self.assertEqual(open(os.path.join(findings.R, 'FINDINGS.md'), encoding='utf-8').read(), findings.md(items))
        self.assertEqual(open(os.path.join(findings.R, 'visuals/findings/index.html'), encoding='utf-8').read(),
                         findings.page(items))


if __name__ == '__main__':
    unittest.main()
