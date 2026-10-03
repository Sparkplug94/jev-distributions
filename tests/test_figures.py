import unittest

import numpy as np

from figures import common as cm


class FigureHelperTests(unittest.TestCase):
    def test_pp_identity(self):
        p = np.array([.2, .3, .5])
        np.testing.assert_allclose(cm.pp_curve(p, p), np.linspace(0, 1, 101), atol=1e-12)

    def test_pp_keeps_tail_mass(self):
        # Jev puts .4 on a choice with no theoretical probability above the support.
        p, q = np.array([.5, .5, 0.]), np.array([.3, .3, .4])
        c = cm.pp_curve(q, p, np.array([0, .5, 1]))
        np.testing.assert_allclose(c, [0, .3, 1])


if __name__ == '__main__':
    unittest.main()
