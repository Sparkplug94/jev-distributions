import unittest

import numpy as np

from experiments import exp6


class MathLadderTests(unittest.TestCase):
    def setUp(self):
        self.cases = exp6.cases()

    def test_no_answer_in_state(self):
        # Level 0 is the copy control and states its answer on purpose.
        self.assertFalse(any(exp6.leaks(c['payload']['state'], c['truth']) for c in self.cases if c['level'] > 0))

    def test_truth_not_in_the_middle(self):
        pos = [c['truth_choice'] for c in self.cases]
        self.assertEqual(len(self.cases), 200)
        self.assertTrue(all(6 <= p <= 45 for p in pos))
        self.assertGreater(np.std(pos), 8)

    def test_truth_inside_its_choice_and_perfect_score(self):
        for c in self.cases:
            e, k = c['edges'], c['truth_choice'] - 1
            self.assertTrue(e[k] <= c['truth'] < e[k + 1])
            q = np.zeros(50)
            q[c['truth_choice']] = 1
            s = exp6.score(c, q)
            self.assertEqual((s['w1'], s['close'], s['top_offset']), (0., 1., 0))
