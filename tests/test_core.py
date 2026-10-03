import unittest

import numpy as np

from jev import cohort, families as fam, physics as ph

SETTINGS = cohort.load()
FORBIDDEN = ('distribution', 'distributed according', 'follows a', 'probability density', 'mean-square', 'random variable')


class CohortTests(unittest.TestCase):
    def test_size(self):
        self.assertEqual(len(SETTINGS), 1000)
        self.assertEqual(len({s['template'] for s in SETTINGS}), 50)

    def test_choices_fixed_within_template(self):
        by = {}
        for s in SETTINGS:
            if s['family'] in 'B':
                continue
            by.setdefault(s['template'], set()).add(tuple(s['labels']))
        for t, labels in by.items():
            self.assertEqual(len(labels), 1, t)

    def test_fifty_choices_except_levels(self):
        for s in SETTINGS:
            if s['family'] != 'B':
                self.assertEqual(len(s['labels']), 50, s['id'])

    def test_mass_mostly_inside_the_bounded_bins(self):
        for s in SETTINGS:
            q = np.array(s['expected'])
            t = s['template']
            if t in ph.SIGNED:
                inside = q[1:-1].sum()
                self.assertGreater(inside, .88 if s['family'] == 'L' else .99, s['id'])
            elif t in ph.POSITIVE:
                self.assertGreater(q[:-1].sum(), .99, s['id'])
            elif s['family'] == 'P':
                self.assertLess(q[-1], 1e-4, s['id'])

    def test_no_answer_text_in_scenarios_or_questions(self):
        for s in SETTINGS:
            text = ph.TEMPLATES[s['template']][0].format(**s['parameters']) + ' ' + ph.question(s['template'], s['parameters'])
            text = text.lower().replace('uniformly distributed', '').replace('distributed homogeneously', '')
            for word in FORBIDDEN:
                self.assertNotIn(word, text, (s['id'], word))
            self.assertNotIn(ph.FAMILIES[s['family']].split()[0].lower(), text, s['id'])

    def test_true_law_reproduced_by_family_code(self):
        for s in SETTINGS:
            q = fam.on_choices(s['template'], s['parameters'], s['family'], fam.truth(s['template'], s['parameters']))
            self.assertLess(.5 * np.abs(q - np.array(s['expected'])).sum(), 1e-9, s['id'])

    def test_nearest_grid_floor(self):
        floors = {}
        for s in SETTINGS:
            t, p, f = s['template'], s['parameters'], s['family']
            true = fam.truth(t, p)
            theta = {}
            for name, values, _, _ in fam.specs(t, p, f):
                v = true[name]
                self.assertTrue(values.min() <= v <= values.max(), (s['id'], name, v))
                theta[name] = float(values[np.argmin(np.abs(np.log(np.abs(values) + 1e-300) - np.log(abs(v) + 1e-300)))
                                    if name not in ('mean', 'center', 'lower', 'upper') else np.argmin(np.abs(values - v))])
            q = fam.on_choices(t, p, f, theta)
            floors.setdefault(f, []).append(.5 * np.abs(q - np.array(s['expected'])).sum())
        for f, v in floors.items():
            self.assertLess(np.mean(v), .06, (f, np.mean(v)))


class RequestFormTests(unittest.TestCase):
    def test_tutorial_form(self):
        from experiments import requests as rq
        for s in SETTINGS[::13]:
            for r in (rq.exp1(s), rq.exp2(s), rq.exp3(s, s['family'])):
                p = r['payload']
                self.assertIsInstance(p['state'], str)
                self.assertEqual(set(p), {'model', 'state', 'questions'})
                for q in p['questions'].values():
                    self.assertEqual(set(q), {'type', 'instructions', 'criteria'})
                    self.assertTrue(all(v == '' for v in q['criteria'].values()))
                self.assertNotIn('distribution', p['state'].split(rq.FAMILY_QUESTION)[0].lower())


if __name__ == '__main__':
    unittest.main()
