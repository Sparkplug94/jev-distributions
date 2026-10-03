"""Experiment 7 controls: a × b (RC1) and a × b / c (RC2), on R1's exact inputs.

    python -m experiments.exp7c generate | run [--limit N] | analyze
The 20 draws reuse the a, b and c of Experiment 7's R1 (read from its frozen manifest), so RC1 → RC2 → R1
adds one operation at a time on the same numbers. Menus follow R1's rule: fixed per row; the answer range
implied by the input ranges (a, c 1–10; b 100–1000), widened by about half a decade on each side; 38
log-spaced bins plus two open-ended choices (40 choices). R1: √(a b / c) 3.16–100 → menu 1–300.
RC1: a b 100–10⁴ → menu 31.6–30,000. RC2: a b / c 10–10⁴ → menu 3.16–30,000.
"""
import argparse
import math
import re

import numpy as np

from experiments import exp7, requests as rq
from jev import core

FOLDER = core.DATA / 'exp7c'
ROWS = ['RC1', 'RC2']
MENUS = {'RC1': (10 ** 1.5, 3e4), 'RC2': (10 ** .5, 3e4)}
QUESTION = dict(RC1='Evaluate a × b.', RC2='Evaluate a × b / c.')
NAMES = dict(RC1='a × b, plain numbers', RC2='a × b / c, plain numbers')


def r1_inputs():
    """(draw, state, a, b, c) for Experiment 7's R1, exactly as sent."""
    out = []
    for case in core.read(exp7.FOLDER / 'manifest.json')['cases']:
        if case['row'] == 'R1':
            a, b, c = (float(x) for x in re.findall(r'= ([0-9]+(?:\.[0-9]+)?)', case['payload']['state']))
            assert abs(math.sqrt(a * b / c) / case['truth'] - 1) < 1e-12
            out.append((case['draw'], case['payload']['state'], a, b, c))
    return out


def menu_edges(row):
    lo, hi = MENUS[row]
    edges = [float(exp7.label(v)) for v in np.geomspace(lo, hi, exp7.BINS + 1)]
    assert len(set(edges)) == len(edges)
    return edges


def cases():
    out = []
    for row in ROWS:
        edges = menu_edges(row)
        for d, state, a, b, c in r1_inputs():
            truth = a * b if row == 'RC1' else a * b / c
            k = int(np.searchsorted(edges, truth, side='right'))
            out.append(core.request(f'{row}_d{d:02d}', state, dict(answer=rq.choice(QUESTION[row], exp7.labels(edges))),
                                    row=row, menu=row, draw=d, truth=truth, edges=edges, truth_choice=k,
                                    leak=exp7.leaks(state, truth)))
    return out


def summarize(rows):
    out = {}
    for row in ROWS:
        r = [x for x in rows if x['row'] == row]
        logc = np.log10([x['centre_ratio'] for x in r])
        out[row] = dict(n=len(r), within=core.bootstrap(np.array([x['within'] for x in r]), [0] * len(r)),
                        centre_ratio=float(10 ** np.median(logc)), centre_log=core.bootstrap(logc, [0] * len(r)),
                        open_mass=float(np.mean([x['open_mass'] for x in r])),
                        top_p=float(np.median([x['top_p'] for x in r])))
    return out


def generate(folder=FOLDER):
    return core.freeze(folder, cases(), experiment='exp7 controls RC1 RC2', source='data/exp7 R1 inputs')


def analyze(folder=FOLDER):
    rows = []
    for case in core.read(folder / 'manifest.json')['cases']:
        q, _ = core.answers(folder, case)
        rows.append(dict(id=case['id'], row=case['row'], menu=case['menu'], draw=case['draw'], truth=case['truth'],
                         q=q.tolist(), **exp7.score(case, q)))
    summary = summarize(rows)
    core.write_json(folder / 'results.json', dict(summary=summary, settings=rows))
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
        for k, v in analyze().items():
            print(k, round(v['within']['mean'], 3), round(v['centre_ratio'], 3))
