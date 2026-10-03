"""Experiment 3, autoregressive parameters: Jev's top family from Experiment 2, then its native parameters.

    python -m supplementary.experiments.exp3 generate | run [--limit N] | analyze
Generate needs Experiment 2's responses. Code builds the law from Jev's answers:
weighted mixture (every grid tuple, weighted by the product of Jev's parameter probabilities)
and MAP (each parameter's most probable value; ties -> median tied value). Score: TV.
"""
import argparse

import numpy as np

from experiments import exp2, requests as rq
from jev import cohort, core, families as fam

FOLDER = core.DATA / 'exp3'


def chosen_families(source=exp2.FOLDER):
    """Jev's top family per setting from Experiment 2 (ties -> first tied family in the fixed ORDER)."""
    out = {}
    for case in core.read(source / 'manifest.json')['cases']:
        v, _ = exp2.probabilities(case, source)
        out[case['id']] = fam.ORDER[int(np.argmax(v))]
    return out


def generate(folder=FOLDER, source=exp2.FOLDER):
    chosen = chosen_families(source)
    settings = [s for s in cohort.load() if s['id'] in chosen]
    return core.freeze(folder, [rq.exp3(s, chosen[s['id']]) for s in settings],
                       experiment='exp3 autoregressive parameters', cohort_seed=cohort.SEED,
                       source=f'{source.relative_to(core.ROOT)}/raw (top family per setting)')


def analyze(folder=FOLDER, direct_folder=core.DATA / 'exp1'):
    settings = {s['id']: s for s in cohort.load()}
    direct = {r['id']: r['tv'] for r in core.read(direct_folder / 'results.json')['settings']}
    rows = []
    for case in core.read(folder / 'manifest.json')['cases']:
        s = settings[case['id']]
        t, p, chosen = s['template'], s['parameters'], case['chosen']
        specs, ws = [], []
        for name, values in case['grids'].items():
            w, _ = core.answers(folder, case, name)
            specs.append((name, np.array(values)))
            ws.append(w)
        mix, q_map, maps, covered = fam.reconstruct(t, p, chosen, specs, ws)
        e = np.array(s['expected'])
        row = dict(id=case['id'], template=t, family=s['family'], chosen=chosen, map_parameters=maps,
                   covered_weight=covered,
                   tv_mixture=1. if mix is None else core.tv(mix, e), tv_map=1. if q_map is None else core.tv(q_map, e),
                   tv_direct=direct.get(case['id']),
                   mixture=None if mix is None else mix.tolist(), map=None if q_map is None else q_map.tolist())
        if chosen == s['family']:
            row['truth'] = fam.truth(t, p)
        rows.append(row)
    strata = [r['template'] for r in rows]
    keys = ['tv_direct', 'tv_mixture', 'tv_map']
    arrays = {k: np.array([r[k] for r in rows]) for k in keys}
    arrays['mixture_minus_direct'] = arrays['tv_mixture'] - arrays['tv_direct']
    arrays['map_minus_direct'] = arrays['tv_map'] - arrays['tv_direct']
    summary = dict(all=core.bootstrap(arrays, strata)[0], families={})
    for f in fam.ORDER:
        idx = [i for i, r in enumerate(rows) if r['family'] == f]
        summary['families'][f] = core.bootstrap({k: a[idx] for k, a in arrays.items()}, [strata[i] for i in idx])[0]
    summary['chosen_matches_true_family'] = sum(r['chosen'] == r['family'] for r in rows)
    core.write_json(folder / 'results.json', dict(summary=summary, settings=rows))
    print(core.dumps(summary['all']))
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
