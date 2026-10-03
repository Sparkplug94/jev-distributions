"""Experiment 1, naive calibration: Jev answers the measurement question on fixed bins.

    python -m experiments.exp1 generate | run [--limit N] | analyze
Score: total variation (TV) between Jev's choice probabilities and the exact bin masses.
"""
import argparse

import numpy as np

from experiments import requests as rq
from jev import cohort, core

FOLDER = core.DATA / 'exp1'


def generate(folder=FOLDER, draws=None):
    settings = [s for s in cohort.load() if draws is None or s['draw'] in draws]
    return core.freeze(folder, [rq.exp1(s) for s in settings], experiment='exp1 naive calibration',
                       cohort_seed=cohort.SEED)


def analyze(folder=FOLDER):
    settings = {s['id']: s for s in cohort.load()}
    manifest = core.read(folder / 'manifest.json')
    rows = []
    for case in manifest['cases']:
        s = settings[case['id']]
        q, raw = core.answers(folder, case)
        rows.append(dict(id=case['id'], template=s['template'], family=s['family'], q=q.tolist(),
                         tv=core.tv(q, s['expected']), model=raw['response'].get('model')))
    tvs = np.array([r['tv'] for r in rows])
    strata = [r['template'] for r in rows]
    summary = dict(all=core.bootstrap(tvs, strata), families={})
    for f in sorted({r['family'] for r in rows}):
        idx = [i for i, r in enumerate(rows) if r['family'] == f]
        summary['families'][f] = core.bootstrap(tvs[idx], [strata[i] for i in idx])
    core.write_json(folder / 'results.json', dict(summary=summary, settings=rows))
    print(core.dumps(dict(all=summary['all'], models=sorted({str(r['model']) for r in rows}))))
    return summary


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('command', choices=['generate', 'run', 'analyze'])
    ap.add_argument('--limit', type=int)
    a = ap.parse_args()
    if a.command == 'generate':
        print(len(generate()['cases']), 'requests frozen')
    elif a.command == 'run':
        core.run(FOLDER, limit=a.limit)
    else:
        analyze()
