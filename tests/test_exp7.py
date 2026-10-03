import unittest

import numpy as np

from experiments import exp7


class FailureAnalysisTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = exp7.cases()

    def test_counts_and_choices(self):
        self.assertEqual(len(self.cases), 240)
        self.assertTrue(all(len(c['payload']['questions']['answer']['criteria']) == 40 for c in self.cases))

    def test_no_answer_in_state_and_ascii_powers(self):
        for c in self.cases:
            state = c['payload']['state']
            self.assertFalse(exp7.leaks(state, c['truth']), c['id'])
            self.assertNotIn('⁻', state)
            self.assertNotIn('e-', state)

    def test_menus_fixed_per_row_and_truth_inside(self):
        menus = {}
        for c in self.cases:
            menus.setdefault((c['row'], c['menu']), set()).add(tuple(c['edges']))
            e, k = c['edges'], c['truth_choice']
            self.assertTrue(1 <= k <= 38 and e[k - 1] <= c['truth'] < e[k])
        self.assertTrue(all(len(v) == 1 for v in menus.values()))

    def test_paired_physical_draws(self):
        # R3 states m in kg at 5 significant figures, so its truth differs from R4-R6 by ~1e-5 relative.
        truth = {}
        for c in self.cases:
            if c['row'] in ('R3', 'R4', 'R5', 'R6'):
                truth.setdefault(c['draw'], []).append(c['truth'])
        self.assertTrue(all(max(v) / min(v) - 1 < 1e-4 for v in truth.values()))

    def test_perfect_answer_scores(self):
        c = self.cases[0]
        q = np.zeros(40)
        q[c['truth_choice']] = 1
        s = exp7.score(c, q)
        self.assertGreater(s['within'], .5)
        self.assertLess(abs(np.log10(s['centre_ratio'])), np.log10(1.17))
