"""Experiment 2, family recognition: which of ten distributions fits the answer?

    python -m experiments.exp2 generate | run [--limit N] | analyze
Reported: mean probability on each family by true family, and the top choice.
"""
import argparse

import numpy as np

from experiments import requests as rq
from jev import cohort, core, families as fam

FOLDER = core.DATA / 'exp2'


def generate(folder=FOLDER, draws=None):
    settings = [s for s in cohort.load() if draws is None or s['draw'] in draws]
    return core.freeze(folder, [rq.exp2(s) for s in settings], experiment='exp2 family recognition',
                       cohort_seed=cohort.SEED)


def probabilities(case, folder=FOLDER):
    """Probabilities in the fixed family ORDER (the menu itself is shuffled per setting)."""
    w, raw = core.answers(folder, case, 'family')
    by = dict(zip(case['menu'], w))
    return np.array([by[f] for f in fam.ORDER]), raw


def analyze(folder=FOLDER):
    manifest = core.read(folder / 'manifest.json')
    rows = []
    for case in manifest['cases']:
        v, raw = probabilities(case, folder)
        top = np.flatnonzero(v == v.max())
        rows.append(dict(id=case['id'], template=case['template'], family=case['family'], probabilities=v.tolist(),
                         top=[fam.ORDER[i] for i in top], correct_probability=float(v[fam.ORDER.index(case['family'])])))
    mean = {f: np.mean([r['probabilities'] for r in rows if r['family'] == f], axis=0).tolist() for f in fam.ORDER}
    top_correct = {f: sum(r['top'] == [f] for r in rows if r['family'] == f) for f in fam.ORDER}
    summary = dict(order=fam.ORDER, mean_probability=mean, top_choice_correct=top_correct,
                   settings_per_family={f: sum(r['family'] == f for r in rows) for f in fam.ORDER},
                   ties=sum(len(r['top']) > 1 for r in rows),
                   below_one=sum(r['correct_probability'] < 1 - 1e-12 for r in rows))
    core.write_json(folder / 'results.json', dict(summary=summary, settings=rows))
    print(core.dumps({k: v for k, v in summary.items() if k != 'mean_probability'}))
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
