import unittest

import numpy as np

from jev import cohort, shape


class ShapeTests(unittest.TestCase):
    def test_theory_profile_is_flat(self):
        for s in cohort.load()[::37]:
            np.testing.assert_allclose(shape.profile(s['expected'], s['expected']), 1, atol=1e-9)

    def test_hand_computed_transport(self):
        np.testing.assert_allclose(np.array([.95, .05]) @ shape.transport([.8, .2], 2), [.95 * .625, .95 * .375 + .05])
        # A zero-theory category at the top edge sends its probability to the last bin.
        np.testing.assert_allclose(np.array([.5, .3, .2]) @ shape.transport([.5, .5, 0.], 2), [.5, .5])

    def test_groups(self):
        counts = {}
        for s in cohort.load():
            g = shape.group(s['template'], s['parameters'])
            counts.setdefault(g, set()).add(s['family'])
        self.assertEqual(counts['skewed'] & {'G', 'L', 'X'}, set())
        self.assertIn('X', counts['boundary'])
        self.assertTrue({'M', 'R'} <= counts['skewed'])
        self.assertIn('U', counts[None])


if __name__ == '__main__':
    unittest.main()
