"""The shared cohort: 10 families x 5 templates x 20 parameter draws = 1,000 settings.

Experiments 1-3 use every setting; Experiment 4 uses draw 0 of each template (50 settings).
The cohort file records the drawn parameters and the exact answer probabilities; it is
never shown to Jev.
"""
import numpy as np

from jev import core, physics as ph

SEED = 20260930
DRAWS = 20
PATH = core.DATA / 'cohort.json'


def build():
    rng = np.random.default_rng(SEED)
    settings = []
    for template in ph.TEMPLATES:
        for draw in range(DRAWS):
            p = ph.sample(template, rng)
            labels, expected, edges = ph.choices(template, p)
            assert abs(expected.sum() - 1) < 1e-9 and (expected >= 0).all(), template
            settings.append(dict(id=f'{template}_d{draw:02d}', template=template, family=template[0],
                                 draw=draw, parameters=p, labels=labels, expected=expected.tolist(),
                                 edges=None if edges is None else [str(x) if not np.isfinite(x) else float(x) for x in edges]))
    return dict(seed=SEED, draws=DRAWS, settings=settings)


def load():
    data = build()
    if PATH.exists():
        assert core.read(PATH) == core.read_value(data), 'cohort.json differs from the code; do not edit either silently'
    else:
        core.write_json(PATH, data)
    return data['settings']
