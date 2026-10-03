import re
import unittest

import numpy as np
from scipy import stats
from scipy.integrate import quad

from jev import grammar as gm, physics as ph


class GrammarTests(unittest.TestCase):
    def test_worked_example_is_laplace(self):
        tr = dict(template='example', ast=None, parameters=[], history=[], parameter_decisions=[])
        for a in gm.EXAMPLE_ACTIONS:
            gm.apply(tr, a)
        self.assertIsNone(gm.hole(tr['ast']))
        self.assertEqual(gm.EXAMPLE['completed_program'], 'lambda x: ' + gm.render(tr['ast']))
        w = lambda x: gm.evaluate(tr['ast'], x, {'p0': 1.})
        self.assertAlmostEqual(quad(w, -np.inf, np.inf)[0], 2, places=8)
        for x in (-2.5, 0, 1, 3.7):
            self.assertAlmostEqual(w(x) / 2, stats.laplace(1, 1).pdf(x), places=12)

    def test_example_is_not_a_tested_family(self):
        text = str(gm.EXAMPLE).lower()
        for name in ('gauss', 'normal', 'lorentz', 'cauchy', 'boltzmann', 'maxwell', 'gamma', 'exponential distribution',
                     'poisson', 'binomial', 'rayleigh', 'uniform'):
            self.assertIsNone(re.search(r'\b' + name + r'\b', text), name)

    def test_flat_program_is_not_the_box_law(self):
        # Normalization uses the answer choices, so w(x) = 1 is flat over the fixed range, not over the true box.
        s = dict(template='U1', parameters=dict(L=5.0))
        tr = dict(template='U1', ast=None, parameters=[], history=[], parameter_decisions=[])
        gm.apply(tr, 'one')
        q = gm.normalize(tr, s, {})
        np.testing.assert_allclose(q, np.full(50, .02))
        truth = ph.choices('U1', s['parameters'])[1]
        self.assertGreater(.5 * np.abs(q - truth).sum(), .4)


if __name__ == '__main__':
    unittest.main()
